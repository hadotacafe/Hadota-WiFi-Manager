from pathlib import Path
import re
root=Path('source/Hadota-WiFi-Manager-Android')
router=root/'app/src/main/java/com/hadota/wifimanager/RouterActivity.java'
s=router.read_text(encoding='utf-8')
start=s.index('        @JavascriptInterface public void captureLive() {')
end=s.index('        @JavascriptInterface public void exitToApp() {', start)
method=r'''        @JavascriptInterface public void captureLive() {
            runOnUiThread(() -> {
                if (router == null) return;
                String js = "(function(){"
                    + "var docs=[document],seen=[];function walk(w){try{for(var i=0;i<w.frames.length;i++){var f=w.frames[i];if(seen.indexOf(f)>=0)continue;seen.push(f);try{if(f.document&&f.document.documentElement){docs.push(f.document);walk(f)}}catch(e){}}}catch(e){}}walk(window);"
                    + "var out=[],keys={};function clean(v){return String(v||'').replace(/\\s+/g,' ').trim()}"
                    + "function add(name,ip,mac,src){ip=ip||'';mac=(mac||'').replace(/-/g,':').toLowerCase();if(!ip&&!mac)return;var k=mac||ip;if(keys[k])return;keys[k]=1;out.push({name:name||'جهاز متصل',ip:ip,mac:mac,source:src||'WLAN',group:'unassigned'})}"
                    + "var ipRe=/\\b((?:192\\.168|10|172\\.(?:1[6-9]|2[0-9]|3[01]))\\.\\d{1,3}\\.\\d{1,3})\\b/i,macRe=/\\b([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})\\b/i;"
                    + "docs.forEach(function(d){try{var href=d.location?d.location.href:location.href,title=d.title||'',src=/(^|[^a-z])lan([^a-z]|$)/i.test(href+' '+title)?'LAN':'WLAN';"
                    + "Array.prototype.slice.call(d.querySelectorAll('table')).forEach(function(t){var rows=Array.prototype.slice.call(t.querySelectorAll('tr'));if(!rows.length)return;var all=clean(t.innerText||t.textContent),im=all.match(ipRe),mm=all.match(macRe),name='';"
                    + "rows.forEach(function(r){var c=Array.prototype.slice.call(r.querySelectorAll('th,td')).map(function(x){return clean(x.innerText||x.textContent)}).filter(Boolean);if(!c.length)return;var label=c[0].toLowerCase().replace(/\\s+/g,' '),value=c.slice(1).join(' ').trim();if(/^(name|device name|host name|hostname)$/i.test(label)&&value)name=value;});"
                    + "if(!name){var candidates=[];rows.forEach(function(r){Array.prototype.slice.call(r.querySelectorAll('th,td')).forEach(function(x){var v=clean(x.innerText||x.textContent);if(v&&!/^(client[- #]?\\d+|ssid\\d*|ssid|name|ip(v4)? address|mac address|ipv6 address|status|online|offline|connected|disconnected|wlan|lan)$/i.test(v)&&!ipRe.test(v)&&!macRe.test(v))candidates.push(v)})});name=candidates.find(function(v){return !/^\\d+$/.test(v)})||''}"
                    + "if(im||mm)add(name,im?im[1]:'',mm?mm[1]:'',src);"
                    + "});"
                    + "var blocks=Array.prototype.slice.call(d.querySelectorAll('body *')).filter(function(e){return e.children.length===0&&/^client[- #]?\\d+$/i.test(clean(e.innerText||e.textContent))});"
                    + "blocks.forEach(function(h){var box=h.closest('table')||h.parentElement&&h.parentElement.parentElement||d.body;var txt=clean(box.innerText||box.textContent),ip=txt.match(ipRe),mac=txt.match(macRe),name='';var rows=box.querySelectorAll('tr');Array.prototype.forEach.call(rows,function(r){var c=Array.prototype.slice.call(r.querySelectorAll('td,th')).map(function(x){return clean(x.innerText||x.textContent)});if(c.length>1&&/^name$/i.test(c[0]))name=c.slice(1).join(' ')});add(name,ip?ip[1]:'',mac?mac[1]:'',src)});"
                    + "}catch(e){}});"
                    + "return JSON.stringify({url:location.href,title:document.title,text:docs.map(function(d){try{return d.body?d.body.innerText:''}catch(e){return ''}}).join('\\n'),frameCount:docs.length,devices:out});})()";
                router.evaluateJavascript(js, value -> {
                    if (router == null) return;
                    try {
                        String payload = new org.json.JSONArray("[" + (value == null ? "null" : value) + "]").optString(0, "{}");
                        org.json.JSONObject page = new org.json.JSONObject(payload);
                        org.json.JSONArray devices = page.optJSONArray("devices");
                        if (devices == null) devices = new org.json.JSONArray();
                        if (devices.length() == 0) {
                            android.widget.Toast.makeText(RouterActivity.this,
                                "لم تُستخرج أجهزة من الصفحة الحالية. تم فحص " + page.optInt("frameCount", 1) + " إطارًا. افتح WLAN Client Status ثم أعد الفحص. لم يتم حذف أي بيانات محفوظة.",
                                android.widget.Toast.LENGTH_LONG).show();
                            return;
                        }
                        Intent result = new Intent();
                        result.putExtra("router_text", page.optString("text", ""));
                        result.putExtra("router_devices", devices.toString());
                        result.putExtra("router_report", payload);
                        result.putExtra("router_scan_note", "تم استخراج " + devices.length() + " جهازًا من صفحات الراوتر.");
                        setResult(RESULT_OK, result);
                        finish();
                    } catch (Exception e) {
                        android.widget.Toast.makeText(RouterActivity.this, "تعذر تحليل بيانات الأجهزة: " + e.getClass().getSimpleName(), android.widget.Toast.LENGTH_LONG).show();
                    }
                });
            });
        }

'''
s=s[:start]+method+s[end:]
router.write_text(s,encoding='utf-8')
html=root/'app/src/main/assets/index.html'
h=html.read_text(encoding='utf-8')
h=h.replace('تحليل ملفات الراوتر (قراءة فقط)','فتح لوحة الراوتر لفحص الأجهزة')
old="function inspectRouterScripts(){$('scriptsResult').textContent='جارٍ تحليل ملفات JavaScript المحلية قراءة فقط...';if(window.AndroidBridge){AndroidBridge.inspectRouterScripts()}else{$('scriptsResult').textContent='الميزة متاحة داخل تطبيق Android فقط.'}}"
new="function inspectRouterScripts(){$('scriptsResult').textContent='سيتم فتح جلسة الراوتر داخل التطبيق. سجّل الدخول ثم استخدم زر فحص بيانات الراوتر من صفحة WLAN Client Status.';openRouterPanel()}"
if old not in h: raise SystemExit('inspectRouterScripts JS target missing')
h=h.replace(old,new)
h=h.replace('لم يتم فحص صفحة الدخول بعد.','اختبار HTTP 302 يعني إعادة توجيه إلى HTTPS فقط، ولا يحدد حالة تسجيل الدخول.')
html.write_text(h,encoding='utf-8')
main=root/'app/src/main/java/com/hadota/wifimanager/MainActivity.java'
m=main.read_text(encoding='utf-8')
m=m.replace('اختبار وصول وقراءة فقط؛ لم يتم تسجيل الدخول أو تغيير الإعدادات.','اختبار اتصال فقط. HTTP 302 يعني أن الراوتر أعاد التوجيه إلى HTTPS؛ هذا الاختبار لا يفحص جلسة الدخول ولا يقرأ قائمة الأجهزة.')
main.write_text(m,encoding='utf-8')
build=root/'app/build.gradle'
g=build.read_text(encoding='utf-8')
g,a=re.subn(r'versionCode\\s+\\d+','versionCode 75',g,count=1)
g,b=re.subn(r"versionName\\s+'[^']+'","versionName '1.12.8'",g,count=1)
if a!=1 or b!=1: raise SystemExit('version metadata update failed')
build.write_text(g,encoding='utf-8')
print('v1.12.8 patched: table/div client extraction, correct router scan action, HTTP 302 diagnostic wording')
