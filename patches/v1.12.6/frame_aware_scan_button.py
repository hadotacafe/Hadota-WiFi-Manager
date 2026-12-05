from pathlib import Path
import re

root = Path("source/Hadota-WiFi-Manager-Android")
p = root / "app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
s = p.read_text(encoding="utf-8")
pattern = r"        @JavascriptInterface public void scanAll\(\) \{.*?\n        \}\n\n        @JavascriptInterface public void scanResult"
replacement = """        @JavascriptInterface public void scanAll() {
            // The ZTE status page renders WLAN/LAN client tables inside nested frames.
            // captureLive() traverses same-origin frames and extracts client rows from each.
            runOnUiThread(() -> captureLive());
        }

        @JavascriptInterface public void scanResult"""
new, n = re.subn(pattern, replacement, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Could not safely locate scanAll method")
p.write_text(new, encoding="utf-8")

g = root / "app/build.gradle"
gs = g.read_text(encoding="utf-8")
gs, a = re.subn(r"versionCode\s+\d+", "versionCode 73", gs, count=1)
gs, b = re.subn(r"versionName\s+'[^']+'", "versionName '1.12.6'", gs, count=1)
if a != 1 or b != 1:
    raise SystemExit("Could not update app version")
g.write_text(gs, encoding="utf-8")
print("v1.12.6: scanAll now uses the existing nested-frame client extractor")
