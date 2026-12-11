#!/usr/bin/env python3
"""Freeze the current app as an old version you can still open.

Usage:  python3 tools/freeze.py 1.0

Copies the live app (repo root) into versions/v1.0/ and changes the copy so it
can never touch the real app:
  * Its data lives under its own keys ("tst-v1.0:tst-data" etc.). On first open
    it starts with a copy of your real tasks; nothing it does reaches the real ones.
  * It has no service worker and no install manifest, so it can't replace or
    clear the real app's offline copy.
  * A bar at the top says which version it is and links back to the current app.
Then it adds the version to versions/index.html.
"""
import pathlib, re, shutil, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
ver = sys.argv[1].lstrip("v") if len(sys.argv) > 1 else sys.exit(__doc__)
if not re.fullmatch(r"\d+\.\d+", ver):
    sys.exit("Version must look like 1.0 or 1.1")
dest = ROOT / "versions" / f"v{ver}"
if dest.exists():
    sys.exit(f"{dest} already exists. Frozen versions are never overwritten.")

html = (ROOT / "index.html").read_text()

def swap(old, new, required=True):
    global html
    n = html.count(old)
    if n != 1 and required:
        sys.exit(f"Expected exactly one {old!r} in index.html, found {n}")
    html = html.replace(old, new)

prefix = f"tst-v{ver}:"
shim = f"""<script>
// Frozen copy of version {ver}: every "tst-" key is stored under "{prefix}" so this copy
// never reads or writes the real app's data. First open starts from a copy of the real tasks.
(function () {{
  const P = "{prefix}", S = Storage.prototype, g = S.getItem, s = S.setItem, r = S.removeItem;
  const k = x => (String(x).startsWith("tst-") ? P + x : x);
  S.getItem = function (x) {{ return g.call(this, k(x)); }};
  S.setItem = function (x, v) {{ return s.call(this, k(x), v); }};
  S.removeItem = function (x) {{ return r.call(this, k(x)); }};
  window.copyRealTasks = function () {{
    const live = g.call(localStorage, "tst-data");
    if (live !== null) s.call(localStorage, P + "tst-data", live); else r.call(localStorage, P + "tst-data");
  }};
  if (g.call(localStorage, P + "tst-data") === null) window.copyRealTasks();
}})();
</script>
"""
bar = f"""<div class="oldbar">
  <span><b>Old Version {ver}</b> · practice copy, your real tasks are safe</span>
  <span><button onclick="if(confirm('Replace this copy\\'s tasks with your current real tasks?')){{copyRealTasks();location.reload();}}">Copy Real Tasks</button>
  <a href="../">All Versions</a> <a href="../../">Current App</a></span>
</div>
<style>
  .oldbar {{ position:sticky; top:0; z-index:50; margin:calc(-16px - env(safe-area-inset-top)) -16px 12px; padding:calc(env(safe-area-inset-top) + 8px) 16px 8px;
            background:#f4d35e; color:#1f3a5f; font-size:13px; display:flex; flex-wrap:wrap; gap:4px 12px; justify-content:space-between; align-items:center; }}
  .oldbar a, .oldbar button {{ color:#1f3a5f; font-weight:700; text-decoration:underline; font-size:13px; padding:0; margin-left:8px; }}
</style>
"""

swap("<title>Time Since Timer</title>", f"<title>Time Since Timer v{ver} (old)</title>\n" + shim)
swap('<link rel="manifest" href="manifest.webmanifest">\n', "")
swap("<body>\n", "<body>\n" + bar)
swap('if ("serviceWorker" in navigator) {', "if (false) { // no service worker in frozen copies")
html = re.sub(r'\s*<!-- versions-link -->.*?<!-- /versions-link -->', "", html, flags=re.S)

dest.mkdir(parents=True)
(dest / "index.html").write_text(html)
for f in ["apple-touch-icon.png", "icon-192.png", "icon-512.png"]:
    shutil.copy(ROOT / f, dest / f)

# Add to the versions list (newest first).
idx = ROOT / "versions" / "index.html"
page = idx.read_text()
row = f'  <li><a href="v{ver}/">Version {ver}</a> <span>frozen {datetime.date.today():%b %-d, %Y}</span></li>\n'
page = page.replace("<!-- list -->\n", "<!-- list -->\n" + row, 1)
idx.write_text(page)
print(f"Frozen version {ver} at versions/v{ver}/")
