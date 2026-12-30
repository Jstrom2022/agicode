import Foundation
import Network

final class LocalStaticServer {
    private let rootURL: URL
    private let rootPrefix: String
    private let listenerQueue = DispatchQueue(label: "ai.agicode.desktop.static-server.listener", qos: .userInitiated)
    private let workerQueue = DispatchQueue(
        label: "ai.agicode.desktop.static-server.worker",
        qos: .userInitiated,
        attributes: .concurrent
    )
    private var listener: NWListener?
    private(set) var port: UInt16 = 0

    private static let headerDelimiter = Data("\r\n\r\n".utf8)
    private static let maxHeaderBytes = 65536
    private static let keepAliveTimeoutSeconds = 15

    var baseURL: URL? {
        guard port > 0 else { return nil }
        return URL(string: "http://127.0.0.1:\(port)/")
    }

    init(rootURL: URL) {
        self.rootURL = rootURL.standardizedFileURL
        let path = self.rootURL.path
        self.rootPrefix = path.hasSuffix("/") ? path : path + "/"
    }

    func start(preferredPort: UInt16 = 5940, completion: @escaping (Result<URL, Error>) -> Void) {
        var candidatePorts: [UInt16] = []
        if let envPort = UInt16(ProcessInfo.processInfo.environment["AGICODE_RENDERER_PORT"] ?? ""), envPort > 0 {
            candidatePorts.append(envPort)
        }
        for offset in 0..<20 {
            let p = preferredPort &+ UInt16(offset)
            if p > 0 && !candidatePorts.contains(p) {
                candidatePorts.append(p)
            }
        }
        candidatePorts.append(0) // 最后回退系统分配临时端口
        tryStart(candidates: candidatePorts, index: 0, completion: completion)
    }

    func stop() {
        listenerQueue.async { [weak self] in
            self?.listener?.cancel()
            self?.listener = nil
            self?.port = 0
        }
    }

    private func tryStart(candidates: [UInt16], index: Int, completion: @escaping (Result<URL, Error>) -> Void) {
        guard index < candidates.count else {
            let err = NSError(
                domain: "LocalStaticServer",
                code: -1,
                userInfo: [NSLocalizedDescriptionKey: "Unable to bind any loopback port for AgiCode renderer."]
            )
            DispatchQueue.main.async { completion(.failure(err)) }
            return
        }

        let targetPort = candidates[index]
        let params = NWParameters.tcp
        params.allowLocalEndpointReuse = true
        params.requiredLocalEndpoint = NWEndpoint.hostPort(
            host: NWEndpoint.Host("127.0.0.1"),
            port: targetPort == 0 ? .any : NWEndpoint.Port(rawValue: targetPort)!
        )

        let newListener: NWListener
        do {
            newListener = try NWListener(using: params)
        } catch {
            tryStart(candidates: candidates, index: index + 1, completion: completion)
            return
        }

        var settled = false
        self.listener = newListener
        newListener.stateUpdateHandler = { [weak self] state in
            guard let self else { return }
            switch state {
            case .ready:
                guard !settled else { return }
                settled = true
                let actualPort = newListener.port?.rawValue ?? targetPort
                self.port = actualPort
                let url = URL(string: "http://127.0.0.1:\(actualPort)/")!
                DispatchQueue.main.async { completion(.success(url)) }
            case .failed:
                guard !settled else { return }
                settled = true
                newListener.cancel()
                if self.listener === newListener {
                    self.listener = nil
                }
                self.tryStart(candidates: candidates, index: index + 1, completion: completion)
            default:
                break
            }
        }

        newListener.newConnectionHandler = { [weak self] connection in
            self?.handleConnection(connection)
        }

        newListener.start(queue: listenerQueue)
    }

    private func handleConnection(_ connection: NWConnection) {
        connection.start(queue: workerQueue)
        readRequest(connection: connection, buffer: Data())
    }

