"""Generate a GitHub profile README via rahuldkjain's generator, driven by Playwright."""

from playwright.sync_api import sync_playwright
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from postprocess_readme import postprocess  # noqa: E402

URL = "https://rahuldkjain.github.io/gh-profile-readme-generator/"

FIELDS = {
    "title-prefix": "Hi 👋, I'm",
    "title-name": "Himanchal Kaushale",
    "subtitle": (
        "Passionate Java Full-Stack and ML engineer from India, currently a B.Tech 3rd-year "
        "student building end-to-end web apps and practical machine learning projects. Focused on "
        "Java/Spring Boot, REST APIs, React, and Python for ML, with a growing portfolio of "
        "data-driven features like recommendation and classification services, aiming to ship "
        "production-grade systems that blend scalable back ends with intelligent models."
    ),
    "currentWork": "Building Rust and Python tooling for AI coding agents",
    "currentWork-link": "https://github.com/himanchalkaushale/Agent-WT",
    "collaborateOn": "Wikimedia Commons Android, Apache Iggy, and Azure SDK for Java",
    "collaborateOn-link": "https://github.com/apache/iggy",
    "currentLearn": "Distributed systems, Rust, and agentic developer tooling",
    "helpWith": "Rust services, backend APIs, and distributed systems",
    "ama": "Rust, Java/Spring Boot, Python, or getting started in open source",
    "contact": "[himanchalkaushale432@gmail.com](mailto:himanchalkaushale432@gmail.com)",
    "portfolio": "https://github.com/himanchalkaushale?tab=repositories",
    "funFact": "24 pull requests merged across 12 open-source repositories",
    "linkedin": "himanchal-kaushale",
    "github": "himanchalkaushale",
}

SKILLS = [
    # programming languages
    "java", "javascript", "typescript", "python", "rust", "kotlin", "cplusplus",
    # frontend
    "react", "html5", "css3", "tailwind", "nextjs",
    # backend
    "nodejs", "express", "spring", "flask",
    # mobile
    "android",
    # databases
    "mongodb", "postgresql", "redis", "sqlite",
    # ai / ml
    "pytorch", "tensorflow", "pandas", "scikit_learn",
    # devops / tools
    "aws", "azure", "docker", "git", "linux", "bash", "postman",
]

# top-languages dropped: it counts commits, not stack, and misrepresents the
# profile (shows JS/TS/Java/Python while the real work is Rust/Java/Python)
ADDONS = ["visitors-count", "github-stats", "streak-stats"]


def main() -> int:
    out = pathlib.Path("README.md")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": 1400, "height": 1100},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page = ctx.new_page()
        page.goto(URL, wait_until="networkidle")
        page.wait_for_selector("#title-name")

        for fid, value in FIELDS.items():
            el = page.query_selector(f"#{fid}")
            if el is None:
                print("!! missing field:", fid)
                continue
            el.fill(value)

        for sid in SKILLS + ADDONS:
            label = page.query_selector(f'label[for="{sid}"] .checkbox-label__control')
            if label is None:
                print("!! missing checkbox:", sid)
                continue
            label.scroll_into_view_if_needed()
            label.click(force=True)
            if not page.evaluate("(id) => document.getElementById(id).checked", sid):
                print("!! not checked:", sid)

        checked = page.evaluate(
            "() => [...document.querySelectorAll('input[type=checkbox]')].filter(c=>c.checked).map(c=>c.id)"
        )
        print("checked:", len(checked), checked)

        gen = page.query_selector(".generate")
        gen.scroll_into_view_if_needed()
        gen.click(force=True)
        page.wait_for_selector("text=download markdown", timeout=20000)

        page.click("text=copy-markdown", force=True)
        page.wait_for_timeout(600)
        md = page.evaluate("() => navigator.clipboard.readText()")

        if not md or "align=" not in md:
            print("!! clipboard empty / unexpected")
            return 1

        # all normalisation / repair / layout fixes live in one place
        md = postprocess(md)
        out.write_text(md, encoding="utf-8", newline="\n")
        print("--- wrote", out, len(md), "chars ---")

        page.screenshot(path="_generated_result.png")
        page.click("text=preview", force=True)
        page.wait_for_timeout(3500)
        page.screenshot(path="_generated_preview.png", full_page=True)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())