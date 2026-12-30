import AppKit

final class StatusBarController: NSObject, NSMenuDelegate {
    private let statusItem: NSStatusItem
    private let menu = NSMenu()
    private let statusMenuItem = NSMenuItem(title: "本地服务：启动中…", action: nil, keyEquivalent: "")
    private let toggleWindowMenuItem = NSMenuItem(title: "显示 AgiCode", action: #selector(handleToggleWindow), keyEquivalent: "")

    private let isWindowVisible: () -> Bool
    private let currentServerStatus: () -> ServerInfo
    private let onShowWindow: () -> Void
    private let onHideWindow: () -> Void
    private let onOpenSettings: () -> Void
    private let onRestartServer: () -> Void
    private let onQuit: () -> Void

    init(
        isWindowVisible: @escaping () -> Bool,
        currentServerStatus: @escaping () -> ServerInfo,
        onShowWindow: @escaping () -> Void,
        onHideWindow: @escaping () -> Void,
        onOpenSettings: @escaping () -> Void,
        onRestartServer: @escaping () -> Void,
        onQuit: @escaping () -> Void
    ) {
        self.statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        self.isWindowVisible = isWindowVisible
        self.currentServerStatus = currentServerStatus
        self.onShowWindow = onShowWindow
        self.onHideWindow = onHideWindow
        self.onOpenSettings = onOpenSettings
        self.onRestartServer = onRestartServer
        self.onQuit = onQuit
        super.init()

        setupStatusButton()
        setupMenu()
        updateServerStatus(currentServerStatus())
    }

    func updateServerStatus(_ info: ServerInfo) {
        let summary = Self.formatStatus(info)
        statusMenuItem.title = summary
        statusItem.button?.toolTip = "AgiCode — \(summary)"
    }

    // MARK: - NSMenuDelegate

    func menuWillOpen(_ menu: NSMenu) {
        updateServerStatus(currentServerStatus())
        toggleWindowMenuItem.title = isWindowVisible() ? "隐藏 AgiCode" : "显示 AgiCode"
    }

    // MARK: - Setup

    private func setupStatusButton() {
        guard let button = statusItem.button else { return }
        if let image = NSImage(named: "StatusBarIcon") {
            image.isTemplate = true
            image.size = NSSize(width: 17, height: 12)
            button.image = image
            button.imagePosition = .imageOnly
        } else if let fallback = NSImage(systemSymbolName: "terminal", accessibilityDescription: "AgiCode") {
            fallback.isTemplate = true
            button.image = fallback
            button.imagePosition = .imageOnly
        } else {
            button.title = "AC"
        }
        button.toolTip = "AgiCode"
    }

    private func setupMenu() {
        menu.delegate = self
        menu.autoenablesItems = false

        statusMenuItem.isEnabled = false
        menu.addItem(statusMenuItem)
        menu.addItem(.separator())

        toggleWindowMenuItem.target = self
        menu.addItem(toggleWindowMenuItem)

        let settingsItem = NSMenuItem(title: "设置…", action: #selector(handleOpenSettings), keyEquivalent: ",")
        settingsItem.target = self
        menu.addItem(settingsItem)

        let restartItem = NSMenuItem(title: "重启本地服务", action: #selector(handleRestartServer), keyEquivalent: "")
        restartItem.target = self
        menu.addItem(restartItem)

        menu.addItem(.separator())

        let quitItem = NSMenuItem(title: "退出 AgiCode", action: #selector(handleQuit), keyEquivalent: "q")
        quitItem.target = self
        menu.addItem(quitItem)

        statusItem.menu = menu
    }

    private static func formatStatus(_ info: ServerInfo) -> String {
        switch info.phase {
        case "ready":
            if let port = info.port {
                return "本地服务：运行中 (:\(port))"
            }
            return "本地服务：运行中"
        case "restarting":
            return "本地服务：重启中…"
        case "error":
            return "本地服务：异常"
        default:
            return "本地服务：启动中…"
        }
    }

    // MARK: - Actions

    @objc private func handleToggleWindow() {
        if isWindowVisible() {
            onHideWindow()
        } else {
            onShowWindow()
        }
    }

    @objc private func handleOpenSettings() {
        onOpenSettings()
    }

    @objc private func handleRestartServer() {
        onRestartServer()
    }

    @objc private func handleQuit() {
        onQuit()
    }
}
