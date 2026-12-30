import test from 'node:test';
import assert from 'node:assert/strict';
import { WebSocket } from 'ws';
import { createRelayServer } from '../src/server.mjs';

async function startServer(options = {}) {
  const ctx = createRelayServer({
    heartbeatMs: 0,
    log: () => {},
    ...options,
  });
  await new Promise((resolve) => ctx.server.listen(0, '127.0.0.1', resolve));
  const { port } = ctx.server.address();
  return {
    ...ctx,
    port,
    httpBase: `http://127.0.0.1:${port}`,
    wsUrl: `ws://127.0.0.1:${port}${ctx.relayPath}`,
  };
}

function connectWs(url) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url);
    const queue = [];
    const waiters = [];

    ws.on('message', (raw) => {
      const msg = JSON.parse(String(raw));
      if (waiters.length > 0) {
        waiters.shift()(msg);
      } else {
        queue.push(msg);
      }
    });

    const nextMsg = (timeoutMs = 2000) => {
      if (queue.length > 0) return Promise.resolve(queue.shift());
      return new Promise((res, rej) => {
        const timer = setTimeout(() => {
          const idx = waiters.indexOf(onMsg);
          if (idx >= 0) waiters.splice(idx, 1);
          rej(new Error(`Timed out waiting for WS message (${timeoutMs}ms)`));
        }, timeoutMs);
        const onMsg = (m) => {
          clearTimeout(timer);
          res(m);
        };
        waiters.push(onMsg);
      });
    };

    const sendJson = (obj) => ws.send(JSON.stringify(obj));

    ws.once('open', () => resolve({ ws, nextMsg, sendJson }));
    ws.once('error', reject);
  });
}

test('healthz, 404 path protection, and ping/pong', async (t) => {
  const srv = await startServer({ relayPath: '/r/secret-path-123' });
  t.after(() => srv.close());

  const healthRes = await fetch(`${srv.httpBase}/healthz`);
  assert.equal(healthRes.status, 200);
  const health = await healthRes.json();
  assert.equal(health.ok, true);
  assert.equal(health.hosts, 0);
  assert.equal(health.sessions, 0);

  const notFoundRes = await fetch(`${srv.httpBase}/unknown`);
  assert.equal(notFoundRes.status, 404);

  // 错误路径的 WebSocket 升级应被拒绝
  await assert.rejects(() => connectWs(`ws://127.0.0.1:${srv.port}/mirachannel/rendezvous`));

  // 正确路径可连通并支持 ping/pong
  const client = await connectWs(srv.wsUrl);
  t.after(() => client.ws.close());
  client.sendJson({ t: 'ping' });
  assert.deepEqual(await client.nextMsg(), { t: 'pong' });
});

test('register, supersede, offline dial, and relay with d0', async (t) => {
  const srv = await startServer({ relayPath: '/r/test-relay' });
  t.after(() => srv.close());

  // 未注册节点拨号返回 node offline
  const probe = await connectWs(srv.wsUrl);
  t.after(() => probe.ws.close());
  probe.sendJson({ t: 'dial', nodeId: 'node-a', transport: 'relay' });
  assert.deepEqual(await probe.nextMsg(), { t: 'error', message: 'node offline' });

  // 首次注册
  const host1 = await connectWs(srv.wsUrl);
  t.after(() => host1.ws.close());
  host1.sendJson({ t: 'register', nodeId: 'node-a' });
  assert.deepEqual(await host1.nextMsg(), { t: 'registered', nodeId: 'node-a' });

  // 重复注册通知旧连接 superseded
  const host2 = await connectWs(srv.wsUrl);
  t.after(() => host2.ws.close());
  host2.sendJson({ t: 'register', nodeId: 'node-a' });
  assert.deepEqual(await host2.nextMsg(), { t: 'registered', nodeId: 'node-a' });
  assert.deepEqual(await host1.nextMsg(), { t: 'superseded', nodeId: 'node-a' });

  // 带 d0 的 Relay 拨号 + 双向消息转发
  const mobile = await connectWs(srv.wsUrl);
  t.after(() => mobile.ws.close());
  mobile.sendJson({ t: 'dial', nodeId: 'node-a', transport: 'relay', d0: 'hello-0rtt' });

  const dialed = await mobile.nextMsg();
  assert.equal(dialed.t, 'dialed');
  assert.equal(dialed.d0, 1);
  assert.equal(typeof dialed.sessionId, 'string');
  const { sessionId } = dialed;

  assert.deepEqual(await host2.nextMsg(), { t: 'open', sessionId, transport: 'relay' });
  assert.deepEqual(await host2.nextMsg(), { t: 'relay', sessionId, d: 'hello-0rtt' });

  host2.sendJson({ t: 'relay', sessionId, d: 'reply-from-host' });
  assert.deepEqual(await mobile.nextMsg(), { t: 'relay', sessionId, d: 'reply-from-host' });

  // 第三方连接不能劫持或关闭已有会话
  const intruder = await connectWs(srv.wsUrl);
  t.after(() => intruder.ws.close());
  intruder.sendJson({ t: 'relay', sessionId, d: 'spoofed' });
  intruder.sendJson({ t: 'end', sessionId });

  mobile.sendJson({ t: 'relay', sessionId, d: 'still-alive' });
  assert.deepEqual(await host2.nextMsg(), { t: 'relay', sessionId, d: 'still-alive' });

  // 正常 end 关闭会话
  mobile.sendJson({ t: 'end', sessionId });
  assert.deepEqual(await host2.nextMsg(), { t: 'close', sessionId });
  assert.equal(srv.broker.stats.sessions, 0);
});

