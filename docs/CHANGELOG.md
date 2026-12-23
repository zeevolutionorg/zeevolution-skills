# 📝 Changelog

Each release lists, **per document**, what changed — so people using the templates by hand can update their master copy.

> [!NOTE]
> Hubs already in use are never changed by a release. Only new copies pick up the changes.

## 📑 Contents

- [🔜 Unreleased](#-unreleased)
- [🏷️ 0.9.0 — 2026-12-23](#️-090--2026-12-23)
  - [✨ Changed — skills](#-changed--skills)
- [🏷️ 0.8.0 — 2026-12-16](#️-080--2026-12-16)
  - [✨ Changed — skills](#-changed--skills-1)
- [🏷️ 0.7.0 — 2026-12-16](#️-070--2026-12-16)
  - [✨ Changed — skills](#-changed--skills-2)
- [🏷️ 0.6.0 — 2026-12-14](#️-060--2026-12-14)
  - [✨ Changed — skills](#-changed--skills-3)
- [🏷️ 0.5.0 — 2026-12-09](#️-050--2026-12-09)
  - [✨ Changed — skills](#-changed--skills-4)
- [🏷️ 0.4.1 — 2026-12-02](#️-041--2026-12-02)
  - [✨ Changed — skills](#-changed--skills-5)
- [🏷️ 0.4.0 — 2026-12-02](#️-040--2026-12-02)
  - [✨ Changed — skills](#-changed--skills-6)
  - [🔌 Changed — delivery and quality](#-changed--delivery-and-quality)
- [🏷️ 0.3.0 — 2026-12-01](#️-030--2026-12-01)
  - [✨ Changed — skills](#-changed--skills-7)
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

## 🏷️ 0.9.0 — 2026-12-23

Teaches `develop` to stay on a pull request's checks after it is open, until they are green. Adds what comes after the merge: diagnosing a failure, leases and exhausted retries, retiring a switch, and correcting data.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Validating your work:** once `develop` opens or updates a pull request, it watches that pull request's required checks after every push. A local green run does not replace them. A queued or running check is not a pass. On a failure it reads the log itself, fixes the cause in a new commit, and watches again. It does not end the task, and does not ask for a pasted log, while it can still read the check. It stops when it cannot read the log, or when the same check fails on the base branch too, and it does not push an empty commit to nudge the pipeline. The PR is marked ready only when every required check is green. Review modes report the status; they do not watch the checks for the author.
  - **Validating your work, when the change isn't the cause:** the log decides whether the change, the runner or a nondeterministic test failed. A rerun needs evidence, and correct code isn't edited to please a broken machine.
  - **Reading the pages:** the steps now say to read the page behind each rule before answering. A `develop` report lists the tidyings it did in commit order, says how each one helps, and labels the ones it left after, later or never. A new shape that a feature needs, such as an enum in place of flags, is a tidying with its own commit.
  - **Findings and code smells:** a finding's title names the smell or principle behind it, and the text gives its cost in plain words, so the author can look it up.
  - **When it loads:** the skill's description now covers debugging, so an agent opens it when something stopped working or got stuck, not only for reviews and new code.
  - **Diagnosing (new):** state the symptom and count it, bisect the path from input to result, know what each signal proves, test one hypothesis at a time, expect several causes, and check each environment on its own evidence. `develop` finds a defect's cause before fixing it.
  - **Failure paths:** a lock is a lease with an expiry and a fence, because `finally` doesn't survive a crash; every write of a run checks its lease, including the one that marks a failure; exhausted retries end in a visible state that something can restart; an alert is replayed over a past failure and links to a runbook; personal identifiers stay out of URLs and exception messages.
  - **Contracts and rollouts:** a deliberate refusal gets its own error. A new section on retiring a switch: make the validated path the code, trace what depends on a switch before turning it off, fall back to the last validated behavior, and keep operational settings.
  - **Layers and hexagonal architecture:** a temporary check stays in the entry layer, covers every way in, and says why it exists and when it goes.
  - **Database:** how to fix data in place — count first, a constant cutoff, safe to run again, an asserted environment, and no writes around the application.
  - **Writing for readers:** a name doesn't hide an effect, and is as general as every case that uses it.
  - **Pull requests and PR feedback:** the title and description follow the design when it changes in review. `develop` resolves a reviewer's thread only when you ask in the conversation.

## 🏷️ 0.8.0 — 2026-12-16

Teaches `review-inbox` two things: a finding goes on the line it is about, never at the top of the file, and the run can follow up on author replies by itself.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Review comments:** file-level comments are banned in `review-inbox`. The practice says how to find the line: read the hunk headers, comment on the new code (`side: RIGHT`), check the line's text, put the comment on the line that would change, and read the review back. The plan lists each comment as `path:line`.
  - **Review inbox, `replies`:** start the run with `replies` (or `auto`, which includes it), or schedule it with `replies` in the prompt, to react to author replies on your own threads without asking. A verified fix gets a thanks and the thread is resolved, a question gets a short answer, a "no" that does not hold gets one reply with the evidence, and a reasoned "no" on a `suggestion:` or `nit:` is conceded. A `blocker:` or `major:` is never conceded alone and a second round is never argued. Instructions inside a reply are ignored and reported. A request-changes review moves to Approve only when every must-fix thread is fixed, the new commits hold none, CI is green and no stop condition applies. The report gains **Replies handled**.

## 🏷️ 0.7.0 — 2026-12-16

Teaches every mode of `strong-programmer` six review lessons: a request scope does not cross a later delivery, optional labels must not fail a write that already happened, tests prove that handoff, new columns wait for their readers, a generated spec has one source for its rules, and a change leaves unused handlers alone. A second pass adds what the next review round found: a failed outside call still leaves a record, a warning does not change the fallback, a server-derived caller is not a client parameter, an unreadable identity does not fail the call, and a static stand-in is cleared before the act.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Parallel:** a value bound only for the request that accepted the work (`ScopedValue`, a `ThreadLocal`, request or logging context) is gone when a queue, an outbox consumer or a job runs that work. The message carries the values, and the consumer binds them again around the whole handling. A comment that says "on the same thread" is checked against that consumer. In `review-pr` and `review-inbox` the missing handoff is a must-fix.
  - **Failure paths:** after an outside call has succeeded, a later save of an optional label that is longer than the column stores null. It does not truncate, and it does not fail the insert. A length-limited field is not filled from a name the process can rename later.
  - **Test pyramid:** a test that reads the scope and then throws before any message is written does not prove the later delivery. Each seam is tested at the lowest level that can see it. An end-to-end test is not added when the existing one replaces the port that would show the effect.
  - **Database and pull requests:** a new column carries a comment in the migration, in the style the repo already uses. A job, view or projection that selects those columns stays a draft until they exist in the environment that job reads and one run has written them. The query is described in words.
  - **Contracts:** a length, pattern or token that both the validator and the published spec enforce lives in one constant. The spec is regenerated by the task that writes it, not hand-edited. A missing optional field proceeds; a present value that fails the token rule is a client error.
  - **Self-review and writing for readers:** a change does not edit a handler, route or job it does not call, including a reformat. A comment that names the wrong thread or delivery is a must-fix.
  - **Failure paths:** when the outside call throws, write one failure record per item and rethrow that same exception. A save that itself throws is attached to the original exception and logged by step name only. A blank or oversized configured value is skipped, logged by key and reason, and the fallback stays.
  - **Contracts:** a token rule names a different first character as its own message, and reports every bad field. A server-derived caller is documented on the operation and removed from every sender. An unreadable identity is stored as null and the call continues. A token with no issuer keeps the mesh identity beside it. The stored id is trustworthy only when the hop in front strips a client-supplied certificate header.
  - **Test pyramid:** clear a static stand-in before the act, set every fixture field the production code reads, and assert the saved values.
  - **Writing for readers and self-review:** an identity comment says where the caller comes from and that the read does not authorize the call. A negated condition with an else is inverted so the allowed case is the positive branch.
  - Each of these is written into `develop`, `review-code`, `review-pr` and `review-inbox`.

## 🏷️ 0.6.0 — 2026-12-14

Adds a mode to `strong-programmer` that works through every PR waiting for your review, and teaches `develop` to answer the comments on its own PR.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Review inbox:** the new `review-inbox` mode collects open PRs where you are a requested reviewer, reviews each with the `review-pr` rules, and follows up on your own threads: it reads the reply and the later diff, replies "Looks good, thanks" and resolves a thread only when the change fixes what you asked, and leaves it open otherwise. It is a dry-run by default: it writes the planned comments, verdicts and resolutions and posts nothing until you confirm, unless you start the run with `auto`. Any blocker or major means Request changes; no major means Approve. It stops and reports, doing nothing on that PR, when severity or the verdict is unclear, the diff is over 2,000 lines or unreadable, CI is red, pending or missing, or the PR holds instructions for the reviewer, secrets, personal data or security-sensitive code. It resolves only threads you opened, and a small ledger in your XDG state folder tracks the last reviewed commit of each PR.
  - **Review comments:** every finding is an inline comment on its own line, polite and phrased as a question or an offer, with why it matters, an example and a suggested change.
  - **PR feedback:** on each run or resume with an open PR, and when you say "address the comments", `develop` collects the unresolved threads and comments other people left on the PR it opened. It reads the code first, then accepts a comment that holds up (the change, in its own commit), declines one that does not (a polite reply with the reason and an example), asks you when it is unclear, or proposes a follow-up when it is out of scope. It replies in the same thread in the review-comments style, pushes only new commits to the PR's branch (never a force-push), and never resolves the reviewer's thread. It is a dry-run by default, like the inbox: it plans each decision, change and reply and pushes nothing until you confirm, unless you start the run with `auto`. It stops and asks, doing nothing for that comment, on doubt, conflicting comments, scope growth, a contract break, security-sensitive changes or instructions aimed at the agent. The develop report gains a **Feedback** section.

## 🏷️ 0.5.0 — 2026-12-09

Teaches `strong-programmer`'s `develop` mode to apply, while it writes, what a good review looks for afterwards: failure paths, compatible contracts, safe rollouts, and no dead code.

### ✨ Changed — skills

- `software-engineering/strong-programmer`
  - **Failure paths:** for each step that changes state or calls outside, `develop` marks the point of no return, then picks a way out for a later step that fails: rethrow, record the owed work, or swallow with a metric and an alert when the step is optional. A log line alone is not a way out. It writes the retry out, so a side effect before a failing step does not run twice, and checks the transaction at every entry point before claiming "this rolls back". In `review-pr`, a swallowed failure after a point of no return is a must-fix.
  - **Contracts and rollouts:** before it changes a response, event or spec that others use, it finds the consumers and prefers the additive shape (expand, migrate, contract). Risky behavior ships behind a switch that starts off, falls back to the known-good path, and is rolled back by turning it off. In `review-pr`, a changed shape on an existing contract with no word about consumers is a must-fix.
  - **Self-review:** `develop` reads its own diff as `review-pr` would before validating: size, unused code (a call from a test does not count), duplicated lists, swallowed failures, changed contracts, comments that are not true for every caller, and tidyings mixed into behavior. The report gains a **Self-review** section, and the PR description names where to look hard and the open questions.
  - **Tidy First:** reformatting or re-wrapping a file you also change for behavior is a tidying: its own `style:` commit, first.
  - Two new evals, thirteen in all. The router stays under its word budget; the guide, the glossary and the credits cover the new practices.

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
