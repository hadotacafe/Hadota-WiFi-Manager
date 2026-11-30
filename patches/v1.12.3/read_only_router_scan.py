from pathlib import Path
p=Path("source/Hadota-WiFi-Manager-Android/app/src/main/java/com/hadota/wifimanager/RouterActivity.java")
s=p.read_text(encoding='utf-8')
start=s.index('        @JavascriptInterface public void scanAll() {')
end=s.index('        @JavascriptInterface public void captureLive() {', start)
new='''        @JavascriptInterface public void scanAll() {
            runOnUiThread(() -> {
                if (router == null) return;
                final String js = """
                    (function(){
                      const pages=[],devices=[],keys=new Set(),errors=[];
                      const ipRx=/(?:^|[^0-9])((?:192[.]168|10|172[.](?:1[6-9]|2[0-9]|3[01]))[.][0-9]{1,3}[.][0-9]{1,3})(?:$|[^0-9])/;
                      const macRx=/([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})/i;
                      const clean=v=>String(v||'').replace(/\\s+/g,' ').trim();
                      const docs=[document],seenWindows=new Set();
                      function walk(w){try{for(let i=0;i<w.frames.length;i++){const f=w.frames[i];if(seenWindows.has(f))continue;seenWindows.add(f);try{if(f.document&&f.document.documentElement){docs.push(f.document);walk(f)}}catch(e){errors.push('frame:'+String(e).slice(0,100))}}}catch(e){errors.push('frames:'+String(e).slice(0,100))}}
                      walk(window);
                      function add(vals,href,title){
                        const line=vals.map(clean).filter(Boolean).join(' | '),im=line.match(ipRx);if(!im)return;
                        const ip=im[1],mm=line.match(macRx),mac=mm?mm[1].replace(/-/g,':').toLowerCase():'';
                        const key=mac||ip;if(keys.has(key))return;keys.add(key);
                        const name=vals.map(clean).find(v=>v&&v!==ip&&(!mac||v.toLowerCase()!==mac)&&!/^(ip address|mac address|host name|device name|online|connected|active|wlan|lan|yes|no)$/i.test(v))||'جهاز متصل';
                        devices.push({name,ip,mac,source:/(^|[^a-z])lan([^a-z]|$)/i.test(href+' '+title)?'LAN':'WLAN',group:'unassigned'});
                      }
                      function expand(){
                        for(const d of docs){try{
                          const els=[...d.querySelectorAll('body *')].filter(e=>e.children.length<4&&/^(wlan|lan)\\s+client\\s+status$/i.test(clean(e.innerText||e.textContent)));
                          for(const e of els){const t=e.closest('a,button,[onclick],[role=button],summary')||e;try{t.click()}catch(x){}}
                          for(const e of d.querySelectorAll('details:not([open])>summary'))try{e.click()}catch(x){}
                        }catch(e){errors.push('expand:'+String(e).slice(0,100))}}
                      }
                      expand();
                      const fresh=[document];seenWindows.clear();
                      (function again(w){try{for(let i=0;i<w.frames.length;i++){const f=w.frames[i];if(seenWindows.has(f))continue;seenWindows.add(f);try{if(f.document&&f.document.documentElement){fresh.push(f.document);again(f)}}catch(e){}}}catch(e){}})(window);
                      for(const d of fresh){try{
                        const href=d.location?d.location.href:location.href,title=d.title||'';
                        const rows=[...d.querySelectorAll('table tr')];
                        rows.forEach(r=>add([...r.querySelectorAll('th,td')].map(c=>c.innerText||c.textContent),href,title));
                        const lines=(d.body?.innerText||'').split(/\\n+/).map(clean).filter(Boolean);
                        lines.forEach((line,i)=>{if(ipRx.test(line))add(lines.slice(Math.max(0,i-2),Math.min(lines.length,i+3)),href,title)});
                        pages.push({url:href,title,rows:rows.length,text:(d.body?.innerText||'').slice(0,3500)});
                      }catch(e){errors.push('document:'+String(e).slice(0,120))}}
                      return {origin:location.origin,currentUrl:location.href,currentTitle:document.title,currentPageAuthenticated:!document.querySelector('input[type=password],input[name*=pass i],input[id*=pass i]'),pages,devices,errors,scannedAt:new Date().toISOString()};
                    })()
                    """;
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> router.evaluateJavascript(js, value -> {
                    if (router == null) return;
                    router.evaluateJavascript("(function(){var x=document.getElementById('hadotaScanBtn');if(x){x.disabled=false;x.dataset.busy='0';x.textContent='فحص بيانات الراوتر'}return true})()", null);
                    String raw = value == null ? "null" : value;
                    try {
                        if (raw == null || raw.trim().isEmpty() || "null".equals(raw.trim())) {
                            throw new org.json.JSONException("WebView returned null; page script did not return a scan object");
                        }
                        Object decoded = new org.json.JSONTokener(raw).nextValue();
                        org.json.JSONObject scan;
                        if (decoded instanceof org.json.JSONObject) {
                            scan = (org.json.JSONObject) decoded;
                        } else if (decoded instanceof String) {
                            scan = new org.json.JSONObject((String) decoded);
                        } else {
                            throw new org.json.JSONException("Unexpected WebView result type: " + decoded.getClass().getSimpleName() + "; raw=" + raw.substring(0, Math.min(raw.length(), 180)));
                        }
                        org.json.JSONArray found = scan.optJSONArray("devices");
                        if (found == null) found = new org.json.JSONArray();
                        org.json.JSONArray scannedPages = scan.optJSONArray("pages");
                        int pageCount = scannedPages == null ? 0 : scannedPages.length();
                        String note = found.length() > 0
                            ? "تم فحص " + pageCount + " صفحة. الأجهزة المكتشفة: " + found.length()
                            : "تم فحص " + pageCount + " صفحة ولم تُكتشف أجهزة. افتح WLAN Client Status أو LAN Client Status داخل الراوتر ثم أعد الفحص.";
                        Intent result = new Intent();
                        result.putExtra("router_report", scan.toString());
                        result.putExtra("router_devices", found.toString());
                        result.putExtra("router_text", scan.optString("currentTitle", "") + "\\n" + scan.optString("currentUrl", ""));
                        result.putExtra("router_scan_note", note);
                        setResult(RESULT_OK, result);
                        finish();
                    } catch (Exception e) {
                        String detail = e.getClass().getSimpleName() + ": " + String.valueOf(e.getMessage());
                        android.util.Log.e("HadotaRouterScan", "WebView scan result parse failed; raw=" + raw, e);
                        android.widget.Toast.makeText(RouterActivity.this, "فشل تحليل نتيجة الفحص: " + detail, android.widget.Toast.LENGTH_LONG).show();
                    }
                }), 700);
            });
        }

'''
s=s[:start]+new+s[end:]
p.write_text(s,encoding='utf-8')
print('patched scanAll')
