package com.huang.electronics;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Base64;

public class MainActivity extends Activity {
    private WebView web;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(true);
        web.setWebViewClient(new WebViewClient());
        web.addJavascriptInterface(new Bridge(), "Android");
        setContentView(web);
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("window.__back && window.__back()", v -> {
            if (v == null || v.equals("false") || v.equals("null")) finish();
        });
    }

    public class Bridge {
        @JavascriptInterface public void httpGet(final String url, final String cbId) {
            new Thread(() -> {
                String result;
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                    c.setConnectTimeout(15000); c.setReadTimeout(30000);
                    c.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) ElectronicsMaster/1.0");
                    c.setRequestProperty("Accept", "application/json,text/plain,*/*");
                    int code = c.getResponseCode();
                    InputStream in = code >= 200 && code < 400 ? c.getInputStream() : c.getErrorStream();
                    ByteArrayOutputStream out = new ByteArrayOutputStream();
                    byte[] buf = new byte[16384]; int n;
                    if (in != null) while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
                    JSONObject o = new JSONObject();
                    o.put("status", code);
                    o.put("body64", Base64.getEncoder().encodeToString(out.toByteArray()));
                    result = o.toString();
                } catch (Exception e) {
                    result = "{\"status\":0,\"error\":" + JSONObject.quote(String.valueOf(e.getMessage())) + "}";
                }
                final String r = result;
                runOnUiThread(() -> web.evaluateJavascript(
                    "window.__cb && window.__cb(" + JSONObject.quote(cbId) + "," + JSONObject.quote(r) + ")", null));
            }).start();
        }

        @JavascriptInterface public void openUrl(String url) {
            try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (Exception ignored) {}
        }
    }
}
