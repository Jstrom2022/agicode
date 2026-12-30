import crypto from 'node:crypto';
import { WebSocket, WebSocketServer } from 'ws';

const DEFAULT_HEARTBEAT_MS = 25_000;
const DEFAULT_MAX_PAYLOAD = 16 * 1024 * 1024;
const DEFAULT_MAX_BUFFERED_AMOUNT = 16 * 1024 * 1024;
const PONG_FRAME = '{"t":"pong"}';

/**
 * 兼容 AgiCode mirachannel V1 Rendezvous/Relay 协议的轻量无状态中继器。
 *
 * 协议消息：
 * - 心跳：  client/host -> { t: "ping" }   => { t: "pong" }
 * - 注册：  host -> { t: "register", nodeId }
 *           => { t: "registered", nodeId }（重复注册时通知旧连接 { t: "superseded", nodeId }）
 * - 拨号：  client -> { t: "dial", nodeId, transport?: "relay", d0?: string }
 *           => client: { t: "dialed", sessionId, d0?: 1 }
 *           => host:   { t: "open", sessionId, transport?: "relay" } (+ 可选首包 { t: "relay", sessionId, d: d0 })
 * - 转发：  client <-> host: { t: "relay", sessionId, d } / { t: "signal", sessionId, data }
 * - 关闭：  client/host -> { t: "end", sessionId } => 对端收到 { t: "close", sessionId }
 */
export class RendezvousBroker {
  /**
   * @param {object} [options]
   * @param {number} [options.heartbeatMs=25000] WebSocket ping 巡检周期（<=0 禁用）
   * @param {number} [options.maxPayload=16777216] 单条 WebSocket 消息最大字节数
   * @param {number} [options.maxBufferedAmount=16777216] 单个对端待发缓冲上限字节数（<=0 禁用背压断连）
   * @param {Iterable<string>|null} [options.allowedNodeIds=null] 可选 nodeId 白名单
   * @param {(message: string) => void} [options.log] 日志输出函数
   */
  constructor(options = {}) {
    const heartbeatMs = options.heartbeatMs ?? DEFAULT_HEARTBEAT_MS;
    const maxPayload = options.maxPayload ?? DEFAULT_MAX_PAYLOAD;
    const maxBufferedAmount = options.maxBufferedAmount ?? DEFAULT_MAX_BUFFERED_AMOUNT;

    this.log = options.log ?? (() => {});
    this.maxBufferedAmount = maxBufferedAmount > 0 ? maxBufferedAmount : 0;
    this.backpressureCloses = 0;
    this.allowedNodeIds = options.allowedNodeIds
      ? new Set([...options.allowedNodeIds].map((id) => String(id).trim()).filter(Boolean))
      : null;
    if (this.allowedNodeIds && this.allowedNodeIds.size === 0) {
      this.allowedNodeIds = null;
    }

    this.wss = new WebSocketServer({
      noServer: true,
      maxPayload,
      perMessageDeflate: false,
    });
    /** @type {Map<string, WebSocket>} */
    this.hosts = new Map();
    /** @type {Map<string, { client: WebSocket, host: WebSocket, nodeId: string }>} */
    this.sessions = new Map();
    /** @type {WeakMap<WebSocket, Set<string>>} */
    this.socketSessions = new WeakMap();
    /** @type {WeakSet<WebSocket>} */
    this.alive = new WeakSet();
    /** @type {NodeJS.Timeout | null} */
    this.sweepTimer = null;

    this.wss.on('connection', (ws) => this.onConnection(ws));

    if (heartbeatMs > 0) {
      this.sweepTimer = setInterval(() => this.sweepOnce(), heartbeatMs);
      this.sweepTimer.unref?.();
    }
  }

  get stats() {
    return {
      hosts: this.hosts.size,
      sessions: this.sessions.size,
      clients: this.wss.clients.size,
      backpressureCloses: this.backpressureCloses,
    };
  }

