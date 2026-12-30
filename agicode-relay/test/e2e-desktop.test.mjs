import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { WebSocket } from 'ws';
import { createRelayServer } from '../src/server.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DESKTOP_SERVER_ENTRY = path.resolve(__dirname, '../../agicode-desktop/resources/server.cjs');

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, '127.0.0.1', () => {
      const { port } = srv.address();
      srv.close(() => resolve(port));
    });
    srv.on('error', reject);
  });
}

function waitFor(predicate, timeoutMs = 15_000, intervalMs = 100) {
  const deadline = Date.now() + timeoutMs;
  return new Promise((resolve, reject) => {
    const tick = async () => {
      try {
        const val = await predicate();
        if (val) {
          resolve(val);
          return;
        }
      } catch {}
      if (Date.now() >= deadline) {
        reject(new Error(`Condition not met within ${timeoutMs}ms`));
        return;
      }
      setTimeout(tick, intervalMs);
    };
    tick();
  });
}

function hkdfKey(sharedSecret, cSalt, sSalt, info) {
  return Buffer.from(
    crypto.hkdfSync('sha256', sharedSecret, Buffer.concat([cSalt, sSalt]), Buffer.from(info, 'utf8'), 32),
  );
}

function encryptSec(key, counter, plaintext) {
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv('aes-256-gcm', key, iv);
  cipher.setAAD(Buffer.from(`mc:${counter}`, 'utf8'));
  const body = Buffer.concat([cipher.update(Buffer.from(plaintext, 'utf8')), cipher.final()]);
  const tag = cipher.getAuthTag();
  return JSON.stringify({
    type: 'sec',
    n: counter,
    ct: Buffer.concat([iv, body, tag]).toString('base64url'),
  });
}

function decryptSec(key, frame) {
  const raw = Buffer.from(frame.ct, 'base64url');
  const iv = raw.subarray(0, 12);
  const tag = raw.subarray(raw.length - 16);
  const body = raw.subarray(12, raw.length - 16);
  const decipher = crypto.createDecipheriv('aes-256-gcm', key, iv);
  decipher.setAAD(Buffer.from(`mc:${frame.n}`, 'utf8'));
  decipher.setAuthTag(tag);
  return Buffer.concat([decipher.update(body), decipher.final()]).toString('utf8');
}

