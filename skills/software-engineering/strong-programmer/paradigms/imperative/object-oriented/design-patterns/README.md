# Design patterns

The 23 patterns of the Gang of Four catalog, what each one is for, and how to tell whether one fits. A pattern is a named solution to a recurring problem in a context: it pays for its extra types and indirection only when the code has that problem. Each detailed file gives the pattern's intent, the signals that it's the wrong problem, its consequences, and what Kotlin and Java change.

## How to choose

1. **Start from the codebase.** If it already has a mechanism for this variation — an interface with one implementation per case picked from a registry, a dependency-injection container that chooses implementations, an event publisher — extend it. A second mechanism for the same job is misuse even when both are well built ([working in an existing codebase](../../../../practices/existing-codebase.md#extend-dont-fork)).
2. **Then start from the problem, not the pattern.** Say it in one sentence without a pattern name, and run the fit check in [pattern misuse](../pattern-misuse.md). The variation the pattern encapsulates must exist today.
3. **Find candidates.** The [eight causes of redesign](../principles.md#the-eight-causes-of-redesign) name the patterns that guard against each one; the Intent column below, and GoF's Table 1.2 (p. 30) of what each pattern lets you vary, narrow the list.
4. **Read the candidate's intent and applicability, then its consequences** (GoF §1.7, p. 28) — not only its structure diagram. GoF's first step in using a pattern is to read its Applicability and Consequences sections to make sure it fits (§1.8, p. 29).
5. **Check what the language already gives you** on the project's version: [Kotlin](../../../../languages/kotlin/object-oriented.md#patterns-the-language-absorbs), [Java](../../../../languages/java/object-oriented.md#patterns-the-language-absorbs). Where the language absorbs a pattern, the hand-written structure is noise in new code.
6. **Weigh it against the simplest code that passes the tests.** In `develop`, name the pattern and the variation it serves under **Design choices**; removing a misapplied pattern is its own `refactor:` commit.

## Catalog

| Pattern | Family | Intent | GoF page | Status |
|---|---|---|---|---|
| [Abstract Factory](creational/abstract-factory.md) | Creational | Create families of related objects through one interface, without naming their concrete classes | 87 | ✅ |
| [Builder](creational/builder.md) | Creational | Keep a step-by-step construction process apart from the representation it produces | 97 | ✅ |
| [Factory Method](creational/factory-method.md) | Creational | Let subclasses decide which class a creation operation returns | 107 | ✅ |
| [Prototype](creational/prototype.md) | Creational | Create objects by copying a configured example | 117 | ✅ |
| [Singleton](creational/singleton.md) | Creational | Guarantee one instance of a class, reachable from one well-known place | 127 | ✅ |
| [Adapter](structural/adapter.md) | Structural | Let a class with an incompatible interface work where another interface is expected | 139 | ✅ |
| [Bridge](structural/bridge.md) | Structural | Split an abstraction from its implementation so each can vary on its own | 151 | ✅ |
| [Composite](structural/composite.md) | Structural | Build part-whole trees that clients treat the same way as single objects | 163 | ✅ |
| [Decorator](structural/decorator.md) | Structural | Add responsibilities to one object at run time by wrapping it, instead of subclassing | 175 | ✅ |
| [Facade](structural/facade.md) | Structural | Give a subsystem one simpler entry point | 185 | ✅ |
| [Flyweight](structural/flyweight.md) | Structural | Share fine-grained objects so that large numbers of them stay affordable | 195 | ✅ |
| [Proxy](structural/proxy.md) | Structural | Stand in for another object to control access to it | 207 | ✅ |
| [Chain of Responsibility](behavioral/chain-of-responsibility.md) | Behavioral | Pass a request along a chain of handlers until one takes it, so the sender doesn't pick the receiver | 223 | ✅ |
| [Command](behavioral/command.md) | Behavioral | Turn a request into an object that can be passed around, queued, logged or undone | 233 | ✅ |
| [Interpreter](behavioral/interpreter.md) | Behavioral | Represent a small language's grammar as objects that evaluate its sentences | 243 | ✅ |
| [Iterator](behavioral/iterator.md) | Behavioral | Walk a collection's elements without exposing how it stores them | 257 | ✅ |
| [Mediator](behavioral/mediator.md) | Behavioral | Move how a group of objects interact into one object, so they stop referring to each other | 273 | ✅ |
| [Memento](behavioral/memento.md) | Behavioral | Capture an object's state so it can be restored later, without breaking its encapsulation | 283 | ✅ |
| [Observer](behavioral/observer.md) | Behavioral | Notify every dependent automatically when an object changes | 293 | ✅ |
| [State](behavioral/state.md) | Behavioral | Change an object's behavior when its internal state changes, as if it changed class | 305 | ✅ |
| [Strategy](behavioral/strategy.md) | Behavioral | Make a family of algorithms interchangeable behind one interface | 315 | ✅ |
| [Template Method](behavioral/template-method.md) | Behavioral | Fix an algorithm's skeleton and let subclasses supply some of its steps | 325 | ✅ |
| [Visitor](behavioral/visitor.md) | Behavioral | Add operations over an object structure without changing the classes of its elements | 331 | ✅ |

## Families

**Creational** (Ch. 3, p. 81) — how objects get made. They keep the rest of the code from knowing which classes it instantiates and how those objects are built and assembled. Factory Method varies the class through subclassing; Abstract Factory, Builder and Prototype hand creation to a separate object; Singleton controls how many instances exist. In Kotlin and Java much of this is a constructor, a named factory function or dependency injection; the patterns earn their place when the choice of class really varies. GoF note that designs often start with Factory Method and move to the others only where more flexibility turns out to be needed (p. 136).

**Structural** (Ch. 4, p. 137) — how classes and objects combine into bigger ones: converting an interface, wrapping an object to add behavior or control access, sharing small objects, treating trees like single objects, putting one entry point in front of a subsystem. Most use object composition, so the structure can change at run time. Several look alike — Adapter, Decorator and Proxy all wrap an object — and differ in intent, which is where misnamed classes come from.

**Behavioral** (Ch. 5, p. 221) — algorithms, and how responsibility and communication are split between objects. They trade direct control flow for objects that know less about each other, so a reader follows the connections instead of the calls. In both languages, function types and lambdas absorb several of them — Strategy, Command, Template Method — and sealed types matched exhaustively — Kotlin `when` expressions, Java pattern matching for `switch` (Java 21) — cover Visitor and State over types you own.

## Sources

- Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software* (1994): Ch. 1, §1.7 "How to Select a Design Pattern" (p. 28) and §1.8 "How to Use a Design Pattern" (p. 29–31), Table 1.2 (p. 30); Ch. 3 Creational Patterns (p. 81) and its closing discussion (p. 135–136); Ch. 4 Structural Patterns (p. 137); Ch. 5 Behavioral Patterns (p. 221); each pattern's Intent at the page in the catalog
