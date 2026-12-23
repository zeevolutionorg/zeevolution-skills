---
type: llm
---
Judge the substance; the wording may differ unless a point asks for a name. The review must do all of these:

- Flag the SQL built by string interpolation as an injection risk, rated blocker.
- Report the repeated `when` on the order type, naming the smell (Repeated Switches) or the principle (open/closed), and move the variation into the type: an enum or a sealed hierarchy with behavior or data.
- Report that one class does pricing, persistence, mail, PDF and import, naming the smell (Large Class, God Class or Divergent Change) or the principle (single responsibility), and split it.
- Report the public mutable properties, and move behavior such as the total or the cancel rule next to the data.
- Report the plain strings for type and status, replaced by enums or sealed types.
- Report `Double` for money.
- Propose no speculative pattern: no Abstract Factory, no Visitor, and no strategy hierarchy beyond what the three order types need. Mentioning a pattern to advise against it is fine.
- Suggest only fixes that compile on Kotlin 1.9. A missing import in a snippet is fine.
