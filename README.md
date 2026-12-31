# AgiCode

AgiCode 跨平台全栈项目仓库，包含桌面端、移动端与自建中继服务：

| 目录 | 说明 |
|---|---|
| `agicode-desktop/` | 桌面端工程（macOS 原生 Swift/WKWebView + Windows/macOS Electron 打包） |
| `agicode-mobile/` | 移动端工程（Capacitor 9.2.1，支持 Android APK 与 iOS Xcode/IPA 构建） |
| `agicode-relay/` | 自建轻量 WebSocket 中继 / 信令服务（Node.js / Docker / systemd） |

## GitHub Actions 自动打包

每次推送 `main` 分支、推送 `v*` 版本标签或在 Actions 页面手动触发 `Build & Package AgiCode`，均会自动构建并上传以下产物：

- **Windows x64（Electron）**：`AgiCode-1.0.1-win32-x64.zip`
- **macOS（原生 Swift App）**：`AgiCode-1.0.1-macos-native.zip`
- **macOS（Electron）**：`AgiCode-1.0.1-darwin-arm64.zip`、`AgiCode-1.0.1-darwin-x64.zip`
- **Android**：`AgiCode-1.0.1-android-debug.apk`
- **iOS（未签名 IPA，供自签/侧载）**：`AgiCode-1.0.1-ios-unsigned.ipa`
- **Relay 中继服务**：`agicode-relay-1.0.1.tar.gz`

当推送 `v*` 标签（如 `v1.0.1`）或在手动触发时勾选 `create_release`，工作流还会汇总全部产物及 `SHA256SUMS.txt` 自动发布到 GitHub Releases。