  handleUpgrade(req, socket, head) {
    socket.setNoDelay?.(true);
    this.wss.handleUpgrade(req, socket, head, (ws) => {
      this.wss.emit('connection', ws, req);
    });
  }

  stop() {
    if (this.sweepTimer) {
      clearInterval(this.sweepTimer);
      this.sweepTimer = null;
    }
    for (const ws of this.wss.clients) {
      try {
        ws.close(1001, 'server shutting down');
      } catch {}
    }
    return new Promise((resolve) => {
      this.wss.close(() => resolve());
    });
  }

  sweepOnce() {
    for (const ws of this.wss.clients) {
      if (!this.alive.has(ws)) {
        try {
          ws.terminate();
        } catch {}
        continue;
      }
      this.alive.delete(ws);
      try {
        ws.ping();
      } catch {}
    }
  }

  sendRaw(ws, text) {
    if (ws.readyState !== WebSocket.OPEN) return false;
    try {
      ws.send(text);
      return true;
    } catch {
      return false;
    }
  }

  send(ws, payload) {
    return this.sendRaw(ws, JSON.stringify(payload));
  }

  forwardToPeer(peer, sender, sessionId, frameText) {
    if (peer.readyState !== WebSocket.OPEN) return;
    if (this.maxBufferedAmount > 0 && peer.bufferedAmount > this.maxBufferedAmount) {
      this.backpressureCloses += 1;
      this.log(
        `backpressure disconnect session=${sessionId.slice(0, 8)} buffered=${peer.bufferedAmount} limit=${this.maxBufferedAmount}`,
      );
      this.send(sender, { t: 'close', sessionId });
      this.forget(sessionId);
      try {
        peer.close(1013, 'backpressure limit exceeded');
      } catch {
        try {
          peer.terminate();
        } catch {}
      }
      return;
    }
    this.sendRaw(peer, frameText);
  }

  track(ws, sessionId) {
    this.socketSessions.get(ws)?.add(sessionId);
  }

  forget(sessionId) {
    const session = this.sessions.get(sessionId);
    if (!session) return;
    this.sessions.delete(sessionId);
    this.socketSessions.get(session.client)?.delete(sessionId);
    this.socketSessions.get(session.host)?.delete(sessionId);
  }

  isNodeAllowed(nodeId) {
    return !this.allowedNodeIds || this.allowedNodeIds.has(nodeId);
  }

