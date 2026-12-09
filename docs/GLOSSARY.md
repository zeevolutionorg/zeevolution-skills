# 📖 Glossary

The shared language for skills, templates and docs. Use these words — don't invent synonyms.

## 📑 Contents

- [🧰 The repository](#-the-repository)
- [👥 People and modes](#-people-and-modes)
- [🗓️ Rituals](#️-rituals)
- [📄 Documents](#-documents)
- [🌱 Growth vocabulary](#-growth-vocabulary)
- [🪜 Career ladder](#-career-ladder)
- [🔌 Delivery](#-delivery)
- [🛠️ Software engineering](#️-software-engineering)
- [🔧 Technical terms](#-technical-terms)

---

## 🧰 The repository

| Term | Meaning |
|---|---|
| **Technologist** | Anyone doing technical work: engineers, data scientists, designers, product managers. |
| **Category** | A folder of skills for one aspect of a technologist's work (e.g. `career-management`). |
| **Toolkit skill** | The user-invoked entry skill of a category (`*-toolkit`) that sets up its documents. |
| **Foundations** | Shared skills every category uses: setup, cloud-workspace, doc-templates, disciplines. |

## 👥 People and modes

| Term | Meaning |
|---|---|
| **Self mode** | Building a hub for your own career. |
| **Lead mode** | Building a hub for someone you lead. |
| **Person** | Who the documents are about. |
| **Leader** | The person's manager — in self mode, the user's manager or mentor. |

## 🗓️ Rituals

| Term | Meaning |
|---|---|
| **Bi-weekly 1:1** | The recommended 1:1 every two weeks, where the Hub is walked and documents are updated. |
| **Working Agreement** | Five questions at the first 1:1 about how the person likes to work, be followed up and get feedback. |
| **Career Check** | Seven questions about direction, once a quarter (the first bi-weekly of the quarter). |

## 📄 Documents

| Term | Meaning |
|---|---|
| **Career Hub** | The central document: links every other document and sets the bi-weekly rhythm. |
| **Development plan** | Either the **Growth Plan** or the **Focus Plan** — alternatives; the pair chooses one. |
| **Growth Plan (PDI)** | Plan built from the gap to the next level: self-analysis + three moves. |
| **Focus Plan** | Plan built from the work ahead: time split, goals, what success looks like ("What do I do?"). |
| **Brag Document** | The person's running log of accomplishments and their impact. |
| **Ladder Assessment** | The automated spreadsheet: self vs leader score per pillar, evidence, readiness. |

## 🌱 Growth vocabulary

| Term | Meaning |
|---|---|
| **SBI** | Feedback format: Situation, Behavior, Impact — plus a Status line (new / improving / unchanged / resolved). |
| **Three moves** | Up to three behaviors to change next period, each with a rule that has a number in it. |
| **Arena** | The real upcoming work where the three moves will be practiced and become visible. |
| **At what cost** | The hidden price of a delivery, named in the review (rework, review load, late decisions). |
| **Main message** | The review's closing paragraph: strengths first, verdict, gap, three moves, arena. |
| **Readiness** | Share of pillars the leader scored "Operating at next level" — a conversation prompt, not a decision. |

## 🪜 Career ladder

| Term | Meaning |
|---|---|
| **Career ladder** | Levels × pillars with expectations. Optional; company or generic. |
| **Pillar** | One dimension of a career ladder. Names differ by company and are filled in after the documents are generated. |
| **Generic ladder** | A sample of the levels × pillars shape. It is not a company's ladder; replace it after the documents are generated. |

## 🔌 Delivery

| Term | Meaning |
|---|---|
| **Connector / MCP** | A Google or Microsoft tool the agent can use to create documents directly. |
| **Files fallback** | Creating real `.docx` / `.xlsx` files locally when no Drive / OneDrive tool can write. |
| **Manual fallback** | Filled-in Markdown documents + a HOW-TO-PASTE guide, when there's no connector, filesystem or Python. |
| **Manual Kit** | Release zip with Markdown, Word and spreadsheet templates for use without AI. |

## 🛠️ Software engineering

| Term | Meaning |
|---|---|
| **ADR (Architecture Decision Record)** | A short document that records one technical decision: its context, the alternatives considered, the decision and its consequences. |
| **Supersede** | Replace an older ADR with a new one; the old one stays, marked "Superseded by". |
| **Service handoff** | Transferring ownership of a service to another team (or a fresh agent session), with the context and checklists they need. |
| **Incoming / outgoing owner** | The team receiving a service / the team handing it over. |
| **Programming paradigm** | A way of structuring computation: imperative (say *how*, step by step) or declarative (say *what* you want). |
| **Approach** | A style within a paradigm: procedural, object-oriented or parallel (imperative); logic, functional or database (declarative). |
| **Knowledge map** | The tree `strong-programmer` reads: paradigms → approaches → topics, with languages across them and practices that apply anywhere. |
| **Map status** | How deep a map node goes: ✅ detailed, 🌱 fundamentals only, 🔜 planned; — in the language matrix means not applicable. |
| **Stacked PRs** | Pull requests built on top of each other and reviewed bottom-up. Keep the stack at most 3 or 4 deep, the upper ones in draft. |
| **Draft PR** | A pull request opened while work continues, so CI runs early; reviewers aren't asked yet. |
| **Conventional Commits** | A commit message format, `<type>[optional scope]: <description>`, with `!` or a `BREAKING CHANGE:` footer for breaking changes. strong-programmer uses it for every commit and PR title unless told otherwise. |
| **Should-when** | A test name that reads with the class as the subject: `should <outcome> when <condition>`. |
| **Writing for readers** | Treating code, comments, and names as an essay for a person who was not in the room. A token that only the author can expand does not belong there unless the same sentence says what it means. |
| **Test pyramid** | A suite with many fast, narrow tests and fewer tests as the scope grows. The ice-cream cone is that shape turned upside down. |
| **Narrow integration test** | A test of one boundary with one outside part, run locally. It proves values survive the crossing. It does not re-check the decisions a unit test already covers. |
| **Point of no return** | A step that can't be undone, such as an accepted payment or a sent message. Every step after it must be safe to run again or must record the work still owed. A log line is neither. |
| **Failure path** | What a step does when it fails, and what has already happened by then. strong-programmer designs it while writing the step. |
| **Additive change** | A change to a response, event or spec that only adds, so existing callers keep working. Moves, renames and removals break them. |
| **Self-review** | Reading your own diff as a reviewer who wasn't there would, before validating and opening the PR. |
| **Characterization test** | A test that records what code does today, odd parts included, so a change can't alter it unnoticed. |
| **Precedent** | A place in the codebase that already makes the same kind of change you're about to make; you read it and follow it. |
| **Branch by abstraction** | Replacing an old mechanism inside a codebase: put the new one behind the interface callers already use, move callers over in small steps, then delete the old one. |
| **Strangler fig** | The same idea at the scale of a whole system: new code grows around the old system, taking over piece by piece, until the old one can be switched off. |
| **Design pattern** | A named, proven solution to a recurring design problem, with its trade-offs — e.g. the 23 patterns of the "Gang of Four" book. |
| **Pattern misuse** | Applying a design pattern to a problem it doesn't solve, where the language already covers it, or where nothing varies yet. |
| **Code smell** | A surface sign that code may be hard to change — a hint to investigate, not a verdict. |
| **SOLID** | Five object-oriented design principles: single responsibility, open/closed, Liskov substitution, interface segregation, dependency inversion. |
| **Tidying** | A small structural change — guard clause, explaining variable, extracted helper — that makes the next behavior change easier without changing what the code does. |
| **Structure vs behavior change** | Structure changes rearrange code without changing its results; behavior changes alter what it computes. Keep them in separate commits. |
| **Layer** | A group of code with one kind of responsibility — presentation, application, domain, infrastructure — arranged so dependencies go one way. |
| **Dependency rule** | Source code dependencies point only inward, toward the business rules; the core never names frameworks, databases or delivery code. |
| **Hexagonal architecture (ports and adapters)** | An application core that talks to the outside only through ports it owns, with adapters translating to each technology. |
| **Port** | An interface (or function type) owned by the core, named for what the core needs: "store appointments", "check a clinician's calendar". |
| **Adapter** | Code that connects a port to a technology — a REST controller, a JDBC repository, an HTTP client. |
| **Driving / driven side** | Driving adapters call the core (controllers, listeners, tests); driven adapters are called by it through ports (databases, other services). |
| **Composition root** | The one place at the edge of the application that creates the adapters and wires them to the core. |

## 🔧 Technical terms

| Term | Meaning |
|---|---|
| **AI assistant / agent** | The AI tool you talk to, such as Claude or Cursor, that can use skills. |
| **Skill** | A packaged set of instructions (and sometimes templates and scripts) that teaches the assistant one practice. |
| **MCP server** | The technical name for a connector in Claude Code and Cursor: a plug-in that lets the assistant work inside another app. |
| **CI (continuous integration)** | A robot that automatically runs a list of checks on every proposed change and blocks it if anything fails. |
| **Pull request (PR)** | A proposed change to the repository, reviewed and checked before it's accepted. |
| **Release** | A published version of the repository, with downloadable files such as the Manual Kits. |
