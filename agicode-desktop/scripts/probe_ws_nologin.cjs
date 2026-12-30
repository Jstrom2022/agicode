#!/usr/bin/env node
/** Connect to a running local AgiCode server and verify login-free operation & LAN pairing RPCs. */
const port = Number(process.argv[2]);
const token = process.argv[3] || "";
const frames = [];
let relay = null;
let pairFrame = null;
let enrollFrame = null;
let loginStatusFrame = null;
let initStateKeys = null;
let connected = false;
let settled = false;

const ws = new WebSocket(`ws://127.0.0.1:${port}/ws?token=${encodeURIComponent(token)}`);

const finish = () => {
  if (settled) return;
  settled = true;
  clearTimeout(timer);
  try { ws.close(); } catch {}
  const relayMode = relay
    ? (relay.mode ?? (relay.failover && relay.failover.enabled ? "cloud" : "local"))
    : null;
  const out = {
    connected,
    frames,
    initStateKeys,
    relayMode,
    relay: relay
      ? {
          keys: Object.keys(relay),
          available: relay.available,
          mode: relay.mode,
          enabled: relay.enabled,
          configured: relay.configured,
          tokenTail: relay.tokenTail,
          failover: relay.failover,
          login: relay.login,
          loginProbe: relay.loginProbe,
        }
      : null,
    pair: pairFrame
      ? {
          type: pairFrame.type,
          ok: pairFrame.ok ?? true,
          hasNodeId: Boolean(pairFrame.pair?.nodeId || pairFrame.nodeId),
          lanDirect: pairFrame.pair?.lanDirect ?? pairFrame.lanDirect ?? null,
          hostsCount: Array.isArray(pairFrame.pair?.hosts) ? pairFrame.pair.hosts.length : null,
        }
      : null,
    enrollment: enrollFrame
      ? {
          type: enrollFrame.type,
          ok: Boolean(enrollFrame.ok),
          hasCode: Boolean(enrollFrame.enrollment?.code || enrollFrame.code),
        }
      : null,
    relayLoginBlocked: loginStatusFrame
      ? { phase: loginStatusFrame.phase ?? null, url: loginStatusFrame.url ?? null }
      : null,
  };
  console.log(JSON.stringify(out));
  process.exit(connected && relayMode === "local" ? 0 : 1);
};

const timer = setTimeout(finish, 6000);

ws.onopen = () => {
  connected = true;
  ws.send(JSON.stringify({ type: "ready" }));
  ws.send(JSON.stringify({ type: "getRelay" }));
  ws.send(JSON.stringify({ type: "getAgiCodechannelPair" }));
  ws.send(JSON.stringify({ type: "mintEnrollmentCode" }));
  ws.send(JSON.stringify({ type: "relayLogin", provider: "google" }));
};

ws.onmessage = (ev) => {
  const raw = String(ev.data);
  let obj = null;
  try { obj = JSON.parse(raw); } catch {}
  frames.push(
    obj
      ? { type: obj.type, keys: Object.keys(obj).slice(0, 20), bytes: raw.length }
      : { raw: raw.slice(0, 200) }
  );
  if (obj && obj.type === "relay" && obj.relay) relay = obj.relay;
  if (obj && obj.relay && !relay) relay = obj.relay;
  if (obj && obj.state && obj.state.relay) relay = obj.state.relay;
  if (obj && obj.type === "init" && obj.state) initStateKeys = Object.keys(obj.state).slice(0, 30);
  if (obj && obj.type === "agicodechannelPair") pairFrame = obj;
  if (obj && obj.type === "devices" && (obj.enrollment || obj.code)) enrollFrame = obj;
  if (obj && obj.type === "relayLoginStatus") loginStatusFrame = obj;
};

ws.onerror = () => finish();
ws.onclose = () => finish();
