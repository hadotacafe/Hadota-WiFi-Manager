from pathlib import Path
import re

root = Path("source/Hadota-WiFi-Manager-Android")
router = root / "app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
s = router.read_text(encoding="utf-8")

old_back = """        nativeBack.setOnClickListener(v -> {
            nativeBack.setEnabled(false);
            nativeBack.setText("جارٍ قراءة الأجهزة...");
            new RouterBridge().captureLive();
        });"""
new_back = """        nativeBack.setOnClickListener(v -> {
            // This control is navigation only; scanning is handled by the scan button.
            setResult(RESULT_CANCELED);
            finish();
        });"""
if old_back in s:
    s = s.replace(old_back, new_back, 1)
elif new_back not in s:
    raise SystemExit("PATCH_TARGET_NOT_FOUND: native router back button")

old_result = """                            Intent result = new Intent();
                            result.putExtra("router_text", page.optString("text", ""));
                            result.putExtra("router_devices", devices.toString());
                            result.putExtra("router_report", payload);
                            result.putExtra("router_scan_note", "تم فحص صفحة الراوتر بعد فتح أقسام WLAN وLAN. الأجهزة المكتشفة: " + devices.length());
                            setResult(RESULT_OK, result);
                            finish();"""
new_result = """                            if (devices.length() == 0) {
                                // Keep the manual router session alive if this is not a client-list page.
                                android.widget.Toast.makeText(RouterActivity.this,
                                    "لم تظهر أجهزة في الصفحة الحالية. افتح WLAN Client Status أو LAN Client Status ثم اضغط فحص بيانات الراوتر مرة أخرى. ستظل جلسة الراوتر مفتوحة.",
                                    android.widget.Toast.LENGTH_LONG).show();
                                return;
                            }
                            Intent result = new Intent();
                            result.putExtra("router_text", page.optString("text", ""));
                            result.putExtra("router_devices", devices.toString());
                            result.putExtra("router_report", payload);
                            result.putExtra("router_scan_note", "تم استخراج " + devices.length() + " جهازًا من صفحة الراوتر الحالية.");
                            setResult(RESULT_OK, result);
                            finish();"""
if old_result in s:
    s = s.replace(old_result, new_result, 1)
elif new_result not in s:
    raise SystemExit("PATCH_TARGET_NOT_FOUND: captureLive empty-result block")

router.write_text(s, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g, a = re.subn(r"versionCode\\s+\\d+", "versionCode 71", g, count=1)
g, b = re.subn(r"versionName\\s+'[^']+'", "versionName '1.12.4'", g, count=1)
if a != 1 or b != 1:
    raise SystemExit("PATCH_TARGET_NOT_FOUND: app version metadata")
gradle.write_text(g, encoding="utf-8")
print("v1.12.4 router session and native back-button fixes applied")
