# AgiCode Relay (自建轻量中继服务)

用于替代官方 `wss://mirachannel.mirasim.ai/mirachannel/rendezvous` 的独立轻量 WebSocket 中继 / 信令服务，兼容 AgiCode 桌面端与移动端，**无需修改或重新打包客户端**。

## 特性

- **极简轻量**：纯 Node.js（18+），仅依赖 `ws` 一个运行时包，内存占用通常 < 30MB，无数据库。
- **端到端加密透传**：中继仅按 `nodeId` 和 `sessionId` 转发加密帧，不持有设备密钥，也无法读取对话与代码内容。
- **零侵入防蹭用**：支持配置随机 WebSocket 路径（如 `/r/<32位随机串>`）与可选 `ALLOWED_NODE_IDS` 白名单。
- **完整协议兼容**：支持 `register` / `superseded`、`dial`（含 Relay `d0` 0-RTT 首包与 WebRTC 打洞信令）、`relay` / `signal`、`end` / `close` 与 25s 心跳保活。

## 目录结构

| 路径 | 说明 |
|---|---|
| `src/broker.mjs` | 核心 `RendezvousBroker` 协议实现 |
| `src/server.mjs` | HTTP/WebSocket 启动入口、`/healthz` 健康检查与优雅退出 |
| `test/broker.test.mjs` | 协议全场景单元测试 |
| `test/e2e-desktop.test.mjs` | 拉起真实 `agicode-desktop` 服务端的端到端联调测试 |
| `deploy/` | `Dockerfile`、`docker-compose.yml`、Caddy/Nginx 模板、`systemd` 服务与 `.env.example` |

---

## 1. 服务器部署

> **前提**：移动端安全策略要求公网中继必须使用受系统信任的 **`wss://`（HTTPS/TLS 域名）**，不能直接填公网 `ws://IP`。

### 方式一：Node.js + systemd（最轻量）

```bash
# 1. 将本目录上传到服务器 /opt/agicode-relay 并安装依赖
cd /opt/agicode-relay
npm install --omit=dev

# 2. 生成随机接入路径并写入 .env
cp deploy/.env.example .env
npm run gen-path
# 把输出的路径（如 /r/9f8e...）填入 .env 中的 RELAY_PATH=

# 3. 注册 systemd 服务并启动
sudo cp deploy/agicode-relay.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now agicode-relay

# 4. 本机健康检查
curl http://127.0.0.1:8787/healthz
```

### 方式二：Docker Compose

```bash
cd /opt/agicode-relay/deploy
cp .env.example .env
# 编辑 .env，设置随机 RELAY_PATH（例如 /r/9f8e...）
docker compose --env-file .env up -d --build
curl http://127.0.0.1:8787/healthz
```

### 2. 配置 HTTPS 反向代理（二选一）

- **Caddy（推荐，自动申请/续期证书）**：参考 `deploy/Caddyfile.example`，填入你的域名和与 `.env` 一致的 `RELAY_PATH`。
- **Nginx**：参考 `deploy/nginx.conf.example`，确保保留 `Upgrade` / `Connection` 升级头与 `proxy_buffering off`。

> 如果境内服务器无法使用 443 端口，可改监听其他端口（如 `8443`）并在桌面端配置中带上端口号：`wss://relay.yourdomain.com:8443/r/...`。

---

## 3. 桌面端与手机端配置

### 桌面端

编辑 `~/.agicode/setting.json`（Windows 为 `%USERPROFILE%\.agicode\setting.json`），增加或修改 `agicodechannelRendezvous`：

```json
{
  "agicodechannelRendezvous": "wss://relay.yourdomain.com/r/你的随机路径"
}
```

也可以通过环境变量临时覆盖（优先级高于 `setting.json`）：

```bash
AGICODECHANNEL_RENDEZVOUS="wss://relay.yourdomain.com/r/你的随机路径"
```

保存后**重启 AgiCode 桌面端**，在服务端日志中看到类似如下输出即表示注册成功：

```text
[agicodechannel] [rendezvous-host] registered nodeId=<你的nodeId>
```

（可选）如需进一步锁定只允许自己电脑接入，把日志里的 `nodeId` 填入服务器 `.env` 的 `ALLOWED_NODE_IDS=<你的nodeId>` 并重启中继。

### 手机端

无需修改手机 App 代码或配置：

1. 在电脑端打开配对弹窗，重新生成二维码或复制连接码；
2. 手机端扫码 / 粘贴连接码配对一次，后续即自动通过你的自建中继跨网连接。

---

## 环境变量说明

| 变量 | 默认值 | 说明 |
|---|---|---|
| `HOST` | `127.0.0.1` | 监听地址（容器内设 `0.0.0.0`） |
| `PORT` | `8787` | 监听端口 |
| `RELAY_PATH` | `/mirachannel/rendezvous` | WebSocket 接入路径（强烈建议改随机路径） |
| `HEALTH_PATH` | `/healthz` | HTTP 健康检查路径，设为空字符串可关闭 |
| `ALLOWED_NODE_IDS` | *(空)* | 逗号分隔的 `nodeId` 白名单，留空则不限制 |
| `HEARTBEAT_MS` | `25000` | WebSocket ping 巡检周期（毫秒） |
| `MAX_PAYLOAD_BYTES` | `16777216` | 单帧最大字节数（默认 16MB） |

## 本地测试

```bash
cd agicode-relay
npm install
npm test
```
