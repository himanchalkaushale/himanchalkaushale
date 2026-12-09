"""Post-process the raw GitHub Profile README Generator output.

The upstream generator emits markup that breaks in three ways:

  1. Six icons (rust, express, flask, nextjs, pandas, bash) are pure/near black
     and vanish entirely against GitHub's dark canvas (#0d1117).
  2. The tech "wall" is one ungrouped <p> of 32 icons - a flat blob with no
     hierarchy, which scales badly as the list grows.
  3. The subtitle is an <h3>, so ~60 words render as solid heavy bold text.

Fixes:
  1. Wrap the affected icons in <picture> + prefers-color-scheme: dark, using
     Simple Icons' white variant. GitHub supports themed images natively.
  2. Split the wall into labelled groups (Languages / Frontend / ...).
  3. Demote the subtitle to a normal-weight <p>.

Also repairs dead icon URLs and swaps stats-card hosts whose free tiers are
down or unreliable. Idempotent: re-running is a no-op.
"""

from __future__ import annotations

import re
import urllib.parse

# --- dead icon URLs the generator still ships -------------------------------
DEVICON = "https://raw.githubusercontent.com/devicons/devicon/master/icons"

# -wordmark variants embed dark-grey text that disappears on a dark canvas.
# The icon-only files are clean at 40px anyway, so drop the wordmarks.
URL_FIXES = {
    "icons/rust/rust-plain.svg": "icons/rust/rust-original.svg",
    # aws: the dark-grey "aws" wordmark vanishes on a dark canvas; the plain
    # variant is the orange logo and reads in both themes.
    f"{DEVICON}/amazonwebservices/amazonwebservices-original-wordmark.svg":
        f"{DEVICON}/amazonwebservices/amazonwebservices-plain.svg",
    f"{DEVICON}/amazonwebservices/amazonwebservices-original.svg":
        f"{DEVICON}/amazonwebservices/amazonwebservices-plain.svg",
    f"{DEVICON}/android/android-original-wordmark.svg":
        f"{DEVICON}/android/android-original.svg",
    f"{DEVICON}/docker/docker-original-wordmark.svg":
        f"{DEVICON}/docker/docker-original.svg",
    f"{DEVICON}/mongodb/mongodb-original-wordmark.svg":
        f"{DEVICON}/mongodb/mongodb-original.svg",
    f"{DEVICON}/postgresql/postgresql-original-wordmark.svg":
        f"{DEVICON}/postgresql/postgresql-original.svg",
    f"{DEVICON}/redis/redis-original-wordmark.svg":
        f"{DEVICON}/redis/redis-original.svg",
    f"{DEVICON}/nodejs/nodejs-original-wordmark.svg":
        f"{DEVICON}/nodejs/nodejs-original.svg",
    f"{DEVICON}/express/express-original-wordmark.svg":
        f"{DEVICON}/express/express-original.svg",
    f"{DEVICON}/css3/css3-original-wordmark.svg":
        f"{DEVICON}/css3/css3-original.svg",
    f"{DEVICON}/html5/html5-original-wordmark.svg":
        f"{DEVICON}/html5/html5-original.svg",
    f"{DEVICON}/react/react-original-wordmark.svg":
        f"{DEVICON}/react/react-original.svg",
    "https://www.vectorlogo.zone/logos/pocoo_flask/pocoo_flask-icon.svg":
        f"{DEVICON}/flask/flask-original.svg",
    "https://cdn.worldvectorlogo.com/logos/nextjs-2.svg":
        f"{DEVICON}/nextjs/nextjs-original.svg",
}

# --- stats hosts: free tiers that are down / decommissioned ----------------
HOST_FIXES = {
    "https://github-readme-streak-stats.herokuapp.com/?user=":
        "https://streak-stats.demolab.com/?user=",
    "https://github-readme-stats.vercel.app/api/top-langs?username=himanchalkaushale"
    "&show_icons=true&locale=en&layout=compact":
        "https://github-profile-summary-cards.vercel.app/api/cards/most-commit-language"
        "?username=himanchalkaushale&theme=default",
    "https://github-readme-stats.vercel.app/api?username=himanchalkaushale"
    "&show_icons=true&locale=en":
        "https://github-profile-summary-cards.vercel.app/api/cards/stats"
        "?username=himanchalkaushale&theme=default",
}

