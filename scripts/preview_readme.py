"""Render the profile README exactly as GitHub would, and screenshot it.

Uses GitHub's own markdown pipeline (POST /markdown) so the HTML matches what
github.com produces, then renders it with GitHub's color tokens in both themes.
Remote assets are inlined as data URIs so that prefers-color-scheme <picture>
elements resolve offline, and so a stale CDN copy cannot mask a broken icon.

Usage:  python scripts/preview_readme.py [README.md]
Output: README-preview.png  (+ _preview_light.png / _preview_dark.png)
"""

from __future__ import annotations

import base64
import concurrent.futures
import hashlib
import json
import pathlib
import re
import subprocess
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTEXT = "himanchalkaushale/himanchalkaushale"
CACHE = ROOT / "_asset_cache"

THEMES = {
    "light": dict(bg="#ffffff", fg="#1f2328", link="#0969da"),
    "dark": dict(bg="#0d1117", fg="#e6edf3", link="#4493f8"),
}

TEMPLATE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<style>
  html,body{margin:0;padding:0}
  body{font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;
       background:BG;color:FG;padding:32px 28px;box-sizing:border-box}
  a{color:LINK;text-decoration:none}
  a:hover{text-decoration:underline}
  img{max-width:100%;vertical-align:middle}
  [align=center]{text-align:center}
  [align=left]{text-align:left}
  ul{padding-left:2em;margin:0}
  li{margin:8px 0}
  h1{margin:0 0 8px}
  h3{margin:22px 0 6px;font-size:1.1em}
  p{margin:0 0 10px}
</style></head><body>BODY</body></html>"""


def gh_markdown(md: str) -> str:
    payload = {"text": md, "mode": "gfm", "context": CONTEXT}
    tmp = ROOT / "_payload.json"
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    try:
        r = subprocess.run(["gh", "api", "-X", "POST", "markdown", "--input", str(tmp)],
                           capture_output=True, text=True, encoding="utf-8")
    finally:
        tmp.unlink(missing_ok=True)
    if not r.stdout.strip():
        raise RuntimeError("markdown render failed: " + (r.stderr or "")[:300])
    return r.stdout.strip()


def _localize(url: str) -> str:
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    blob, ctype = CACHE / f"{key}.bin", CACHE / f"{key}.ct"
    if blob.exists():
        data, mime = blob.read_bytes(), ctype.read_text()
    else:
        import urllib.request
        try:
            resp = urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30)
            data, mime = resp.read(), resp.headers.get("Content-Type", "application/octet-stream")
            blob.write_bytes(data)
            ctype.write_text(mime)
        except Exception:
            return url
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def inline_assets(html: str) -> str:
    urls = sorted(set(re.findall(r'(?:src|srcset)="(https://[^"]+)"', html)))
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        mapping = dict(zip(urls, ex.map(_localize, urls)))
    for url, local in mapping.items():
        html = html.replace(url, local)
    print(f"inlined {len(mapping)} remote assets")
    return html


def uri(p: pathlib.Path) -> str:
    return "file:///" + str(p.resolve()).replace("\\", "/")


def main() -> int:
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "README.md"
    body = inline_assets(gh_markdown(target.read_text(encoding="utf-8")))

    paths = {}
    for name, cfg in THEMES.items():
        html = (TEMPLATE.replace("BG", cfg["bg"]).replace("FG", cfg["fg"])
                        .replace("LINK", cfg["link"]).replace("BODY", body))
        p = ROOT / f"_preview_{name}.html"
        p.write_text(html, encoding="utf-8")
        paths[name] = p

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for name, p in paths.items():
            page = browser.new_page(viewport={"width": 880, "height": 1200},
                                    device_scale_factor=2, color_scheme=name)
            page.goto(uri(p), wait_until="networkidle")
            page.evaluate("""() => Promise.all([...document.images].filter(i => !i.complete)
                             .map(i => new Promise(r => { i.onload = i.onerror = r })))""")
            page.wait_for_timeout(2000)
            broken = page.evaluate(
                "() => [...document.images].filter(i => !i.naturalWidth).map(i => i.alt || i.src)")
            print(f"{name}: {len(broken)} broken images")
            for b in broken:
                print("   !", str(b)[:100])
            page.screenshot(path=str(ROOT / f"_preview_{name}.png"), full_page=True)
            page.close()

        sheet = f"""<!doctype html><html><head><meta charset="utf-8"><style>
        body{{margin:0;padding:20px;background:#30363d;font:13px -apple-system,Segoe UI,sans-serif}}
        .row{{display:flex;gap:20px;align-items:flex-start}}
        .cell{{flex:1;border-radius:10px;overflow:hidden;box-shadow:0 4px 18px rgba(0,0,0,.45)}}
        .cap{{padding:10px 16px;color:#fff;font-weight:700;letter-spacing:.08em;font-size:11px}}
        iframe{{width:100%;height:1180px;border:0;display:block}}
        </style></head><body><div class="row">
        <div class="cell"><div class="cap" style="background:#57606a">LIGHT MODE</div>
          <iframe src="{uri(paths['light'])}"></iframe></div>
        <div class="cell"><div class="cap" style="background:#010409">DARK MODE</div>
          <iframe src="{uri(paths['dark'])}"></iframe></div>
        </div></body></html>"""
        sheet_path = ROOT / "_sheet.html"
        sheet_path.write_text(sheet, encoding="utf-8")
        sp = browser.new_page(viewport={"width": 1460, "height": 1300}, device_scale_factor=1.5)
        sp.goto(uri(sheet_path), wait_until="networkidle")
        sp.wait_for_timeout(3500)
        sp.screenshot(path=str(ROOT / "README-preview.png"), full_page=True)
        print("wrote README-preview.png")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
