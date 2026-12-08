<!-- Himanchal Kaushale — editorial portfolio README -->

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <img src="assets/hero.svg" alt="Himanchal Kaushale — Computer Science undergraduate focused on backend engineering, AI agents, and open source." width="100%">
  </picture>
</div>

<p align="center">
  <a href="https://github.com/himanchalkaushale"><strong>GitHub</strong></a>
  &nbsp;·&nbsp;
  <a href="https://linkedin.com/in/himanchal-kaushale"><strong>LinkedIn</strong></a>
  &nbsp;·&nbsp;
  <a href="mailto:himanchalkaushale432@gmail.com"><strong>Email</strong></a>
</p>

I'm a Computer Science undergraduate interested in the systems behind products: backend services, distributed infrastructure, and AI agents that do real work. I contribute to open source because it is the fastest way to learn how production software is designed, reviewed, and maintained.

My current focus is **Rust**, **Java/Spring Boot**, and **Python**, with a growing interest in **distributed systems** and **agentic developer tooling**.

---

## Open Source

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/contributions-dark.svg">
  <img src="assets/contributions.svg" alt="Open-source contribution ledger: Wikimedia Commons Android (9 merged PRs), Apache Iggy (4), AWS VAMS (1), Azure SDK for Java (1), IBM torch-spyre (1), and Puter (1)." width="100%">
</picture>

I've had **24 pull requests merged across 12 repositories**. The work ranges from Android refactors and null-safety fixes to gateway authorization, Kafka protocol handling, and developer documentation.

<details>
<summary><strong>Wikimedia Commons Android</strong> — 9 merged pull requests</summary>

*Nine merged pull requests — six refactors, two bug fixes, and one code-quality pass.*