# --- icons that are invisible on a dark background ------------------------
# Measured mean luminance over opaque pixels was <= 27/255 for each of these.
# Simple Icons ships a white variant that reads correctly on #0d1117.
DARK_VARIANT = {
    "rust": "rust",
    "express": "express",
    "flask": "flask",
    "nextjs": "nextdotjs",
    "pandas": "pandas",
    "bash": "gnubash",
}

# --- grouping -------------------------------------------------------------
GROUPS: list[tuple[str, list[str]]] = [
    ("Languages", ["cplusplus", "java", "javascript", "kotlin", "python", "rust", "typescript"]),
    ("Frontend", ["css3", "html5", "nextjs", "react", "tailwind"]),
    ("Backend & Mobile", ["android", "express", "flask", "nodejs", "spring"]),
    ("Data & ML", ["pandas", "pytorch", "scikit_learn", "tensorflow"]),
    ("Databases", ["mongodb", "postgresql", "redis", "sqlite"]),
    ("Tools & Infrastructure", ["aws", "azure", "bash", "docker", "git", "linux", "postman"]),
]

ICON_RE = re.compile(
    r'<a href="(?P<href>[^"]+)"[^>]*>\s*'
    r'<img src="(?P<src>[^"]+)" alt="(?P<alt>[^"]+)"'
    r'(?P<rest>[^>]*)>\s*</a>',
    re.S,
)


def _icon_markup(href: str, src: str, alt: str, width: int = 40) -> str:
    """One icon, wrapped in <picture> when it needs a dark-mode variant."""
    img = f'<img src="{src}" alt="{alt}" title="{alt}" width="{width}" height="{width}">'
    slug = DARK_VARIANT.get(alt)
    if slug:
        dark = f"https://cdn.simpleicons.org/{slug}/FFFFFF"
        img = (
            "<picture>\n"
            f'    <source media="(prefers-color-scheme: dark)" srcset="{dark}">\n'
            f"    {img}\n"
            "  </picture>"
        )
    return f'<a href="{href}" target="_blank" rel="noreferrer"> {img} </a>'


def _apply_url_fixes(md: str) -> str:
    for bad, good in URL_FIXES.items():
        md = md.replace(bad, good)
    for bad, good in HOST_FIXES.items():
        md = md.replace(bad, good)
    return md


def _demote_subtitle(md: str) -> str:
    """<h3 align="center">60-word blurb</h3> -> normal-weight <p>."""
    return re.sub(
        r'<h3 align="center">(?P<text>[^<]{80,})</h3>',
        lambda m: f'<p align="center">{m.group("text").strip()}</p>',
        md,
        count=1,
    )


def _regroup_icons(md: str) -> str:
    """Replace the single flat icon wall with labelled, grouped rows."""
    heading = '<h3 align="left">Languages and Tools:</h3>'
    start = md.find(heading)
    if start == -1:
        return md

    # the wall is the <p align="left"> ... </p> immediately after the heading
    p_open = md.find('<p align="left">', start)
    p_close = md.find("</p>", p_open)
    if p_open == -1 or p_close == -1:
        return md

    wall = md[p_open:p_close]
    found: dict[str, tuple[str, str]] = {}
    for m in ICON_RE.finditer(wall):
        found[m.group("alt")] = (m.group("href"), m.group("src"))

    if not found:
        return md

    blocks: list[str] = []
    seen: set[str] = set()
    for label, members in GROUPS:
        icons, missing = [], []
        for alt in members:
            if alt in found:
                href, src = found[alt]
                icons.append(_icon_markup(href, src, alt))
                seen.add(alt)
            else:
                missing.append(alt)
        if missing:
            print(f"  ! group '{label}' missing icons: {missing}")
        if icons:
            blocks.append(
                f'<h3 align="left">{label}</h3>\n<p align="left">\n  '
                + "\n  ".join(icons)
                + "\n</p>"
            )

    leftover = sorted(set(found) - seen)
    if leftover:
        print(f"  ! icons not assigned to a group: {leftover}")
        extra = [_icon_markup(*found[a], a) for a in leftover]
        blocks.append('<h3 align="left">Other</h3>\n<p align="left">\n  '
                      + "\n  ".join(extra) + "\n</p>")

    new_wall = "\n\n".join(blocks)
    # the singular heading is replaced by a section header + labelled groups
    header = '<h3 align="left">Tech Stack</h3>'
    md = md[:start] + header + "\n\n" + new_wall + md[p_close + len("</p>"):]
    return md


