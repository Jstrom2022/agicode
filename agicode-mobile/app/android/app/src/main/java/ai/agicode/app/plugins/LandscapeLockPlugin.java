package ai.agicode.app.plugins;

import android.content.pm.ActivityInfo;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/**
 * AgiCode LandscapeLockPlugin: orientation subset. Fold-count reporting returns zero
 * because the original fold-posture tracker depends on obfuscated internals.
 */
@CapacitorPlugin(name = "LandscapeLock")
public class LandscapeLockPlugin extends Plugin {
    private Integer lastAppliedOrientation = null;

    private void apply(final String requested, PluginCall call) {
        final androidx.appcompat.app.AppCompatActivity activity = getActivity();
        if (activity == null) {
            call.resolve();
            return;
        }
        final String mode = "landscape".equals(requested) || "free".equals(requested) ? requested : "portrait";
        final int targetOrientation;
        if ("landscape".equals(mode)) {
            targetOrientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE;
        } else if ("free".equals(mode)) {
            targetOrientation = ActivityInfo.SCREEN_ORIENTATION_FULL_SENSOR;
        } else {
            targetOrientation = ActivityInfo.SCREEN_ORIENTATION_PORTRAIT;
        }
        activity.runOnUiThread(() -> {
            if (!Integer.valueOf(targetOrientation).equals(lastAppliedOrientation)) {
                lastAppliedOrientation = targetOrientation;
                activity.setRequestedOrientation(targetOrientation);
            }
            call.resolve();
        });
    }

    @PluginMethod
    public void getWindowFolds(PluginCall call) {
        JSObject result = new JSObject();
        result.put("count", 0);
        call.resolve(result);
    }

    @PluginMethod
    public void setLandscape(PluginCall call) {
        apply(Boolean.TRUE.equals(call.getBoolean("on", Boolean.FALSE)) ? "landscape" : "portrait", call);
    }

    @PluginMethod
    public void setMode(PluginCall call) {
        apply(call.getString("mode", "portrait"), call);
    }
}
