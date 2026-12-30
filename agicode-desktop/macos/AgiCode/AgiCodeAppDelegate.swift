import AppKit
import UserNotifications

final class AgiCodeAppDelegate: NSObject, NSApplicationDelegate, UNUserNotificationCenterDelegate {
    private let serverManager = ServerProcessManager()
    private var staticServer: LocalStaticServer?
    private var mainWindowController: MainWindowController?
    private var statusBarController: StatusBarController?
    private var pendingURLs: [URL] = []

    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApp.mainMenu = MenuBuilder.buildMainMenu(target: self)
        NSApp.setActivationPolicy(.regular)

        if Bundle.main.bundleIdentifier != nil {
            UNUserNotificationCenter.current().delegate = self
        }

        // 监听系统唤醒事件，通知前端重连本地服务
        NSWorkspace.shared.notificationCenter.addObserver(
            self,
            selector: #selector(handleSystemWake),
            name: NSWorkspace.didWakeNotification,
            object: nil
        )

        setupStatusBar()
        serverManager.onStatusChange = { [weak self] info in
            self?.statusBarController?.updateServerStatus(info)
            self?.mainWindowController?.handleServerStatusChange(info)
        }
        serverManager.start()

        guard let rendererURL = Bundle.main.resourceURL?.appendingPathComponent("renderer"),
              FileManager.default.fileExists(atPath: rendererURL.appendingPathComponent("index.html").path) else {
            showFatalAlert(
                title: "AgiCode Renderer Missing",
                detail: "Could not locate renderer/index.html in AgiCode.app/Contents/Resources/."
            )
            NSApp.terminate(nil)
            return
        }

        let server = LocalStaticServer(rootURL: rendererURL)
        self.staticServer = server
        server.start { [weak self] result in
            guard let self else { return }
            switch result {
            case .success(let baseURL):
                self.openMainWindow(rendererURL: baseURL)
            case .failure(let error):
                self.showFatalAlert(title: "Failed to Start Local UI Server", detail: error.localizedDescription)
                NSApp.terminate(nil)
            }
        }
    }

    func application(_ application: NSApplication, open urls: [URL]) {
        if let controller = mainWindowController {
            showMainWindow()
            for url in urls {
                controller.handleIncomingURL(url)
            }
        } else {
            pendingURLs.append(contentsOf: urls)
        }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        false
    }

    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        if !flag {
            showMainWindow()
        }
        return true
    }

    func applicationWillTerminate(_ notification: Notification) {
        NSWorkspace.shared.notificationCenter.removeObserver(self)
        statusBarController = nil
        staticServer?.stop()
        serverManager.stop()
    }

    // MARK: - Status Bar & Window Lifecycle

    private func setupStatusBar() {
        statusBarController = StatusBarController(
            isWindowVisible: { [weak self] in
                self?.mainWindowController?.isMainWindowVisible ?? false
            },
            currentServerStatus: { [weak self] in
                self?.serverManager.currentStatus ?? ServerInfo(
                    phase: "starting",
                    port: nil,
                    url: nil,
                    wsUrl: nil,
                    token: nil,
                    defaultPort: ServerProcessManager.defaultPort,
                    error: nil
                )
            },
            onShowWindow: { [weak self] in
                self?.showMainWindow()
            },
            onHideWindow: { [weak self] in
                self?.hideMainWindow()
            },
            onOpenSettings: { [weak self] in
                self?.openSettings(nil)
            },
            onRestartServer: { [weak self] in
                self?.restartLocalServer(nil)
            },
            onQuit: {
                NSApp.terminate(nil)
            }
        )
    }

    private func openMainWindow(rendererURL: URL) {
        let controller = MainWindowController(serverManager: serverManager, rendererBaseURL: rendererURL)
        controller.onWindowHidden = { [weak self] in
            self?.handleMainWindowHidden()
        }
        self.mainWindowController = controller
        showMainWindow()

        if !pendingURLs.isEmpty {
            let queued = pendingURLs
            pendingURLs.removeAll()
            for url in queued {
                controller.handleIncomingURL(url)
            }
        }
    }

    func showMainWindow() {
        let switchedPolicy = NSApp.activationPolicy() != .regular
        if switchedPolicy {
            NSApp.setActivationPolicy(.regular)
        }
        mainWindowController?.presentWindow()
        NSApp.activate(ignoringOtherApps: true)
        if switchedPolicy {
            DispatchQueue.main.async { [weak self] in
                self?.mainWindowController?.presentWindow()
                NSApp.activate(ignoringOtherApps: true)
            }
        }
    }

    func hideMainWindow() {
        mainWindowController?.hideToMenuBar()
    }

    private func handleMainWindowHidden() {
        if NSApp.activationPolicy() != .accessory {
            NSApp.setActivationPolicy(.accessory)
        }
    }

    // MARK: - Window & Menu Actions

    @objc private func handleSystemWake() {
        mainWindowController?.dispatchEvent("systemWake", payload: nil)
    }

    @objc func openSettings(_ sender: Any?) {
        showMainWindow()
        mainWindowController?.navigateMenu("settings")
    }

    @objc func restartLocalServer(_ sender: Any?) {
        serverManager.restart(onPort: nil) { _ in }
    }

    @objc func reloadPage(_ sender: Any?) {
        mainWindowController?.reloadApp()
    }

    @objc func zoomIn(_ sender: Any?) {
        mainWindowController?.adjustZoom(delta: 0.1)
    }

    @objc func zoomOut(_ sender: Any?) {
        mainWindowController?.adjustZoom(delta: -0.1)
    }

    @objc func zoomReset(_ sender: Any?) {
        mainWindowController?.resetZoom()
    }

    // MARK: - UNUserNotificationCenterDelegate

    func userNotificationCenter(
        _ center: UNUserNotificationCenter,
        didReceive response: UNNotificationResponse,
        withCompletionHandler completionHandler: @escaping () -> Void
    ) {
        showMainWindow()
        let sessionKey = response.notification.request.content.userInfo["sessionKey"] as? String
        mainWindowController?.dispatchEvent("notifyClick", payload: sessionKey)
        completionHandler()
    }

    private func showFatalAlert(title: String, detail: String) {
        let alert = NSAlert()
        alert.alertStyle = .critical
        alert.messageText = title
        alert.informativeText = detail
        alert.addButton(withTitle: "Quit")
        alert.runModal()
    }
}
