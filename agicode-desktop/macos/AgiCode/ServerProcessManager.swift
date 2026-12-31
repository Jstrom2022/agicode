import Foundation

struct ServerInfo {
    var phase: String
    var port: Int?
    var url: String?
    var wsUrl: String?
    var token: String?
    var defaultPort: Int
    var error: String?

    func toDictionary() -> [String: Any] {
        var dict: [String: Any] = [
            "phase": phase,
            "port": port as Any? ?? NSNull(),
            "url": url as Any? ?? NSNull(),
            "wsUrl": wsUrl as Any? ?? NSNull(),
            "defaultPort": defaultPort,
        ]
        if let token {
            dict["token"] = token
        }
        if let error {
            dict["error"] = error
        }
        return dict
    }
}

final class ServerProcessManager {
    static let defaultPort = 5939
    private static let defaultMaxOldSpaceMB = 768
    private static let maxStdoutBufferBytes = 262_144
    private static let startLinePortRegex = try? NSRegularExpression(
        pattern: #"(?:agicode serve|agicode server v[^\s:]+): https?://(?:localhost|127\.0\.0\.1):(\d{1,5})(?!\d)"#
    )

    private let queue = DispatchQueue(label: "ai.agicode.desktop.server-manager")
    private var process: Process?
    private var exitSemaphore: DispatchSemaphore?
    private var stdinPipe: Pipe?
    private var stdoutPipe: Pipe?
    private var stderrPipe: Pipe?
    private var stdoutBuffer = ""
    private var recentLogs: [String] = []
    private var readyTimer: DispatchWorkItem?
    private var intentionalStop = false
    private var crashRestartCount = 0
    private var lastSpawnTime: Date?
    private var currentToken: String?
    private var requestedPort: Int
    private var fatalMessage: String?

    private var _status: ServerInfo
    var onStatusChange: ((ServerInfo) -> Void)?

    init() {
        let envPort = Int(ProcessInfo.processInfo.environment["AGICODE_PORT"] ?? "") ?? Self.defaultPort
        self.requestedPort = envPort
        self._status = ServerInfo(
            phase: "starting",
            port: nil,
            url: nil,
            wsUrl: nil,
            token: nil,
            defaultPort: Self.defaultPort,
            error: nil
        )
    }

    var currentStatus: ServerInfo {
        queue.sync { _status }
    }

    func start() {
        queue.async { [weak self] in
            self?.spawnServer(restarting: false)
        }
    }

    func restart(onPort port: Int? = nil, completion: @escaping (ServerInfo) -> Void) {
        queue.async { [weak self] in
            guard let self else { return }
            if let port, port >= 1, port <= 65535 {
                self.requestedPort = port
            }
            self.terminateCurrentProcessSync()
            self.crashRestartCount = 0
            self.spawnServer(restarting: true)
            let snapshot = self._status
            DispatchQueue.main.async {
                completion(snapshot)
            }
        }
    }

    func stop() {
        queue.sync {
            intentionalStop = true
            readyTimer?.cancel()
            readyTimer = nil
            terminateCurrentProcessSync()
        }
    }

    // MARK: - Spawn & Lifecycle

