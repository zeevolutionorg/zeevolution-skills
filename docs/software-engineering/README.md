# 🛠️ Software engineering

> 🛠️ **Category: software engineering** · three skills: recording decisions, handing services over, developing and reviewing code. [All categories →](../README.md)

## 📑 Contents

- [🏛️ /create-adr](#️-create-adr)
- [🤝 /service-handoff](#-service-handoff)
- [💪 strong-programmer](#-strong-programmer)
- [✋ Without AI](#-without-ai)

---

## 🏛️ /create-adr

Writes one durable **Architecture Decision Record** — the *why* behind a technical decision, readable years later.

| | |
|---|---|
| 📐 **Format** | Nygard (Title, Status, Context, Decision, Consequences) + MADR's **Alternatives considered** |
| 🔀 **Four ways in** | **compress** a shipped spec + plan · **from-pr** (one PR or a stack) · **free-prompt** (an interview) · **supersede** an older ADR |
| 💬 **Always asks first** | The input mode and the destination folder — it never guesses a location |
| ✂️ **Stays short** | Size budget (~2,500 tokens), names only 1–2 "anchor" classes, leaves the *how* to the code |
| 🧹 **Safe cleanup** | Asks before deleting compressed sources; optionally updates `mkdocs.yaml` |

```text
/create-adr
```

## 🤝 /service-handoff

Builds a **service-ownership handoff** — for a new team, or a fresh agent session — as a Markdown document with actionable checklists.

| | |
|---|---|
| 🧭 **Any scope** | One service, several services, or a whole domain across repos (backend, frontend, mobile, libraries, infra, alerts, data) |
| 💬 **Interviews you first** | Handoff type, outgoing and incoming owners, docs, decisions, risks, on-call, channels |
| 🔎 **Reads the repos** | Ownership files, recent changes (themed, not raw logs), open PRs — via local clones or the `gh` CLI |
| 📈 **Observability baseline** | Traffic, errors, latency, alerts and on-call — from observability tools when available, otherwise marked TBD |
| ✅ **Checklists** | Incoming-owner checklist, learning plan, per-repo ownership-transfer PRs |

```text
/service-handoff What will the next owner focus on?
```

> [!TIP]
> Want the handoff as a Google Doc or Word file? Ask for it — the skill hands the Markdown to **cloud-workspace**, which creates the document or falls back to a `.docx` / paste guide.

## 💪 strong-programmer

Develops a task and answers the comments on its own pull request, reviews existing code, reviews a pull request, or works through every pull request waiting for your review — and orients itself before it judges or writes anything.

| | |
|---|---|
| 🧭 **Orients first** | Language and version, the paradigm and approach the code is written in, the layers, the project's checks and CI |
| 🔀 **Four modes** | `develop` · `review-code` · `review-pr` · `review-inbox` |
| 🗺️ **Knowledge map** | Paradigms → approaches → topics, with languages across them and practices for any paradigm ([map](../../skills/software-engineering/strong-programmer/map.md)) |
| 📏 **Pull-request habits** | Small, sliced, stacked at most 3 or 4 deep, opened as drafts, described for a reviewer with no context; reviews that block only on must-fix items |
| 📝 **Conventional Commits** | Every commit message and PR title follows [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/#specification) by default — unless you ask for another format, or the repository enforces one |
| ✅ **Validates its own work** | Runs what CI runs, stays on the open PR's checks until they are green, and says what it couldn't run |
| 🧩 **Fits the codebase** | Finds precedents and reuses the codebase's patterns instead of adding a second way; changes legacy code safely (Chesterton's fence, characterization tests, seams, migrating with a plan) |

It steps in on its own when you ask for a review or an implementation. You can also call it:

```text
/strong-programmer review PR #123
```

### What it knows today

| Area | Status |
|---|---|
| Paradigms and the six approaches | 🌱 fundamentals of each approach; object-oriented ✅ |
| Object-oriented: principles, smells, pattern misuse, DDD building blocks | ✅ |
| Design patterns (the 23 GoF patterns) | ✅ all 23: intent, when it's the wrong problem, Kotlin and Java |
| Kotlin and Java | ✅ features by version (Java 8–25, Kotlin up to 2.4), to target suggestions at the project's version; object-oriented idioms and pitfalls; how each language absorbs or simplifies the GoF patterns, and which stay class-level designs; 🌱 version detection and the procedural, functional and parallel approaches |
| Pull requests, validating your work, working in an existing codebase | ✅ including how to tell a broken runner from a broken change |
| Diagnosing | ✅ bisects the path from input to result, knows what each signal proves, expects several causes, and checks each environment on its own evidence, in every mode |
| Fixing data in place | ✅ counts first, bounds the set with a constant, safe to run again, asserts the environment, and doesn't write around the application |
| Test names | ✅ `should <outcome> when <condition>`, in `develop`, `review-code` and `review-pr` |
| Writing for readers | ✅ code and comments as an essay for a person; no lookup tokens; a comment that names the thread must be true, in every mode |
| Test pyramid | ✅ which test covers which responsibility — unit, narrow integration, contract, UI, end-to-end — and proves the handoff rather than the prelude; a static stand-in is cleared before the act, in every mode |
| Failure paths | ✅ the point of no return, swallowed errors, retries, transaction boundaries, optional metadata that must not fail the write, a failed call that still leaves a record, locks that expire, retries that end in a state, alerts proven against a past failure, and personal data kept out of URLs and errors, in every mode |
| Review inbox | ✅ every PR waiting on you: dry-run first, inline polite comments with examples, thread follow-up, stop-and-report on doubt |
| PR feedback | ✅ `develop` answers the comments on the PR it opened: reads the code, then accepts, declines with an example, asks or defers; dry-run first, never force-pushes, never resolves the reviewer's thread unless you ask, stops on doubt, conflicts, contract breaks or instructions aimed at it |
| Contracts and rollouts | ✅ additive changes, finding consumers, switches that start off, rollback, one source for a generated rule, a derived caller that is not a client parameter, a refusal with its own error, and retiring a switch, in every mode |
| Self-review | ✅ reads the diff first: size, unused code, duplicates, failure paths, contracts, claims, and handlers the change does not call, in every mode |
| Tidy First | ✅ first / after / later / never, the 15 tidyings, managing them, coupling and cohesion |
| Layers and hexagonal architecture | ✅ dependency rule, ports and adapters, composition root, temporary checks at the entry, overkill signals; in all six approaches; enforced in Kotlin and Java |

✅ detailed · 🌱 fundamentals only · 🔜 planned

In a 🔜 area, or a language it doesn't list, the skill works from general knowledge and lists it under **Not covered yet** in its report.

Next: detailing the other approaches (functional, parallel, database, …) and more languages.

## ✋ Without AI

The templates are plain Markdown you can copy into your docs tool:

- 🏛️ [ADR template](../../skills/software-engineering/create-adr/template.md)
- 🤝 [Handoff template](../../skills/software-engineering/service-handoff/template.md) · [Stack cheat-sheet](../../skills/software-engineering/service-handoff/stack-cheatsheet.md)
- 💪 [strong-programmer knowledge map](../../skills/software-engineering/strong-programmer/map.md) — what the skill knows, with a link to every file
