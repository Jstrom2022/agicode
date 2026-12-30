import Capacitor
import Foundation
import ImageIO
import Photos
import UIKit

@objc(SaveToPhotosPlugin)
public class SaveToPhotosPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "SaveToPhotosPlugin"
    public let jsName = "SaveToPhotos"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "save", returnType: CAPPluginReturnPromise)
    ]

    @objc public func save(_ call: CAPPluginCall) {
        guard let rawPath = call.getString("path")?.trimmingCharacters(in: .whitespacesAndNewlines),
              !rawPath.isEmpty,
              let fileURL = Self.resolveFileURL(rawPath),
              FileManager.default.fileExists(atPath: fileURL.path) else {
            call.reject("SaveToPhotos: invalid or missing file path", "input")
            return
        }

        let kind = (call.getString("kind") ?? "image").lowercased()
        if kind != "image" && kind != "video" {
            call.reject("SaveToPhotos: unsupported media kind \(kind)", "input")
            return
        }

        if kind == "image" && !Self.isReadableImage(at: fileURL) {
            call.reject("SaveToPhotos: image data is unreadable or corrupt", "corrupt")
            return
        }

        PHPhotoLibrary.requestAuthorization(for: .addOnly) { status in
            guard status == .authorized || status == .limited else {
                call.reject("SaveToPhotos: photo library permission denied", "denied")
                return
            }

            PHPhotoLibrary.shared().performChanges({
                if kind == "video" {
                    PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: fileURL)
                } else {
                    PHAssetChangeRequest.creationRequestForAssetFromImage(atFileURL: fileURL)
                }
            }) { success, error in
                if success {
                    call.resolve(["saved": true])
                } else {
                    call.reject(error?.localizedDescription ?? "SaveToPhotos: failed to save asset", "failed")
                }
            }
        }
    }

    private static func resolveFileURL(_ raw: String) -> URL? {
        if raw.hasPrefix("file://"), let url = URL(string: raw), url.isFileURL {
            return url
        }
        if raw.hasPrefix("/") {
            return URL(fileURLWithPath: raw)
        }
        return URL(string: raw).flatMap { $0.isFileURL ? $0 : nil }
    }

    private static func isReadableImage(at url: URL) -> Bool {
        if let source = CGImageSourceCreateWithURL(url as CFURL, nil),
           CGImageSourceGetCount(source) > 0 {
            return true
        }
        return UIImage(contentsOfFile: url.path) != nil
    }
}
