# AgiCode Desktop (V1.0.1)

AgiCode 桌面端工程（支持原生 macOS AppKit/WKWebView 容器与 Electron Windows/macOS 打包），已移除 AgiCode 平台登录门禁，默认纯本地运行并保留局域网直连配对能力。

## 目录结构

| 路径 | 说明 |
|---|---|
| `macos/` | 原生 macOS Swift / Xcode 工程（`AgiCode.xcodeproj`、`project.yml`、资源同步脚本），详见 `macos/README.md` |
| `app/` | 共享前端渲染产物（`app/dist/renderer/`）与 Electron 主进程/预加载脚本（`main.cjs`、`preload.cjs`、`page-preload.cjs`） |
| `resources/` | 共享本地后端服务（`server.cjs`、`server-main.cjs`）、CLI 工具、浏览器扩展、原生辅助工具与托盘图标 |
| `assets/` | 跨平台应用图标（`icon.icns`、`icon.ico`、`icon.png`） |
| `launcher/` | Windows 原生启动器源码（`AgiCodeLauncher.cs`）、安全启动脚本与停止脚本 |
| `scripts/` | 去登录补丁、稳定性补丁、本地服务探测、Electron 下载与跨平台打包/校验脚本 |
| `reports/` | 当前有效的去登录补丁记录与本地服务无登录探测报告 |
| `package.json` | Electron 打包工具依赖声明（`pnpm install` 按需安装，macOS 原生工程不依赖） |

## 核心改造说明

1. **移除 AgiCode 平台登录与门禁**（`scripts/remove_login.py`）：
   - 渲染层：关闭首次启动登录向导、隐藏侧栏与设置页中的平台账号/登录入口与锁定态，移动配对弹窗直接展示局域网二维码/配对码。
   - 服务端（`resources/server-main.cjs`）：禁用平台 Relay 路由，忽略历史存储的平台 token/manualKey，解锁本地特性权限，并屏蔽外部登录流程；本地模型、Agent/CLI 凭据与局域网直连配对保持可用。
2. **运行稳定性与 Windows 常驻托盘**（`scripts/fix_runtime_stability.py`、`scripts/fix_windows_launch.py`、`scripts/fix_windows_tray.py`）：
   - `resources/server.cjs` 为回调式 `fs.watch()` 自动附加 `error` 监听器，防止受限目录触发未捕获 `EPERM` 导致本地服务崩溃。
   - `app/dist/main.cjs` 在 Windows 上强制常驻系统托盘图标并拦截主窗口关闭动作隐藏到托盘（保持后台本地服务运行），仅在托盘菜单点击“退出 AgiCode”时停止后台服务、销毁托盘并真正退出；托盘菜单同步提供本地服务状态、显示/隐藏窗口、设置、重启本地服务与退出入口，同时保留 `--no-sandbox` 注入以兼容提权会话。
   - `launcher/AgiCodeLauncher.cs` 在启动 Electron 前清理 `ELECTRON_RUN_AS_NODE`/`NODE_OPTIONS`，隔离可写 `userdata` 与 `AGICODE_HOME`。

## 构建与验证

### 1. macOS 原生工程（推荐，不依赖 Electron / `node_modules`）

详细架构与签名说明见 `macos/README.md`。

```bash
# Xcode 打开
open agicode-desktop/macos/AgiCode.xcodeproj

# 命令行构建（复用 .derivedData）
xcodebuild \
  -project agicode-desktop/macos/AgiCode.xcodeproj \
  -scheme AgiCode \
  -configuration Debug \
  -derivedDataPath agicode-desktop/macos/.derivedData \
  -jobs 4 -parallel-testing-enabled NO \
  build
```

### 2. 本地服务无登录验证

```bash
python3 agicode-desktop/scripts/remove_login.py
python3 agicode-desktop/scripts/probe_server_nologin.py
```

### 3. Electron 打包（按需在对应平台执行）

清理后已移除可重新生成的 `node_modules/`、`toolchain/`、`dist/` 与 `artifacts/`。如需打包 Electron 分发包：

```bash
cd agicode-desktop
pnpm install
python3 scripts/fetch_electron.py

# Windows（需在 Windows 环境下编译 C# 启动器并运行 rcedit）
node scripts/package_desktop.mjs win32 x64
node scripts/validate_windows_asar.mjs
python3 scripts/archive_windows.py

# macOS Electron ZIP（依赖上一步生成的 app.asar）
python3 scripts/package_macos_zip.py x64 arm64
python3 scripts/validate_macos_archives.py
```
