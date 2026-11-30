from pathlib import Path
p=Path("source/Hadota-WiFi-Manager-Android/app/src/main/java/com/hadota/wifimanager/RouterActivity.java")
s=p.read_text(encoding='utf-8')
start=s.index('        @JavascriptInterface public void scanAll() {')
end=s.index('        @JavascriptInterface public void captureLive() {', start)
new='''        @JavascriptInterface public void scanAll() {
            // Use the ES5-compatible live capture path; avoid raw JS object return values.
            captureLive();
        }

'''
s=s[:start]+new+s[end:]
p.write_text(s,encoding='utf-8')
print('patched scanAll')
