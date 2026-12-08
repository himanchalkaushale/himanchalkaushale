#!/usr/bin/env python3
"""Generate the monochrome SVG assets used by the profile README.

The contribution calendar and language totals are read from data/*.json.
Run this script after refreshing those snapshots:

    python scripts/generate_assets.py

No third-party Python packages are required.
"""

from __future__ import annotations

import html
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data"

SERIF = "Georgia, 'Iowan Old Style', 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": {
        "bg": "#ffffff",
        "panel": "#fafafa",
        "ink": "#09090b",
        "body": "#3f3f46",
        "muted": "#71717a",
        "faint": "#a1a1aa",
        "line": "#e4e4e7",
        "line2": "#d4d4d8",
        "accent": "#18181b",
        "accentInk": "#ffffff",
        "g0": "#f4f4f5",
        "g1": "#d4d4d8",
        "g2": "#a1a1aa",
        "g3": "#52525b",
        "g4": "#18181b",
        "seg": ["#18181b", "#3f3f46", "#71717a", "#a1a1aa", "#d4d4d8", "#e4e4e7"],
        "tileStroke": "#e4e4e7",
    },
    "dark": {
        "bg": "#0d1117",
        "panel": "#11161d",
        "ink": "#f0f6fc",
        "body": "#c9d1d9",
        "muted": "#8b949e",
        "faint": "#6e7681",
        "line": "#21262d",
        "line2": "#30363d",
        "accent": "#f0f6fc",
        "accentInk": "#0d1117",
        "g0": "#161b22",
        "g1": "#30363d",
        "g2": "#6e7681",
        "g3": "#b1bac4",
        "g4": "#f0f6fc",
        "seg": ["#f0f6fc", "#c9d1d9", "#8b949e", "#6e7681", "#30363d", "#21262d"],
        "tileStroke": "#30363d",
    },
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def text(
    x: float,
    y: float,
    value: str,
    *,
    size: float = 14,
    fill: str,
    family: str = SANS,
    weight: int = 400,
    anchor: str = "start",
    spacing: float | None = None,
    opacity: float | None = None,
) -> str:
    attrs = [
        f'x="{x:g}"',
        f'y="{y:g}"',
        f'font-family="{family}"',
        f'font-size="{size:g}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
        f'text-anchor="{anchor}"',
    ]
    if spacing is not None:
        attrs.append(f'letter-spacing="{spacing:g}"')
    if opacity is not None:
        attrs.append(f'opacity="{opacity:g}"')
    return f"<text {' '.join(attrs)}>{esc(value)}</text>"


def lines(
    x: float,
    y: float,
    values: list[str],
    *,
    size: float = 13,
    fill: str,
    family: str = SANS,
    weight: int = 400,
    leading: float = 20,
    anchor: str = "start",
) -> str:
    spans = []
    for index, value in enumerate(values):
        dy = 0 if index == 0 else leading
        spans.append(f'<tspan x="{x:g}" dy="{dy:g}">{esc(value)}</tspan>')
    return (
        f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size:g}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">'
        + "".join(spans)
        + "</text>"
    )


def rect(
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    fill: str,
    stroke: str | None = None,
    rx: float = 0,
    opacity: float | None = None,
    stroke_width: float | None = None,
) -> str:
    attrs = [
        f'x="{x:g}"',
        f'y="{y:g}"',
        f'width="{width:g}"',
        f'height="{height:g}"',
        f'fill="{fill}"',
    ]
    if stroke:
        attrs.append(f'stroke="{stroke}"')
    if rx:
        attrs.append(f'rx="{rx:g}"')
    if opacity is not None:
        attrs.append(f'opacity="{opacity:g}"')
    if stroke_width is not None:
        attrs.append(f'stroke-width="{stroke_width:g}"')
    return f"<rect {' '.join(attrs)}/>"


