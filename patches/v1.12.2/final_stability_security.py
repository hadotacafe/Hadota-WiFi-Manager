from pathlib import Path
import re

ROOT = Path("source/Hadota-WiFi-Manager-Android")
checks = []

def edit(path, old, new, label):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    if new in s:
        checks.append((label, "already applied"))
        return
    if old not in s:
        raise SystemExit(f"PATCH_TARGET_NOT_FOUND: {label}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    checks.append((label, "patched"))

edit("app/src/main/assets/index.html",
"""  }else{
   Object.assign(prev,d);
   // Preserve the user's existing classification and display name.
   if(!prev.group)prev.group='unassigned';
  }
  
  prev.name=prev.name||d.name||'جهاز متصل';""",
"""  }else{
   // Router refreshes are observations, not edits: preserve user-managed fields.
   const savedName=prev.name, savedGroup=prev.group, savedNotes=prev.notes, savedRole=prev.role;
   Object.assign(prev,d);
   prev.name=savedName||d.name||'جهاز متصل';
   prev.group=savedGroup||'unassigned';
   if(savedNotes!==undefined)prev.notes=savedNotes;
   if(savedRole!==undefined)prev.role=savedRole;
  }
  if(!prev.group)prev.group='unassigned';
  prev.name=prev.name||d.name||'جهاز متصل';""", "preserve-inventory-classification")

p = ROOT / "app/src/main/java/com/hadota/wifimanager/MainActivity.java"
s = p.read_text(encoding="utf-8")
old = """                if (u.startsWith("hadota://capture")) { captureRouterPage(); return true; }
                return false;"""
new = """                if (u.startsWith("hadota://capture")) { captureRouterPage(); return true; }
                android.net.Uri uri = request.getUrl();
                if ("file".equalsIgnoreCase(uri.getScheme()) && "android_asset".equals(uri.getHost())
                        && "/index.html".equals(uri.getPath())) return false;
                if ("about".equalsIgnoreCase(uri.getScheme())) return false;
                return true;"""
if new not in s:
    if old not in s: raise SystemExit("PATCH_TARGET_NOT_FOUND: main-webview-navigation-guard")
    s = s.replace(old, new, 1)
    checks.append(("main-webview-navigation-guard", "patched"))
else: checks.append(("main-webview-navigation-guard", "already applied"))
s = s.replace("var source=(/lan/i.test(location.href+' '+document.title)?'LAN':'WLAN');",
              "var source=(/(^|[^a-z])lan([^a-z]|$)/i.test(location.href+' '+document.title)?'LAN':'WLAN');")
s = s.replace('String source = (pageUrl.contains("lan") || pageText.toLowerCase(java.util.Locale.ROOT).contains("lan client status")) ? "LAN" : "WLAN";',
              'String source = (java.util.regex.Pattern.compile("(^|[^a-z])lan([^a-z]|$)", java.util.regex.Pattern.CASE_INSENSITIVE).matcher(pageUrl + " " + pageText).find()) ? "LAN" : "WLAN";')
p.write_text(s, encoding="utf-8")

p = ROOT / "app/src/main/java/com/hadota/wifimanager/RouterActivity.java"
s = p.read_text(encoding="utf-8")
old = """            @Override public void onPageFinished(WebView view, String url) {
                view.evaluateJavascript("""
new = """            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                android.net.Uri uri = request.getUrl();
                String host = uri == null ? null : uri.getHost();
                return host == null || !host.equalsIgnoreCase(gateway);
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, String url) {
                android.net.Uri uri = android.net.Uri.parse(url);
                String host = uri.getHost();
                return host == null || !host.equalsIgnoreCase(gateway);
            }
            @Override public void onPageFinished(WebView view, String url) {
                String host = url == null ? null : android.net.Uri.parse(url).getHost();
                if (host == null || !host.equalsIgnoreCase(gateway)) return;
                view.evaluateJavascript("""
if new not in s:
    if old not in s: raise SystemExit("PATCH_TARGET_NOT_FOUND: router-webview-navigation-guard")
    s = s.replace(old, new, 1)
    checks.append(("router-webview-navigation-guard", "patched"))
else: checks.append(("router-webview-navigation-guard", "already applied"))
s = s.replace("/lan/i.test(url+' '+title)?'LAN':'WLAN'", "/(^|[^a-z])lan([^a-z]|$)/i.test(url+' '+title)?'LAN':'WLAN'")
s = s.replace("/lan/i.test(href+' '+title)?'LAN':'WLAN'", "/(^|[^a-z])lan([^a-z]|$)/i.test(href+' '+title)?'LAN':'WLAN'")
p.write_text(s, encoding="utf-8")

for label, status in checks:
    print(f"{status}: {label}")
