#!/usr/bin/env node
/**
 * SSH_ASKPASS helper — what OpenSSH actually execs (via the tiny wrapper script
 * `electron/remote-ssh.ts` writes into userData) whenever it needs a secret or a
 * yes/no confirmation from a human and cannot fall back to a tty
 * (`SSH_ASKPASS_REQUIRE=force`, set on every ssh/scp child `RemoteSshManager` spawns
 * in the desktop shell — see that file's `extraEnv`). Runs on Electron's OWN Node
 * (`ELECTRON_RUN_AS_NODE=1`, since a packaged app carries no standalone `node`
 * binary), so this file is deliberately plain CommonJS with zero dependencies. It
 * ships as-is: `build/askpass.cjs` in a dev run, `<resourcesPath>/askpass.cjs` once
 * packaged (see `electron-builder.yml`'s `extraResources`) — never bundled, never
 * transpiled.
 *
 * Protocol (see `electron/askpass-server.ts` for the main-process side): connect to
 * the unix socket at `AGICODE_ASKPASS_SOCK`, send one line of JSON
 * `{id, prompt, kind}`, read one line of JSON back `{answer}`.
 *   - `answer` a string → write it to stdout (+ newline), exit 0. OpenSSH reads this
 *     as the secret (or, for a `confirm` kind, as the dialog's free-form response).
 *   - `answer: null` (cancelled, or nothing ever answered) → write nothing, exit 1.
 *     OpenSSH treats a non-zero exit as "no answer" and gives up the connection
 *     attempt — this is deliberately the SAME outcome as any transport failure
 *     below, so a broken bridge fails the ssh attempt cleanly instead of hanging it
 *     or falling through to an interactive tty prompt that doesn't exist here.
 *   - No socket configured, connection refused, malformed reply, or the reply never
 *     arriving within the safety timeout — all treated as a cancel too. Nothing is
 *     ever printed to stderr: a stray stack trace could otherwise leak into an ssh
 *     transcript users might paste into a bug report.
 *
 * `kind` comes from `SSH_ASKPASS_PROMPT`: OpenSSH sets it to "confirm" for a yes/no
 * dialog (e.g. a host-key fingerprint prompt); unset/anything else means a regular
 * secret entry (password/passphrase).
 */
'use strict';

const net = require('node:net');

// Generous on purpose: the human answering the prompt sets the pace here, not the
// network. This only guards against a truly stuck/never-closed connection (e.g. the
// desktop shell quit without draining pending requests) so the spawned ssh child
// eventually gives up rather than becoming an orphaned zombie forever.
const REPLY_TIMEOUT_MS = 10 * 60 * 1000;

function cancel() {
  process.exit(1);
}

function main() {
  const prompt = process.argv[2] || '';
  const kind = process.env.SSH_ASKPASS_PROMPT === 'confirm' ? 'confirm' : 'secret';
  const sockPath = process.env.AGICODE_ASKPASS_SOCK || '';
  if (!sockPath) {
    cancel();
    return;
  }

  const id = `${process.pid}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
  const socket = net.connect(sockPath);
  let buf = '';
  let settled = false;

  const finish = (fn) => {
    if (settled) return;
    settled = true;
    clearTimeout(timer);
    fn();
  };

  const timer = setTimeout(() => {
    finish(() => {
      socket.destroy();
      cancel();
    });
  }, REPLY_TIMEOUT_MS);
  // An un-refed timer never keeps this process alive on its own — only the socket does.
  if (typeof timer.unref === 'function') timer.unref();

  socket.setEncoding('utf8');
  socket.on('connect', () => {
    socket.write(`${JSON.stringify({ id, prompt, kind })}\n`);
  });
  socket.on('data', (chunk) => {
    buf += chunk;
  });
  socket.on('error', () => finish(cancel));
  socket.on('close', () => {
    finish(() => {
      let parsed;
      try {
        parsed = JSON.parse(buf.trim());
      } catch {
        cancel();
        return;
      }
      if (!parsed || typeof parsed.answer !== 'string') {
        cancel();
        return;
      }
      process.stdout.write(`${parsed.answer}\n`);
      process.exit(0);
    });
  });
}

main();