  onConnection(ws) {
    /** @type {string | null} */
    let registeredNodeId = null;
    /** @type {Set<string>} */
    const ownedSessions = new Set();
    let cleaned = false;

    this.socketSessions.set(ws, ownedSessions);
    this.alive.add(ws);

    ws.on('pong', () => this.alive.add(ws));
    ws.on('ping', () => this.alive.add(ws));

    ws.on('message', (raw, isBinary) => {
      this.alive.add(ws);
      if (isBinary) return;
      const rawText = Buffer.isBuffer(raw) ? raw.toString('utf8') : String(raw);
      let msg;
      try {
        msg = JSON.parse(rawText);
      } catch {
        return;
      }
      if (!msg || typeof msg !== 'object') return;

      switch (msg.t) {
        case 'ping': {
          this.sendRaw(ws, PONG_FRAME);
          return;
        }

        case 'register': {
          const nodeId = String(msg.nodeId || '').trim();
          if (!nodeId) {
            this.send(ws, { t: 'error', message: 'nodeId required' });
            return;
          }
          if (!this.isNodeAllowed(nodeId)) {
            this.send(ws, { t: 'error', message: 'nodeId not allowed' });
            this.log(`register rejected nodeId=${nodeId}`);
            return;
          }

          if (registeredNodeId && registeredNodeId !== nodeId && this.hosts.get(registeredNodeId) === ws) {
            this.hosts.delete(registeredNodeId);
          }

          const existing = this.hosts.get(nodeId);
          if (existing && existing !== ws && existing.readyState === WebSocket.OPEN) {
            this.send(existing, { t: 'superseded', nodeId });
            this.log(`host superseded nodeId=${nodeId}`);
          }

          this.hosts.set(nodeId, ws);
          registeredNodeId = nodeId;
          this.send(ws, { t: 'registered', nodeId });
          this.log(`host registered nodeId=${nodeId} (hosts=${this.hosts.size})`);
          return;
        }

        case 'dial': {
          const nodeId = String(msg.nodeId || '').trim();
          if (!nodeId) {
            this.send(ws, { t: 'error', message: 'nodeId required' });
            return;
          }
          if (!this.isNodeAllowed(nodeId)) {
            this.send(ws, { t: 'error', message: 'nodeId not allowed' });
            return;
          }

          const host = this.hosts.get(nodeId);
          if (!host || host.readyState !== WebSocket.OPEN) {
            this.send(ws, { t: 'error', message: 'node offline' });
            return;
          }

          const sessionId = crypto.randomUUID();
          const transport = msg.transport === 'relay' ? 'relay' : undefined;
          const d0 = transport && typeof msg.d0 === 'string' ? msg.d0 : null;

          this.sessions.set(sessionId, { client: ws, host, nodeId });
          ownedSessions.add(sessionId);
          this.track(host, sessionId);

          this.send(ws, d0 !== null ? { t: 'dialed', sessionId, d0: 1 } : { t: 'dialed', sessionId });
          this.send(host, transport ? { t: 'open', sessionId, transport } : { t: 'open', sessionId });
          if (d0 !== null) {
            this.send(host, { t: 'relay', sessionId, d: d0 });
          }

          this.log(
            `dial nodeId=${nodeId}${transport ? ' transport=relay' : ''}${d0 !== null ? ' +d0' : ''} -> session=${sessionId.slice(0, 8)}`,
          );
          return;
        }

        case 'signal': {
          const sessionId = String(msg.sessionId || '');
          const session = this.sessions.get(sessionId);
          if (!session) return;
          if (ws !== session.client && ws !== session.host) return;
          const peer = ws === session.client ? session.host : session.client;
          const canPassthrough =
            typeof msg.sessionId === 'string' && Object.keys(msg).length === 3 && 'data' in msg;
          this.forwardToPeer(
            peer,
            ws,
            sessionId,
            canPassthrough ? rawText : JSON.stringify({ t: 'signal', sessionId, data: msg.data }),
          );
          return;
        }

        case 'relay': {
          const sessionId = String(msg.sessionId || '');
          const session = this.sessions.get(sessionId);
          if (!session || typeof msg.d !== 'string') return;
          if (ws !== session.client && ws !== session.host) return;
          const peer = ws === session.client ? session.host : session.client;
          const canPassthrough = typeof msg.sessionId === 'string' && Object.keys(msg).length === 3;
          this.forwardToPeer(
            peer,
            ws,
            sessionId,
            canPassthrough ? rawText : JSON.stringify({ t: 'relay', sessionId, d: msg.d }),
          );
          return;
        }

        case 'end': {
          const sessionId = String(msg.sessionId || '');
          const session = this.sessions.get(sessionId);
          if (!session) return;
          if (ws !== session.client && ws !== session.host) return;
          const peer = ws === session.client ? session.host : session.client;
          this.send(peer, { t: 'close', sessionId });
          this.forget(sessionId);
          return;
        }
      }
    });

    const cleanup = () => {
      if (cleaned) return;
      cleaned = true;

      if (registeredNodeId && this.hosts.get(registeredNodeId) === ws) {
        this.hosts.delete(registeredNodeId);
        this.log(`host gone nodeId=${registeredNodeId} (hosts=${this.hosts.size})`);
      }

      for (const sessionId of [...ownedSessions]) {
        const session = this.sessions.get(sessionId);
        if (!session) continue;
        const peer = ws === session.client ? session.host : session.client;
        this.send(peer, { t: 'close', sessionId });
        this.forget(sessionId);
      }
    };

    ws.on('close', cleanup);
    ws.on('error', cleanup);
  }
}