    private func readRequest(connection: NWConnection, buffer: Data) {
        if let headerEnd = buffer.range(of: Self.headerDelimiter) {
            let headerData = buffer[..<headerEnd.lowerBound]
            let remainder = Data(buffer[headerEnd.upperBound...])
            serveHTTPRequest(headerData: Data(headerData), remainder: remainder, connection: connection)
            return
        }

        let idleCancel = DispatchWorkItem { [weak connection] in
            connection?.cancel()
        }
        workerQueue.asyncAfter(deadline: .now() + .seconds(Self.keepAliveTimeoutSeconds), execute: idleCancel)

        connection.receive(minimumIncompleteLength: 1, maximumLength: 16384) { [weak self] data, _, isComplete, error in
            idleCancel.cancel()
            guard let self else {
                connection.cancel()
                return
            }
            if error != nil {
                connection.cancel()
                return
            }
            var accumulated = buffer
            if let data, !data.isEmpty {
                accumulated.append(data)
            }
            if accumulated.count > Self.maxHeaderBytes {
                self.sendError(connection: connection, status: "413 Payload Too Large")
                return
            }
            if let headerEnd = accumulated.range(of: Self.headerDelimiter) {
                let headerData = Data(accumulated[..<headerEnd.lowerBound])
                let remainder = Data(accumulated[headerEnd.upperBound...])
                self.serveHTTPRequest(headerData: headerData, remainder: remainder, connection: connection)
                return
            }
            if isComplete {
                connection.cancel()
                return
            }
            self.readRequest(connection: connection, buffer: accumulated)
        }
    }

    private func serveHTTPRequest(headerData: Data, remainder: Data, connection: NWConnection) {
        guard let headerString = String(data: headerData, encoding: .utf8) else {
            sendError(connection: connection, status: "400 Bad Request")
            return
        }

        let lines = headerString.components(separatedBy: "\r\n")
        guard let firstLine = lines.first else {
            sendError(connection: connection, status: "400 Bad Request")
            return
        }

        let parts = firstLine.split(separator: " ")
        guard parts.count >= 2 else {
            sendError(connection: connection, status: "400 Bad Request")
            return
        }

        let method = String(parts[0]).uppercased()
        let httpVersion = parts.count >= 3 ? String(parts[2]).uppercased() : "HTTP/1.1"
        guard method == "GET" || method == "HEAD" else {
            sendError(connection: connection, status: "405 Method Not Allowed")
            return
        }

        var ifNoneMatch: String?
        var connectionHeader: String?
        for line in lines.dropFirst() {
            guard let colon = line.firstIndex(of: ":") else { continue }
            let key = line[..<colon].trimmingCharacters(in: .whitespaces).lowercased()
            let val = line[line.index(after: colon)...].trimmingCharacters(in: .whitespaces)
            if key == "if-none-match" {
                ifNoneMatch = val
            } else if key == "connection" {
                connectionHeader = val.lowercased()
            }
        }

        let keepAlive: Bool
        if let connectionHeader {
            keepAlive = !connectionHeader.contains("close") && (httpVersion == "HTTP/1.1" || connectionHeader.contains("keep-alive"))
        } else {
            keepAlive = (httpVersion == "HTTP/1.1")
        }

        let rawTarget = String(parts[1])
        let pathOnly = rawTarget.split(separator: "?", maxSplits: 1).first.map(String.init) ?? "/"
        guard let decodedPath = pathOnly.removingPercentEncoding else {
            sendError(connection: connection, status: "400 Bad Request")
            return
        }

        let relative = decodedPath == "/" || decodedPath.isEmpty
            ? "index.html"
            : String(decodedPath.drop(while: { $0 == "/" }))

        let candidateURL = rootURL.appendingPathComponent(relative).standardizedFileURL
        guard candidateURL.path == rootURL.path || candidateURL.path.hasPrefix(rootPrefix) else {
            sendError(connection: connection, status: "403 Forbidden")
            return
        }

        var isDir: ObjCBool = false
        let fileURL: URL
        if FileManager.default.fileExists(atPath: candidateURL.path, isDirectory: &isDir) {
            if isDir.boolValue {
                fileURL = candidateURL.appendingPathComponent("index.html")
            } else {
                fileURL = candidateURL
            }
        } else {
            sendError(connection: connection, status: "404 Not Found")
            return
        }

        guard let values = try? fileURL.resourceValues(forKeys: [.fileSizeKey, .contentModificationDateKey]),
              let fileSize = values.fileSize else {
            sendError(connection: connection, status: "404 Not Found")
            return
        }

        let mtimeMs = Int64(((values.contentModificationDate?.timeIntervalSince1970) ?? 0) * 1000)
        let etag = "W/\"\(fileSize)-\(mtimeMs)\""
        let ext = fileURL.pathExtension.lowercased()
        let isImmutableAsset = relative.hasPrefix("assets/") && ext != "html" && ext != "htm"
        let cacheControl = isImmutableAsset ? "public, max-age=31536000, immutable" : "no-cache"
        let connHeader = keepAlive ? "keep-alive" : "close"

        let finish: (NWError?) -> Void = { [weak self] err in
            guard let self, err == nil, keepAlive else {
                connection.cancel()
                return
            }
            self.readRequest(connection: connection, buffer: remainder)
        }

        if let ifNoneMatch, Self.etagMatches(headerValue: ifNoneMatch, current: etag) {
            var header = "HTTP/1.1 304 Not Modified\r\n"
            header += "ETag: \(etag)\r\n"
            header += "Cache-Control: \(cacheControl)\r\n"
            header += "Connection: \(connHeader)\r\n"
            if keepAlive {
                header += "Keep-Alive: timeout=\(Self.keepAliveTimeoutSeconds)\r\n"
            }
            header += "\r\n"
            connection.send(content: Data(header.utf8), completion: .contentProcessed(finish))
            return
        }

        let mime = Self.mimeType(for: ext)
        var header = "HTTP/1.1 200 OK\r\n"
        header += "Content-Type: \(mime)\r\n"
        header += "Content-Length: \(fileSize)\r\n"
        header += "ETag: \(etag)\r\n"
        header += "Cache-Control: \(cacheControl)\r\n"
        header += "Connection: \(connHeader)\r\n"
        if keepAlive {
            header += "Keep-Alive: timeout=\(Self.keepAliveTimeoutSeconds)\r\n"
        }
        header += "\r\n"

        let headerBytes = Data(header.utf8)
        if method == "HEAD" || fileSize == 0 {
            connection.send(content: headerBytes, completion: .contentProcessed(finish))
            return
        }

        guard let body = try? Data(contentsOf: fileURL, options: .mappedIfSafe) else {
            sendError(connection: connection, status: "404 Not Found")
            return
        }

        // 分两帧批发送 Header 和内存映射 Body，避免将大文件（如 8.5MB JS）复制拼接成一份新 Data。
        connection.batch {
            connection.send(content: headerBytes, completion: .idempotent)
            connection.send(content: body, completion: .contentProcessed(finish))
        }
    }

