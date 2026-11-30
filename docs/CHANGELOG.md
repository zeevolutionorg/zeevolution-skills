# 📝 Changelog

Each release lists, **per document**, what changed — so people using the templates by hand can update their master copy.

> [!NOTE]
> Hubs already in use are never changed by a release. Only new copies pick up the changes.

## 📑 Contents

- [🔜 Unreleased](#-unreleased)
- [🏷️ 0.2.0 — 2026-11-30](#️-020--2026-11-30)
- [🏷️ 0.1.0 — 2026-11-23](#️-010--2026-11-23)
  - [✨ Added — skills](#-added--skills)
  - [🔌 Added — delivery and quality](#-added--delivery-and-quality)
  - [📄 Added — documents (career-management)](#-added--documents-career-management)

---

## 🔜 Unreleased

Nothing yet.

## 🏷️ 0.2.0 — 2026-11-30

- **Added — skill:** `software-engineering/strong-programmer` develops a task, reviews existing code or reviews a pull request, after orienting on the language version, the paradigm and approach, the layers and the project's checks. This first version ships the router, the knowledge map, overviews of the imperative and declarative paradigms, Kotlin and Java (the approaches each supports, and version detection), and three practices: pull-request habits (including Conventional Commits for every commit message and PR title, by default), validating your own work, and working in an existing codebase (reuse its patterns instead of adding a second way; change legacy code safely). Four new evals.
- **Changed — skill:** `strong-programmer` now knows the fundamentals of all six approaches (procedural, object-oriented, parallel, logic, functional, database) and object-oriented design in depth: GoF principles and the eight causes of redesign, SOLID, code smells and anti-patterns, pattern misuse (the right pattern for the wrong problem, or a second mechanism beside the codebase's own), and DDD building blocks. Fixing a smell is a `refactor:` commit, and renaming a published type is marked as a breaking change. Two new evals.
- **Changed — skill:** `strong-programmer` knows Kotlin and Java in depth for object-oriented code: what each version added (Java 8–25, Kotlin up to 2.4), so it targets its suggestions at the project's version and treats an upgrade as the team's decision, not a review fix; the idioms and pitfalls that matter in review; and, for each of the 23 GoF patterns, how the language absorbs or simplifies it or why it stays a class-level design, while a hand-written pattern the codebase uses consistently stays its convention. A language or JDK upgrade is its own `build:` commit, and API changes Java callers feel (records, `@Jvm*` annotations) are marked as breaking. One new eval.
- **Changed — skill:** `create-adr`. `template.md`: the PR table's link column is now a `<PR link>` placeholder instead of `[#NNNN](https://…)` (update your master copy), and the link to the Nygard template points to its new home. `SKILL.md`: the same link moved.
- **Changed — tooling:** `make check` now runs every CI stage. Newly added: markdownlint (Node ≥ 22), the dry-run report, the release build, the leak check on `dist/` and the secret scan. actionlint, the LibreOffice tests and the secret scan (needs Go) are skipped when their tool is missing. `tests/test_makefile.py` keeps it in step with CI. The pull request template asks what changed, why, how it was tested and where to start reading.
- **Changed — tooling:** a GitHub release's notes are now only that version's section of this changelog (`scripts/release_notes.py`), and a contract test checks that the manifests' version has a dated section.
- **Changed — docs:** the README links the GitHub releases list (download Manual Kits and `.skill` files there) and shows the CI badge.

## 🏷️ 0.1.0 — 2026-11-23

First release.

### ✨ Added — skills

- `career-management/career-hub-toolkit` — one command to build a career hub (self mode and lead mode; English and Brazilian Portuguese; Google Workspace, Microsoft 365 or files).
- `career-management/career-ladder` — map a company career ladder into levels × pillars. Pillar names are filled in after the documents are generated.
- `foundations/setup-zeevolution-skills`, `foundations/cloud-workspace`, `foundations/doc-templates`, `foundations/disciplines`.
- **New category — software engineering:** `software-engineering/create-adr` (Architecture Decision Records: compress a spec + plan, from merged PRs, interview, or supersede) and `software-engineering/service-handoff` (service-ownership handoff with interview, repo evaluation, observability baseline and checklists).

### 🔌 Added — delivery and quality

- **Manual fallback**: with no connector, no filesystem or no Python, `/career-hub-toolkit` delivers filled-in Markdown documents plus a HOW-TO-PASTE guide (Google Docs, Word, Notion, Confluence) — as files or in the chat.
- `cloud-workspace/scripts/make_bundle.py` renders a whole hub (Files or Manual) in one command; `templates/career-management/bundle.yaml` lists the documents.
- Test suite mirroring the repository (unit, contract, e2e, LibreOffice formula tests), staged CI, nightly and release workflows, pre-commit.
- Manual Kit file names omit characters Windows cannot store. The 1:1 notes file is `01 - 🎶 1-1 Notes` in English and `01 - 🎶 Notas de 1-1` in Portuguese. The title inside the document stays "1:1".

### 📄 Added — documents (career-management)

- `00 Career Hub` — central page; "meet every two weeks" block; one "Development plan: Growth or Focus" row.
- `01 1:1 Notes` — Working Agreement, bi-weekly 1:1 with SBI status lines, quarterly Career Check with follow-up, Review Conversation.
- `02 Growth Plan` — self-analysis and three moves with rules; alternative to the Focus Plan.
- `03 Brag Document` — goals, quarterly self-assessment, work log.
- `04 Focus Plan` — two-quarter plan; alternative to the Growth Plan.
- `05 Ladder Assessment` — automated spreadsheet (dropdowns, expectations by level, gap and readiness, chart, history) plus a text fallback.
- `06 Performance Review`, `07 Evidence Doc`, `08 Onboarding Plan 30/60/90`.
