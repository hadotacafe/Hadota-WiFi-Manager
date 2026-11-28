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
            new RouterBridge().captureLive();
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


// Read the authenticated router page after expanding the firmware's WLAN/LAN client panels.
router_source = router.read_text(encoding="utf-8")
if "public void captureLive()" not in router_source:
    marker = "        @JavascriptInterface public void exitToApp() {"
    if marker not in router_source:
        raise SystemExit("RouterBridge insertion point missing; cannot safely add live capture")
    live_method = r"""
        @JavascriptInterface public void captureLive() {
            runOnUiThread(() -> {
                if (router == null) return;
                String expandJs = "(function(){"
                    + "var docs=[document],seen=[];function walk(w){try{for(var i=0;i<w.frames.length;i++){var f=w.frames[i];if(seen.indexOf(f)>=0)continue;seen.push(f);try{if(f.document&&f.document.documentElement){docs.push(f.document);walk(f)}}catch(e){}}}catch(e){}}walk(window);"
                    + "docs.forEach(function(d){try{Array.from(d.querySelectorAll('body *')).filter(function(e){return e.children.length<4&&/^(wlan|lan)\\s+client\\s+status$/i.test((e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim())}).forEach(function(e){var t=e.closest('a,button,[onclick],[role=button],summary')||e;try{t.click()}catch(x){}});Array.from(d.querySelectorAll('details:not([open])>summary')).forEach(function(e){try{e.click()}catch(x){}})}catch(x){}});return true;})()";
                router.evaluateJavascript(expandJs, ignored -> router.postDelayed(() -> {
                    if (router == null) return;
                    String extractJs = "(function(){"
                        + "var docs=[document],seen=[];function walk(w){try{for(var i=0;i<w.frames.length;i++){var f=w.frames[i];if(seen.indexOf(f)>=0)continue;seen.push(f);try{if(f.document&&f.document.documentElement){docs.push(f.document);walk(f)}}catch(e){}}}catch(e){}}walk(window);"
                        + "var out=[],keys={};function clean(v){return String(v||'').replace(/\\s+/g,' ').trim()}var ipRx=/\\b((?:192\\.168|10|172\\.(?:1[6-9]|2[0-9]|3[01]))\\.\\d{1,3}\\.\\d{1,3})\\b/i,macRx=/\\b([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})\\b/i;"
                        + "docs.forEach(function(d){try{var href=d.location?d.location.href:location.href,title=d.title||'';var rows=Array.from(d.querySelectorAll('table tr'));rows.forEach(function(r){var vals=Array.from(r.querySelectorAll('th,td')).map(function(x){return clean(x.innerText||x.textContent)});var line=vals.join(' | '),im=line.match(ipRx);if(!im)return;var mm=line.match(macRx),ip=im[1],mac=mm?mm[1].replace(/-/g,':').toLowerCase():'';var key=mac||ip;if(keys[key])return;keys[key]=1;var name=vals.find(function(v){return v&&v!==ip&&(!mac||v.toLowerCase()!==mac)&&!/^(ip address|mac address|host name|device name|online|connected|active|wlan|lan)$/i.test(v)})||'جهاز متصل';out.push({name:name,ip:ip,mac:mac,source:/lan/i.test(href+' '+title)?'LAN':'WLAN',group:'unassigned'})});"
                        + "var lines=(d.body?d.body.innerText:'').split(/\\n+/).map(clean).filter(Boolean);lines.forEach(function(line,i){var im=line.match(ipRx);if(!im)return;var windowText=lines.slice(Math.max(0,i-2),Math.min(lines.length,i+3)).join(' | '),mm=windowText.match(macRx),ip=im[1],mac=mm?mm[1].replace(/-/g,':').toLowerCase():'';var key=mac||ip;if(keys[key])return;keys[key]=1;out.push({name:'جهاز متصل',ip:ip,mac:mac,source:/lan/i.test(href+' '+title)?'LAN':'WLAN',group:'unassigned'})});}catch(e){}});"
                        + "return JSON.stringify({url:location.href,title:document.title,text:docs.map(function(d){try{return d.body?d.body.innerText:''}catch(e){return ''}}).join('\\n'),frameCount:docs.length,devices:out});})()";
                    router.evaluateJavascript(extractJs, value -> {
                        if (router == null) return;
                        try {
                            String payload = new org.json.JSONArray("[" + (value == null ? "null" : value) + "]").optString(0, "{}");
                            org.json.JSONObject page = new org.json.JSONObject(payload);
                            org.json.JSONArray devices = page.optJSONArray("devices");
                            if (devices == null) devices = new org.json.JSONArray();
                            Intent result = new Intent();
                            result.putExtra("router_text", page.optString("text", ""));
                            result.putExtra("router_devices", devices.toString());
                            result.putExtra("router_report", payload);
                            result.putExtra("router_scan_note", "تم فحص صفحة الراوتر بعد فتح أقسام WLAN وLAN. الأجهزة المكتشفة: " + devices.length());
                            setResult(RESULT_OK, result);
                            finish();
                        } catch (Exception e) {
                            android.widget.Toast.makeText(RouterActivity.this, "تعذر قراءة بيانات الأجهزة من صفحة الراوتر.", android.widget.Toast.LENGTH_LONG).show();
                        }
                    });
                }, 700));
            });
        }

"""
    router_source = router_source.replace(marker, live_method + marker, 1)
    router.write_text(router_source, encoding="utf-8")