def line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    stroke: str,
    width: float = 1,
    opacity: float | None = None,
) -> str:
    attrs = [
        f'x1="{x1:g}"',
        f'y1="{y1:g}"',
        f'x2="{x2:g}"',
        f'y2="{y2:g}"',
        f'stroke="{stroke}"',
        f'stroke-width="{width:g}"',
    ]
    if opacity is not None:
        attrs.append(f'opacity="{opacity:g}"')
    return f"<line {' '.join(attrs)}/>"


def circle(
    cx: float,
    cy: float,
    r: float,
    *,
    fill: str = "none",
    stroke: str | None = None,
    width: float = 1,
    opacity: float | None = None,
) -> str:
    attrs = [f'cx="{cx:g}"', f'cy="{cy:g}"', f'r="{r:g}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{width:g}"')
    if opacity is not None:
        attrs.append(f'opacity="{opacity:g}"')
    return f"<circle {' '.join(attrs)}/>"


def svg_open(width: int, height: int, title: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="title desc">\n'
        f"<title id=\"title\">{esc(title)}</title>\n"
        f"<desc id=\"desc\">{esc(desc)}</desc>\n"
    )


def hero(theme: dict[str, str]) -> str:
    c = theme
    parts = [svg_open(1200, 480, "Himanchal Kaushale", "Computer Science undergraduate focused on backend engineering, AI agents, and open source.")]
    parts.append(rect(0, 0, 1200, 480, fill=c["bg"], stroke=c["line"], rx=18))
    parts.append(text(64, 64, "PORTFOLIO / 2026", size=11, fill=c["muted"], family=MONO, spacing=2.2))
    parts.append(text(1136, 64, "SOFTWARE ENGINEERING / OPEN SOURCE", size=10, fill=c["muted"], family=MONO, anchor="end", spacing=1.6))
    parts.append(text(64, 172, "Himanchal", size=78, fill=c["ink"], family=SERIF, weight=400, spacing=-2))
    parts.append(text(64, 252, "Kaushale", size=78, fill=c["ink"], family=SERIF, weight=400, spacing=-2))
    parts.append(lines(64, 312, [
        "Computer Science undergraduate building backend systems,",
        "AI agents, and open-source software.",
    ], size=20, fill=c["body"], leading=30))
    parts.append(line(64, 382, 624, 382, stroke=c["line"]))
    parts.append(text(64, 420, "FOCUS", size=10, fill=c["muted"], family=MONO, spacing=1.8))
    parts.append(text(64, 442, "Backend · AI Agents · Systems", size=13, fill=c["body"]))
    parts.append(text(300, 420, "CURRENT", size=10, fill=c["muted"], family=MONO, spacing=1.8))
    parts.append(text(300, 442, "B.Tech Computer Science", size=13, fill=c["body"]))
    parts.append(text(520, 420, "OPEN SOURCE", size=10, fill=c["muted"], family=MONO, spacing=1.8))
    parts.append(text(520, 442, "24 merged pull requests", size=13, fill=c["body"]))
    parts.append(line(720, 64, 720, 416, stroke=c["line"]))
    # Geometric monogram
    parts.append(circle(960, 240, 160, stroke=c["line"]))
    parts.append(circle(960, 240, 110, stroke=c["line2"]))
    parts.append(circle(960, 240, 60, stroke=c["line"]))
    parts.append(line(800, 240, 1120, 240, stroke=c["line"]))
    parts.append(line(960, 80, 960, 400, stroke=c["line"]))
    parts.append(text(960, 272, "HK", size=92, fill=c["ink"], family=SERIF, anchor="middle", spacing=4))
    parts.append(text(800, 96, "01", size=10, fill=c["muted"], family=MONO, spacing=1.5))
    parts.append(text(1120, 400, "PORTFOLIO", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.8))
    parts.append("</svg>\n")
    return "".join(parts)


