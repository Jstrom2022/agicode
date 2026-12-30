# AgiCode Mobile (V1.0.0)

AgiCode 移动端跨平台工程（Capacitor 9.2.1，支持 Android 与 iOS），已移除 AgiCode 平台登录墙与云端账号门禁，可直接通过局域网配对码 / 二维码连接桌面端本地服务。

## 目录结构

| 路径 | 说明 |
|---|---|
| `app/` | Capacitor 跨平台工程根目录（`package.json`、`capacitor.config.json`） |
| `app/dist/` | 移动端 Web 前端资源（320 个文件，已应用无登录补丁） |
| `app/android/` | Android 原生工程（Java 21 / AGP 9.4.1 / Gradle 9.8.2，含 4 个原生插件与已同步 Web 资产） |
| `app/ios/` | iOS 原生 Xcode 工程（SwiftUI + Capacitor SPM，含 4 个 Swift 插件、`CapApp-SPM/Vendor` 本地依赖与已同步 Web 资产） |
| `scripts/` | 无登录补丁、iOS 校验/品牌资产/SPM 整理、Android 工具链引导与归档脚本 |
| `reports/` | 当前有效的去登录补丁记录与 iOS 工程校验报告 |
| `IOS_BUILD.md` | macOS / Xcode 模拟器与真机构建、签名及插件详细说明 |

## 应用信息与技术栈

- **应用名称 / 包名**：`AgiCode` / `ai.agicode.app`
- **版本**：`1.0.0`（`versionCode` / `CURRENT_PROJECT_VERSION`: `1000000`）
- **URL Scheme**：`agicode://`、`ai.agicode.app://`
- **跨平台框架**：Capacitor `9.2.1`
- **官方 Capacitor 插件（10 个）**：`SecureStorage`、`App`、`BarcodeScanner`、`Browser`、`Device`、`Filesystem`、`Keyboard`、`Preferences`、`Share`、`StatusBar`

### 自定义原生插件

| 平台 | 已实现插件 | 说明 |
|---|---|---|
| Android (`ai.agicode.app.plugins`) | `TouchFeedback`、`WindowFloor`、`EdgeGesture`、`LandscapeLock` | 在 `MainActivity.java` 注册 |
| iOS (`App/Plugins/`) | `TouchFeedback`、`WindowFloor`、`LandscapeLock`、`SaveToPhotos` | 在 `AgiCodeBridgeViewController.swift` 注册 |

未移植的平台专属/私有插件（如 `ApkUpdater`、`AppMigration`、`AttentionNotifier`、`ForegroundService`、`HomeShortcut` 等）前端均通过 `isPluginAvailable()` 探测并自动降级。

## 去登录改造（`scripts/remove_login.py`）

已对 `app/dist/assets/index-BEhxys8r.js` 应用 17 处单点幂等补丁，并同步至 Android `assets/public/` 与 iOS `App/public/`：

- 跳过首启全屏登录墙，直接进入局域网配对码 / 二维码配对页或已配对主机聊天页；
- 允许未登录状态下自动重连已配对主机、切换主机及响应 `agicode://` 配对深链；
- 隐藏设置抽屉、主机切换与错误页中的平台账号卡片、云端登录入口、Labs 排行榜、迁移弹窗及云端公告拉取。

## 构建与校验

### iOS（macOS + Xcode 16+）

完整步骤见 `IOS_BUILD.md`。工程已自包含本地 SPM 插件包（`app/ios/App/CapApp-SPM/Vendor`），无需 `node_modules` 或 CocoaPods：

```bash
# 打开 Xcode
open agicode-mobile/app/ios/App/App.xcodeproj

# 校验工程结构并运行 iphonesimulator 增量编译（复用 .derivedData）
python3 agicode-mobile/scripts/validate_ios_project.py --build
```

### Android

```bash
# 1. 安装 Capacitor JS 依赖（Gradle 通过 capacitor.settings.gradle 引用 app/node_modules）
cd agicode-mobile/app
pnpm install

# 2. 配置 ANDROID_HOME / JAVA_HOME（或运行 scripts/bootstrap_toolchain.py 与 scripts/bootstrap_android_sdk.py）
# 3. 执行调试构建（可选通过 -I ../scripts/gradle-mirrors.init.gradle 使用国内镜像）
cd android
./gradlew assembleDebug
```

> 同步修改 `app/dist/` 后，记得同步更新 `app/android/app/src/main/assets/public/` 与 `app/ios/App/App/public/`（或安装依赖后运行 `npx cap copy`）。
