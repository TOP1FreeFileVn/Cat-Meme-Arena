package com.catarena.app;

import android.app.Activity;
import android.content.*;
import android.content.pm.ApplicationInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.OutputStream;

/** Vỏ Android của game: mở bản trên Cloudflare, nên sửa game là app cập nhật theo. Không dùng thư viện ngoài. */
public class MainActivity extends Activity {
  static final String HOST = "catarena.pages.dev", HOME = "https://" + HOST + "/";
  WebView web; FrameLayout root; ValueCallback<Uri[]> picking; boolean debug;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    debug = (getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0;
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    root = new FrameLayout(this); root.setBackgroundColor(Color.rgb(11, 42, 61));
    root.setOnApplyWindowInsetsListener((v, i) -> {            // Android 15+: ứng dụng tràn viền, tự chừa thanh trạng thái, tai thỏ và bàn phím
      if (Build.VERSION.SDK_INT >= 30) { android.graphics.Insets s = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime()); v.setPadding(s.left, s.top, s.right, s.bottom); return WindowInsets.CONSUMED; }
      v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(), i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom()); return i.consumeSystemWindowInsets(); });
    setContentView(root); makeWeb();
    web.loadUrl(start(getIntent()));
    if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::back);
  }
  String start(Intent i) {
    Uri u = i == null ? null : i.getData(); if (u != null && "https".equals(u.getScheme()) && HOST.equals(u.getHost())) return u.toString();
    if (!debug) return HOME;
    SharedPreferences p = getSharedPreferences("test", MODE_PRIVATE); String t = i == null ? null : i.getStringExtra("url");            // bản thử: adb có thể trỏ sang máy chủ khác, mở lại bằng icon vẫn nhớ
    if (t != null) p.edit().putString("url", t).apply(); return t != null ? t : p.getString("url", HOME);
  }
  boolean ours(Uri u) { return HOST.equals(u.getHost()) && "https".equals(u.getScheme()) || debug && "127.0.0.1".equals(u.getHost()); }

  void makeWeb() {
    web = new WebView(this); web.setBackgroundColor(Color.rgb(11, 42, 61)); root.addView(web, new FrameLayout.LayoutParams(-1, -1));
    WebView.setWebContentsDebuggingEnabled(debug);
    WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100);
    web.addJavascriptInterface(new Bridge(), "AndroidApp");            // chỉ trang của game chạy trong WebView này (xem shouldOverrideUrlLoading)
    web.setWebViewClient(new WebViewClient() {
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
        if (ours(r.getUrl())) return false; if (r.isForMainFrame()) try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (ActivityNotFoundException e) { } return true; }
      @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
        if (r.isForMainFrame()) v.loadDataWithBaseURL(null, "<meta name=viewport content='width=device-width'><body style='background:#34201a;color:#f6ecd2;font:18px sans-serif;text-align:center;padding-top:38vh'><b>Chưa vào được game</b><p>Cần mạng ở lần mở đầu tiên.</p><a style='display:inline-block;background:#ffc93c;color:#14202b;padding:12px 24px;border-radius:14px;font-weight:bold;text-decoration:none' href='" + HOME + "'>Thử lại</a>", "text/html", "utf-8", null); }
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { root.removeView(v); v.destroy(); makeWeb(); web.loadUrl(HOME); return true; }            // máy thiếu bộ nhớ: mở lại game thay vì sập app
    });
    web.setWebChromeClient(new WebChromeClient() {
      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
        if (picking != null) picking.onReceiveValue(null); picking = cb;
        Intent cam = new Intent(MediaStore.ACTION_IMAGE_CAPTURE).putExtra(MediaStore.EXTRA_OUTPUT, PhotoProvider.URI).addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
        cam.setClipData(ClipData.newRawUri("", PhotoProvider.URI));
        Intent pick = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*").putExtra(Intent.EXTRA_ALLOW_MULTIPLE, p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE);
        PhotoProvider.file(MainActivity.this).delete();
        try { startActivityForResult(p.isCaptureEnabled() ? cam : pick, 1); } catch (ActivityNotFoundException e) { try { startActivityForResult(pick, 1); } catch (ActivityNotFoundException e2) { picking = null; return false; } }
        return true; }
    });
  }
  @Override protected void onActivityResult(int q, int r, Intent d) {
    if (q != 1 || picking == null) return; Uri[] out = null;
    if (r == RESULT_OK) { if (d != null && d.getClipData() != null && d.getClipData().getItemCount() > 0 && !PhotoProvider.URI.equals(d.getClipData().getItemAt(0).getUri())) { ClipData c = d.getClipData(); out = new Uri[c.getItemCount()]; for (int i = 0; i < out.length; i++) out[i] = c.getItemAt(i).getUri(); }
      else if (d != null && d.getData() != null) out = new Uri[]{d.getData()}; else if (PhotoProvider.file(this).length() > 0) out = new Uri[]{PhotoProvider.URI}; }
    picking.onReceiveValue(out); picking = null;
  }
  void back() {            // đang ở màn khác thì về Sảnh, đang ở Sảnh thì thoát
    web.evaluateJavascript("(()=>{const c=window.CatCustom;if(c&&c.league&&c.league.back())return 0;if(!c||c.run('get_state').screen==='home')return 1;c.go('home');return 0})()", v -> { if (!"0".equals(v)) moveTaskToBack(true); }); }
  @Override public void onBackPressed() { back(); }
  @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); if (i.getData() != null || debug && i.hasExtra("url")) web.loadUrl(start(i)); }
  @Override protected void onPause() { super.onPause(); web.onPause(); web.pauseTimers(); CookieManager.getInstance().flush(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); web.resumeTimers(); }

  class Bridge {            // WebView không có chia sẻ và tải file của trình duyệt
    @JavascriptInterface public void share(String text) { runOnUiThread(() -> startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text), null))); }
    @JavascriptInterface public void copy(String text) { runOnUiThread(() -> ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("", text))); }
    @JavascriptInterface public boolean save(String name, String dataUrl) {            // ảnh PNG vào thư mục Ảnh / Cat Meme Arena
      try { byte[] b = Base64.decode(dataUrl.substring(dataUrl.indexOf(',') + 1), Base64.DEFAULT);
        if (Build.VERSION.SDK_INT < 29) { java.io.File f = PhotoProvider.file(MainActivity.this); try (OutputStream o = new java.io.FileOutputStream(f)) { o.write(b); }            // Android cũ: mở bảng chia sẻ để lưu, khỏi xin quyền bộ nhớ
          runOnUiThread(() -> startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("image/png").putExtra(Intent.EXTRA_STREAM, PhotoProvider.URI).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION), null))); return true; }
        ContentValues v = new ContentValues(); v.put(MediaStore.MediaColumns.DISPLAY_NAME, name); v.put(MediaStore.MediaColumns.MIME_TYPE, "image/png"); v.put(MediaStore.MediaColumns.RELATIVE_PATH, "Pictures/Cat Meme Arena");
        Uri u = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v); try (OutputStream o = getContentResolver().openOutputStream(u)) { o.write(b); }
        runOnUiThread(() -> Toast.makeText(MainActivity.this, "Đã lưu vào Ảnh", Toast.LENGTH_SHORT).show()); return true;
      } catch (Exception e) { return false; } }
  }
}
