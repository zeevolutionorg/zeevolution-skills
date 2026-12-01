# Iterator

## Intent

Let callers walk the elements of a collection one by one without knowing how the collection stores them.

## Problem it solves

Callers need to go through the elements of an aggregate you own — a tree of product categories, a ledger split across files, the results of a paged API — without depending on how it's stored, and sometimes in several orders or with several walks at once. A client for Acme's paged invoices API lets callers loop over every invoice while it fetches the next page only when the loop needs it. The aggregate keeps its representation private and can change it without breaking a caller.

## Signals it's the wrong problem

- A hand-written iterator class over a standard `List`, `Set` or `Map`: expose the collection as a read-only type, or return a `Sequence` or a stream.
- A getter returns the internal mutable collection "so callers can iterate": that exposes exactly what the pattern hides. Return a read-only view, a copy, or a walk.
- Callers need a size, random access or a lookup, not a walk: give them a collection or a query method.
- The codebase already solves this another way — a pagination helper, a cursor or streaming type in its data-access layer. Return that instead of a second iterator type ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Iterator | Declares how to get the next element and whether there is one |
| Concrete iterator | Tracks the current position in one walk over one aggregate |
| Aggregate | Declares how to get an iterator |
| Concrete aggregate | Returns the iterator that fits its representation |

## Consequences

- One aggregate supports several traversals — orders, filters — without growing its interface.
- Several walks can be in progress at once, since each iterator keeps its own position.
- The aggregate's own interface stays small.
- Changing the aggregate during a walk is a hazard unless the iterator defines what happens; Java's standard collections fail fast with `ConcurrentModificationException`.
- External iterators, where the caller asks for the next element, are more flexible; internal ones, where the caller passes a function as with `forEach`, are simpler to use correctly.

## Kotlin

Implementing `Iterable<T>`, or an `operator fun iterator()` — even as an extension — makes a type work in `for` loops (KiA §7.3.4). For lazy walks, return a `Sequence` (KiA §5.3) and build it with `sequence {}` and `yield` (Kotlin 1.3) instead of a hand-written `hasNext` / `next` class.

```kotlin
class AcmeInvoices(private val client: AcmeInvoicesClient) {
    fun all(): Sequence<Invoice> = sequence {           // Kotlin 1.3
        var cursor: String? = null
        do {
            val page = client.fetchPage(after = cursor)
            yieldAll(page.items)
            cursor = page.nextCursor
        } while (cursor != null)
    }
}
```

A caller that stops after the first match fetches only the pages it read. `sequence {}` can't call suspending functions; for a suspending client, build a `Flow` with `flow {}` (kotlinx.coroutines 1.3) instead.

## Java

`Iterable<T>` makes a type work in for-each (Java 5); a `stream()` method (Java 8) gives callers lazy pipelines. Hand-write an `Iterator` only for lazy traversal of your own structure.

```java
public final class Ledger implements Iterable<Entry> {
    private final List<Entry> entries = new ArrayList<>();

    public void record(Entry entry) {
        entries.add(entry);
    }

    @Override
    public Iterator<Entry> iterator() {
        return Collections.unmodifiableList(entries).iterator(); // remove() throws
    }

    public Stream<Entry> stream() {
        return entries.stream();
    }
}
```

Callers write `for (Entry entry : ledger)` or `ledger.stream().filter(...)`, and never see the list. Replacing a hand-written iterator with one of these is a `refactor:` commit; changing a public return type, say from `List` to `Stream`, breaks callers and is a `refactor!:` in a library.

## Review checklist

- Does the type expose a walk — `Iterable`, `Sequence`, a stream — rather than its internal mutable collection?
- Is a hand-written `hasNext` / `next` class doing what a standard collection, a `Sequence` or a stream already does?
- Is a lazy walk really lazy, with no full fetch or copy hidden at the start, and are connections or files closed when a caller stops early?
- Is it clear what happens when the aggregate changes during a walk?
- Is this the codebase's pagination or streaming type, not a second iterator beside it?

## Related patterns

[Composite](../structural/composite.md) structures are common aggregates to walk. Polymorphic iterators come from a [Factory Method](../creational/factory-method.md) — `iterator()` is one. A [Memento](memento.md) can capture a walk's position, and a [Visitor](visitor.md) can apply an operation to each element an iterator reaches.

## Source

GoF, *Design Patterns*, Ch. 5, Iterator, p. 257.
