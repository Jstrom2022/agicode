import AppKit
import UniformTypeIdentifiers
import WebKit

private final class DropAwareWebView: WKWebView {
    var onFilesDropped: (([String]) -> Void)?

    override init(frame: CGRect, configuration: WKWebViewConfiguration) {
        super.init(frame: frame, configuration: configuration)
        registerForDraggedTypes([.fileURL])
    }

    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    override func draggingEntered(_ sender: NSDraggingInfo) -> NSDragOperation {
        if hasFileURLs(sender) {
            return .copy
        }
        return super.draggingEntered(sender)
    }

    override func performDragOperation(_ sender: NSDraggingInfo) -> Bool {
        if let paths = extractFilePaths(sender), !paths.isEmpty {
            onFilesDropped?(paths)
            return true
        }
        return super.performDragOperation(sender)
    }

    private func hasFileURLs(_ info: NSDraggingInfo) -> Bool {
        info.draggingPasteboard.canReadObject(forClasses: [NSURL.self], options: [.urlReadingFileURLsOnly: true])
    }

    private func extractFilePaths(_ info: NSDraggingInfo) -> [String]? {
        guard let urls = info.draggingPasteboard.readObjects(
            forClasses: [NSURL.self],
            options: [.urlReadingFileURLsOnly: true]
        ) as? [URL] else {
            return nil
        }
        return urls.filter(\.isFileURL).map(\.path)
    }
}

final class MainWindowController: NSWindowController, NSWindowDelegate, WKNavigationDelegate, WKUIDelegate {
    private let serverManager: ServerProcessManager
    private let rendererBaseURL: URL
    private var bridge: NativeBridge!
    private var webView: DropAwareWebView!
    private var ownTrafficLights = false
    private var trafficLightCenterY: Double?
    private var lastTrafficLightContainerHeight: CGFloat = -1
    private var lastTrafficLightHidden: Bool?
    private var pendingHideAfterExitFullScreen = false
    private var rendererHidden = false
    var onWindowHidden: (() -> Void)?

    var isFullScreen: Bool {
        window?.styleMask.contains(.fullScreen) ?? false
    }

    var isMainWindowVisible: Bool {
        guard let window else { return false }
        return window.isVisible && !window.isMiniaturized
    }

    var pageZoom: CGFloat {
        get { webView?.pageZoom ?? 1.0 }
        set { webView?.pageZoom = newValue }
    }

    init(serverManager: ServerProcessManager, rendererBaseURL: URL) {
        self.serverManager = serverManager
        self.rendererBaseURL = rendererBaseURL

        let frame = NSRect(x: 0, y: 0, width: 1360, height: 880)
        let style: NSWindow.StyleMask = [
            .titled,
            .closable,
            .miniaturizable,
            .resizable,
            .fullSizeContentView,
        ]
        let window = NSWindow(contentRect: frame, styleMask: style, backing: .buffered, defer: false)
        window.title = "AgiCode"
        window.titleVisibility = .hidden
        window.titlebarAppearsTransparent = true
        window.isMovableByWindowBackground = false
        window.minSize = NSSize(width: 900, height: 600)
        window.backgroundColor = NSColor(srgbRed: 0.11, green: 0.106, blue: 0.098, alpha: 1.0)
        window.center()
        window.setFrameAutosaveName("AgiCodeMainWindow")

        super.init(window: window)
        window.delegate = self

        setupWebView(in: window)
        loadInitialPageRefreshingCacheIfBundleChanged()
    }

    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    private func setupWebView(in window: NSWindow) {
        let userContentController = WKUserContentController()
        bridge = NativeBridge(windowController: self, serverManager: serverManager)
        userContentController.addScriptMessageHandler(bridge, contentWorld: .page, name: "agicode")

        let appVersion = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0.1"
        let scriptSource = NativeBridgeScript.makeScript(
            appName: "AgiCode",
            appVersion: appVersion,
            initialServerInfo: serverManager.currentStatus
        )
        let bridgeScript = WKUserScript(
            source: scriptSource,
            injectionTime: .atDocumentStart,
            forMainFrameOnly: true
        )
        userContentController.addUserScript(bridgeScript)

        let config = WKWebViewConfiguration()
        config.userContentController = userContentController
        config.websiteDataStore = .default()
        #if DEBUG
        let enableDevExtras = true
        #else
        let enableDevExtras = UserDefaults.standard.bool(forKey: "AgiCodeDeveloperExtras")
        #endif
        config.preferences.setValue(enableDevExtras, forKey: "developerExtrasEnabled")

        let wv = DropAwareWebView(frame: window.contentLayoutRect, configuration: config)
        wv.autoresizingMask = [.width, .height]
        wv.navigationDelegate = self
        wv.uiDelegate = self
        wv.setValue(false, forKey: "drawsBackground")
        #if DEBUG
        if #available(macOS 13.3, *) {
            wv.isInspectable = true
        }
        #endif
        wv.onFilesDropped = { [weak self] paths in
            for path in paths {
                self?.dispatchEvent("openDroppedPath", payload: path)
            }
        }

