import Capacitor
import UIKit

final class AgiCodeBridgeViewController: CAPBridgeViewController {
    override func capacitorDidLoad() {
        super.capacitorDidLoad()
        bridge?.registerPluginInstance(TouchFeedbackPlugin())
        bridge?.registerPluginInstance(WindowFloorPlugin())
        bridge?.registerPluginInstance(LandscapeLockPlugin())
        bridge?.registerPluginInstance(SaveToPhotosPlugin())
    }

    override var supportedInterfaceOrientations: UIInterfaceOrientationMask {
        if let overrideMask = OrientationLockStore.shared.overrideMask {
            return overrideMask
        }
        return super.supportedInterfaceOrientations
    }
}
