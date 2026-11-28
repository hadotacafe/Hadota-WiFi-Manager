from pathlib import Path
import re

root = Path("source/Hadota-WiFi-Manager-Android")
router = root / "app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
s = router.read_text(encoding="utf-8")

if "nativeRouterControls" not in s:
    anchor = "        setContentView(router);"
    if anchor not in s:
        raise SystemExit("RouterActivity content view anchor missing; cannot safely add native controls")
    native = """        // Native controls remain visible independently of router page HTML.
        android.widget.FrameLayout nativeRouterControls = new android.widget.FrameLayout(this);
        nativeRouterControls.setBackgroundColor(android.graphics.Color.WHITE);
        nativeRouterControls.addView(router, new android.widget.FrameLayout.LayoutParams(
            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
            android.view.ViewGroup.LayoutParams.MATCH_PARENT));

        android.widget.LinearLayout nativeToolbar = new android.widget.LinearLayout(this);
        nativeToolbar.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        nativeToolbar.setGravity(android.view.Gravity.CENTER_VERTICAL);
        nativeToolbar.setPadding(6, 6, 6, 6);
        nativeToolbar.setBackgroundColor(android.graphics.Color.argb(235, 11, 16, 23));

        android.widget.Button nativeScan = new android.widget.Button(this);
        nativeScan.setText("فحص بيانات الراوتر");
        nativeScan.setAllCaps(false);
        nativeScan.setTextSize(13);
        nativeScan.setOnClickListener(v -> {
            nativeScan.setEnabled(false);
            nativeScan.setText("جارٍ الفحص...");
            new RouterBridge().scanAll();
            nativeScan.postDelayed(() -> {
                if (!isFinishing()) {
                    nativeScan.setEnabled(true);
                    nativeScan.setText("فحص بيانات الراوتر");
                }
            }, 18000);
        });

        android.widget.Button nativeBack = new android.widget.Button(this);
        nativeBack.setText("رجوع للتطبيق");
        nativeBack.setAllCaps(false);
        nativeBack.setTextSize(13);
        nativeBack.setOnClickListener(v -> {
            nativeBack.setEnabled(false);
            nativeBack.setText("جارٍ قراءة الأجهزة...");
            new RouterBridge().capture();
        });

        android.widget.LinearLayout.LayoutParams nativeParams =
            new android.widget.LinearLayout.LayoutParams(0,
                android.view.ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        nativeToolbar.addView(nativeScan, nativeParams);
        nativeToolbar.addView(nativeBack, nativeParams);
        nativeRouterControls.addView(nativeToolbar, new android.widget.FrameLayout.LayoutParams(
            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
            android.view.ViewGroup.LayoutParams.WRAP_CONTENT,
            android.view.Gravity.TOP | android.view.Gravity.CENTER_HORIZONTAL));
        setContentView(nativeRouterControls);"""
    s = s.replace(anchor, native, 1)
    router.write_text(s, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g, code_count = re.subn(r"versionCode\s+\d+", "versionCode 70", g, count=1)
g, name_count = re.subn(r"versionName\s+'[^']+'", "versionName '1.12.1'", g, count=1)
if code_count != 1 or name_count != 1:
    raise SystemExit("Could not update Android version metadata")
gradle.write_text(g, encoding="utf-8")
print("v1.12.1 native toolbar patch applied")