        window.contentView = wv
        self.webView = wv
    }

    func handleServerStatusChange(_ info: ServerInfo) {
        dispatchEvent("serverStatus", payload: info.toDictionary())
    }

    private func loadInitialPageRefreshingCacheIfBundleChanged() {
        let stampKey = "AgiCodeRendererCacheStamp"
        let currentStamp = currentRendererBundleStamp()
        let previousStamp = UserDefaults.standard.string(forKey: stampKey)
        guard let currentStamp, currentStamp != previousStamp else {
            loadInitialPage()
            return
        }
        // 仅清理 HTTP 磁盘/内存缓存，保留 localStorage / IndexedDB / Cookies 等全部用户数据
        let cacheTypes: Set<String> = [WKWebsiteDataTypeDiskCache, WKWebsiteDataTypeMemoryCache]
        WKWebsiteDataStore.default().removeData(ofTypes: cacheTypes, modifiedSince: .distantPast) { [weak self] in
            UserDefaults.standard.set(currentStamp, forKey: stampKey)
            self?.loadInitialPage(ignoringCache: true)
        }
    }

    private func currentRendererBundleStamp() -> String? {
        guard let integrityURL = Bundle.main.resourceURL?
            .appendingPathComponent("renderer/integrity.json"),
            let values = try? integrityURL.resourceValues(forKeys: [.fileSizeKey, .contentModificationDateKey]),
            let size = values.fileSize else {
            return nil
        }
        let mtimeMs = Int64(((values.contentModificationDate?.timeIntervalSince1970) ?? 0) * 1000)
        return "\(size)-\(mtimeMs)"
    }

    private func loadInitialPage(ignoringCache: Bool = false) {
        let policy: URLRequest.CachePolicy = ignoringCache ? .reloadIgnoringLocalCacheData : .useProtocolCachePolicy
        let req = URLRequest(url: rendererBaseURL, cachePolicy: policy, timeoutInterval: 30)
        webView.load(req)
    }

    // MARK: - Public Actions

    func reloadApp() {
        loadInitialPage(ignoringCache: true)
    }

    func toggleFullScreen() {
        window?.toggleFullScreen(nil)
    }

    func adjustZoom(delta: CGFloat) {
        pageZoom = max(0.5, min(2.5, pageZoom + delta))
    }

    func resetZoom() {
        pageZoom = 1.0
    }

    func navigateMenu(_ section: String) {
        dispatchEvent("menuNavigate", payload: section)
    }

    func handleIncomingURL(_ url: URL) {
        dispatchEvent("chatLink", payload: url.absoluteString)
    }

    func presentWindow() {
        pendingHideAfterExitFullScreen = false
        guard let window else { return }
        if window.isMiniaturized {
            window.deminiaturize(nil)
        }
        showWindow(nil)
        window.makeKeyAndOrderFront(nil)
        setRendererHidden(false)
    }

    func hideToMenuBar() {
        guard let window else { return }
        if isFullScreen {
            pendingHideAfterExitFullScreen = true
            window.toggleFullScreen(nil)
            return
        }
        window.orderOut(nil)
        setRendererHidden(true)
        onWindowHidden?()
    }

    private func setRendererHidden(_ hidden: Bool) {
        guard rendererHidden != hidden else { return }
        rendererHidden = hidden
        dispatchEvent("windowHidden", payload: hidden)
    }

    func noteRendererMounted() {
        NSLog("[AgiCode] renderer mounted")
    }

    func noteRendererPainted() {
        NSLog("[AgiCode] renderer painted")
    }

    func resolveQuitConfirm(allow: Bool) {
        guard allow else { return }
        NSApp.terminate(nil)
    }

    func dispatchEvent(_ name: String, payload: Any?) {
        let encodedPayload: String
        if let payload {
            if JSONSerialization.isValidJSONObject(payload),
               let data = try? JSONSerialization.data(withJSONObject: payload),
               let json = String(data: data, encoding: .utf8) {
                encodedPayload = json
            } else if let str = payload as? String,
                      let data = try? JSONSerialization.data(withJSONObject: [str]),
                      let raw = String(data: data, encoding: .utf8),
                      raw.count >= 2 {
                encodedPayload = String(raw.dropFirst().dropLast())
            } else if let boolVal = payload as? Bool {
                encodedPayload = boolVal ? "true" : "false"
            } else if let numVal = payload as? NSNumber {
                encodedPayload = numVal.stringValue
            } else {
                encodedPayload = "null"
            }
        } else {
            encodedPayload = "null"
        }

        guard let nameData = try? JSONSerialization.data(withJSONObject: [name]),
              let nameRaw = String(data: nameData, encoding: .utf8),
              nameRaw.count >= 2 else {
            return
        }
        let encodedName = String(nameRaw.dropFirst().dropLast())
        let js = "window.__agicodeDispatch && window.__agicodeDispatch(\(encodedName), \(encodedPayload));"
        DispatchQueue.main.async { [weak self] in
            self?.webView?.evaluateJavaScript(js, completionHandler: nil)
        }
    }

    // MARK: - Traffic Lights & Titlebar

    func setOwnTrafficLights(_ own: Bool) {
        guard ownTrafficLights != own else { return }
        ownTrafficLights = own
        lastTrafficLightHidden = nil
        applyTrafficLightLayout()
    }

    func placeTrafficLights(yCenter: Double) -> [String: Any] {
        if trafficLightCenterY != yCenter {
            trafficLightCenterY = yCenter
            lastTrafficLightContainerHeight = -1
            applyTrafficLightLayout()
        }
        return ["zoom": Double(pageZoom), "end": 78.0]
    }

    private func applyTrafficLightLayout() {
        guard let window else { return }
        let buttons: [NSWindow.ButtonType] = [.closeButton, .miniaturizeButton, .zoomButton]
        let hideSystemButtons = ownTrafficLights && !isFullScreen
        if lastTrafficLightHidden != hideSystemButtons {
            lastTrafficLightHidden = hideSystemButtons
            for type in buttons {
                window.standardWindowButton(type)?.isHidden = hideSystemButtons
            }
        }
        guard !hideSystemButtons, let centerY = trafficLightCenterY else { return }
        guard let firstButton = window.standardWindowButton(.closeButton),
              let container = firstButton.superview else { return }
        let containerHeight = container.bounds.height
        guard abs(containerHeight - lastTrafficLightContainerHeight) > 0.5 else { return }
        lastTrafficLightContainerHeight = containerHeight
        let spacing: CGFloat = 20
        let leftInset: CGFloat = 14
        for (idx, type) in buttons.enumerated() {
            guard let button = window.standardWindowButton(type) else { continue }
            let targetY = containerHeight - CGFloat(centerY) - button.frame.height / 2.0
            button.setFrameOrigin(NSPoint(x: leftInset + CGFloat(idx) * spacing, y: max(4, targetY)))
        }
    }

    func applyTitleBarOverlay(_ opts: [String: Any]) {
        guard let window else { return }
        if let hex = opts["color"] as? String, let color = NSColor(hexString: hex) {
            window.backgroundColor = color
            let luminance = color.perceivedLuminance
            window.appearance = NSAppearance(named: luminance < 0.5 ? .darkAqua : .aqua)
        }
    }

    // MARK: - NSWindowDelegate

    func windowDidResize(_ notification: Notification) {
        applyTrafficLightLayout()
    }

    func windowDidMiniaturize(_ notification: Notification) {
        setRendererHidden(true)
    }

    func windowDidDeminiaturize(_ notification: Notification) {
        setRendererHidden(false)
    }

    func windowDidEnterFullScreen(_ notification: Notification) {
        lastTrafficLightHidden = nil
        lastTrafficLightContainerHeight = -1
        applyTrafficLightLayout()
        dispatchEvent("fullScreenChange", payload: true)
    }

    func windowDidExitFullScreen(_ notification: Notification) {
        lastTrafficLightHidden = nil
        lastTrafficLightContainerHeight = -1
        applyTrafficLightLayout()
        dispatchEvent("fullScreenChange", payload: false)
        if pendingHideAfterExitFullScreen {
            pendingHideAfterExitFullScreen = false
            window?.orderOut(nil)
            setRendererHidden(true)
            onWindowHidden?()
        }
    }

    func windowShouldClose(_ sender: NSWindow) -> Bool {
        hideToMenuBar()
        return false
    }

    // MARK: - WKNavigationDelegate

    func webView(
        _ webView: WKWebView,
        decidePolicyFor navigationAction: WKNavigationAction,
        decisionHandler: @escaping (WKNavigationActionPolicy) -> Void
    ) {
        guard let url = navigationAction.request.url else {
            decisionHandler(.allow)
            return
        }
        let host = (url.host ?? "").lowercased()
        let isLocal = host == "127.0.0.1" || host == "localhost"
        if navigationAction.targetFrame == nil || (!isLocal && (url.scheme == "http" || url.scheme == "https")) {
            if url.scheme == "http" || url.scheme == "https" || url.scheme == "mailto" {
                if !isBlockedMiraExternalURL(url) {
                    NSWorkspace.shared.open(url)
                }
                decisionHandler(.cancel)
                return
            }
        }
        decisionHandler(.allow)
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        renderErrorPage(title: "Failed to load AgiCode UI", detail: error.localizedDescription)
    }

    private func renderErrorPage(title: String, detail: String) {
        let escapedTitle = title.replacingOccurrences(of: "<", with: "&lt;")
        let escapedDetail = detail.replacingOccurrences(of: "<", with: "&lt;")
        let html = """
        <!doctype html>
        <html>
        <head><meta charset="utf-8"><style>
        body{margin:0;padding:48px;background:#1c1b19;color:#eae6df;font:14px/1.6 -apple-system,BlinkMacSystemFont,sans-serif;}
        pre{padding:12px;border-radius:8px;background:rgba(255,255,255,.06);white-space:pre-wrap;}
        button{margin-top:12px;padding:8px 16px;border-radius:8px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.08);color:inherit;cursor:pointer;}
        </style></head>
        <body><h2>\(escapedTitle)</h2><pre>\(escapedDetail)</pre><button onclick="location.reload()">Reload</button></body>
        </html>
        """
        webView.loadHTMLString(html, baseURL: nil)
    }

    // MARK: - WKUIDelegate

    func webView(
        _ webView: WKWebView,
        createWebViewWith configuration: WKWebViewConfiguration,
        for navigationAction: WKNavigationAction,
        windowFeatures: WKWindowFeatures
    ) -> WKWebView? {
        if let url = navigationAction.request.url,
           let scheme = url.scheme?.lowercased(),
           scheme == "http" || scheme == "https" || scheme == "mailto",
           !isBlockedMiraExternalURL(url) {
            NSWorkspace.shared.open(url)
        }
        return nil
    }

    func webView(
        _ webView: WKWebView,
        runJavaScriptAlertPanelWithMessage message: String,
        initiatedByFrame frame: WKFrameInfo,
        completionHandler: @escaping () -> Void
    ) {
        let alert = NSAlert()
        alert.messageText = "AgiCode"
        alert.informativeText = message
        alert.addButton(withTitle: "OK")
        if let window {
            alert.beginSheetModal(for: window) { _ in completionHandler() }
        } else {
            alert.runModal()
            completionHandler()
        }
    }

    func webView(
        _ webView: WKWebView,
        runJavaScriptConfirmPanelWithMessage message: String,
        initiatedByFrame frame: WKFrameInfo,
        completionHandler: @escaping (Bool) -> Void
    ) {
        let alert = NSAlert()
        alert.messageText = "AgiCode"
        alert.informativeText = message
        alert.addButton(withTitle: "OK")
        alert.addButton(withTitle: "Cancel")
        if let window {
            alert.beginSheetModal(for: window) { resp in completionHandler(resp == .alertFirstButtonReturn) }
        } else {
            completionHandler(alert.runModal() == .alertFirstButtonReturn)
        }
    }

    func webView(
        _ webView: WKWebView,
        runJavaScriptTextInputPanelWithPrompt prompt: String,
        defaultText: String?,
        initiatedByFrame frame: WKFrameInfo,
        completionHandler: @escaping (String?) -> Void
    ) {
        let alert = NSAlert()
        alert.messageText = prompt
        alert.addButton(withTitle: "OK")
        alert.addButton(withTitle: "Cancel")
        let field = NSTextField(frame: NSRect(x: 0, y: 0, width: 280, height: 24))
        field.stringValue = defaultText ?? ""
        alert.accessoryView = field
        if let window {
            alert.beginSheetModal(for: window) { resp in
                completionHandler(resp == .alertFirstButtonReturn ? field.stringValue : nil)
            }
        } else {
            completionHandler(alert.runModal() == .alertFirstButtonReturn ? field.stringValue : nil)
        }
    }

    func webView(
        _ webView: WKWebView,
        runOpenPanelWith parameters: WKOpenPanelParameters,
        initiatedByFrame frame: WKFrameInfo,
        completionHandler: @escaping ([URL]?) -> Void
    ) {
        let panel = NSOpenPanel()
        panel.canChooseFiles = true
        panel.canChooseDirectories = parameters.allowsDirectories
        panel.allowsMultipleSelection = parameters.allowsMultipleSelection
        if let window {
            panel.beginSheetModal(for: window) { resp in
                completionHandler(resp == .OK ? panel.urls : nil)
            }
        } else {
            completionHandler(panel.runModal() == .OK ? panel.urls : nil)
        }
    }
}

private extension NSColor {
    convenience init?(hexString: String) {
        let trimmed = hexString.trimmingCharacters(in: .whitespacesAndNewlines)
        guard trimmed.hasPrefix("#") else { return nil }
        let hex = String(trimmed.dropFirst())
        guard hex.count == 6, let rgb = UInt32(hex, radix: 16) else { return nil }
        let r = CGFloat((rgb >> 16) & 0xFF) / 255.0
        let g = CGFloat((rgb >> 8) & 0xFF) / 255.0
        let b = CGFloat(rgb & 0xFF) / 255.0
        self.init(srgbRed: r, green: g, blue: b, alpha: 1.0)
    }

    var perceivedLuminance: CGFloat {
        guard let c = usingColorSpace(.sRGB) else { return 0 }
        return 0.2126 * c.redComponent + 0.7152 * c.greenComponent + 0.0722 * c.blueComponent
    }
}
