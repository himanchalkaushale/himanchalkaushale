"""Build a single, self-contained preview page for the profile README.

The output (README-preview.html) opens straight from disk with no server and no
network access: the markdown is rendered by GitHub's own pipeline, and every
remote image is inlined as a data URI, so the prefers-color-scheme <picture>
elements resolve correctly even offline.

Usage:  python scripts/build_preview_page.py [README.md]
Output: README-preview.html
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

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTEXT = "himanchalkaushale/himanchalkaushale"
CACHE = ROOT / "_asset_cache"
OUT = ROOT / "README-preview.html"


def gh_markdown(md: str) -> str:
    """Render markdown exactly as github.com would."""
    payload = {"text": md, "mode": "gfm", "context": CONTEXT}
    tmp = ROOT / "_payload.json"
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    try:
        r = subprocess.run(
            ["gh", "api", "-X", "POST", "markdown", "--input", str(tmp)],
            capture_output=True, text=True, encoding="utf-8",
        )
    finally:
        tmp.unlink(missing_ok=True)
    if not r.stdout.strip():
        raise RuntimeError("markdown render failed: " + (r.stderr or "")[:300])
    return r.stdout.strip()


def find_urls(html: str) -> list[str]:
    """Every remote URL referenced by an img/source element."""
    urls = set(re.findall(r'(?:src|srcset)="(https?://[^"]+)"', html))
    # camo-proxied URLs from GitHub's renderer point at the canonical source
    for canon in re.findall(r'data-canonical-src="(https?://[^"]+)"', html):
        urls.add(canon)
    return sorted(urls)


def fetch(url: str) -> tuple[str, str | None]:
    """Download an asset, cached on disk. Returns (url, data_uri | None)."""
    import urllib.request

    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    blob, ctype = CACHE / f"{key}.bin", CACHE / f"{key}.ct"
    if blob.exists():
        data, mime = blob.read_bytes(), ctype.read_text()
    else:
        try:
            resp = urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
                timeout=30,
            )
            data, mime = resp.read(), resp.headers.get("Content-Type", "application/octet-stream")
            blob.write_bytes(data)
            ctype.write_text(mime)
        except Exception:
            return url, None
    return url, f"data:{mime};base64," + base64.b64encode(data).decode()


def inline_assets(html: str) -> tuple[str, list[str]]:
    urls = find_urls(html)
    failed: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        for url, data_uri in ex.map(fetch, urls):
            if data_uri is None:
                failed.append(url)
                continue
            html = html.replace(url, data_uri)
    return html, failed


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>README preview - Himanchal Kaushale</title>
<style>
  :root {
    --bg: #ffffff; --fg: #1f2328; --muted: #59636e;
    --link: #0969da; --border: #d1d9e0; --chip: #f6f8fa;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #0d1117; --fg: #e6edf3; --muted: #9198a1;
      --link: #4493f8; --border: #3d444d; --chip: #151b23;
    }
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--bg); color: var(--fg);
    font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  }
  .bar {
    position: sticky; top: 0; z-index: 10; display: flex; align-items: center; gap: 12px;
    padding: 10px 20px; background: var(--chip);
    border-bottom: 1px solid var(--border);
    font-size: 13px; color: var(--muted);
  }
  .bar strong { color: var(--fg); font-weight: 600; }
  .bar .spacer { flex: 1; }
  .bar button {
    font: inherit; font-size: 12px; cursor: pointer;
    padding: 5px 12px; border-radius: 6px;
    border: 1px solid var(--border); background: var(--bg); color: var(--fg);
  }
  .bar button:hover { border-color: var(--muted); }
  .wrap { max-width: 900px; margin: 0 auto; padding: 32px 24px 80px; }
  a { color: var(--link); text-decoration: none; }
  a:hover { text-decoration: underline; }
  img { max-width: 100%; vertical-align: middle; border-style: none; }
  [align="center"] { text-align: center; }
  [align="left"] { text-align: left; }
  [align="right"] { text-align: right; }
  ul { padding-left: 2em; margin: 0 0 16px; }
  li { margin: 8px 0; }
  h1 { margin: 0 0 8px; font-size: 2em; }
  h3 { margin: 24px 0 6px; font-size: 1.15em; }
  p { margin: 0 0 12px; }
  strong { font-weight: 600; }
  /* the icon rows: tighten the gaps GitHub leaves between inline images */
  p[align="left"] > a > img,
  p[align="left"] > picture > img { margin: 0 2px; }
</style>
</head>
<body>
<div class="bar">
  <strong>README preview</strong>
  <span>__SUMMARY__</span>
  <span class="spacer"></span>
  <button id="theme" type="button">Toggle light / dark</button>
</div>
<div class="wrap">
__BODY__
</div>
<script>
  // override the OS preference so both themes can be inspected on one machine
  var btn = document.getElementById('theme');
  var forced = null;
  btn.addEventListener('click', function () {
    forced = forced === 'dark' ? 'light' : 'dark';
    var css = forced === 'dark'
      ? '--bg:#0d1117;--fg:#e6edf3;--muted:#9198a1;--link:#4493f8;--border:#3d444d;--chip:#151b23'
      : '--bg:#ffffff;--fg:#1f2328;--muted:#59636e;--link:#0969da;--border:#d1d9e0;--chip:#f6f8fa';
    document.documentElement.setAttribute('style', css);
    document.documentElement.setAttribute('data-theme', forced);
  });
</script>
</body>
</html>
"""


def main() -> int:
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "README.md"
    md = target.read_text(encoding="utf-8")
    body = gh_markdown(md)
    body, failed = inline_assets(body)

    if failed:
        print(f"warning: {len(failed)} asset(s) could not be inlined and will need network:")
        for u in failed:
            print("   !", u[:110])

    # a compact summary line for the header
    summary = (
        f"{len(md):,} chars &middot; "
        f"{md.count('<picture>')} dark-mode variants &middot; "
        f"{md.count('<img')} images"
    )
    page = PAGE.replace("__BODY__", body).replace("__SUMMARY__", summary)
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.name} ({len(page):,} chars, self-contained)")
    return 0


if __name__ == "__main__":
    sys.exit(main())