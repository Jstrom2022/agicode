import AppKit
import Foundation
import UserNotifications
import WebKit

private let blockedMiraExternalHosts: Set<String> = [
    "mira.pro",
    "www.mira.pro",
    "mirasim.ai",
    "www.mirasim.ai",
    "support.mirasim.ai",
]

func isBlockedMiraExternalURL(_ url: URL) -> Bool {
    guard let scheme = url.scheme?.lowercased(),
          scheme == "http" || scheme == "https",
          let host = url.host?.lowercased() else {
        return false
    }
    return blockedMiraExternalHosts.contains(host)
}

final class NativeBridge: NSObject, WKScriptMessageHandlerWithReply {
    private weak var windowController: MainWindowController?
    private let serverManager: ServerProcessManager
    private var lastPickedDirectory: URL?
    private var notificationSoundEnabled: Bool {
        get { UserDefaults.standard.object(forKey: "AgiCodeNotificationSound") as? Bool ?? true }
        set { UserDefaults.standard.set(newValue, forKey: "AgiCodeNotificationSound") }
    }
    private var activeDownloads: [String: URLSessionDownloadTask] = [:]
    private let maxClipboardFileBytes: UInt64 = 100 * 1024 * 1024
    private let maxClipboardTotalBytes: UInt64 = 150 * 1024 * 1024

    init(windowController: MainWindowController, serverManager: ServerProcessManager) {
        self.windowController = windowController
        self.serverManager = serverManager
        super.init()
    }

    func userContentController(
        _ userContentController: WKUserContentController,
        didReceive message: WKScriptMessage,
        replyHandler: @escaping (Any?, String?) -> Void
    ) {
        guard let body = message.body as? [String: Any],
              let method = body["method"] as? String else {
            replyHandler(nil, "Invalid bridge message")
            return
        }
        let args = body["args"] as? [Any] ?? []
        handle(method: method, args: args, reply: replyHandler)
    }

