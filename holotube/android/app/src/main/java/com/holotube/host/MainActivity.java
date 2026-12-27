package com.holotube.host;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.text.InputType;
import android.view.View;
import android.view.WindowManager;
import android.webkit.PermissionRequest;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;

/** Shows the hologram page full screen, with camera and microphone, and keeps it running. */
public class MainActivity extends Activity {
    private static final long RETRY_MS = 5000;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable reload = this::load;
    private WebView web;
    private int backPresses;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        createWebView();

        String[] needed = {Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO};
        boolean granted = true;
        for (String p : needed) granted &= checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED;
        if (granted) start(); else requestPermissions(needed, 1);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] permissions, int[] results) {
        start(); // the page itself reports a missing camera or microphone
    }

    private void start() {
        if (url().isEmpty()) askForUrl(); else load();
    }

    private SharedPreferences prefs() {
        return getSharedPreferences("host", MODE_PRIVATE);
    }

    private String url() {
        return prefs().getString("url", BuildConfig.DISPLAY_URL);
    }

    private void load() {
        handler.removeCallbacks(reload);
        if (!url().isEmpty()) web.loadUrl(url());
    }

    private void retryLater() {
        handler.removeCallbacks(reload);
        handler.postDelayed(reload, RETRY_MS);
    }

    private void createWebView() {
        web = new WebView(this);
        web.setBackgroundColor(0xFFFFFFFF);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(PermissionRequest request) {
                // Camera and microphone only for our own server.
                Uri ours = Uri.parse(url()), asking = request.getOrigin();
                boolean same = "https".equals(asking.getScheme())
                        && asking.getHost() != null && asking.getHost().equalsIgnoreCase(ours.getHost())
                        && port(asking) == port(ours);
                if (same) request.grant(request.getResources()); else request.deny();
            }
        });

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String host = request.getUrl().getHost();
                return host == null || !host.equalsIgnoreCase(Uri.parse(url()).getHost());
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) {
                    view.loadDataWithBaseURL(null, "<body style='background:#fff'>", "text/html", "utf-8", null);
                    retryLater();
                }
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse response) {
                if (request.isForMainFrame()) retryLater();
            }

            @Override
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                view.destroy();
                createWebView();
                retryLater();
                return true;
            }
        });
        setContentView(web);
    }

    private static int port(Uri u) {
        return u.getPort() == -1 ? 443 : u.getPort();
    }

    private void askForUrl() {
        EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        input.setHint("https://…/display/?key=…");
        input.setText(url());
        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle("Display link from the admin page")
                .setView(input)
                .setPositiveButton("Save", null)
                .setNeutralButton("Android settings", (d, w) -> startActivity(new Intent(Settings.ACTION_SETTINGS)))
                .setNegativeButton("Cancel", null)
                .create();
        dialog.show();
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
            String value = input.getText().toString().trim();
            Uri uri = Uri.parse(value);
            // Android gives a web page the camera and microphone only over https.
            if (!"https".equals(uri.getScheme()) || uri.getHost() == null) {
                input.setError("The link must start with https://");
                return;
            }
            prefs().edit().putString("url", value).apply();
            dialog.dismiss();
            load();
        });
    }

    /** Pressing Back five times within three seconds opens the staff settings. */
    @Override
    public void onBackPressed() {
        if (backPresses++ == 0) handler.postDelayed(() -> backPresses = 0, 3000);
        if (backPresses >= 5) {
            backPresses = 0;
            askForUrl();
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            getWindow().getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        }
    }

    @Override
    protected void onDestroy() {
        handler.removeCallbacksAndMessages(null);
        web.destroy();
        super.onDestroy();
    }
}
