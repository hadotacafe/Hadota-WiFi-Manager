from pathlib import Path
import base64
root=Path("source/Hadota-WiFi-Manager-Android")
p=root/"app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
g=root/"app/build.gradle"
s=p.read_text()
if "recordNetworkEvent(String payload)" not in s:
 js="""(function(){function hook(w){try{if(!w||!w.document||w.__hadotaProbe)return;w.__hadotaProbe=1;function url(v){try{var u=new URL(v,w.location.href);if(u.host!==w.location.host)return "";var q=[];u.searchParams.forEach(function(_,k){q.push(encodeURIComponent(k)+"=[redacted]")});return u.pathname+(q.length?"?"+q.join("&"):"")}catch(e){return String(v||"").split("?")[0]}}function cat(v){v=(v||"").toLowerCase();return /qos|bandwidth|traffic|queue|rate.?limit/.test(v)?"QOS":/filter|parental|blacklist|whitelist|mac.?acl|access.?control/.test(v)?"FILTER":/dhcp|client|device|host|arp|wlan|wireless|lan/.test(v)?"DEVICES":"OTHER"}function emit(o){try{if(w.RouterBridge)w.RouterBridge.recordNetworkEvent(JSON.stringify(o))}catch(e){}}if(w.fetch){var f=w.fetch;w.fetch=function(i,n){var u=url(typeof i==="string"?i:i&&i.url),m=((n&&n.method)||(i&&i.method)||"GET").toUpperCase(),t=Date.now(),r=f.apply(this,arguments);r.then(function(x){var o={kind:"fetch",method:m,url:u,category:cat(u),status:x.status,contentType:x.headers.get("content-type")||"",elapsedMs:Date.now()-t,time:new Date().toISOString()};if(/json/i.test(o.contentType))x.clone().text().then(function(z){try{o.responseKeys=Object.keys(JSON.parse(z)).slice(0,40)}catch(e){}emit(o)});else emit(o)}).catch(function(){});return r}}if(w.XMLHttpRequest){var X=w.XMLHttpRequest,op=X.prototype.open,se=X.prototype.send;X.prototype.open=function(m,u){this.__h={method:String(m||"GET").toUpperCase(),url:url(u),category:cat(url(u)),t:Date.now()};return op.apply(this,arguments)};X.prototype.send=function(){var x=this;x.addEventListener("loadend",function(){try{var a=x.__h||{},o={kind:"xhr",method:a.method,url:a.url,category:a.category,status:x.status,contentType:x.getResponseHeader("content-type")||"",elapsedMs:Date.now()-(a.t||Date.now()),time:new Date().toISOString()};try{var j=JSON.parse(x.responseText);o.responseKeys=Object.keys(j).slice(0,40)}catch(e){}emit(o)}catch(e){}},{once:true});return se.apply(this,arguments)}}try{Array.from(w.document.forms).forEach(function(f){f.addEventListener("submit",function(){emit({kind:"form",method:(f.method||"GET").toUpperCase(),url:url(f.action||w.location.href),category:cat(f.action),fieldNames:Array.from(f.elements).map(function(e){return e.name}).filter(Boolean),time:new Date().toISOString()})},true)})}catch(e){}}catch(e){}}hook(window);try{for(var i=0;i<frames.length;i++)hook(frames[i])}catch(e){}})();"""
 b64=base64.b64encode(js.encode()).decode()
 s=s.replace("    private boolean triedHttpFallback = false;","    private boolean triedHttpFallback = false;\n    private final org.json.JSONArray networkEvents = new org.json.JSONArray();")
 needle="                view.evaluateJavascript(\"(function(){if(!document.getElementById('hadotaScanBtn'))"
 if needle not in s: raise SystemExit("page injection anchor missing")
 s=s.replace(needle,"                installNetworkProbe();\n"+needle,1)
 s=s.replace("        android.widget.LinearLayout.LayoutParams nativeParams =",'''        android.widget.Button nativeTrace = new android.widget.Button(this);
        nativeTrace.setText("سجل أوامر الراوتر"); nativeTrace.setAllCaps(false);
        nativeTrace.setOnClickListener(v -> showNetworkTrace());
        android.widget.LinearLayout.LayoutParams nativeParams =''',1)
 s=s.replace("        nativeToolbar.addView(nativeBack, nativeParams);","        nativeToolbar.addView(nativeBack, nativeParams);\n        nativeToolbar.addView(nativeTrace, nativeParams);",1)
 marker="    private class RouterBridge {"
 methods='''    private void installNetworkProbe() {
        if (router == null) return;
        String js = "try{eval(new TextDecoder().decode(Uint8Array.from(atob(" + org.json.JSONObject.quote("''' + b64 + '''") + "),c=>c.charCodeAt(0)))}catch(e){}";
        router.evaluateJavascript(js, null);
    }
    private void showNetworkTrace() {
        if (router == null) return;
        synchronized (networkEvents) {
            android.widget.EditText box = new android.widget.EditText(this);
            org.json.JSONObject report = new org.json.JSONObject();
            try { report.put("router", gateway); report.put("events", new org.json.JSONArray(networkEvents.toString())); report.put("note", "Read-only metadata; credentials, cookies, tokens and field values are not collected."); } catch(Exception ignored) {}
            String data = report.toString(); box.setText(data); box.setTextIsSelectable(true);
            new android.app.AlertDialog.Builder(this).setTitle("سجل أوامر الراوتر — قراءة فقط").setView(box)
                .setPositiveButton("نسخ التقرير", (d,w) -> { android.content.ClipboardManager cm=(android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE); cm.setPrimaryClip(android.content.ClipData.newPlainText("Hadota Router Trace",data)); })
                .setNegativeButton("إغلاق",null).show();
        }
    }

'''
 s=s.replace(marker,methods+marker,1)
 bridge="        @JavascriptInterface public void scanAll() {"
 methods2='''        @JavascriptInterface public void recordNetworkEvent(String payload) {
            if(payload==null||payload.length()>12000)return;
            try { org.json.JSONObject e=new org.json.JSONObject(payload); synchronized(networkEvents){if(networkEvents.length()>=300)networkEvents.remove(0);networkEvents.put(e);} } catch(Exception ignored) {}
        }
'''
 s=s.replace(bridge,methods2+bridge,1)
 p.write_text(s)
b=g.read_text().replace("versionCode 75","versionCode 76").replace("versionName '1.12.8'","versionName '1.12.9'")
g.write_text(b)
print("Router API trace bridge v1.12.9 applied")