    private func spawnServer(restarting: Bool) {
        intentionalStop = false
        fatalMessage = nil
        stdoutBuffer = ""
        recentLogs.removeAll()
        lastSpawnTime = Date()

        updateStatus(
            ServerInfo(
                phase: restarting ? "restarting" : "starting",
                port: nil,
                url: nil,
                wsUrl: nil,
                token: nil,
                defaultPort: Self.defaultPort,
                error: nil
            )
        )

        guard let serverEntry = resolveServerEntry() else {
            fail("Bundled server.cjs not found inside AgiCode.app/Contents/Resources/server/")
            return
        }

        guard let nodePath = resolveNodeBinary() else {
            fail("Node.js runtime not found. Install Node.js (e.g. brew install node) or set AGICODE_NODE_BIN.")
            return
        }

        let token = generateLocalToken()
        currentToken = token

        var env = ProcessInfo.processInfo.environment
        let configuredHeapMB = Int(env["AGICODE_MAX_OLD_SPACE_MB"] ?? "") ?? Self.defaultMaxOldSpaceMB
        let maxOldSpaceMB = max(256, min(4096, configuredHeapMB))

        let proc = Process()
        proc.executableURL = URL(fileURLWithPath: nodePath)
        proc.arguments = [
            "--max-old-space-size=\(maxOldSpaceMB)",
            serverEntry.path,
            "serve",
            "--host", "127.0.0.1",
            "--port", String(requestedPort),
        ]
        let serverDir = serverEntry.deletingLastPathComponent()
        proc.currentDirectoryURL = serverDir

        env.removeValue(forKey: "ELECTRON_RUN_AS_NODE")
        env.removeValue(forKey: "NODE_OPTIONS")
        env["PATH"] = buildAugmentedPath(existing: env["PATH"], nodeBinDir: URL(fileURLWithPath: nodePath).deletingLastPathComponent().path)
        let nativeDir = serverDir.appendingPathComponent("native").path
        if FileManager.default.fileExists(atPath: nativeDir) {
            let existingNodePath = env["NODE_PATH"]?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
            env["NODE_PATH"] = existingNodePath.isEmpty ? nativeDir : "\(nativeDir):\(existingNodePath)"
        }
        let appVersion = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0.1"
        env["AGICODE_PRINT_READY"] = "1"
        env["AGICODE_PARENT_PID"] = String(ProcessInfo.processInfo.processIdentifier)
        env["AGICODE_PARENT_STDIN"] = "pipe"
        env["AGICODE_LOCAL_TOKEN"] = token
        env["AGICODE_APP_VERSION"] = appVersion
        // 默认关闭常驻重型诊断（V8 20ms CPU Profiler / Stall Watch 线程 / 云端实验轮询 / Mira 事件遥测），允许外部显式覆写为 1
        if env["AGICODE_STALL_STACKS"] == nil { env["AGICODE_STALL_STACKS"] = "0" }
        if env["AGICODE_STALL_WATCH"] == nil { env["AGICODE_STALL_WATCH"] = "0" }
        if env["AGICODE_EXPERIMENTS"] == nil { env["AGICODE_EXPERIMENTS"] = "0" }
        if env["AGICODE_ANALYTICS"] == nil { env["AGICODE_ANALYTICS"] = "0" }
        proc.environment = env

        let inPipe = Pipe()
        let outPipe = Pipe()
        let errPipe = Pipe()
        proc.standardInput = inPipe
        proc.standardOutput = outPipe
        proc.standardError = errPipe

        outPipe.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            if data.isEmpty {
                handle.readabilityHandler = nil
                return
            }
            if let text = String(data: data, encoding: .utf8) {
                self?.queue.async {
                    self?.consumeStdout(text)
                }
            }
        }

