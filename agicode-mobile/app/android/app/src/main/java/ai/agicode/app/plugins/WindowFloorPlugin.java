package ai.agicode.app.plugins;

import android.graphics.Color;
import android.graphics.drawable.ColorDrawable;
import android.view.View;
import android.view.ViewParent;
import android.webkit.WebView;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/**
 * AgiCode WindowFloorPlugin.
 * Web contract: setColor({ color: "#rrggbb" }).
 */
@CapacitorPlugin(name = "WindowFloor")
public class WindowFloorPlugin extends Plugin {
    private Integer lastAppliedColor = null;

    private static Integer parse(String value) {
        if (value == null || !value.matches("#[0-9a-fA-F]{6}")) return null;
        try {
            return Color.parseColor(value);
        } catch (IllegalArgumentException ignored) {
            return null;
        }
    }

    @PluginMethod
    public void setColor(PluginCall call) {
        final Integer color = parse(call.getString("color", null));
        final androidx.appcompat.app.AppCompatActivity activity = getActivity();
        if (color == null) {
            call.reject("WindowFloor.setColor: expected #rrggbb", "bad_request");
            return;
        }
        if (activity == null) {
            call.resolve();
            return;
        }
        activity.runOnUiThread(() -> {
            if (color.equals(lastAppliedColor)) {
                call.resolve();
                return;
            }
            lastAppliedColor = color;
            activity.getWindow().setBackgroundDrawable(new ColorDrawable(color));
            WebView webView = getBridge() == null ? null : getBridge().getWebView();
            if (webView != null) {
                webView.setBackgroundColor(color);
                ViewParent parent = webView.getParent();
                if (parent instanceof View) ((View) parent).setBackgroundColor(color);
            }
            call.resolve();
        });
    }
}
