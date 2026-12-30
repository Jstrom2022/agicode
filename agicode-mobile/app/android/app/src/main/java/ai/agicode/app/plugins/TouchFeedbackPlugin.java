package ai.agicode.app.plugins;

import android.view.HapticFeedbackConstants;
import android.webkit.WebView;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/**
 * AgiCode TouchFeedbackPlugin.
 * Web contract: play({ kind: "tick" | "hold" }).
 */
@CapacitorPlugin(name = "TouchFeedback")
public class TouchFeedbackPlugin extends Plugin {
    @PluginMethod
    public void play(PluginCall call) {
        final String kind = call.getString("kind", "tick");
        final androidx.appcompat.app.AppCompatActivity activity = getActivity();
        final WebView webView = getBridge() == null ? null : getBridge().getWebView();
        if (activity == null || webView == null) {
            call.resolve();
            return;
        }
        activity.runOnUiThread(() -> {
            webView.performHapticFeedback("hold".equals(kind)
                ? HapticFeedbackConstants.LONG_PRESS
                : HapticFeedbackConstants.CLOCK_TICK);
            call.resolve();
        });
    }
}
