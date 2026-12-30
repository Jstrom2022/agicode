import http from 'node:http';
import { pathToFileURL } from 'node:url';
import { RendezvousBroker } from './broker.mjs';

export function normalizePath(raw, fallback = '/mirachannel/rendezvous') {
  const trimmed = String(raw ?? '').trim();
  if (!trimmed) return fallback;
  const withLead = trimmed.startsWith('/') ? trimmed : `/${trimmed}`;
  return withLead.length > 1 ? withLead.replace(/\/+$/, '') : withLead;
}

function parseIntEnv(value, fallback) {
  if (value === undefined || value === null || String(value).trim() === '') return fallback;
  const n = Number(value);
  return Number.isInteger(n) && n >= 0 ? n : fallback;
}

function parseAllowedNodeIds(raw) {
  if (!raw) return null;
  const list = String(raw)
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);
  return list.length > 0 ? list : null;
}

function formatLog(msg) {
  const ts = new Date().toISOString();
  process.stdout.write(`[agicode-relay ${ts}] ${msg}\n`);
}

/**
 * 创建并配置 HTTP + WebSocket 中继服务（不自动 listen，便于测试复用）。
 */
export function createRelayServer(options = {}) {
  const relayPath = normalizePath(options.relayPath ?? process.env.RELAY_PATH, '/mirachannel/rendezvous');
  const healthPathRaw = options.healthPath ?? process.env.HEALTH_PATH ?? '/healthz';
  const healthPath = String(healthPathRaw).trim() === '' ? null : normalizePath(healthPathRaw, '/healthz');
  const heartbeatMs = options.heartbeatMs ?? parseIntEnv(process.env.HEARTBEAT_MS, 25_000);
  const maxPayload = options.maxPayload ?? parseIntEnv(process.env.MAX_PAYLOAD_BYTES, 16 * 1024 * 1024);
  const maxBufferedAmount =
    options.maxBufferedAmount ?? parseIntEnv(process.env.MAX_BUFFERED_BYTES, 16 * 1024 * 1024);
  const allowedNodeIds = options.allowedNodeIds ?? parseAllowedNodeIds(process.env.ALLOWED_NODE_IDS);
  const log = options.log ?? formatLog;
  const startedAt = Date.now();

  const broker = new RendezvousBroker({
    heartbeatMs,
    maxPayload,
    maxBufferedAmount,
    allowedNodeIds,
    log,
  });

  const server = http.createServer((req, res) => {
    let pathname = '/';
    try {
      pathname = normalizePath(new URL(req.url || '/', 'http://localhost').pathname, '/');
    } catch {
      res.writeHead(400, { 'content-type': 'text/plain; charset=utf-8' });
      res.end('bad request');
      return;
    }

    if (req.method === 'GET' && healthPath && pathname === healthPath) {
      const body = JSON.stringify({
        ok: true,
        ...broker.stats,
        uptimeSec: Math.floor((Date.now() - startedAt) / 1000),
      });
      res.writeHead(200, {
        'content-type': 'application/json; charset=utf-8',
        'cache-control': 'no-store',
      });
      res.end(body);
      return;
    }

    res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' });
    res.end('not found');
  });

  server.on('upgrade', (req, socket, head) => {
    let pathname = '/';
    try {
      pathname = normalizePath(new URL(req.url || '/', 'http://localhost').pathname, '/');
    } catch {
      socket.destroy();
      return;
    }

    if (pathname !== relayPath) {
      socket.write('HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n');
      socket.destroy();
      return;
    }

    broker.handleUpgrade(req, socket, head);
  });

  async function close() {
    await broker.stop();
    await new Promise((resolve) => {
      server.close(() => resolve());
      server.closeAllConnections?.();
    });
  }

  return { server, broker, relayPath, healthPath, close };
}

function isDirectRun() {
  if (!process.argv[1]) return false;
  return import.meta.url === pathToFileURL(process.argv[1]).href;
}

if (isDirectRun()) {
  const host = (process.env.HOST || '127.0.0.1').trim();
  const port = parseIntEnv(process.env.PORT, 8787);
  const { server, relayPath, healthPath, close } = createRelayServer();

  server.listen(port, host, () => {
    const addr = server.address();
    const boundPort = typeof addr === 'object' && addr ? addr.port : port;
    formatLog(`listening on http://${host}:${boundPort}`);
    formatLog(`websocket endpoint: ws://${host}:${boundPort}${relayPath}`);
    if (healthPath) {
      formatLog(`health endpoint:    http://${host}:${boundPort}${healthPath}`);
    }
  });

  let stopping = false;
  const shutdown = (signal) => {
    if (stopping) return;
    stopping = true;
    formatLog(`received ${signal}, shutting down...`);
    close()
      .then(() => process.exit(0))
      .catch(() => process.exit(1));
  };

  process.on('SIGINT', () => shutdown('SIGINT'));
  process.on('SIGTERM', () => shutdown('SIGTERM'));
}
