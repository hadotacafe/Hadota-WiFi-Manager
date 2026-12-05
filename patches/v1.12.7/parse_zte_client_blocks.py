from pathlib import Path
import re

root = Path("source/Hadota-WiFi-Manager-Android")
router = root / "app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
s = router.read_text(encoding="utf-8")

start = s.index("        @JavascriptInterface public void captureLive() {")
end = s.index("        @JavascriptInterface public void exitToApp() {", start)

method = r'''        @JavascriptInterface public void captureLive() {
            runOnUiThread(() -> {
                if (router == null) return;
                String expandJs = "(function(){"
                    + "var docs=[document],seen=[];function walk(w){try{for(var i=0;i<w.frames.length;i++){var f=w.frames[i];if(seen.indexOf(f)>=0)continue;seen.push(f);try{if(f.document&&f.document.documentElement){docs.push(f.document);walk(f)}}catch(e){}}}catch(e){}}walk(window);"
                    + "docs.forEach(function(d){try{Array.prototype.slice.call(d.querySelectorAll('body *')).forEach(function(e){if(e.children.length<4&&/^(wlan|lan)\\s+client\\s+status$/i.test((e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim())){var t=e.closest('a,button,[onclick],[role=button],summary')||e;try{t.click()}catch(x){}}})}catch(x){}});return true;})()";
                router.evaluateJavascript(expandJs, ignored -> router.postDelayed(() -> {
                    if (router == null) return;
                    String extractJs = "(function(){"
                        + "var docs=[document],seen=[];function walk(w){try{for(var i=0;i<w.frames.length;i++){var f=w.frames[i];if(seen.indexOf(f)>=0)continue;seen.push(f);try{if(f.document&&f.document.documentElement){docs.push(f.document);walk(f)}}catch(e){}}}catch(e){}}walk(window);"
                        + "var out=[],keys={};function clean(v){return String(v||'').replace(/\\s+/g,' ').trim()}"
                        + "function add(c){if(!c||!c.ip)return;var key=c.mac||c.ip;if(keys[key])return;keys[key]=1;out.push({name:c.name||'جهاز متصل',ip:c.ip,mac:c.mac||'',source:c.source||'WLAN',group:'unassigned'})}"
                        + "docs.forEach(function(d){try{var href=d.location?d.location.href:location.href,title=d.title||'',src=/lan/i.test(href+' '+title)?'LAN':'WLAN',rows=Array.prototype.slice.call(d.querySelectorAll('tr')),cur=null;"
                        + "function flush(){if(cur){add(cur);cur=null}}"
                        + "rows.forEach(function(r){var cells=Array.prototype.slice.call(r.querySelectorAll('th,td')).map(function(x){return clean(x.innerText||x.textContent)}).filter(Boolean);if(!cells.length)return;var line=cells.join(' | ');"
                        + "var head=line.match(/client\\s*[-#:]?\\s*(\\d+)/i);if(head){flush();cur={name:'',ip:'',mac:'',source:src};return}"
                        + "if(!cur)cur={name:'',ip:'',mac:'',source:src};"
                        + "var ip=line.match(/(?:IPv4\\s*)?IP\\s*Address\\s*[:：|]?\\s*((?:\\d{1,3}\\.){3}\\d{1,3})/i)||line.match(/\\b((?:192\\.168|10|172\\.(?:1[6-9]|2[0-9]|3[01]))\\.\\d{1,3}\\.\\d{1,3})\\b/);"
                        + "var mac=line.match(/(?:MAC\\s*Address\\s*[:：|]?\\s*)?\\b([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})\\b/i);"
                        + "if(/^(name|device\\s*name|host\\s*name)$/i.test(cells[0])&&cells.length>1)cur.name=cells.slice(1).join(' ');"
                        + "else if(/^(ip(v4)?\\s*address)$/i.test(cells[0])&&cells.length>1){var m=cells.join(' ').match(/((?:\\d{1,3}\\.){3}\\d{1,3})/);if(m)cur.ip=m[1]}"
                        + "else if(/^mac\\s*address$/i.test(cells[0])&&cells.length>1){var m2=cells.join(' ').match(/([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})/i);if(m2)cur.mac=m2[1].replace(/-/g,':').toLowerCase()}"
                        + "if(ip)cur.ip=ip[1];if(mac)cur.mac=mac[1].replace(/-/g,':').toLowerCase();"
                        + "if(cur.ip&&cur.mac){if(!cur.name){var candidate=cells.filter(function(v){return v!==cur.ip&&v.toLowerCase()!==cur.mac&& !/^(ssid|name|ip address|ipv4 address|mac address)$/i.test(v)});if(candidate.length)cur.name=candidate[candidate.length-1]}flush()}"
                        + "});flush();"
                        + "}catch(e){}});"
                        + "return JSON.stringify({url:location.href,title:document.title,text:docs.map(function(d){try{return d.body?d.body.innerText:''}catch(e){return ''}}).join('\\n'),frameCount:docs.length,devices:out});})()";
                    router.evaluateJavascript(extractJs, value -> {
                        if (router == null) return;
                        try {
                            String payload = new org.json.JSONArray("[" + (value == null ? "null" : value) + "]").optString(0, "{}");
                            org.json.JSONObject page = new org.json.JSONObject(payload);
                            org.json.JSONArray devices = page.optJSONArray("devices");
                            if (devices == null) devices = new org.json.JSONArray();
                            if (devices.length() == 0) {
                                android.widget.Toast.makeText(RouterActivity.this,
                                    "لم تُستخرج أجهزة. تم فحص " + page.optInt("frameCount", 1) + " إطارًا؛ لم يتم حذف أي جهاز محفوظ.",
                                    android.widget.Toast.LENGTH_LONG).show();
                                return;
                            }
                            Intent result = new Intent();
                            result.putExtra("router_text", page.optString("text", ""));
                            result.putExtra("router_devices", devices.toString());
                            result.putExtra("router_report", payload);
                            result.putExtra("router_scan_note", "تم استخراج " + devices.length() + " جهازًا من جداول Client Status.");
                            setResult(RESULT_OK, result);
                            finish();
                        } catch (Exception e) {
                            android.widget.Toast.makeText(RouterActivity.this, "تعذر تحليل جدول أجهزة الراوتر.", android.widget.Toast.LENGTH_LONG).show();
                        }
                    });
                }, 700));
            });
        }

'''
s = s[:start] + method + s[end:]
router.write_text(s, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g, a = re.subn(r"versionCode\s+\d+", "versionCode 74", g, count=1)
g, b = re.subn(r"versionName\s+'[^']+'", "versionName '1.12.7'", g, count=1)
if a != 1 or b != 1:
    raise SystemExit("Could not update app version metadata")
gradle.write_text(g, encoding="utf-8")
print("v1.12.7: parse ZTE Client-N grouped rows across same-origin frames; preserve roster on empty scan")
