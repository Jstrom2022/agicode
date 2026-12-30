# AgiCode V1.0.0 — iOS / Xcode 构建说明

本目录中的 iOS 工程基于 Capacitor 9.2.1 官方模板，已同步完整移动 Web 前端（320 个文件），并补齐了面向 iOS 原生体验的 4 个 Swift 插件与共享 Scheme。
工程使用 **Swift Package Manager**，不依赖 CocoaPods；`App/CapApp-SPM/Vendor/` 已自带 Capacitor 9.2.1 与 10 个官方插件的 Swift 包，无需额外执行 `npx cap sync ios`。

## 在 macOS 上打开与构建模拟器版本

环境：macOS 14+、Xcode 16+（已在 Xcode 27.3 / iOS 27.0 模拟器实测编译并运行通过）。

### 方式一：Xcode 打开运行

```bash
open agicode-mobile/app/ios/App/App.xcodeproj
```

直接选择共享 Scheme `App` 与目标模拟器即可 **Run (⌘R)**。

### 方式二：命令行构建

```bash
cd agicode-mobile/app/ios/App

# 首次解析 SPM 依赖（三个第三方包来自 GitHub：keychain-swift、OSBarcodeLib-iOS、ion-ios-filesystem）
xcodebuild -resolvePackageDependencies -project App.xcodeproj -scheme App

# 模拟器构建（工程已为 iphonesimulator 配置 ad-hoc 签名 "-"，无需 Apple Developer 证书）
xcodebuild \
  -project App.xcodeproj \
  -scheme App \
  -configuration Debug \
  -sdk iphonesimulator \
  -destination 'generic/platform=iOS Simulator' \
  -derivedDataPath .derivedData \
  -jobs 4 -parallel-testing-enabled NO \
  build
```

> **签名提示**：`App.xcodeproj` 已配置 `CODE_SIGN_IDENTITY[sdk=iphonesimulator*] = "-"`，使模拟器构建默认启用本地 ad-hoc 签名。请**不要**附加 `CODE_SIGNING_ALLOWED=NO`，否则模拟器中的 `SecureStorage`（Keychain API）会返回 `-34018`（`errSecMissingEntitlement`）。

## 真机 / TestFlight

1. 在 Xcode 打开 `App.xcodeproj`，选中 `App` target → **Signing & Capabilities**。
2. 选择你的 Apple Developer Team；如不使用原 Bundle ID，可将 `ai.agicode.app` 改为自己的标识。
3. 真机调试可直接 Run；归档使用 **Product → Archive**，再通过 Organizer 分发 TestFlight / App Store。
4. 工程已在 `Info.plist` 声明相机、麦克风、相册读取与写入、联系人、日历、定位的用途说明；上架前请结合实际业务核对隐私清单。

## 原生插件与能力范围

- **官方 Capacitor 插件（10 个，通过 `CapApp-SPM` 链接）**：
  `SecureStorage`、`App`、`BarcodeScanner`、`Browser`、`Device`、`Filesystem`、`Keyboard`、`Preferences`、`Share`、`StatusBar`。
- **新增 iOS 原生 Swift 插件（4 个，在 `AgiCodeBridgeViewController.swift` 中注册）**：
  - `Plugins/TouchFeedbackPlugin.swift`（`TouchFeedback`）：对接 `UISelectionFeedbackGenerator` / `UIImpactFeedbackGenerator` 提供 `tick` 与 `hold` 触觉反馈。
  - `Plugins/WindowFloorPlugin.swift`（`WindowFloor`）：同步底层 `WKWebView` / `UIWindow` 背景色与浅色/深色外观样式，消除过渡闪烁。
  - `Plugins/LandscapeLockPlugin.swift`（`LandscapeLock`）：支持 `portrait` / `landscape` / `free` 方向锁定与 `UIWindowScene.requestGeometryUpdate` 动态旋转控制。
  - `Plugins/SaveToPhotosPlugin.swift`（`SaveToPhotos`）：通过 `PHPhotoLibrary` 将图片与视频保存到系统相册，并按前端契约映射 `input` / `corrupt` / `denied` / `failed` 错误码。
- **工程修复记录**：
  - 已清理 `project.pbxproj` Debug 配置中残留的 `-D COCOAPODS` 编译标记；
  - 已补充共享 Scheme `App.xcodeproj/xcshareddata/xcschemes/App.xcscheme`；
  - 已配置模拟器默认 ad-hoc 签名以支持 Keychain 读写。
- **降级范围**：Web 端对 Android 专属私有插件（如 `ApkUpdater`、`AppMigration`、`AttentionNotifier`、`ForegroundService`、`HomeShortcut` 等）均通过 `isPluginAvailable()` 探测并自动降级；`AgiCodePush` 等需 APNs 证书的能力未包含在内。

## 工程校验脚本

可在仓库根目录运行静态与构建校验脚本并刷新报告（`agicode-mobile/reports/ios-project-validation.json`）：

```bash
python3 agicode-mobile/scripts/validate_ios_project.py          # 校验结构、插件、资源与现有构建状态
python3 agicode-mobile/scripts/validate_ios_project.py --build  # 额外执行一次 iphonesimulator 编译校验
```
