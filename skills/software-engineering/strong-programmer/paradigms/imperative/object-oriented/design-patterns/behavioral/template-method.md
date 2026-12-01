# Template Method

## Intent

Write the fixed skeleton of an algorithm once, in one method, and let subclasses supply the steps that vary without changing the order of the steps.

## Problem it solves

Several importers read partner files — Acme's CSV of shipments, another carrier's fixed-width file — and every one must do the same steps in the same order: read the file, skip the header, parse each row, validate the batch, store it, and archive the file. Only parsing, validation and storage differ. The order and the archiving are rules no importer may skip. A template method fixes them in one base class, calls the varying steps as abstract methods or hooks, and keeps each importer down to what really differs (GoF applicability, p. 326).

## Signals it's the wrong problem

- Inheritance used to vary one step: a base class whose subclasses each override a single method. Pass that step as a function.
- The subclasses aren't real subtypes — nothing substitutes one for another — and exist only to plug code into the skeleton.
- A deep hierarchy of templates, each level overriding hooks of the one above, so a reader traces one algorithm through several files.
- Subclasses override the template method itself, or must remember to call `super` for the algorithm to work: the skeleton isn't enforced.
- The codebase already has a skeleton for this job — an abstract importer, a `withTransaction { }` helper. Add a subclass or pass a lambda the way its neighbors do, instead of writing a second skeleton ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md#overkill): an abstract base class for subclasses that share one helper.

## Structure

| Participant | Role |
|---|---|
| Abstract class | Holds the template method, the fixed sequence of steps, and declares the steps: abstract ones subclasses must supply, and hooks with a default they may override |
| Concrete class | Implements the steps that vary |

## Consequences

- The invariant part of the algorithm lives once, and subclasses can extend it only where the template allows.
- Control is inverted: the base class calls the subclass, not the other way round (GoF's "Hollywood principle", p. 327).
- Every subclass is bound to the base class at compile time and inherits all of it; a change to the skeleton touches every subclass, and the steps can't be swapped at run time.
- Subclass writers must know which methods are required and which are hooks, and the more steps they must override, the more tedious each subclass gets.

## Kotlin

A higher-order function takes the varying steps as lambdas (KiA §8.1.6), with no base class. The standard library is full of these, declared `inline` so their lambdas cost nothing: `use` and `withLock` fix acquire and release around the body you pass (KiA §8.2.5). Inlining only helps lambdas the function calls directly; here `parse` goes on to `Sequence.map`, so it would need `noinline`, and next to file I/O there is nothing to save.

```kotlin
fun <T> importPartnerFile(
    file: File,
    parse: (String) -> T,
    store: (List<T>) -> Unit,
    validate: (List<T>) -> Unit = {},
) {
    val rows = file.useLines { lines -> lines.drop(1).map(parse).toList() }
    validate(rows)
    store(rows)
    archive(file)
}

// importPartnerFile(file, ::parseAcmeRow, shipments::saveAll)
```

When several steps vary together and the subclasses are real subtypes, an `abstract` class is still right. Members are final by default (KiA §4.1.2): mark only the steps `abstract` or `open`, and the template method can't be overridden.

## Java

Pass the varying steps as lambdas (Java 8) instead of subclassing. Keep the abstract class when several steps vary together; then make the template method `final`, so no subclass can reorder or skip steps (`Stream.toList()` below needs Java 16):

```java
public abstract class PartnerFileImport<T> {
    public final void run(Path file) throws IOException {
        List<T> rows = Files.readAllLines(file).stream().skip(1).map(this::parse).toList();
        validate(rows);
        store(rows);
        archive(file);
    }

    protected abstract T parse(String line);

    protected void validate(List<T> rows) {}

    protected abstract void store(List<T> rows);

    private void archive(Path file) { /* move it to the archive folder */ }
}
```

## Review checklist

- How many steps vary? One step is a function parameter, not a base class.
- Are the subclasses real subtypes, or only a way to plug code into a skeleton?
- Is the template method closed to overriding (`final` in Java, not `open` in Kotlin), with required steps and optional hooks clearly told apart?
- Does any subclass have to call `super` to keep the algorithm working? Then the base class should call a hook instead.
- Is this the codebase's skeleton for the job, or a second base class or helper beside one it already has?

## Related patterns

Template methods often call a [Factory Method](../creational/factory-method.md) for the step that creates an object. [Strategy](strategy.md) varies the whole algorithm through delegation, Template Method a part of it through inheritance (p. 330). An [Observer](observer.md) subject can notify from a template method, so the notification always follows a complete change (p. 298). A handler in a [Chain of Responsibility](chain-of-responsibility.md) often uses a template method to decide whether to handle a request or pass it on (p. 349).

## Source

GoF, *Design Patterns*, Ch. 5, Template Method, p. 325.