test('WebRTC signaling and abrupt disconnect cleanup', async (t) => {
  const srv = await startServer();
  t.after(() => srv.close());

  const host = await connectWs(srv.wsUrl);
  t.after(() => host.ws.close());
  host.sendJson({ t: 'register', nodeId: 'node-rtc' });
  await host.nextMsg();

  const client = await connectWs(srv.wsUrl);
  client.sendJson({ t: 'dial', nodeId: 'node-rtc' });
  const dialed = await client.nextMsg();
  assert.equal(dialed.t, 'dialed');
  assert.equal(dialed.d0, undefined);

  const open = await host.nextMsg();
  assert.deepEqual(open, { t: 'open', sessionId: dialed.sessionId });

  client.sendJson({ t: 'signal', sessionId: dialed.sessionId, data: { kind: 'offer', sdp: 'v=0' } });
  assert.deepEqual(await host.nextMsg(), {
    t: 'signal',
    sessionId: dialed.sessionId,
    data: { kind: 'offer', sdp: 'v=0' },
  });

  // 客户端异常断开应通知宿主机 close 并清理会话
  client.ws.terminate();
  assert.deepEqual(await host.nextMsg(), { t: 'close', sessionId: dialed.sessionId });
  assert.equal(srv.broker.stats.sessions, 0);
});

test('ALLOWED_NODE_IDS enforces whitelist', async (t) => {
  const srv = await startServer({ allowedNodeIds: ['allowed-1'] });
  t.after(() => srv.close());

  const peer = await connectWs(srv.wsUrl);
  t.after(() => peer.ws.close());

  peer.sendJson({ t: 'register', nodeId: 'denied-1' });
  assert.deepEqual(await peer.nextMsg(), { t: 'error', message: 'nodeId not allowed' });

  peer.sendJson({ t: 'register', nodeId: 'allowed-1' });
  assert.deepEqual(await peer.nextMsg(), { t: 'registered', nodeId: 'allowed-1' });
});

test('backpressure guard disconnects stalled peer and closes session', async (t) => {
  const srv = await startServer({ maxBufferedAmount: 1024 });
  t.after(() => srv.close());

  const host = await connectWs(srv.wsUrl);
  t.after(() => host.ws.close());
  host.sendJson({ t: 'register', nodeId: 'node-bp' });
  await host.nextMsg();

  const client = await connectWs(srv.wsUrl);
  t.after(() => client.ws.close());
  client.sendJson({ t: 'dial', nodeId: 'node-bp', transport: 'relay' });
  const dialed = await client.nextMsg();
  await host.nextMsg(); // open

  // 模拟对端发送缓冲积压超过阈值
  const session = srv.broker.sessions.get(dialed.sessionId);
  assert.ok(session);
  Object.defineProperty(session.host, 'bufferedAmount', {
    get: () => 4096,
    configurable: true,
  });

  client.sendJson({ t: 'relay', sessionId: dialed.sessionId, d: 'overflow-frame' });
  assert.deepEqual(await client.nextMsg(), { t: 'close', sessionId: dialed.sessionId });
  assert.equal(srv.broker.stats.sessions, 0);
  assert.equal(srv.broker.stats.backpressureCloses, 1);
});