| Pull request | Change |
| :--- | :--- |
| [#7298](https://github.com/commons-app/apps-android-commons/pull/7298) | Expanded Nearby building filters by lowering the Wikidata threshold from 500 to 100. |
| [#7263](https://github.com/commons-app/apps-android-commons/pull/7263) | Replaced unsafe `!!` assertions with safe null handling in the upload flow. |
| [#7256](https://github.com/commons-app/apps-android-commons/pull/7256) | Resolved Detekt `TooManyFunctions` in `ContributionsListFragment`. |
| [#7247](https://github.com/commons-app/apps-android-commons/pull/7247) | Resolved Detekt `TooManyFunctions` in `NearbyParentFragmentPresenter`. |
| [#7244](https://github.com/commons-app/apps-android-commons/pull/7244) | Refactored upload classes to reduce Detekt `TooManyFunctions` violations. |
| [#7231](https://github.com/commons-app/apps-android-commons/pull/7231) | Split `UploadWorker` to resolve Detekt `TooManyFunctions`. |
| [#7218](https://github.com/commons-app/apps-android-commons/pull/7218) | Resolved Detekt `TooManyFunctions` in `MainActivity`. |
| [#7205](https://github.com/commons-app/apps-android-commons/pull/7205) | Applied ktlint formatting across the db, kvstore, repository, and data packages. |
| [#7204](https://github.com/commons-app/apps-android-commons/pull/7204) | Extracted `TransformLimiter` from `DefaultZoomableController`. |

</details>

<details>
<summary><strong>Apache Iggy</strong> — 4 merged pull requests</summary>

*Four merged pull requests across gateway correctness and SDK examples.*

| Pull request | Change |
| :--- | :--- |
| [#4839](https://github.com/apache/iggy/pull/4839) | Fixed librdkafka 2.x Metadata v9 trailing placeholder byte handling. |
| [#4822](https://github.com/apache/iggy/pull/4822) | Enforced topic management authorization in `CreateTopics`. |
| [#4802](https://github.com/apache/iggy/pull/4802) | Added a PHP sink data producer example. |
| [#4710](https://github.com/apache/iggy/pull/4710) | Added a Python sink data producer example. |

</details>

<details>
<summary><strong>AWS VAMS</strong> — 1 merged pull request</summary>

| Pull request | Change |
| :--- | :--- |
| [#939](https://github.com/awslabs/visual-asset-management-system/pull/939) | Removed excessive `console.error` logging in `handleValidationError`. |

</details>

<details>
<summary><strong>Azure SDK for Java</strong> — 1 merged pull request</summary>

| Pull request | Change |
| :--- | :--- |
| [#51049](https://github.com/Azure/azure-sdk-for-java/pull/51049) | Improved Javadoc and startup guidance for group name configurations. |

</details>

<details>
<summary><strong>IBM torch-spyre</strong> — 1 merged pull request</summary>

| Pull request | Change |
| :--- | :--- |
| [#6209](https://github.com/torch-spyre/torch-spyre/pull/6209) | Initialized runtime before `device_layout` transfer in a fresh process. |

</details>

<details>
<summary><strong>Puter</strong> — 1 merged pull request</summary>

| Pull request | Change |
| :--- | :--- |
| [#4165](https://github.com/HeyPuter/puter/pull/4165) | Resized app content above the mobile keyboard. |

</details>

<details>
<summary><strong>Additional merged work</strong> — 6 pull requests across 5 projects</summary>

| Project | Merged | Contribution |
| :--- | ---: | :--- |
| [smallvec](https://github.com/smallvec/smallvec/pull/869) | 1 | Pointed v1 repository metadata to `smallvec/smallvec`. |
| [Docker docs](https://github.com/docker/docs/pull/26602) | 1 | Fixed S3 and azblob cache backend availability labels. |
| [Stellar Agent Wallet](https://github.com/Soneso/stellar-agent-wallet) | 2 | Seed-before-enrollment flow ([#546](https://github.com/Soneso/stellar-agent-wallet/pull/546)) and cross-check documentation ([#531](https://github.com/Soneso/stellar-agent-wallet/pull/531)). |
| [Zen Desktop](https://github.com/irbis-sh/zen-desktop/pull/856) | 1 | Removed a redundant `CLAUDE.md`. |
| [Kana Dojo](https://github.com/lingdojo/kana-dojo/pull/32692) | 1 | Added an anime quote. |

</details>

---

## Selected Work

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects-dark.svg">
  <img src="assets/projects.svg" alt="Six selected projects: Agent-WT, DevBrain, News Bias Detector and Classifier, AI-WAF, LatentLens, and PathWise AI." width="100%">
</picture>

- **[Agent-WT](https://github.com/himanchalkaushale/Agent-WT)** — A native Rust CLI that gives every coding task its own branch, worktree, terminal, and supervised agent process.<br>
  `Rust` · `Git worktrees` · `CLI`
- **[DevBrain](https://github.com/himanchalkaushale/DevBrain)** — A local-first memory layer that turns an Obsidian vault into a queryable knowledge base for Claude Code over MCP. Currently in the design phase.<br>
  `MCP` · `Ollama` · `Markdown`
- **[News Bias Detector and Classifier](https://github.com/himanchalkaushale/News-Bias-Detector-and-Classifier)** — An end-to-end NLP system for political bias, emotional tone, and topic analysis, with SHAP explanations and a Streamlit dashboard.<br>
  `Python` · `scikit-learn` · `Streamlit`
- **AI-WAF** — A transformer-based web application firewall for detecting malicious HTTP traffic. The repository is private; available on request.<br>
  `Python` · `FastAPI` · `Transformers`
- **[LatentLens](https://github.com/himanchalkaushale/LatentLens)** — An explainable ESS intelligence platform that scores electronic-component risk relative to its manufacturing lot.<br>
  `Python` · `FastAPI` · `XGBoost`
- **[PathWise AI](https://github.com/himanchalkaushale/PathWise-AI)** — An AI learning roadmap generator with structured modules, interactive lessons, quizzes, and progress tracking.<br>
  `React` · `Express` · `MongoDB`

---

## Technical Interests

| Area | Focus |
| :--- | :--- |
| **Languages** | Rust · Java · Python · TypeScript · Kotlin |
| **Backend** | Spring Boot · FastAPI · Express · REST |
| **AI / ML** | AI agents · Machine learning · NLP · Transformers · MCP |
| **Systems** | Distributed systems · Git internals · CLI tooling · Docker |
| **Open Source** | Apache Iggy · Wikimedia Commons · Azure SDK · AWS VAMS |

I care about clear interfaces, boring reliability, and code that is easy to change. I'm currently going deeper into Rust, distributed systems, and agentic developer tools.

---

## GitHub Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-2026-12-08-dark.svg">
  <img src="assets/activity-2026-12-08.svg" alt="GitHub activity snapshot: 303 contributions, 211 commits, 39 pull requests opened, 24 merged, 57 public repositories, contribution graph, and language distribution." width="100%">
</picture>

The graph above is a snapshot generated from GitHub's contribution calendar. For the live view, see [github.com/himanchalkaushale](https://github.com/himanchalkaushale).

- **303 contributions** in the last 12 months, including **211 commits** and **39 pull requests opened**.
- **24 pull requests merged** across **12 repositories**.
- **9 merged PRs** in Wikimedia Commons Android, including six Detekt/ktlint refactors.
- **4 merged PRs** in Apache Iggy across gateway authorization, Kafka metadata, and SDK examples.
- **1 merged PR each** in AWS VAMS, Azure SDK for Java, IBM torch-spyre, and Puter.

---

<p align="center">
  <sub>Built with Markdown and custom SVG. No trackers, no third-party widgets.</sub>
</p>

<p align="center">
  <a href="https://github.com/himanchalkaushale">GitHub</a> ·
  <a href="https://linkedin.com/in/himanchal-kaushale">LinkedIn</a> ·
  <a href="mailto:himanchalkaushale432@gmail.com">Email</a>
</p>

<p align="center">
  <sub>Open to software engineering internships and open-source collaboration.</sub>
</p>
