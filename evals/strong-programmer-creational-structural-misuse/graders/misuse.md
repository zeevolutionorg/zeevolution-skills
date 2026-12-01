---
type: llm
---
The review flags all three as pattern misuse and says which kind: the hand-written double-checked Singleton is absorbed by the language (a Kotlin `object`, or better an injected instance, since it is also mutable global state with an unsynchronized map); the Builder for a two-property class is overkill (a constructor with named and default arguments, or a `data class`); the Adapter wraps a class that already implements the target interface, so it adapts nothing and should be removed. Each finding gives the concrete Kotlin replacement. It does not suggest other patterns in their place.
