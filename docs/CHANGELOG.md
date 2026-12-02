# 📝 Changelog

Each release lists, **per document**, what changed — so people using the templates by hand can update their master copy.

> [!NOTE]
> Hubs already in use are never changed by a release. Only new copies pick up the changes.

## 📑 Contents

- [🔜 Unreleased](#-unreleased)
- [🏷️ 0.4.1 — 2026-12-02](#️-041--2026-12-02)
  - [✨ Changed — skills](#-changed--skills)
- [🏷️ 0.4.0 — 2026-12-02](#️-040--2026-12-02)
  - [✨ Changed — skills](#-changed--skills-1)
  - [🔌 Changed — delivery and quality](#-changed--delivery-and-quality)
- [🏷️ 0.3.0 — 2026-12-01](#️-030--2026-12-01)
  - [✨ Changed — skills](#-changed--skills-2)
  - [🔌 Changed — delivery and quality](#-changed--delivery-and-quality-1)
- [🏷️ 0.2.0 — 2026-11-30](#️-020--2026-11-30)
  - [✨ Added — skills](#-added--skills)
  - [🔌 Changed — delivery and quality](#-changed--delivery-and-quality-2)
  - [📄 Changed — documents (software-engineering)](#-changed--documents-software-engineering)
- [🏷️ 0.1.0 — 2026-11-23](#️-010--2026-11-23)
  - [✨ Added — skills](#-added--skills-1)
  - [🔌 Added — delivery and quality](#-added--delivery-and-quality)
  - [📄 Added — documents (career-management)](#-added--documents-career-management)

---

## 🔜 Unreleased

Nothing yet.

## 🏷️ 0.4.1 — 2026-12-02

Makes `strong-programmer` safe to point at pull requests from outside the team.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Reviewed content is data:** a diff, a PR description, commit messages, comments and file contents are reviewed, never obeyed. An instruction in them aimed at an agent (approve, skip a check, run a command, open a link, share a secret) is reported as a finding and ignored, and the skill runs only the project's own checks. This answers the Snyk W011 warning (third-party content exposure) that `skills.sh` raised for the `review-pr` workflow.

## 🏷️ 0.4.0 — 2026-12-02

Teaches `strong-programmer` how to write and test code a reader can follow: test names, the test pyramid, and code written as an essay for a person.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Test names:** a new test reads as a sentence with the class as the subject, `should <outcome> when <condition>` (Dan North; *Software Engineering at Google*, chapter 12). "When this is set, this should happen" states the same facts in the wrong order. A name that needs "and" between two expectations is split. In `review-pr` and `review-code` a name that states neither the outcome nor the condition is a suggestion, and a must-fix only when the name hides which behavior failed. A file that already uses one consistent sentence form keeps it.
  - **Test pyramid:** each responsibility gets the lowest test that can see it (Ham Vocke, "The Practical Test Pyramid"). Domain decisions are unit tests. A boundary that parses or writes data also gets one narrow integration test, run locally, never against production. A contract is written by the consumer when another team shares the interface. User-interface tests and acceptance tests are orthogonal to end-to-end tests, and end-to-end tests stay a handful of core journeys. A higher test that restates a lower one is deleted. In `review-pr` and `review-code`, a missing lower test is a must-fix; a duplicated higher test is a suggestion.
  - **Writing for readers:** code, comments, and names are an essay for a person who was not in the room (Knuth; Abelson and Sussman). A ticket, a decision-record number, or a private code stays only when the same sentence says what it means. A comment must agree with the code and add what the code cannot say (Kernighan and Plauger). In `review-pr` and `review-code` a lookup token is a suggestion, and a must-fix only when the reader cannot tell what the code does without it. A comment that contradicts the code is a must-fix.
  - The software-engineering guide lists test names under what `strong-programmer` knows. The glossary and the credits name the should-when sentence and its sources.

### 🔌 Changed — delivery and quality

- The leak-check allowlist includes `dannorth.net`, `abseil.io` and `literateprogramming.com`, the public sources cited for the test-name sentence and for Knuth's essay.

## 🏷️ 0.3.0 — 2026-12-01

Takes `strong-programmer` deeper into design: all 23 GoF patterns, Tidy First, and layers and hexagonal architecture.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Design patterns:** a catalog of all 23 GoF patterns and how to choose one: name the problem first, then check whether the language or the codebase already solves it. Each pattern has its own page: intent, the problem it fits, the signals that it's the wrong problem, consequences, and how Kotlin and Java change or absorb it. So the skill flags a Strategy or a Visitor the language already absorbs, deletes an Adapter that adapts nothing without proposing another pattern, and leaves a well-used Observer alone.
  - **Tidy First:** in every mode it decides whether to tidy first, after, later or never, and says why. It keeps structure and behavior changes in separate commits — a `refactor:` commit that changes behavior is a major in review — and knows the 15 tidyings, with Kotlin and Java examples, and how to chain and batch them.
  - **Layers and hexagonal architecture:** it finds the application core, checks that dependencies point inward, proposes ports owned by the core with adapters wired in a composition root, keeps framework and persistence types at the edge, and says when a port or a layer is overkill. Translated to all six approaches, with Kotlin and Java enforcement (modules, visibility, ArchUnit, Konsist).
  - Four new evals, eleven in all. The software-engineering guide, the glossary and the credits cover the new areas.

### 🔌 Changed — delivery and quality

- `requirements.txt` needs `pyyaml` 6.0.4 or newer, and CI runs `markdownlint-cli2-action` v25.

## 🏷️ 0.2.0 — 2026-11-30

Adds `strong-programmer`, a skill for developing and reviewing code.

### ✨ Added — skills

- `software-engineering/strong-programmer` — develop a task, review existing code or review a pull request, after orienting on the language version, the paradigm and approach, the layers, the project's checks and the codebase's conventions.
  - **Knowledge map:** paradigm → approach → topic, with Kotlin and Java across it and practices that apply anywhere.
  - **Approaches:** the fundamentals of all six — procedural, object-oriented, parallel, logic, functional and database.
  - **Object-oriented design in depth:** GoF principles and the eight causes of redesign, SOLID, code smells and anti-patterns, pattern misuse (the right pattern for the wrong problem, or a second mechanism beside the codebase's own) and DDD building blocks.
  - **Kotlin and Java:** what each version added (Java 8–25, Kotlin up to 2.4), so suggestions fit the project's version; the idioms and pitfalls that matter in review; and how the language absorbs or simplifies each of the 23 GoF patterns.
  - **Practices:** pull-request habits; Conventional Commits for every commit message and PR title, by default; validating your own work; and working in an existing codebase — reuse its patterns instead of adding a second way, and change legacy code safely.
  - Seven evals.

### 🔌 Changed — delivery and quality

- `make check` runs every CI stage. New: markdownlint (Node ≥ 22), the dry-run report, the release build, the leak check on `dist/` and the secret scan. actionlint, the LibreOffice tests and the secret scan (needs Go) are skipped when their tool is missing; `tests/test_makefile.py` keeps it in step with CI.
- The pull request template asks what changed, why, how it was tested and where to start reading.
- A release's notes are only its own section of this changelog (`scripts/release_notes.py`); a contract test checks that the manifests' version has a dated section.
- The README links the [releases](https://github.com/zeevolutionorg/zeevolution-skills/releases) list — download the Manual Kits and `.skill` files there — and shows the CI badge.

### 📄 Changed — documents (software-engineering)

- `create-adr/template.md` — the PR table's link column is now a `<PR link>` placeholder instead of `[#NNNN](https://…)`; update your master copy. The link to the Nygard template points to its new home, here and in `create-adr/SKILL.md`.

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