    private func handle(method: String, args: [Any], reply: @escaping (Any?, String?) -> Void) {
        switch method {
        case "getServerInfo":
            reply(serverManager.currentStatus.toDictionary(), nil)

        case "restartServer":
            serverManager.restart(onPort: nil) { info in
                reply(info.toDictionary(), nil)
            }

        case "restartServerOnPort":
            let port = (args.first as? NSNumber)?.intValue
            serverManager.restart(onPort: port) { info in
                reply(info.toDictionary(), nil)
            }

        case "isFullScreen":
            let fs = windowController?.isFullScreen ?? false
            reply(fs, nil)

        case "toggleFullScreen":
            windowController?.toggleFullScreen()
            reply(nil, nil)

        case "getPageZoomFactor":
            let zoom = Double(windowController?.pageZoom ?? 1.0)
            reply(zoom, nil)

        case "setPageZoomFactor":
            if let num = args.first as? NSNumber {
                windowController?.pageZoom = CGFloat(max(0.5, min(3.0, num.doubleValue)))
            }
            reply(nil, nil)

        case "placeTrafficLights":
            let yCenter = (args.first as? NSNumber)?.doubleValue ?? 22.0
            let result = windowController?.placeTrafficLights(yCenter: yCenter) ?? ["zoom": 1.0, "end": 78.0]
            reply(result, nil)

        case "setOwnTrafficLights":
            let own = (args.first as? Bool) ?? false
            windowController?.setOwnTrafficLights(own)
            reply(nil, nil)

        case "minimizeWindow":
            windowController?.window?.miniaturize(nil)
            reply(nil, nil)

        case "zoomWindow":
            windowController?.window?.zoom(nil)
            reply(nil, nil)

        case "closeWindow":
            windowController?.window?.performClose(nil)
            reply(nil, nil)

        case "startWindowDrag":
            if let window = windowController?.window, let event = NSApp.currentEvent {
                window.performDrag(with: event)
            }
            reply(nil, nil)

        case "setTitleBarOverlay":
            if let opts = args.first as? [String: Any] {
                windowController?.applyTitleBarOverlay(opts)
            }
            reply(nil, nil)

        case "openExternal":
            if let raw = args.first as? String, let url = URL(string: raw),
               let scheme = url.scheme?.lowercased(),
               ["http", "https", "mailto", "agicode"].contains(scheme),
               !isBlockedMiraExternalURL(url) {
                NSWorkspace.shared.open(url)
            }
            reply(nil, nil)

        case "pickFolder":
            let defaultPath = args.first as? String
            pickDirectories(defaultPath: defaultPath, allowMultiple: false) { paths in
                reply(paths?.first ?? NSNull(), nil)
            }

        case "pickFolders":
            let defaultPath = args.first as? String
            pickDirectories(defaultPath: defaultPath, allowMultiple: true) { paths in
                reply(paths ?? NSNull(), nil)
            }

        case "relaunch":
            windowController?.reloadApp()
            reply(nil, nil)

        case "readClipboardFilePaths":
            reply(readClipboardPaths(), nil)

        case "readClipboardFiles":
            let paths = readClipboardPaths()
            DispatchQueue.global(qos: .userInitiated).async { [maxClipboardFileBytes, maxClipboardTotalBytes] in
                var files: [[String: Any]] = []
                var tooLarge: [String] = []
                var totalBytes: UInt64 = 0
                let fm = FileManager.default
                for path in paths {
                    autoreleasepool {
                        let url = URL(fileURLWithPath: path)
                        guard let attrs = try? fm.attributesOfItem(atPath: path),
                              let type = attrs[.type] as? FileAttributeType,
                              type == .typeRegular,
                              let size = attrs[.size] as? UInt64 else {
                            return
                        }
                        if size > maxClipboardFileBytes || totalBytes &+ size > maxClipboardTotalBytes {
                            tooLarge.append(url.lastPathComponent)
                        } else if let data = try? Data(contentsOf: url, options: .mappedIfSafe) {
                            totalBytes &+= size
                            files.append([
                                "name": url.lastPathComponent,
                                "base64": data.base64EncodedString(),
                            ])
                        }
                    }
                }
                DispatchQueue.main.async {
                    reply(["files": files, "tooLarge": tooLarge], nil)
                }
            }

        case "writeClipboardFiles":
            let paths = (args.first as? [String]) ?? []
            let urls = paths
                .map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
                .filter { $0.hasPrefix("/") }
                .map { URL(fileURLWithPath: $0) as NSURL }
            let pb = NSPasteboard.general
            pb.clearContents()
            let ok = !urls.isEmpty && pb.writeObjects(urls)
            reply(ok, nil)

        case "editCommand":
            let cmd = (args.first as? String) ?? ""
            reply(performEditCommand(cmd), nil)

        case "notifyTask":
            if let payload = args.first as? [String: Any] {
                postLocalNotification(payload)
            }
            reply(nil, nil)

        case "getNotificationSound":
            reply(notificationSoundEnabled, nil)

        case "setNotificationSound":
            let enabled = (args.first as? Bool) ?? true
            notificationSoundEnabled = enabled
            windowController?.dispatchEvent("notificationSound", payload: enabled)
            reply(nil, nil)

        case "setDockBadge":
            if let count = (args.first as? NSNumber)?.intValue, count > 0 {
                NSApp.dockTile.badgeLabel = String(count)
            } else if let str = args.first as? String, !str.isEmpty, str != "0" {
                NSApp.dockTile.badgeLabel = str
            } else {
                NSApp.dockTile.badgeLabel = nil
            }
            reply(nil, nil)

        case "filesDownloadUrl":
            let urlStr = (args.first as? String) ?? ""
            let fileName = args.count > 1 ? ((args[1] as? String) ?? "") : ""
            reply(startDownload(urlString: urlStr, suggestedName: fileName), nil)

        case "filesDownloadCancel":
            let id = (args.first as? String) ?? ""
            if let task = activeDownloads.removeValue(forKey: id) {
                task.cancel()
                reply(true, nil)
            } else {
                reply(false, nil)
            }

        case "filesReveal":
            let path = (args.first as? String) ?? ""
            if !path.isEmpty && FileManager.default.fileExists(atPath: path) {
                NSWorkspace.shared.activateFileViewerSelecting([URL(fileURLWithPath: path)])
                reply(true, nil)
            } else {
                reply(false, nil)
            }

        case "rendererMounted":
            windowController?.noteRendererMounted()
            reply(nil, nil)

        case "rendererPainted":
            windowController?.noteRendererPainted()
            reply(nil, nil)

        case "rendererError":
            let kind = (args.first as? String) ?? "unknown"
            let detail = args.count > 1 ? String(describing: args[1]) : ""
            NSLog("[AgiCodeRendererError] %@ %@", kind, detail)
            reply(nil, nil)

        case "replyQuitConfirm":
            let allow = (args.first as? Bool) ?? true
            windowController?.resolveQuitConfirm(allow: allow)
            reply(nil, nil)

        default:
            reply(nil, nil)
        }
    }

    // MARK: - Native Helpers

    private func pickDirectories(defaultPath: String?, allowMultiple: Bool, completion: @escaping ([String]?) -> Void) {
        let panel = NSOpenPanel()
        panel.canChooseFiles = false
        panel.canChooseDirectories = true
        panel.canCreateDirectories = true
        panel.allowsMultipleSelection = allowMultiple
        panel.treatsFilePackagesAsDirectories = true

        if let defaultPath, !defaultPath.isEmpty, FileManager.default.fileExists(atPath: defaultPath) {
            panel.directoryURL = URL(fileURLWithPath: defaultPath)
        } else if let lastPickedDirectory {
            panel.directoryURL = lastPickedDirectory
        }

        let handler: (NSApplication.ModalResponse) -> Void = { [weak self] response in
            guard response == .OK, !panel.urls.isEmpty else {
                completion(nil)
                return
            }
            self?.lastPickedDirectory = panel.urls.first
            completion(panel.urls.map(\.path))
        }

        if let window = windowController?.window {
            panel.beginSheetModal(for: window, completionHandler: handler)
        } else {
            handler(panel.runModal())
        }
    }