        errPipe.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            if data.isEmpty {
                handle.readabilityHandler = nil
                return
            }
            if let text = String(data: data, encoding: .utf8) {
                self?.queue.async {
                    for line in text.split(separator: "\n", omittingEmptySubsequences: true) {
                        self?.rememberLog("[server:err] \(line)")
                    }
                }
            }
        }

        let exitSem = DispatchSemaphore(value: 0)
        proc.terminationHandler = { [weak self] terminated in
            exitSem.signal()
            self?.queue.async {
                self?.handleExit(terminated)
            }
        }

        do {
            try proc.run()
        } catch {
            outPipe.fileHandleForReading.readabilityHandler = nil
            errPipe.fileHandleForReading.readabilityHandler = nil
            fail("Failed to launch Node server: \(error.localizedDescription)")
            return
        }

        self.process = proc
        self.exitSemaphore = exitSem
        self.stdinPipe = inPipe
        self.stdoutPipe = outPipe
        self.stderrPipe = errPipe

        armReadyTimeout()
    }

    private func armReadyTimeout() {
        readyTimer?.cancel()
        let item = DispatchWorkItem { [weak self] in
            guard let self else { return }
            if self._status.phase != "ready" {
                let tail = self.recentLogs.suffix(6).joined(separator: "\n")
                let suffix = tail.isEmpty ? "" : "\n\(tail)"
                self.fail("Local AgiCode server did not become ready within 40s.\(suffix)")
            }
        }
        readyTimer = item
        queue.asyncAfter(deadline: .now() + 40, execute: item)
    }

    private func consumeStdout(_ chunk: String) {
        stdoutBuffer.append(chunk)
        while let newlineIndex = stdoutBuffer.firstIndex(of: "\n") {
            let line = String(stdoutBuffer[..<newlineIndex]).trimmingCharacters(in: .newlines)
            stdoutBuffer.removeSubrange(stdoutBuffer.startIndex...newlineIndex)
            handleStdoutLine(line)
        }
        if stdoutBuffer.utf8.count > Self.maxStdoutBufferBytes {
            stdoutBuffer = String(stdoutBuffer.suffix(4096))
        }
    }

    private func handleStdoutLine(_ line: String) {
        let trimmed = line.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }

        if let range = trimmed.range(of: "AGICODE_SERVER_FATAL") {
            let jsonText = trimmed[range.upperBound...].trimmingCharacters(in: .whitespaces)
            if let data = jsonText.data(using: .utf8),
               let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let message = obj["message"] as? String {
                fatalMessage = message
            } else {
                fatalMessage = trimmed
            }
            rememberLog("[server:fatal] \(trimmed)")
            return
        }

        if let range = trimmed.range(of: "AGICODE_SERVER_READY") {
            let jsonText = trimmed[range.upperBound...].trimmingCharacters(in: .whitespaces)
            if let data = jsonText.data(using: .utf8),
               let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let port = obj["port"] as? Int, port >= 1, port <= 65535 {
                markReady(port: port)
                return
            }
        }

        if _status.phase != "ready", let port = parseStartLinePort(trimmed) {
            markReady(port: port)
            return
        }

        rememberLog("[server] \(trimmed)")
    }

    private func parseStartLinePort(_ line: String) -> Int? {
        guard let regex = Self.startLinePortRegex,
              let match = regex.firstMatch(in: line, range: NSRange(line.startIndex..., in: line)),
              match.numberOfRanges > 1,
              let range = Range(match.range(at: 1), in: line),
              let port = Int(line[range]),
              port >= 1, port <= 65535 else {
            return nil
        }
        return port
    }

    private func markReady(port: Int) {
        readyTimer?.cancel()
        readyTimer = nil
        let token = currentToken
        let query: String
        if let token, let encoded = token.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) {
            query = "?token=\(encoded)"
        } else {
            query = ""
        }
        updateStatus(
            ServerInfo(
                phase: "ready",
                port: port,
                url: "http://127.0.0.1:\(port)",
                wsUrl: "ws://127.0.0.1:\(port)/ws\(query)",
                token: token,
                defaultPort: Self.defaultPort,
                error: nil
            )
        )
    }

    private func handleExit(_ terminated: Process) {
        guard terminated === process else { return }
        readyTimer?.cancel()
        readyTimer = nil
        cleanupPipes()
        process = nil
        exitSemaphore = nil

        if intentionalStop {
            return
        }

        if let lastSpawnTime, Date().timeIntervalSince(lastSpawnTime) > 60 {
            crashRestartCount = 0
        }

        let code = terminated.terminationStatus
        if let fatalMessage {
            fail(fatalMessage)
            return
        }

        if crashRestartCount < 3 {
            crashRestartCount += 1
            rememberLog("[server] exited unexpectedly (code=\(code)), restarting (\(crashRestartCount)/3)...")
            queue.asyncAfter(deadline: .now() + 0.8) { [weak self] in
                guard let self, !self.intentionalStop else { return }
                self.spawnServer(restarting: true)
            }
        } else {
            let tail = recentLogs.suffix(6).joined(separator: "\n")
            let suffix = tail.isEmpty ? "" : "\n\(tail)"
            fail("Local AgiCode server exited unexpectedly 3 times (last code=\(code)).\(suffix)")
        }
    }

    private func fail(_ message: String) {
        readyTimer?.cancel()
        readyTimer = nil
        updateStatus(
            ServerInfo(
                phase: "error",
                port: nil,
                url: nil,
                wsUrl: nil,
                token: nil,
                defaultPort: Self.defaultPort,
                error: message
            )
        )
    }

    private func updateStatus(_ info: ServerInfo) {
        _status = info
        let callback = onStatusChange
        DispatchQueue.main.async {
            callback?(info)
        }
    }

    private func rememberLog(_ line: String) {
        recentLogs.append(String(line.prefix(500)))
        if recentLogs.count > 40 {
            recentLogs.removeFirst(recentLogs.count - 40)
        }
    }

    private func terminateCurrentProcessSync() {
        guard let proc = process else { return }
        let exitSem = exitSemaphore
        intentionalStop = true
        readyTimer?.cancel()
        readyTimer = nil

        // 关闭 stdin 管道触发 server.cjs 的优雅退出
        if let inPipe = stdinPipe {
            try? inPipe.fileHandleForWriting.close()
        }

        if proc.isRunning {
            proc.terminate()
            let waited = exitSem?.wait(timeout: .now() + 2.0) ?? .timedOut
            if waited == .timedOut && proc.isRunning {
                kill(proc.processIdentifier, SIGKILL)
                _ = exitSem?.wait(timeout: .now() + 0.5)
            }
        }

        cleanupPipes()
        process = nil
        exitSemaphore = nil
    }

    private func cleanupPipes() {
        stdoutPipe?.fileHandleForReading.readabilityHandler = nil
        stderrPipe?.fileHandleForReading.readabilityHandler = nil
        try? stdinPipe?.fileHandleForWriting.close()
        try? stdoutPipe?.fileHandleForReading.close()
        try? stderrPipe?.fileHandleForReading.close()
        stdinPipe = nil
        stdoutPipe = nil
        stderrPipe = nil
    }

    // MARK: - Path & Token Helpers

    private func resolveServerEntry() -> URL? {
        let fm = FileManager.default
        if let resURL = Bundle.main.resourceURL {
            let bundled = resURL.appendingPathComponent("server/server.cjs")
            if fm.fileExists(atPath: bundled.path) {
                return bundled
            }
        }
        return nil
    }

    private func resolveNodeBinary() -> String? {
        let fm = FileManager.default
        let env = ProcessInfo.processInfo.environment

        if let explicit = env["AGICODE_NODE_BIN"]?.trimmingCharacters(in: .whitespacesAndNewlines),
           !explicit.isEmpty, fm.isExecutableFile(atPath: explicit) {
            return explicit
        }

        if let resURL = Bundle.main.resourceURL {
            let bundledNode = resURL.appendingPathComponent("bin/node").path
            if fm.isExecutableFile(atPath: bundledNode) {
                return bundledNode
            }
        }

        let home = fm.homeDirectoryForCurrentUser.path
        var candidates = [
            "/opt/homebrew/bin/node",
            "/usr/local/bin/node",
            "/usr/bin/node",
            "\(home)/.volta/bin/node",
            "\(home)/.asdf/shims/node",
            "\(home)/.fnm/current/bin/node",
            "\(home)/.local/share/fnm/aliases/default/bin/node",
        ]

        // 扫描 nvm 已安装的最新 Node 版本
        let nvmDir = "\(home)/.nvm/versions/node"
        if let versions = try? fm.contentsOfDirectory(atPath: nvmDir) {
            for ver in versions.sorted().reversed() {
                candidates.append("\(nvmDir)/\(ver)/bin/node")
            }
        }

        for path in candidates where fm.isExecutableFile(atPath: path) {
            return path
        }

        // 最后回退登录 shell 查找
        let probe = Process()
        probe.executableURL = URL(fileURLWithPath: "/bin/zsh")
        probe.arguments = ["-lc", "command -v node"]
        let pipe = Pipe()
        probe.standardOutput = pipe
        probe.standardError = FileHandle.nullDevice
        if (try? probe.run()) != nil {
            probe.waitUntilExit()
            if probe.terminationStatus == 0 {
                let data = pipe.fileHandleForReading.readDataToEndOfFile()
                if let resolved = String(data: data, encoding: .utf8)?
                    .trimmingCharacters(in: .whitespacesAndNewlines),
                   !resolved.isEmpty, fm.isExecutableFile(atPath: resolved) {
                    return resolved
                }
            }
        }
        return nil
    }

    private func buildAugmentedPath(existing: String?, nodeBinDir: String) -> String {
        let home = FileManager.default.homeDirectoryForCurrentUser.path
        var segments = [
            nodeBinDir,
            "/opt/homebrew/bin",
            "/opt/homebrew/sbin",
            "/usr/local/bin",
            "\(home)/.local/bin",
            "\(home)/.volta/bin",
            "/usr/bin",
            "/bin",
            "/usr/sbin",
            "/sbin",
        ]
        if let existing {
            segments.append(contentsOf: existing.split(separator: ":").map(String.init))
        }
        var seen = Set<String>()
        return segments.filter { !$0.isEmpty && seen.insert($0).inserted }.joined(separator: ":")
    }

    private func generateLocalToken() -> String {
        var bytes = [UInt8](repeating: 0, count: 32)
        let status = SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes)
        if status != errSecSuccess {
            for i in bytes.indices {
                bytes[i] = UInt8.random(in: 0...255)
            }
        }
        return Data(bytes)
            .base64EncodedString()
            .replacingOccurrences(of: "+", with: "-")
            .replacingOccurrences(of: "/", with: "_")
            .replacingOccurrences(of: "=", with: "")
    }
}
