import Capacitor
import UIKit

final class OrientationLockStore {
    static let shared = OrientationLockStore()
    var overrideMask: UIInterfaceOrientationMask?
}

@objc(LandscapeLockPlugin)
public class LandscapeLockPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "LandscapeLockPlugin"
    public let jsName = "LandscapeLock"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setMode", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "setLandscape", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getWindowFolds", returnType: CAPPluginReturnPromise),
    ]

    private var lastAppliedMode: String?

    @objc public func setMode(_ call: CAPPluginCall) {
        let mode = call.getString("mode") ?? "portrait"
        applyMode(mode, call: call)
    }

    @objc public func setLandscape(_ call: CAPPluginCall) {
        let on = call.getBool("on") ?? false
        applyMode(on ? "landscape" : "portrait", call: call)
    }

    @objc public func getWindowFolds(_ call: CAPPluginCall) {
        call.resolve(["count": 0])
    }

    private func applyMode(_ requested: String, call: CAPPluginCall) {
        let normalizedMode = (requested == "landscape" || requested == "free") ? requested : "portrait"
        let targetMask: UIInterfaceOrientationMask
        switch normalizedMode {
        case "landscape":
            targetMask = .landscape
        case "free":
            targetMask = UIDevice.current.userInterfaceIdiom == .pad ? .all : .allButUpsideDown
        default:
            targetMask = .portrait
        }

        DispatchQueue.main.async { [weak self] in
            guard let self else {
                call.resolve()
                return
            }
            let nextOverride: UIInterfaceOrientationMask? = normalizedMode == "free" ? nil : targetMask
            if self.lastAppliedMode == normalizedMode && OrientationLockStore.shared.overrideMask == nextOverride {
                call.resolve()
                return
            }
            self.lastAppliedMode = normalizedMode
            OrientationLockStore.shared.overrideMask = nextOverride
            if let vc = self.bridge?.viewController {
                vc.setNeedsUpdateOfSupportedInterfaceOrientations()
                if let windowScene = vc.view.window?.windowScene {
                    let prefs = UIWindowScene.GeometryPreferences.iOS(interfaceOrientations: targetMask)
                    windowScene.requestGeometryUpdate(prefs) { _ in }
                }
            }
            call.resolve()
        }
    }
}
