# Observer

## Intent

Let one object announce a change to any number of dependents without knowing who they are, so that each one reacts on its own.

## Problem it solves

A library catalog records each change in a book's available copies, and several parts of the system react: reservations offers the copy to the next member in the queue, the reading-list page refreshes its "available now" badge, and the recommendations index stops suggesting books nobody can borrow. Each reaction belongs to a different part of the system and subscribes on its own; a new one, such as a notice for branch staff, joins without touching the catalog. The catalog's change doesn't depend on any of their results, and it doesn't know how many there are. That open set of independent dependents is what Observer is for (GoF applicability, p. 294): a listener list or a published event is the right design here, and a review shouldn't flag it.

## Signals it's the wrong problem

- One dependent, known in advance and required: the subject's operation isn't done until that dependent has run. Call it directly; a listener hides who does the work and whether its failure fails the operation.
- The subscribers must run in a fixed order, share a transaction, roll back together, or send back an answer the subject needs. That's a sequence of calls, not a broadcast: observers are independent by design, and a notification returns nothing.
- The codebase already publishes changes another way — an event bus, domain events collected on aggregates, the framework's application events, a message broker between services. Add an event type to it instead of a second listener mechanism ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md): its first example is an Observer with one known listener.

## Structure

| Participant | Role |
|---|---|
| Subject | Keeps its observers, lets them subscribe and unsubscribe, and notifies all of them after a change |
| Observer | The interface, usually one method, that receives the notification |
| Concrete observer | Reacts to the change, using what the notification carries (push) or reading more from the subject (pull) |

## Consequences

- Subjects and observers vary independently: an observer is added without editing the subject or the other observers, a lower-layer subject can notify a higher-layer observer without depending on it, and the subject broadcasts without caring how many observers there are.
- Unexpected updates: an observer can't see what its reaction costs, and one change can cascade through observers that are subjects themselves (p. 296). The flow is hard to follow, too, because subscriptions are wired far from the code that notifies; GoF find Mediator easier to understand for this reason (p. 346).
- Failure, ordering and lifetime are undefined until you define them: one throwing observer can stop the rest, a slow one delays the subject, and an observer that never unsubscribes is kept alive.

## Kotlin

A listener is a function type, or a `fun interface` (Kotlin 1.4) when the role needs a name; either way subscribers register lambdas. Here the catalog is the subject and notifies once its own change is done. A `CopyOnWriteArrayList` lets one thread register while another notifies, and catching per listener keeps one failing listener from stopping the others:

```kotlin
class Catalog(private val copies: CopyLedger, private val onListenerError: (AvailabilityChanged, Exception) -> Unit) {
    private val availabilityListeners = CopyOnWriteArrayList<(AvailabilityChanged) -> Unit>()

    fun onAvailabilityChanged(listener: (AvailabilityChanged) -> Unit) { availabilityListeners += listener }

    fun recordReturn(bookId: BookId) {
        val change = copies.returnOne(bookId)
        for (listener in availabilityListeners) {
            try {
                listener(change)
            } catch (e: Exception) {
                onListenerError(change, e)
            }
        }
    }
}
```

In a codebase that already uses coroutines, a `SharedFlow` for events or a `StateFlow` for a current value does this job without a hand-written list (kotlinx.coroutines 1.4; `Flow` itself 1.3); elsewhere a listener list is fine, and switching isn't a finding. It's a library: check its version, not Kotlin's. Expose the read-only type and keep the `MutableSharedFlow` private. `Delegates.observable` (KiA §7.5.3) reacts to changes of one property: one callback, not an open set of subscribers.

## Java

A listener interface, or a standard `Consumer<T>`, written as lambdas (Java 8). Return a handle so short-lived subscribers can unsubscribe:

```java
public final class AvailabilityEvents {
    private static final Logger log = LoggerFactory.getLogger(AvailabilityEvents.class);
    private final List<Consumer<AvailabilityChanged>> listeners = new CopyOnWriteArrayList<>();

    public Runnable subscribe(Consumer<AvailabilityChanged> listener) {
        listeners.add(listener);
        return () -> listeners.remove(listener);
    }

    public void publish(AvailabilityChanged change) {
        for (Consumer<AvailabilityChanged> listener : listeners) {
            try {
                listener.accept(change);
            } catch (RuntimeException e) {
                log.warn("listener failed for book {}", change.bookId(), e);
            }
        }
    }
}
```

`java.util.Observable` is deprecated since Java 9; don't use it in new code. `java.util.concurrent.Flow` (Java 9) defines reactive-streams interfaces with back-pressure, implemented by `SubmissionPublisher` or a reactive library: right for asynchronous streams, overkill for in-process listeners. If the codebase has a message broker, notifications that must survive a crash or reach another service go there; an in-memory list is for in-process reactions. Without evidence that a dependent can't miss a notification, ask about durability as a question, not a finding.

## Review checklist

- Are there several independent dependents today, or is the subject open by design to subscribers it can't know, such as a library's extension point?
- When an observer throws or is slow, do the others still run, and does the subject's operation still succeed?
- Does any observer rely on another's effect or on running order? Then it's a sequence, not a broadcast.
- Does the subject notify only when its state is consistent, and who unsubscribes observers that live shorter than it?
- Is this the codebase's event mechanism, or a second one beside its event bus, domain events or broker?

## Related patterns

[Mediator](mediator.md) centralizes the communication that Observer distributes; an object that maps subjects to observers and decides how to update them is a mediator (p. 300), and GoF suggest making it a [Singleton](../creational/singleton.md). A [Template Method](template-method.md) on the subject can make the notification its last step, so observers never see a half-made change (p. 298).

## Source

GoF, *Design Patterns*, Ch. 5, Observer, p. 293.