def _add_github_social(md: str) -> str:
    """The generator silently omits its own GitHub social icon."""
    if "icons/Social/github.svg" in md:
        return md
    badge = (
        '<a href="https://github.com/himanchalkaushale" target="blank">'
        '<img align="center" src="https://raw.githubusercontent.com/rahuldkjain/'
        'github-profile-readme-generator/master/src/images/icons/Social/github.svg" '
        'alt="himanchalkaushale" height="30" width="40" /></a>\n'
    )
    return md.replace('<p align="left">\n<a href="https://linkedin.com',
                      '<p align="left">\n' + badge + '<a href="https://linkedin.com')


# matches the card in any shape: raw <p><img align=...>, or a tidied <img ...> line
TOP_LANG_RE = re.compile(
    r'^\s*<p>\s*<img[^>]*(?:top-langs|most-commit-language)[^>]*>\s*</p>\s*$'
    r'|^\s*<img[^>]*(?:top-langs|most-commit-language)[^>]*>\s*$',
    re.M,
)
STATS_BLOCK_RE = re.compile(
    r'(?:<div align="center">\s*)?'
    r'<p>&nbsp;<img align="center" src="(?P<stats>[^"]+)"[^>]*></p>\s*'
    r'<p><img align="center" src="(?P<streak>[^"]+)"[^>]*></p>',
    re.S,
)


def _drop_top_languages(md: str) -> str:
    """Drop the 'Top Languages by Commit' card.

    It ranks by commit count across all repos including forks, which reports
    JavaScript/TypeScript/Java/Python and buries Rust - the opposite of the
    actual stack. The remaining cards are enough.
    """
    before = md
    md = TOP_LANG_RE.sub("", md)
    # a leftover generated divider row may now be empty
    md = re.sub(r'<div align="center">\s*</div>', "", md)
    if md != before:
        print("  - dropped top-languages card")
    return md


def _tidy_stats(md: str) -> str:
    """The generator mixes align=left and align=center <p> wrappers, which makes
    the cards stagger across the page. Put them in one centered row."""
    def repl(m: re.Match[str]) -> str:
        return (
            '<div align="center">\n'
            f'  <img src="{m.group("stats")}" alt="GitHub stats" height="160">\n'
            f'  <img src="{m.group("streak")}" alt="Contribution streak" height="160">\n'
            "</div>"
        )
    return STATS_BLOCK_RE.sub(repl, md)


def postprocess(md: str) -> str:
    md = md.replace("\r\n", "\n")
    md = _apply_url_fixes(md)
    md = _add_github_social(md)
    md = _demote_subtitle(md)
    md = _regroup_icons(md)
    md = _drop_top_languages(md)
    md = _tidy_stats(md)
    return md.rstrip() + "\n"


if __name__ == "__main__":
    import pathlib
    import sys

    target = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
    before = target.read_text(encoding="utf-8")
    after = postprocess(before)
    target.write_text(after, encoding="utf-8", newline="\n")
    print(f"postprocessed {target} ({len(before)} -> {len(after)} chars)")