    private static func etagMatches(headerValue: String, current: String) -> Bool {
        let trimmed = headerValue.trimmingCharacters(in: .whitespaces)
        if trimmed == "*" { return true }
        let normalizedCurrent = current.hasPrefix("W/") ? String(current.dropFirst(2)) : current
        for token in trimmed.split(separator: ",") {
            let candidate = token.trimmingCharacters(in: .whitespaces)
            if candidate == current { return true }
            let normalizedCandidate = candidate.hasPrefix("W/") ? String(candidate.dropFirst(2)) : candidate
            if normalizedCandidate == normalizedCurrent { return true }
        }
        return false
    }

    private func sendError(connection: NWConnection, status: String) {
        let body = Data("\(status)\n".utf8)
        let header = "HTTP/1.1 \(status)\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: \(body.count)\r\nConnection: close\r\n\r\n"
        var response = Data(header.utf8)
        response.append(body)
        connection.send(content: response, completion: .contentProcessed { _ in
            connection.cancel()
        })
    }

    private static func mimeType(for ext: String) -> String {
        switch ext {
        case "html", "htm": return "text/html; charset=utf-8"
        case "js", "mjs", "cjs": return "application/javascript; charset=utf-8"
        case "css": return "text/css; charset=utf-8"
        case "json", "map": return "application/json; charset=utf-8"
        case "svg": return "image/svg+xml"
        case "png": return "image/png"
        case "jpg", "jpeg": return "image/jpeg"
        case "webp": return "image/webp"
        case "gif": return "image/gif"
        case "ico": return "image/x-icon"
        case "woff": return "font/woff"
        case "woff2": return "font/woff2"
        case "ttf": return "font/ttf"
        case "otf": return "font/otf"
        case "wasm": return "application/wasm"
        case "xml": return "application/xml; charset=utf-8"
        case "txt": return "text/plain; charset=utf-8"
        case "mp3": return "audio/mpeg"
        case "wav": return "audio/wav"
        case "mp4": return "video/mp4"
        case "webm": return "video/webm"
        default: return "application/octet-stream"
        }
    }
}
