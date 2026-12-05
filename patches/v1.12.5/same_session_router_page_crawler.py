from pathlib import Path
import re

ROOT = Path("source/Hadota-WiFi-Manager-Android")
router = ROOT / "app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
s = router.read_text(encoding="utf-8")

start = s.index("        @JavascriptInterface public void scanAll() {")
end = s.index("        @JavascriptInterface public void captureLive() {", start)

method = r'''        @JavascriptInterface public void scanAll() {
            runOnUiThread(() -> {
                if (router == null) return;
                String js = "(function(){"
                    + "var base=location.href,host=location.host,found=[],seen={},urls={},docs=[document],done=false;"
                    + "function clean(v){return String(v||'').replace(/\\s+/g,' ').trim()}"
                    + "var ipRx=/\\b((?:192\\.168|10|172\\.(?:1[6-9]|2[0-9]|3[01]))\\.\\d{1,3}\\.\\d{1,3})\\b/i;"
                    + "var macRx=/\\b([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})\\b/i;"
                    + "function parse(d,src){try{var rows=d.querySelectorAll('tr');for(var i=0;i<rows.length;i++){var cells=rows[i].querySelectorAll('th,td'),vals=[];for(var j=0;j<cells.length;j++)vals.push(clean(cells[j].innerText||cells[j].textContent));var line=vals.join(' | '),im=line.match(ipRx);if(!im)continue;var mm=line.match(macRx),ip=im[1],mac=mm?mm[1].replace(/-/g,':').toLowerCase():'',key=mac||ip;if(seen[key])continue;seen[key]=1;var name='جهاز متصل';for(var k=0;k<vals.length;k++){var v=vals[k];if(v&&v!==ip&&(!mac||v.toLowerCase()!==mac)&&!/^(ip address|mac address|host name|device name|online|connected|active|wlan|lan|dhcp)$/i.test(v)){name=v;break}}found.push({name:name,ip:ip,mac:mac,source:src,group:'unassigned'})}}catch(e){}}"
                    + "function finish(){if(done)return;done=true;return JSON.stringify({url:base,title:document.title,text:(document.body?document.body.innerText:'').slice(0,12000),devices:found,checkedPages:Object.keys(urls).length+1,loginRequired:!!document.querySelector('input[type=password],input[name*=pass i],input[id*=pass i]')})}"
                    + "parse(document,/lan/i.test(base+' '+document.title)?'LAN':'WLAN');"
                    + "var links=document.querySelectorAll('a[href],iframe[src],frame[src],form[action]');"
                    + "for(var i=0;i<links.length;i++){var raw=links[i].getAttribute('href')||links[i].getAttribute('src')||links[i].getAttribute('action')||'';try{var u=new URL(raw,base);if(u.host===host&&/wlan|wireless|lan|client|dhcp|host|device|status|station|arp/i.test(u.href)&&u.href!==base)urls[u.href]=1}catch(e){}}"
                    + "var list=Object.keys(urls).slice(0,24),idx=0;"
                    + "function next(){if(idx>=list.length){var result=finish();RouterBridge.scanResult(result);return}var u=list[idx++],x=new XMLHttpRequest();x.open('GET',u,true);x.withCredentials=true;x.timeout=4500;x.onreadystatechange=function(){if(x.readyState===4){try{if(x.status>=200&&x.status<400){var d=new DOMParser().parseFromString(x.responseText,'text/html');parse(d,/lan/i.test(u)?'LAN':'WLAN')}}catch(e){}next()}};x.ontimeout=x.onerror=function(){next()};try{x.send()}catch(e){next()}}"
                    + "if(list.length===0){RouterBridge.scanResult(finish());return}next();return 'started';})()";
                router.evaluateJavascript(js, value -> {
                    // Result is delivered asynchronously through scanResult().
                });
            });
        }

        @JavascriptInterface public void scanResult(String payload) {
            runOnUiThread(() -> {
                if (router == null || payload == null) return;
                try {
                    org.json.JSONObject page = new org.json.JSONObject(payload);
                    org.json.JSONArray devices = page.optJSONArray("devices");
                    if (devices == null) devices = new org.json.JSONArray();
                    if (devices.length() == 0) {
                        String msg = page.optBoolean("loginRequired")
                            ? "صفحة الراوتر تطلب تسجيل الدخول. سجّل الدخول داخل نفس الصفحة ثم أعد الفحص."
                            : "لم تُكتشف أجهزة في صفحات الراوتر المتاحة. لم يتم حذف أو تغيير أي جهاز محفوظ.";
                        android.widget.Toast.makeText(RouterActivity.this, msg, android.widget.Toast.LENGTH_LONG).show();
                        return;
                    }
                    Intent result = new Intent();
                    result.putExtra("router_text", page.optString("text", ""));
                    result.putExtra("router_devices", devices.toString());
                    result.putExtra("router_report", payload);
                    result.putExtra("router_scan_note", "تم فحص " + page.optInt("checkedPages", 1) + " صفحة واستخراج " + devices.length() + " جهاز.");
                    setResult(RESULT_OK, result);
                    finish();
                } catch (Exception e) {
                    android.widget.Toast.makeText(RouterActivity.this, "تعذر تحليل نتيجة فحص الراوتر.", android.widget.Toast.LENGTH_LONG).show();
                }
            });
        }

'''
s = s[:start] + method + s[end:]
router.write_text(s, encoding="utf-8")

gradle = ROOT / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g, a = re.subn(r"versionCode\s+\d+", "versionCode 72", g, count=1)
g, b = re.subn(r"versionName\s+'[^']+'", "versionName '1.12.5'", g, count=1)
if a != 1 or b != 1:
    raise SystemExit("Could not update version metadata")
gradle.write_text(g, encoding="utf-8")
print("v1.12.5 same-WebView authenticated page crawler patch applied")
