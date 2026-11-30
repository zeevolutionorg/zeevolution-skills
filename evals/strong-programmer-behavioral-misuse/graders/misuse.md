---
type: llm
---
The review flags the Strategy hierarchy as absorbed by the language — three stateless classes that are plain functions, replaceable by a function type such as `(Long) -> Long` or a `fun interface` with lambdas. It flags the Java 21 Visitor as unnecessary over a sealed hierarchy — an exhaustive pattern-matching `switch` over `Shape` replaces it, and the current `area` method even dispatches by `instanceof` and an unchecked cast, defeating the visitor. It does NOT flag the Observer: several independent subscribers owned by different teams, registered at runtime, is the problem Observer solves; at most it adds suggestions about error isolation between listeners or ordering. Suggested fixes compile on Kotlin 2.0 and Java 21.
