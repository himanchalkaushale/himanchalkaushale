# Maintaining the portfolio

The README is intentionally static: GitHub renders Markdown and SVG, so there is no runtime, no JavaScript, and no third-party widget to break. The visual assets are generated from the JSON snapshots in `data/`.

## File map

| Path | Purpose |
|:--|:--|
| `README.md` | The profile README. Links, tables, and section copy live here. |
| `assets/hero.svg` | Light hero. |
| `assets/hero-dark.svg` | Dark hero. |
| `assets/contributions.svg` | Light open-source ledger. |
| `assets/contributions-dark.svg` | Dark open-source ledger. |
| `assets/projects.svg` | Light project grid. |
| `assets/projects-dark.svg` | Dark project grid. |
| `assets/activity-2026-12-08.svg` | Light contribution graph, stats, and language distribution. |
| `assets/activity-2026-12-08-dark.svg` | Dark activity panel. |
| `data/contributions.json` | Contribution calendar and profile stats snapshot. |
| `data/languages.json` | Language totals across owned source repositories. |
| `data/merged_prs.json` | Merged PR snapshot used when updating the README tables. |
| `scripts/generate_assets.py` | Regenerates all eight SVGs from the JSON snapshots. |

## Update the contribution graph and stats

1. Fetch the contribution calendar with the GitHub GraphQL API. The query used for the current snapshot is:

   ```graphql
   query {
     user(login: "himanchalkaushale") {
       contributionsCollection {
         totalCommitContributions
         totalIssueContributions
         totalPullRequestContributions
         totalPullRequestReviewContributions
         totalRepositoryContributions
         restrictedContributionsCount
         contributionCalendar {
           totalContributions
           weeks {
             contributionDays {
               date
               contributionCount
               weekday
             }
           }
         }
       }
     }
   }
   ```

2. Update `data/contributions.json` with the new `stats` and `weeks` values. Keep the same shape:

   ```json
   {
     "generatedAt": "YYYY-MM-DD",
     "range": { "start": "YYYY-MM-DD", "end": "YYYY-MM-DD" },
     "stats": {
       "totalContributions": 0,
       "totalCommitContributions": 0,
       "totalIssueContributions": 0,
       "totalPullRequestContributions": 0,
       "totalPullRequestReviewContributions": 0,
       "totalRepositoryContributions": 0,
       "publicRepositories": 0,
       "sourceRepositories": 0,
       "mergedPullRequests": 0,
       "repositoriesWithMergedPRs": 0
     },
     "weeks": [
       { "days": [{ "date": "YYYY-MM-DD", "count": 0, "weekday": 0 }] }
     ]
   }
   ```

3. Run:

   ```bash
   python scripts/generate_assets.py
   ```

4. Update the snapshot date in `scripts/generate_assets.py` (`SNAPSHOT 2026-12-08`) and the activity copy in `README.md` if the date range changes. If GitHub's image cache still serves an old activity panel, bump the version suffix in the generated filename (for example, `activity-2026-12-08.svg` → `activity-2026-12-15.svg`) and update the two `activity-...` paths in `README.md`.

## Update language distribution

1. List owned source repositories:

   ```bash
   gh repo list himanchalkaushale --limit 200 --source --json name
   ```

2. Fetch each repository's language bytes:

   ```bash
   gh api repos/himanchalkaushale/<repo>/languages
   ```

3. Sum the bytes and write `data/languages.json`:

   ```json
   {
     "totalBytes": 0,
     "languages": [
       { "name": "TypeScript", "bytes": 0, "percent": 0.0 }
     ]
   }
   ```

4. Run `python scripts/generate_assets.py`.

The activity panel shows the top five languages plus an `OTHER` segment. The label says "source repositories" because the total includes private source repositories as well as public ones.

## Update project cards

1. Edit the `cards` list in `scripts/generate_assets.py`. Each card has:

   ```python
   {
       "index": "01",
       "category": "AI AGENT TOOLING",
       "title": "Agent-WT",
       "glyph": "A",
       "desc": ["Line one", "Line two", "Line three"],
       "tech": "RUST · GIT WORKTREES · CLI",
       "status": "PUBLIC REPOSITORY",
   }
   ```

2. Keep descriptions to three short lines so they fit the card. The large faint glyph is the first letter of the project; change it if the title changes.

3. Run `python scripts/generate_assets.py`.

4. Update the matching bullet in the **Selected Work** section of `README.md` with the project name, description, stack, and repository link.

## Update the open-source ledger

1. Edit the `rows` list in the `contributions()` function in `scripts/generate_assets.py`:

   ```python
   ("Wikimedia Commons Android", "Kotlin", "9", "Refactors, null-safety, Nearby filters"),
   ```

   The columns are project, stack, merged count, and focus.

2. Run `python scripts/generate_assets.py`.

3. Update the **Open Source** tables in `README.md` with the new PR links and descriptions. Each repository table is wrapped in a `<details>` block so the README stays compact; keep the `<summary>` count in sync with the table. The SVG is the visual summary; the Markdown tables are the accessible, linkable record.

## Update the hero

Edit the `hero()` function in `scripts/generate_assets.py`. The name, subtitle, focus columns, and monogram are all plain SVG text. Run the generator after editing.

## Preview and validate

- Validate the SVGs:

  ```bash
  python - <<'PY'
  import glob, xml.etree.ElementTree as ET
  for f in glob.glob('assets/*.svg'):
      ET.parse(f)
      print('OK', f)
  PY
  ```

- Lint the README:

  ```bash
  npx markdownlint-cli2 README.md
  ```

- Render the README through GitHub's Markdown API to confirm tables and `<picture>` elements survive:

  ```bash
  python - <<'PY'
  import json
  text = open('README.md', encoding='utf-8').read()
  with open('payload.json', 'w', encoding='utf-8') as f:
      json.dump({'text': text, 'mode': 'gfm', 'context': 'himanchalkaushale/himanchalkaushale'}, f, ensure_ascii=False)
  PY
  curl -s -X POST \
    -H "Authorization: token $(gh auth token)" \
    -H "Accept: application/vnd.github+json" \
    -H "Content-Type: application/json; charset=utf-8" \
    https://api.github.com/markdown \
    --data-binary @payload.json > rendered.html
  ```

- Check every external link:

  ```bash
  grep -oE 'https://[^)"]+' README.md | sort -u | while read -r url; do
    printf '%s %s\n' "$(curl -s -o /dev/null -w '%{http_code}' -L "$url")" "$url"
  done
  ```

## Notes

- **Dark mode:** the README uses `<picture>` with `media="(prefers-color-scheme: dark)"`. GitHub's theme must be set to **Sync with system** for the dark asset to follow the GitHub theme; otherwise the browser's system preference decides. This is the standard GitHub-supported approach.
- **AI-WAF:** the repository is private, so the card is marked `PRIVATE / IN DEVELOPMENT` and the README says "available on request." Do not add a public link until the repository is public.
- **No third-party widgets:** the contribution graph, stats, and language distribution are generated from GitHub data and committed as SVG. There is no dependency on `github-readme-stats`, streak stats, or a view counter.
