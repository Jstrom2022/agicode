package ai.agicode.app;

import ai.agicode.app.plugins.EdgeGesturePlugin;
import ai.agicode.app.plugins.LandscapeLockPlugin;
import ai.agicode.app.plugins.TouchFeedbackPlugin;
import ai.agicode.app.plugins.WindowFloorPlugin;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // Local Capacitor native plugins for AgiCode; remaining optional
        // native extensions are guarded by isPluginAvailable().
        registerPlugin(TouchFeedbackPlugin.class);
        registerPlugin(WindowFloorPlugin.class);
        registerPlugin(EdgeGesturePlugin.class);
        registerPlugin(LandscapeLockPlugin.class);
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
    }
}
