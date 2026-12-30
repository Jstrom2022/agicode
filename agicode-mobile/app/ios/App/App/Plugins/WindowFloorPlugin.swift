import Capacitor
import UIKit

@objc(WindowFloorPlugin)
public class WindowFloorPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "WindowFloorPlugin"
    public let jsName = "WindowFloor"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setColor", returnType: CAPPluginReturnPromise)
    ]

    private var lastAppliedColorHex: String?
    private var lastAppliedTheme: String?
    private var lastAppliedHadWindow = false

    @objc public func setColor(_ call: CAPPluginCall) {
        guard let rawColor = call.getString("color"),
              let color = Self.parseHexColor(rawColor) else {
            call.reject("WindowFloor.setColor: expected #rrggbb", "bad_request")
            return
        }
        let normalizedHex = rawColor.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        let theme = call.getString("theme")

        DispatchQueue.main.async { [weak self] in
            guard let self else {
                call.resolve()
                return
            }
            let window = self.bridge?.viewController?.view.window
            let hasWindow = window != nil
            if self.lastAppliedColorHex == normalizedHex,
               self.lastAppliedTheme == theme,
               self.lastAppliedHadWindow == hasWindow {
                call.resolve()
                return
            }
            self.lastAppliedColorHex = normalizedHex
            self.lastAppliedTheme = theme
            self.lastAppliedHadWindow = hasWindow

            if let webView = self.bridge?.webView {
                webView.backgroundColor = color
                webView.scrollView.backgroundColor = color
                webView.superview?.backgroundColor = color
            }
            if let vc = self.bridge?.viewController {
                vc.view.backgroundColor = color
                if let window {
                    window.backgroundColor = color
                    if let theme {
                        switch theme {
                        case "dark":
                            window.overrideUserInterfaceStyle = .dark
                        case "light":
                            window.overrideUserInterfaceStyle = .light
                        case "system":
                            window.overrideUserInterfaceStyle = .unspecified
                        default:
                            break
                        }
                    }
                }
            }
            call.resolve()
        }
    }

    private static func parseHexColor(_ value: String) -> UIColor? {
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
        guard trimmed.count == 7, trimmed.hasPrefix("#") else { return nil }
        let hex = String(trimmed.dropFirst())
        guard let rgb = UInt32(hex, radix: 16) else { return nil }
        let r = CGFloat((rgb >> 16) & 0xFF) / 255.0
        let g = CGFloat((rgb >> 8) & 0xFF) / 255.0
        let b = CGFloat(rgb & 0xFF) / 255.0
        return UIColor(red: r, green: g, blue: b, alpha: 1.0)
    }
}
