# Memento

## Intent

Capture an object's internal state in an opaque snapshot, so the object can be restored to it later without exposing that state to anyone else.

## Problem it solves

An object must go back exactly to an earlier state — undo in an editor, rolling back a tentative change, a checkpoint before a risky step — and that state is internal, so a caller can't save and rebuild it through the public interface. A route planner tries a re-route that rebalances loads across trucks; when the dispatcher rejects it, the planner must return to the previous plan exactly. The planner hands out a snapshot only it can read, and an undo history keeps the snapshots without looking inside.

## Signals it's the wrong problem

- The object is immutable: keep a reference to the previous value. There's nothing to snapshot.
- "Undo" means loading an earlier version from the database or an audit table: that's persistence or history, not a memento.
- The state is already public, as in a data class or a record of plain values: a copy is enough, and there's no encapsulation to protect.
- Each snapshot copies large state on every change: keep the state immutable, so a snapshot is a reference, or store only what changed (GoF p. 287).
- The codebase already solves this another way — event sourcing, versioned entities, an undo manager from its UI framework. Use that instead of a second history ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Memento | Holds a snapshot of the originator's state; opaque to everyone else |
| Originator | Creates a memento of its current state, and restores itself from one |
| Caretaker | Keeps mementos — an undo stack, a checkpoint — and never looks inside |

## Consequences

- Encapsulation holds: only the originator reads its snapshots.
- The originator stays simple; the caretaker decides how many snapshots to keep and when to drop them.
- Snapshots can be expensive when the state is large or snapshots are frequent.
- Letting only the originator read a memento is hard in some languages (GoF p. 286); nesting and visibility get close in Kotlin and Java.
- The caretaker doesn't know how big a memento is, so a long history can hold a lot of memory unnoticed.

## Kotlin

An outer Kotlin class can't see the `private` members of a class nested in it (KiA §4.1.3). So nest the snapshot as a `private` class behind an opaque interface: callers hold the interface, which exposes nothing, and only the originator sees the data. Use a plain class: a `data class` would add a `toString()` that prints the snapshot to anyone holding it. Copy mutable collections into the snapshot, or keep the state immutable as here.

```kotlin
class RoutePlan(legs: List<Leg>) {
    private var legs: List<Leg> = legs.toList()

    sealed interface Snapshot                          // Kotlin 1.5; a sealed class before

    private class State(val legs: List<Leg>) : Snapshot

    fun snapshot(): Snapshot = State(legs)

    fun restore(snapshot: Snapshot) {
        legs = when (snapshot) { is State -> snapshot.legs } // an expression: checked against the sealed cases
    }

    fun reroute(from: Depot, to: Depot) { legs = legs.map { it.redirect(from, to) } }
}
```

The caretaker is any list of `RoutePlan.Snapshot`: push before `reroute`, pop to undo. Because `legs` is replaced rather than changed, a snapshot is a reference, not a copy.

## Java

Records (Java 16) make snapshots short, but record accessors and `toString()` are public. Nest the record privately in the originator and hand out an opaque type, or keep it package-private. Java lets an outer class read its nested classes' private members, so a static nested class with private fields does the same on any version.

```java
public final class RoutePlan {
    public interface Snapshot {}                       // what the caretaker sees: nothing

    private record State(List<Leg> legs) implements Snapshot {}

    private List<Leg> legs;

    public RoutePlan(List<Leg> legs) {
        this.legs = List.copyOf(legs);
    }

    public Snapshot snapshot() {
        return new State(legs);
    }

    public void restore(Snapshot snapshot) {
        this.legs = ((State) snapshot).legs();
    }
}
```

## Review checklist

- Can the caretaker read or change what's inside a snapshot? It shouldn't.
- Is the snapshot deep enough: no mutable collections shared with the live object?
- How many snapshots are kept, how big can they get, and is the history bounded?
- Would keeping the previous immutable value be simpler?
- Is this the codebase's only undo or history mechanism, not a second one beside event sourcing or versioning?

## Related patterns

[Command](command.md) uses mementos to undo, and an [Iterator](iterator.md) can keep its position in one. [Prototype](../creational/prototype.md) also copies an object, but to make a new one, not to restore the old one.

## Source

GoF, *Design Patterns*, Ch. 5, Memento, p. 283.
