import Capacitor
import UIKit

@objc(TouchFeedbackPlugin)
public class TouchFeedbackPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "TouchFeedbackPlugin"
    public let jsName = "TouchFeedback"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "play", returnType: CAPPluginReturnPromise)
    ]

    private var impactGenerator: UIImpactFeedbackGenerator?
    private var selectionGenerator: UISelectionFeedbackGenerator?

    @objc public func play(_ call: CAPPluginCall) {
        let kind = call.getString("kind") ?? "tick"
        DispatchQueue.main.async { [weak self] in
            guard let self else {
                call.resolve()
                return
            }
            if kind == "hold" {
                let generator = self.impactGenerator ?? {
                    let g = UIImpactFeedbackGenerator(style: .medium)
                    self.impactGenerator = g
                    return g
                }()
                generator.impactOccurred()
                generator.prepare()
            } else {
                let generator = self.selectionGenerator ?? {
                    let g = UISelectionFeedbackGenerator()
                    self.selectionGenerator = g
                    return g
                }()
                generator.selectionChanged()
                generator.prepare()
            }
            call.resolve()
        }
    }
}