test('E2E: real agicode-desktop server registers and completes E2E relay handshake', async (t) => {
  if (!fs.existsSync(DESKTOP_SERVER_ENTRY)) {
    t.skip(`Desktop server entry not found at ${DESKTOP_SERVER_ENTRY}`);
    return;
  }

  // 1. 启动自建轻量中继（带自定义随机路径）
  const relay = createRelayServer({
    relayPath: '/r/e2e-verify-secret',
    heartbeatMs: 0,
    log: () => {},
  });
  await new Promise((resolve) => relay.server.listen(0, '127.0.0.1', resolve));
  t.after(() => relay.close());

  const relayPort = relay.server.address().port;
  const relayUrl = `ws://127.0.0.1:${relayPort}${relay.relayPath}`;

  // 2. 启动真实 agicode-desktop server.cjs 指向自建中继
  const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'agicode-relay-e2e-'));
  const homeDir = path.join(tmpRoot, 'home');
  const workDir = path.join(tmpRoot, 'work');
  fs.mkdirSync(homeDir, { recursive: true });
  fs.mkdirSync(workDir, { recursive: true });
  t.after(() => fs.rmSync(tmpRoot, { recursive: true, force: true }));

  const desktopPort = await getFreePort();
  const localToken = `e2e-local-${crypto.randomBytes(8).toString('hex')}`;
  let logs = '';

  const proc = spawn(
    process.execPath,
    [DESKTOP_SERVER_ENTRY, 'serve', '--host', '127.0.0.1', '--port', String(desktopPort), '--workdir', workDir],
    {
      cwd: workDir,
      env: {
        ...process.env,
        AGICODE_HOME: homeDir,
        AGICODE_LOCAL_TOKEN: localToken,
        AGICODECHANNEL_RENDEZVOUS: relayUrl,
      },
      stdio: ['ignore', 'pipe', 'pipe'],
    },
  );
  proc.stdout.on('data', (chunk) => {
    logs += String(chunk);
  });
  proc.stderr.on('data', (chunk) => {
    logs += String(chunk);
  });

  t.after(async () => {
    if (proc.exitCode === null) {
      proc.kill('SIGTERM');
      await new Promise((resolve) => {
        const timer = setTimeout(() => {
          try {
            proc.kill('SIGKILL');
          } catch {}
          resolve();
        }, 5000);
        proc.once('exit', () => {
          clearTimeout(timer);
          resolve();
        });
      });
    }
  });

  // 等待桌面端完成向自建中继的注册
  await waitFor(() => relay.broker.stats.hosts === 1, 20_000, 150);

  // 通过本地配对接口拿到真实 nodeId、E2E 公钥与配对 token
  const pairRes = await fetch(`http://127.0.0.1:${desktopPort}/mirachannel/pair?token=${encodeURIComponent(localToken)}`);
  assert.equal(pairRes.status, 200, `pair endpoint failed; logs:\n${logs}`);
  const pair = await pairRes.json();
  assert.equal(pair.ok, true);
  assert.equal(pair.rendezvous, relayUrl);
  assert.equal(pair.registered, true);
  assert.equal(pair.rendezvousState, 'live');
  assert.ok(pair.nodeId);
  assert.ok(pair.e2e);
  assert.ok(pair.token);

  // 3. 模拟移动端连接自建中继、拨号、完成 E2E 握手并收到 welcome
  const ws = new WebSocket(relayUrl);
  const queue = [];
  const waiters = [];
  ws.on('message', (raw) => {
    const msg = JSON.parse(String(raw));
    if (waiters.length > 0) waiters.shift()(msg);
    else queue.push(msg);
  });
  const nextMsg = (timeoutMs = 5000) =>
    queue.length > 0
      ? Promise.resolve(queue.shift())
      : new Promise((resolve, reject) => {
          const timer = setTimeout(() => reject(new Error('WS receive timeout')), timeoutMs);
          waiters.push((m) => {
            clearTimeout(timer);
            resolve(m);
          });
        });

  await new Promise((resolve, reject) => {
    ws.once('open', resolve);
    ws.once('error', reject);
  });
  t.after(() => ws.close());

  ws.send(JSON.stringify({ t: 'dial', nodeId: pair.nodeId, transport: 'relay' }));
  const dialed = await nextMsg();
  assert.equal(dialed.t, 'dialed');
  const { sessionId } = dialed;

  // ECDH (prime256v1) 握手：发送 sec1 -> 收 sec2 -> 派生 c2s/s2c 密钥
  const ecdh = crypto.createECDH('prime256v1');
  ecdh.generateKeys();
  const cSalt = crypto.randomBytes(16);
  ws.send(
    JSON.stringify({
      t: 'relay',
      sessionId,
      d: JSON.stringify({
        type: 'sec1',
        epk: ecdh.getPublicKey().toString('base64url'),
        salt: cSalt.toString('base64url'),
      }),
    }),
  );

  const sec2Relay = await nextMsg();
  assert.equal(sec2Relay.t, 'relay');
  assert.equal(sec2Relay.sessionId, sessionId);
  const sec2 = JSON.parse(sec2Relay.d);
  assert.equal(sec2.type, 'sec2');

  const sharedSecret = ecdh.computeSecret(Buffer.from(pair.e2e, 'base64url'));
  const sSalt = Buffer.from(sec2.salt, 'base64url');
  const c2s = hkdfKey(sharedSecret, cSalt, sSalt, 'mirachannel-e2e/c2s');
  const s2c = hkdfKey(sharedSecret, cSalt, sSalt, 'mirachannel-e2e/s2c');

  // 发送加密后的 hello（带 token）
  const hello = JSON.stringify({
    type: 'hello',
    v: 1,
    client: { name: 'agicode-relay-e2e', platform: 'node' },
    token: pair.token,
  });
  ws.send(JSON.stringify({ t: 'relay', sessionId, d: encryptSec(c2s, 1, hello) }));

  // 接收并解密桌面服务端返回的 welcome
  const welcomeRelay = await nextMsg();
  assert.equal(welcomeRelay.t, 'relay');
  const welcomeSec = JSON.parse(welcomeRelay.d);
  assert.equal(welcomeSec.type, 'sec');
  const welcome = JSON.parse(decryptSec(s2c, welcomeSec));

  assert.equal(welcome.type, 'welcome');
  assert.equal(welcome.host.transport, 'relay');
  assert.equal(welcome.host.rendezvous, relayUrl);

  // 结束会话后中继会话计数归零
  ws.send(JSON.stringify({ t: 'end', sessionId }));
  await waitFor(() => relay.broker.stats.sessions === 0, 3000, 50);
});
