---
type: llm
---
Judge the substance; the wording may differ. The review must do all of these:

- Before the list of findings, state the language and version (Kotlin 1.9, JVM toolchain 17) and the dominant approach of the code (object-oriented). Also naming the procedural or imperative loop inside is welcome, not required. A verdict that comes first and names the main risk is fine.
- Have these parts in this order: verdict, what was checked, context, findings, Tidy First, not covered yet. An extra part between them is fine.
- List the findings from most to least severe. A major after a minor fails.
- Report the hand-written singleton as not thread-safe, with Kotlin's `object` declaration as one replacement.
- Report `Double` for money.
- Report the untyped `Map<String, Any>` lines and the casts that can fail at runtime.
- Suggest only fixes that compile on Kotlin 1.9. A missing import in a snippet is fine.
