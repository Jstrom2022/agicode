# AgiCode macOS — 原生 Swift / Xcode 工程说明

本目录包含 `agicode-desktop` 的独立 macOS 原生 Xcode 工程 `AgiCode.xcodeproj`（版本 `V1.0.1`，Bundle ID `ai.agicode.desktop`，最低部署目标 macOS 13.0）。

## 架构概览

该工程以 **AppKit + WKWebView** 原生容器替代 Electron 壳，复用单数据源的前端与服务端产物（不把大体积构建产物静态拷贝进源码树）：

| 模块 | 路径 | 职责 |
|---|---|---|
| 工程定义 | `project.yml` / `AgiCode.xcodeproj` | 由 XcodeGen 生成，关闭 App Sandbox，含共享 `AgiCode` Scheme 与 Post-Build 资源同步脚本 |
| 入口与生命周期 | `AgiCode/main.swift`、`AgiCode/AgiCodeAppDelegate.swift`、`AgiCode/StatusBarController.swift` | 应用启动、右上角菜单栏常驻与状态展示、关闭窗口隐藏至菜单栏（同步隐藏 Dock 图标）、`agicode://` Deep Link、系统通知与完整退出清理 |
| 本地后端进程管理 | `AgiCode/ServerProcessManager.swift` | 托管 `Resources/server/server.cjs`，探测 Node 运行时，通过 `AGICODE_PRINT_READY=1` 与 stdin 管道完成启动握手与优雅退出 |
| 本地静态 UI 服务 | `AgiCode/LocalStaticServer.swift` | 基于 `Network.NWListener` 在 `127.0.0.1:5940+` 提供前端静态资源，规避 `file://` 的 ES Modules/Worker/WASM 限制并满足后端 Origin 校验 |
| 窗口与 WebView | `AgiCode/MainWindowController.swift` | 无边框融合标题栏（`fullSizeContentView`）、标题栏拖动与双击缩放、缩放倍率持久化、主题背景同步 |
| 原生桥接 | `AgiCode/NativeBridge.swift`、`AgiCode/NativeBridgeScript.swift` | 在 `WKWebView` 注入 `window.agicode` 原生桥（端口/Token、文件与目录选择、剪贴板、本地通知、系统打开/Reveal、剪贴板图片、外部浏览器与窗口控制），并对 Electron 专有高级子系统做特性隐藏与优雅降级 |
| 菜单栏 | `AgiCode/MenuBuilder.swift` | macOS 原生菜单栏（应用、编辑、视图缩放、开发工具、窗口等快捷键） |
| 资源增量同步 | `Scripts/sync-resources.sh` | 构建期通过 `rsync` 同步 `../app/dist/renderer/` 与 `../resources/`（排除 `*.exe`、`*.ico`、`win32-*`）到 `AgiCode.app/Contents/Resources/` |

## 打开与构建

环境要求：macOS 13+、Xcode 16+、Node.js（用于运行内置 `server.cjs`）。

### 方式一：Xcode 打开运行

```bash
open agicode-desktop/macos/AgiCode.xcodeproj
```

选中 `AgiCode` Scheme 后直接 **Product → Run (⌘R)** 即可。如需修改工程结构，编辑 `project.yml` 后重新运行：

```bash
cd agicode-desktop/macos
xcodegen generate
```

### 方式二：命令行构建

```bash
xcodebuild \
  -project agicode-desktop/macos/AgiCode.xcodeproj \
  -scheme AgiCode \
  -configuration Debug \
  -derivedDataPath agicode-desktop/macos/.derivedData \
  -jobs 4 -parallel-testing-enabled NO \
  build
```

构建产物路径：`agicode-desktop/macos/.derivedData/Build/Products/Debug/AgiCode.app`。

## Node.js 运行时探测与可选内置

`ServerProcessManager` 启动 `server.cjs` 时按以下优先级查找 Node.js：

1. 环境变量 `AGICODE_NODE_BIN`
2. 应用包内置 `AgiCode.app/Contents/Resources/bin/node`
3. 常见本机路径：`/opt/homebrew/bin/node`、`/usr/local/bin/node`、`~/.nvm`、`~/.volta`、`~/.fnm`、`~/.asdf` 及登录 shell `PATH`

如需打出自包含（不依赖系统安装 Node）的 `.app`：将对应架构的 macOS `node` 可执行文件放到 `agicode-desktop/macos/Vendor/node` 并赋予可执行权限，重新构建时 `Scripts/sync-resources.sh` 会自动将其打入 `Contents/Resources/bin/node`。

## 签名与权限说明

- 工程默认配置本地 ad-hoc 签名（`CODE_SIGN_IDENTITY = "-"`），并关闭 App Sandbox（因为后端 `server.cjs` 需要调用本地命令行工具与读写用户目录）。
- 如需公证与分发，请在 Xcode **Signing & Capabilities** 选择你的 Developer ID 证书并开启 Hardened Runtime（按需配置 `com.apple.security.cs.allow-jit`、`allow-unsigned-executable-memory`、`disable-library-validation` 等 entitlements）。

## 能力与降级范围

- **已原生支持**：本地 `server.cjs` 托管与 WebSocket 双链路通信、右上角菜单栏常驻（关闭主窗口自动隐藏到菜单栏并隐藏 Dock 图标，点击菜单栏“退出 AgiCode”或 `⌘Q` / Dock 退出时彻底停止本地服务并退出）、文件/目录选择器、剪贴板读写与图片保存、系统原生通知、外部链接与 Finder 定位、窗口缩放/居中/全屏/拖拽标题栏、`agicode://` Deep Link、基础终端与文件能力。
- **优雅降级（Electron 专有子系统）**：桌面宠物、截图贴图、内嵌 `<webview>` 浏览器、QuickVoice、SkyLive 与远程 SSH/端口转发等依赖 Electron 多窗口或平台原生插件的模块已按前端特性检测隐藏或安全降级，不影响主聊天与工作区使用。
