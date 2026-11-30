# Composite

## Intent

Arrange objects into a tree, and let clients treat a single object and a group of objects through the same interface.

## Problem it solves

Some structures are part-whole hierarchies: a shipment holds items and smaller bundles, which hold more items; a discount rule combines other rules. Callers want `weight()` or `total()` on any node without asking whether it's a leaf or a group. Without Composite, every caller writes the recursion and the type checks.

## Signals it's the wrong problem

- The tree is fixed and shallow: an order always has lines, and lines never have children. Two plain classes with a list are clearer than a uniform node type.
- Leaves and groups need very different operations. Putting `add` and `remove` on leaves gives methods that throw; with little in common, there's nothing to treat uniformly.
- The codebase already models this tree another way: a sealed node type matched with `when` or `switch`, a visitor, a library's tree such as JSON nodes. Add the new node kind there instead of a second model of the same structure ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Component | The interface every node shares: the operations clients call, and optionally access to children |
| Leaf | A node with no children; does the work itself |
| Composite | A node with children; implements each operation by combining its children's results |
| Client | Works with any node through the component interface |

## Consequences

- Clients stay simple: one call works on a leaf or a whole subtree, with no type switches.
- New node kinds work with existing clients unchanged.
- The design can become too general: the types can't stop a composite from holding children it shouldn't, so those rules become run-time checks.
- Where child management lives is a trade-off. On the component, clients treat every node alike, but leaves get meaningless `add` methods (transparency). On the composite only, misuse fails at compile time, but clients must tell the two apart (safety) (GoF, Implementation, p. 167).

## Kotlin

A closed set of node kinds is a sealed hierarchy (KiA §4.1.5) whose composite case holds a list of the sealed type; operations are recursive `when` expressions, so a new kind won't compile until every operation handles it. That reverses GoF's trade-off: a new operation is one function, and a new kind touches every operation.

```kotlin
sealed interface Parcel {                     // Kotlin 1.5; a sealed class before
    data class Item(val sku: String, val grams: Int) : Parcel
    data class Bundle(val contents: List<Parcel>) : Parcel
}

fun weightInGrams(parcel: Parcel): Int = when (parcel) {
    is Parcel.Item -> parcel.grams
    is Parcel.Bundle -> parcel.contents.sumOf { weightInGrams(it) }
}
```

When other modules must add node kinds, the hierarchy can't be sealed: keep the GoF form, an interface with an operation each node implements.

## Java

A sealed interface of records (Java 17) models the closed tree; a pattern-matching `switch` (Java 21) gives the exhaustive check.

```java
sealed interface Parcel permits Item, Bundle {}

record Item(String sku, int grams) implements Parcel {}

record Bundle(List<Parcel> contents) implements Parcel {
    Bundle {
        contents = List.copyOf(contents);
    }
}

final class Parcels {
    static int weightInGrams(Parcel parcel) {
        return switch (parcel) {
            case Item item -> item.grams();
            case Bundle bundle -> bundle.contents().stream().mapToInt(Parcels::weightInGrams).sum();
        };
    }
}
```

On Java 17–20 no `switch` over the cases is checked: give `Parcel` a `weightInGrams()` method that each record implements — the classic Composite.

## Review checklist

- Is the structure really recursive — can a group hold groups — and do callers really treat nodes alike?
- Does every component operation make sense for both leaves and composites, or do leaves throw?
- Is the set of node kinds closed? Then a sealed type with an exhaustive `when` or `switch` beats open subclasses.
- Who enforces the structural rules — no cycles, which children are allowed — and are they tested?
- Is this the codebase's only model of the tree, not a second one beside an existing node type or visitor?

## Related patterns

[Decorator](decorator.md) is often used with Composite, through the same component interface; a decorator looks like a composite with one child, but it adds behavior instead of aggregating. [Flyweight](flyweight.md) lets leaves be shared, but then they can't point to their parent. [Iterator](../behavioral/iterator.md) traverses composites, [Visitor](../behavioral/visitor.md) collects the operations over them, and a child-to-parent link supports [Chain of Responsibility](../behavioral/chain-of-responsibility.md).

## Source

GoF, *Design Patterns*, Ch. 4, Composite, p. 163.