def contributions(theme: dict[str, str]) -> str:
    c = theme
    parts = [svg_open(1200, 760, "Open-source contributions", "Merged contributions to Wikimedia Commons Android, Apache Iggy, AWS VAMS, Azure SDK for Java, IBM torch-spyre, and Puter.")]
    parts.append(rect(0, 0, 1200, 760, fill=c["bg"], stroke=c["line"], rx=18))
    parts.append(text(64, 64, "01 / OPEN SOURCE", size=11, fill=c["muted"], family=MONO, spacing=2.2))
    parts.append(text(64, 122, "Contributions to established projects", size=44, fill=c["ink"], family=SERIF, spacing=-0.8))
    parts.append(text(64, 156, "Merged work across Android, streaming, cloud, and AI infrastructure.", size=16, fill=c["body"]))
    parts.append(text(1136, 122, "24", size=44, fill=c["ink"], family=SERIF, anchor="end"))
    parts.append(text(1136, 146, "MERGED PULL REQUESTS", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    parts.append(text(1136, 164, "ACROSS 12 REPOSITORIES", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    parts.append(line(64, 196, 1136, 196, stroke=c["line"]))
    headers = [(64, "PROJECT"), (520, "STACK"), (680, "MERGED"), (780, "FOCUS")]
    for x, label in headers:
        parts.append(text(x, 222, label, size=9, fill=c["muted"], family=MONO, spacing=1.6))
    rows = [
        ("Wikimedia Commons Android", "Kotlin", "9", "Refactors, null-safety, Nearby filters"),
        ("Apache Iggy", "Rust", "4", "Gateway auth, Kafka metadata, SDK examples"),
        ("AWS VAMS", "Python / React", "1", "Frontend logging cleanup"),
        ("Azure SDK for Java", "Java", "1", "Javadoc and startup guidance"),
        ("IBM torch-spyre", "Python", "1", "Runtime initialization fix"),
        ("Puter", "TypeScript", "1", "Mobile keyboard layout fix"),
    ]
    y = 250
    for index, (project, stack, count, focus) in enumerate(rows):
        parts.append(rect(64, y + 18, 6, 6, fill=c["ink"]))
        parts.append(text(82, y + 28, project, size=20, fill=c["ink"], weight=600))
        parts.append(text(520, y + 28, stack, size=12, fill=c["muted"], family=MONO))
        parts.append(text(680, y + 32, count, size=30, fill=c["ink"], family=SERIF))
        parts.append(text(780, y + 28, focus, size=13, fill=c["body"]))
        if index < len(rows) - 1:
            parts.append(line(64, y + 56, 1136, y + 56, stroke=c["line"]))
        y += 72
    parts.append(line(64, 682, 1136, 682, stroke=c["line"]))
    parts.append(text(64, 718, "Also merged: smallvec · Docker docs · Stellar Agent Wallet · Zen Desktop · Kana Dojo", size=11, fill=c["muted"]))
    parts.append(text(1136, 718, "github.com/himanchalkaushale", size=10, fill=c["muted"], family=MONO, anchor="end"))
    parts.append("</svg>\n")
    return "".join(parts)


def projects(theme: dict[str, str]) -> str:
    c = theme
    parts = [svg_open(1200, 1120, "Selected work", "Six selected projects: Agent-WT, DevBrain, News Bias Detector and Classifier, AI-WAF, LatentLens, and PathWise AI.")]
    parts.append(rect(0, 0, 1200, 1120, fill=c["bg"], stroke=c["line"], rx=18))
    parts.append(text(64, 64, "02 / SELECTED WORK", size=11, fill=c["muted"], family=MONO, spacing=2.2))
    parts.append(text(64, 122, "Projects built end to end", size=44, fill=c["ink"], family=SERIF, spacing=-0.8))
    parts.append(text(64, 156, "Systems, tools, and experiments that turn an idea into a working interface.", size=16, fill=c["body"]))
    parts.append(text(1136, 122, "06", size=44, fill=c["ink"], family=SERIF, anchor="end"))
    parts.append(text(1136, 146, "SELECTED PROJECTS", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    parts.append(line(64, 196, 1136, 196, stroke=c["line"]))

    cards = [
        {
            "index": "01", "category": "AI AGENT TOOLING", "title": "Agent-WT", "glyph": "A",
            "desc": ["Parallel coding agents in isolated Git", "worktrees, with supervised processes", "and guarded cleanup."],
            "tech": "RUST · GIT WORKTREES · CLI", "status": "PUBLIC REPOSITORY",
        },
        {
            "index": "02", "category": "AI MEMORY", "title": "DevBrain", "glyph": "D",
            "desc": ["A local-first memory layer that turns an", "Obsidian vault into a queryable knowledge", "base for Claude Code over MCP."],
            "tech": "MCP · OLLAMA · MARKDOWN", "status": "DESIGN PHASE",
        },
        {
            "index": "03", "category": "NLP / ML", "title": "News Bias Detector", "glyph": "N",
            "desc": ["An end-to-end NLP system for political", "bias, emotional tone, and topic analysis,", "with SHAP explanations."],
            "tech": "PYTHON · SCIKIT-LEARN · STREAMLIT", "status": "PUBLIC REPOSITORY",
        },
        {
            "index": "04", "category": "SECURITY / AI", "title": "AI-WAF", "glyph": "W",
            "desc": ["A transformer-based web application", "firewall for detecting malicious", "HTTP traffic."],
            "tech": "PYTHON · FASTAPI · TRANSFORMERS", "status": "PRIVATE / IN DEVELOPMENT",
        },
        {
            "index": "05", "category": "APPLIED ML", "title": "LatentLens", "glyph": "L",
            "desc": ["An explainable ESS intelligence platform", "that scores component risk relative to", "its manufacturing lot."],
            "tech": "PYTHON · FASTAPI · XGBOOST", "status": "PUBLIC REPOSITORY",
        },
        {
            "index": "06", "category": "FULL STACK / AI", "title": "PathWise AI", "glyph": "P",
            "desc": ["An AI learning roadmap generator with", "structured modules, interactive lessons,", "quizzes, and progress tracking."],
            "tech": "REACT · EXPRESS · MONGODB", "status": "PUBLIC REPOSITORY",
        },
    ]
    positions = [(64, 210), (624, 210), (64, 494), (624, 494), (64, 778), (624, 778)]
    for card, (x, y) in zip(cards, positions):
        parts.append(rect(x, y, 536, 260, fill=c["panel"], stroke=c["line"], rx=14))
        parts.append(text(x + 24, y + 32, card["index"], size=10, fill=c["muted"], family=MONO, spacing=1.5))
        parts.append(text(x + 512, y + 32, card["category"], size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
        parts.append(text(x + 24, y + 82, card["title"], size=30, fill=c["ink"], family=SERIF, spacing=-0.4))
        parts.append(lines(x + 24, y + 116, card["desc"], size=13, fill=c["body"], leading=20))
        parts.append(text(x + 24, y + 204, card["tech"], size=10, fill=c["muted"], family=MONO, spacing=0.8))
        parts.append(circle(x + 28, y + 232, 3, fill=c["ink"]))
        parts.append(text(x + 38, y + 236, card["status"], size=9, fill=c["muted"], family=MONO, spacing=1.2))
        parts.append(text(x + 512, y + 220, card["glyph"], size=120, fill=c["line"], family=SERIF, anchor="end", opacity=0.75))
    parts.append(line(64, 1060, 1136, 1060, stroke=c["line"]))
    parts.append(text(64, 1096, "Full descriptions, stacks, and repository links below.", size=10, fill=c["muted"], family=MONO))
    parts.append(text(1136, 1096, "02 / SELECTED WORK", size=10, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    parts.append("</svg>\n")
    return "".join(parts)


TECHNOLOGIES = [
    ("rust", "Rust"),
    ("openjdk", "Java"),
    ("python", "Python"),
    ("typescript", "TypeScript"),
    ("javascript", "JavaScript"),
    ("kotlin", "Kotlin"),
    ("springboot", "Spring Boot"),
    ("fastapi", "FastAPI"),
    ("nodedotjs", "Node.js"),
    ("express", "Express"),
    ("react", "React"),
    ("tailwindcss", "Tailwind CSS"),
    ("vite", "Vite"),
    ("scikitlearn", "scikit-learn"),
    ("pandas", "Pandas"),
    ("numpy", "NumPy"),
    ("streamlit", "Streamlit"),
    ("docker", "Docker"),
    ("git", "Git"),
    ("github", "GitHub"),
    ("linux", "Linux"),
    ("postgresql", "PostgreSQL"),
    ("mongodb", "MongoDB"),
    ("pytorch", "PyTorch"),
]


def load_logo(slug: str) -> tuple[str, str]:
    root = ET.parse(ASSETS / "logos" / f"{slug}.svg").getroot()
    fill = root.get("fill", "#000000")
    path = root.find("{http://www.w3.org/2000/svg}path")
    if path is None:
        raise ValueError(f"No path found in {slug}.svg")
    return fill, path.get("d", "")


def technologies(theme: dict[str, str]) -> str:
    c = theme
    parts = [svg_open(
        1200,
        860,
        "Known technologies",
        "A colorful grid of languages, frameworks, and tools: Rust, Java, Python, TypeScript, JavaScript, Kotlin, Spring Boot, FastAPI, Node.js, Express, React, Tailwind CSS, Vite, scikit-learn, Pandas, NumPy, Streamlit, Docker, Git, GitHub, Linux, PostgreSQL, MongoDB, and PyTorch.",
    )]
    parts.append(
        '<defs>'
        '<linearGradient id="rainbow" x1="0" y1="0" x2="1200" y2="860" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#ff3b30"/>'
        '<stop offset="0.16" stop-color="#ff9500"/>'
        '<stop offset="0.33" stop-color="#ffcc00"/>'
        '<stop offset="0.5" stop-color="#34c759"/>'
        '<stop offset="0.66" stop-color="#00c7be"/>'
        '<stop offset="0.83" stop-color="#007aff"/>'
        '<stop offset="1" stop-color="#af52de"/>'
        '<animateTransform attributeName="gradientTransform" type="rotate" from="0 600 430" to="360 600 430" dur="14s" repeatCount="indefinite"/>'
        '</linearGradient>'
        '</defs>'
    )
    parts.append(rect(4, 4, 1192, 852, fill="none", stroke="url(#rainbow)", rx=24, stroke_width=8))
    parts.append(rect(12, 12, 1176, 836, fill=c["bg"], rx=20))
    parts.append(rect(20, 20, 1160, 820, fill="none", stroke=c["line"], rx=16))
    parts.append(text(64, 72, "02 / KNOWN TECHNOLOGIES", size=11, fill=c["muted"], family=MONO, spacing=2.2))
    parts.append(text(64, 132, "Known technologies", size=48, fill=c["ink"], family=SERIF, spacing=-1))
    parts.append(text(64, 166, "The languages, frameworks, and tools I reach for when building software.", size=16, fill=c["body"]))
    rainbow = ["#ff3b30", "#ff9500", "#ffcc00", "#34c759", "#00c7be", "#007aff", "#af52de"]
    for index, color in enumerate(rainbow[:6]):
        parts.append(circle(1010 + index * 20, 120, 5, fill=color))
    parts.append(text(1136, 146, "STACK", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    parts.append(text(1136, 164, "24 TOOLS", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    angles = [-1.5, 1.2, -0.8, 1.5, -1.2, 0.8]
    for index, (slug, name) in enumerate(TECHNOLOGIES):
        col = index % 6
        row = index // 6
        x = 80 + col * 176
        y = 220 + row * 136
        cx, cy = x + 80, y + 60
        angle = angles[index % len(angles)]
        fill, path_d = load_logo(slug)
        parts.append(f'<g transform="rotate({angle} {cx} {cy})">')
        parts.append(rect(x, y, 160, 120, fill="#ffffff", stroke=c["tileStroke"], rx=18))
        parts.append(circle(cx, y + 48, 28, fill=fill, opacity=0.12))
        parts.append(
            f'<g transform="translate({x + 64} {y + 32}) scale(1.333333)" fill="{fill}">'
            f'<path d="{html.escape(path_d, quote=True)}"/>'
            '</g>'
        )
        parts.append(text(cx, y + 100, name, size=12, fill="#18181b", family=SANS, weight=600, anchor="middle"))
        parts.append(rect(x + 24, y + 108, 112, 3, fill=fill, rx=1.5, opacity=0.85))
        parts.append(circle(x + 140, y + 20, 4, fill=fill))
        parts.append('</g>')
    parts.append(text(64, 800, "Logos: Simple Icons (CC0 1.0).", size=9, fill=c["muted"], family=MONO))
    parts.append(text(1136, 800, "02 / KNOWN TECHNOLOGIES", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.2))
    parts.append("</svg>\n")
    return "".join(parts)


def activity(theme: dict[str, str], data: dict, languages: dict) -> str:
    c = theme
    stats = data["stats"]
    weeks = data["weeks"]
    parts = [svg_open(1200, 800, "GitHub activity", "Contribution calendar, public repository statistics, language distribution, and open-source highlights.")]
    parts.append(rect(0, 0, 1200, 800, fill=c["bg"], stroke=c["line"], rx=18))
    parts.append(text(64, 64, "03 / ACTIVITY", size=11, fill=c["muted"], family=MONO, spacing=2.2))
    parts.append(text(64, 122, "A public record of building in the open", size=44, fill=c["ink"], family=SERIF, spacing=-0.8))
    parts.append(text(64, 156, "Contribution activity over the last 12 months, generated from GitHub data.", size=16, fill=c["body"]))
    parts.append(text(1136, 122, "LAST 12 MONTHS", size=10, fill=c["muted"], family=MONO, anchor="end", spacing=1.4))
    parts.append(text(1136, 142, "DEC 2025 — DEC 2026", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.2))
    parts.append(line(64, 196, 1136, 196, stroke=c["line"]))

    stat_items = [
        (str(stats["totalContributions"]), "CONTRIBUTIONS"),
        (str(stats["totalCommitContributions"]), "COMMITS"),
        (str(stats["totalPullRequestContributions"]), "PRS OPENED"),
        (str(stats["mergedPullRequests"]), "PRS MERGED"),
        (str(stats["publicRepositories"]), "PUBLIC REPOS"),
    ]
    for index, (value, label) in enumerate(stat_items):
        x = 64 + index * 214
        parts.append(text(x, 252, value, size=40, fill=c["ink"], family=SERIF))
        parts.append(text(x, 274, label, size=9, fill=c["muted"], family=MONO, spacing=1.4))

    parts.append(text(64, 322, "CONTRIBUTION CALENDAR", size=10, fill=c["muted"], family=MONO, spacing=1.6))
    graph_x, graph_y = 120, 350
    cell, gap, step = 14, 4, 18
    # Month labels: place a label at the first week whose first day is in a new month.
    month_names = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    last_month = None
    for week_index, week in enumerate(weeks):
        first = week["days"][0]["date"]
        month = int(first[5:7])
        if month != last_month:
            if week_index > 0:
                parts.append(text(graph_x + week_index * step, 338, month_names[month - 1], size=9, fill=c["muted"], family=MONO, spacing=1.2))
            last_month = month
    for row, label in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        parts.append(text(graph_x - 16, graph_y + row * step + 10, label, size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.2))
    for week_index, week in enumerate(weeks):
        for day in week["days"]:
            count = day["count"]
            if count == 0:
                fill = c["g0"]
            elif count <= 3:
                fill = c["g1"]
            elif count <= 9:
                fill = c["g2"]
            elif count <= 24:
                fill = c["g3"]
            else:
                fill = c["g4"]
            parts.append(rect(graph_x + week_index * step, graph_y + day["weekday"] * step, cell, cell, fill=fill, rx=3))
    # Legend
    legend_x, legend_y = 900, 500
    parts.append(text(legend_x, legend_y + 10, "LESS", size=9, fill=c["muted"], family=MONO, spacing=1.2))
    for index, fill in enumerate([c["g0"], c["g1"], c["g2"], c["g3"], c["g4"]]):
        parts.append(rect(legend_x + 44 + index * 18, legend_y, cell, cell, fill=fill, rx=3))
    parts.append(text(legend_x + 140, legend_y + 10, "MORE", size=9, fill=c["muted"], family=MONO, spacing=1.2))

    parts.append(text(64, 550, "LANGUAGE DISTRIBUTION", size=10, fill=c["muted"], family=MONO, spacing=1.6))
    parts.append(text(1136, 550, "BY CODE VOLUME ACROSS 40 SOURCE REPOSITORIES", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.2))
    top = languages["languages"][:5]
    other_percent = round(100 - sum(item["percent"] for item in top), 2)
    segments = [(item["name"].upper(), item["percent"]) for item in top] + [("OTHER", other_percent)]
    bar_x, bar_y, bar_w, bar_h = 64, 566, 1072, 10
    cursor = bar_x
    for index, (name, percent) in enumerate(segments):
        width = bar_w * percent / 100
        parts.append(rect(cursor, bar_y, width, bar_h, fill=c["seg"][index], rx=5 if index in (0, len(segments) - 1) else 0))
        label = f"{name} {percent:.1f}%"
        parts.append(text(cursor + 4, bar_y + 30, label, size=10, fill=c["muted"], family=MONO, spacing=0.6))
        cursor += width

    parts.append(text(64, 650, "CONTRIBUTION HIGHLIGHTS", size=10, fill=c["muted"], family=MONO, spacing=1.6))
    highlights = [
        ("9", "WIKIMEDIA COMMONS ANDROID", ["Six refactors, two bug fixes,", "one code-quality pass."]),
        ("4", "APACHE IGGY", ["Gateway authorization, Kafka", "metadata, and SDK examples."]),
        ("1", "AWS VAMS · AZURE SDK · TORCH-SPYRE · PUTER", ["Focused fixes across cloud", "and AI infrastructure."]),
    ]
    for index, (number, label, body) in enumerate(highlights):
        x = 64 + index * 356
        parts.append(text(x, 690, number, size=28, fill=c["ink"], family=SERIF))
        parts.append(text(x + 34, 682, label, size=9, fill=c["muted"], family=MONO, spacing=1.2))
        parts.append(lines(x + 34, 700, body, size=12, fill=c["body"], leading=17))
    parts.append(line(64, 744, 1136, 744, stroke=c["line"]))
    parts.append(text(64, 776, "Live graph: github.com/himanchalkaushale", size=10, fill=c["muted"], family=MONO))
    parts.append(text(1136, 776, "SNAPSHOT 2026-12-08", size=9, fill=c["muted"], family=MONO, anchor="end", spacing=1.2))
    parts.append("</svg>\n")
    return "".join(parts)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    data = json.loads((DATA / "contributions.json").read_text(encoding="utf-8"))
    languages = json.loads((DATA / "languages.json").read_text(encoding="utf-8"))
    for name, theme in THEMES.items():
        suffix = "" if name == "light" else "-dark"
        (ASSETS / f"hero{suffix}.svg").write_text(hero(theme), encoding="utf-8")
        (ASSETS / f"contributions{suffix}.svg").write_text(contributions(theme), encoding="utf-8")
        (ASSETS / f"projects{suffix}.svg").write_text(projects(theme), encoding="utf-8")
        (ASSETS / f"activity-2026-12-08{suffix}.svg").write_text(activity(theme, data, languages), encoding="utf-8")
        (ASSETS / f"technologies{suffix}.svg").write_text(technologies(theme), encoding="utf-8")
    print("Generated 10 SVG assets in", ASSETS)


if __name__ == "__main__":
    main()