    private func readClipboardPaths() -> [String] {
        let pb = NSPasteboard.general
        let classes: [AnyClass] = [NSURL.self]
        let options: [NSPasteboard.ReadingOptionKey: Any] = [.urlReadingFileURLsOnly: true]
        guard let urls = pb.readObjects(forClasses: classes, options: options) as? [URL] else {
            return []
        }
        return urls.filter(\.isFileURL).map(\.path)
    }

    private func performEditCommand(_ command: String) -> Bool {
        let selector: Selector?
        switch command {
        case "undo": selector = Selector(("undo:"))
        case "redo": selector = Selector(("redo:"))
        case "cut": selector = #selector(NSText.cut(_:))
        case "copy": selector = #selector(NSText.copy(_:))
        case "paste": selector = #selector(NSText.paste(_:))
        case "selectAll": selector = #selector(NSText.selectAll(_:))
        default: selector = nil
        }
        guard let selector else { return false }
        return NSApp.sendAction(selector, to: nil, from: nil)
    }

    private func postLocalNotification(_ payload: [String: Any]) {
        guard let title = payload["title"] as? String, !title.isEmpty else { return }
        if NSApp.isActive, windowController?.window?.isKeyWindow == true {
            return
        }
        guard Bundle.main.bundleIdentifier != nil else { return }

        let center = UNUserNotificationCenter.current()
        center.requestAuthorization(options: [.alert, .sound, .badge]) { [weak self] granted, _ in
            guard granted, let self else { return }
            let content = UNMutableNotificationContent()
            content.title = title
            if let body = payload["body"] as? String {
                content.body = body
            }
            if self.notificationSoundEnabled {
                content.sound = .default
            }
            if let sessionKey = payload["sessionKey"] as? String {
                content.userInfo["sessionKey"] = sessionKey
            }
            let req = UNNotificationRequest(identifier: UUID().uuidString, content: content, trigger: nil)
            center.add(req)
        }
    }

    private func startDownload(urlString: String, suggestedName: String) -> Bool {
        guard let url = URL(string: urlString),
              let scheme = url.scheme?.lowercased(),
              scheme == "http" || scheme == "https" else {
            return false
        }

        let downloadId = UUID().uuidString
        let rawName = suggestedName.trimmingCharacters(in: .whitespacesAndNewlines)
        let fallbackName = url.lastPathComponent.isEmpty ? "download" : url.lastPathComponent
        let safeName = sanitizeFilename(rawName.isEmpty ? fallbackName : rawName)

        windowController?.dispatchEvent("filesDownloadProgress", payload: [
            "id": downloadId,
            "name": safeName,
            "state": "starting",
            "received": 0,
            "total": 0,
        ])

        let task = URLSession.shared.downloadTask(with: url) { [weak self] tempURL, _, error in
            DispatchQueue.main.async {
                guard let self else { return }
                self.activeDownloads.removeValue(forKey: downloadId)
                guard error == nil, let tempURL else {
                    self.windowController?.dispatchEvent("filesDownloadDone", payload: [
                        "id": downloadId,
                        "name": safeName,
                        "state": "interrupted",
                        "path": "",
                    ])
                    return
                }
                let downloadsDir = FileManager.default.urls(for: .downloadsDirectory, in: .userDomainMask).first
                    ?? FileManager.default.temporaryDirectory
                let destURL = self.uniqueDestinationURL(in: downloadsDir, fileName: safeName)
                do {
                    try FileManager.default.moveItem(at: tempURL, to: destURL)
                    self.windowController?.dispatchEvent("filesDownloadDone", payload: [
                        "id": downloadId,
                        "name": destURL.lastPathComponent,
                        "state": "completed",
                        "path": destURL.path,
                    ])
                } catch {
                    self.windowController?.dispatchEvent("filesDownloadDone", payload: [
                        "id": downloadId,
                        "name": safeName,
                        "state": "interrupted",
                        "path": "",
                    ])
                }
            }
        }
        activeDownloads[downloadId] = task
        task.resume()
        return true
    }

    private func sanitizeFilename(_ name: String) -> String {
        let base = URL(fileURLWithPath: name).lastPathComponent
        let cleaned = base.replacingOccurrences(of: "/", with: "_").replacingOccurrences(of: ":", with: "_")
        return cleaned.isEmpty ? "download" : cleaned
    }

    private func uniqueDestinationURL(in directory: URL, fileName: String) -> URL {
        let fm = FileManager.default
        var candidate = directory.appendingPathComponent(fileName)
        if !fm.fileExists(atPath: candidate.path) {
            return candidate
        }
        let stem = candidate.deletingPathExtension().lastPathComponent
        let ext = candidate.pathExtension
        for idx in 1...999 {
            let nextName = ext.isEmpty ? "\(stem) (\(idx))" : "\(stem) (\(idx)).\(ext)"
            candidate = directory.appendingPathComponent(nextName)
            if !fm.fileExists(atPath: candidate.path) {
                return candidate
            }
        }
        return directory.appendingPathComponent("\(UUID().uuidString)-\(fileName)")
    }
}
