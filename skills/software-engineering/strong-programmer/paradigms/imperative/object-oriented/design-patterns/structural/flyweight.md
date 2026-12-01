# Flyweight

## Intent

Share one object among many uses, so that very large numbers of small objects fit in memory.

## Problem it solves

A program needs a huge number of fine-grained objects — every cell of a ledger exported to a spreadsheet, every tile of a warehouse map — and most of what each one holds is the same as in thousands of others. Flyweight keeps the shared part (intrinsic state, such as a cell's font and number format) in a few shared, immutable objects. The part that varies (extrinsic state, such as the cell's position and value) stays with the caller, which passes it in on each call.

## Signals it's the wrong problem

- There's no measured memory problem. Without a heap profile showing these objects matter, sharing adds a factory, a lookup and identity surprises for nothing.
- The "flyweight" holds extrinsic state — a position, a quantity, an owner — or can be changed. Shared mutable state means one caller's change shows up everywhere.
- The objects are shared to save time, not memory: parsed templates, open connections. That's a cache or a pool; review it as one.
- The platform or the codebase already shares these values: enum constants, `Integer.valueOf`, an existing lookup of `Currency` or country instances. Use that instead of a second pool for the same values ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Flyweight | The interface whose operations take the extrinsic state as parameters |
| Concrete flyweight | Holds only intrinsic, immutable state; shared by every use |
| Flyweight factory | Hands out the shared instance for a key, creating it the first time |
| Client | Keeps or computes the extrinsic state, and gets flyweights only from the factory |

## Consequences

- Memory drops with the number of objects shared and the amount of state each would have duplicated.
- Run-time cost moves to finding, passing or computing the extrinsic state.
- Code mustn't rely on identity: two conceptually different uses are the same object.
- In a tree, shared leaves can't point to their parent; the parent has to be passed in.

## Kotlin

When the shared values are known in advance, enum entries (KiA §2.3.1) or `object`s (KiA §4.4.1) are flyweights for free. For a wrapper around one value, a value class (Kotlin 1.5) avoids the allocation in most uses, so there is nothing to share.

```kotlin
enum class CellStyle(val bold: Boolean, val numberFormat: String) {
    HEADER(bold = true, numberFormat = "@"),
    AMOUNT(bold = false, numberFormat = "#,##0.00"),
    TEXT(bold = false, numberFormat = "@")
}

@JvmInline
value class Sku(val code: String)                  // Kotlin 1.5
```

Each write passes the extrinsic state and shares the style: `sheet.write(row, column, invoice.total, CellStyle.AMOUNT)`. When the set is open — styles built from user templates — keep the map from key to instance in a class the exporter owns and injects, not in a global `object`.

## Java

Enums and `Integer.valueOf` are the JDK's own flyweights; for your own types, a factory backed by a concurrent map (`computeIfAbsent`, Java 8) hands out the shared instance. Make the flyweight a record (Java 16) or a final class with final fields.

```java
public final class CellStyles {
    private final Map<String, CellStyle> shared = new ConcurrentHashMap<>();

    public CellStyle of(boolean bold, String numberFormat) {
        return shared.computeIfAbsent(bold + "|" + numberFormat, key -> new CellStyle(bold, numberFormat));
    }
}
```

Never mutate a shared flyweight, and compare your own flyweights — like any boxed value — with `equals`, not `==`: `Integer.valueOf` only guarantees sharing for -128 to 127. Enum constants are the exception: `==` is safe and idiomatic for them.

## Review checklist

- Is there a measured memory problem, such as a heap profile or an out-of-memory error, that sharing fixes?
- Is the shared object immutable and free of extrinsic state?
- Do callers get instances only through the factory, and is the factory safe across threads?
- Does no code compare these objects by identity or rely on them being distinct?
- Is it the only sharing mechanism for these values, not a second pool beside an enum or lookup the codebase already has?

## Related patterns

Flyweight is often combined with [Composite](composite.md): a tree whose leaves are shared, which then can't hold a parent reference. [State](../behavioral/state.md) and [Strategy](../behavioral/strategy.md) objects are often best shared as flyweights.

## Source

GoF, *Design Patterns*, Ch. 4, Flyweight, p. 195.
