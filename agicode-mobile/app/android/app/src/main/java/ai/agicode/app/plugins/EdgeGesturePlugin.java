package ai.agicode.app.plugins;

import android.graphics.Rect;
import android.os.Build;
import android.view.View;
import android.webkit.WebView;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.Collections;
import java.util.List;

/**
 * AgiCode EdgeGesturePlugin: claims a narrow
 * left-edge system-gesture exclusion zone at the bottom of the WebView.
 */
@CapacitorPlugin(name = "EdgeGesture")
public class EdgeGesturePlugin extends Plugin {
    private static final int EDGE_DP = 24;
    private static final int MAX_EXCLUSION_DP = 200;
    private boolean claimed = false;
    private Boolean lastAppliedClaimed = null;
    private int lastAppliedEdge = -1;
    private int lastAppliedViewHeight = -1;
    private int lastAppliedRectHeight = -1;
    private final Rect exclusionRect = new Rect();
    private final List<Rect> exclusionList = Collections.singletonList(exclusionRect);
    private final View.OnLayoutChangeListener onLayout =
        (view, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) -> {
            if (claimed && (bottom - top) != (oldBottom - oldTop)) {
                apply(true);
            }
        };

    private WebView webViewOrNull() {
        return getBridge() == null ? null : getBridge().getWebView();
    }

    private void apply(boolean claim) {
        if (Build.VERSION.SDK_INT < 29) return;
        WebView webView = webViewOrNull();
        if (webView == null) return;
        if (!claim) {
            if (Boolean.FALSE.equals(lastAppliedClaimed)) return;
            lastAppliedClaimed = Boolean.FALSE;
            lastAppliedEdge = -1;
            lastAppliedViewHeight = -1;
            lastAppliedRectHeight = -1;
            webView.setSystemGestureExclusionRects(Collections.emptyList());
            return;
        }
        int viewHeight = webView.getHeight();
        float density = webView.getResources().getDisplayMetrics().density;
        int edge = Math.round(EDGE_DP * density);
        int height = Math.min(Math.round(MAX_EXCLUSION_DP * density), viewHeight);
        if (edge <= 0 || height <= 0) return;
        if (Boolean.TRUE.equals(lastAppliedClaimed)
            && edge == lastAppliedEdge
            && viewHeight == lastAppliedViewHeight
            && height == lastAppliedRectHeight) {
            return;
        }
        lastAppliedClaimed = Boolean.TRUE;
        lastAppliedEdge = edge;
        lastAppliedViewHeight = viewHeight;
        lastAppliedRectHeight = height;
        exclusionRect.set(0, viewHeight - height, edge, viewHeight);
        webView.setSystemGestureExclusionRects(exclusionList);
    }

    @Override
    public void load() {
        WebView webView = webViewOrNull();
        if (webView != null) webView.addOnLayoutChangeListener(onLayout);
    }

    @Override
    protected void handleOnDestroy() {
        WebView webView = webViewOrNull();
        if (webView != null) webView.removeOnLayoutChangeListener(onLayout);
        super.handleOnDestroy();
    }

    @PluginMethod
    public void setLeftEdgeClaimed(PluginCall call) {
        final boolean next = Boolean.TRUE.equals(call.getBoolean("claimed", Boolean.FALSE));
        claimed = next;
        final androidx.appcompat.app.AppCompatActivity activity = getActivity();
        if (activity == null) {
            call.resolve();
            return;
        }
        activity.runOnUiThread(() -> {
            apply(next);
            call.resolve();
        });
    }
}
