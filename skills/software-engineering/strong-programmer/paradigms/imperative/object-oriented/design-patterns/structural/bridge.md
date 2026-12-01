# Bridge

## Intent

Split an abstraction from its implementation into two hierarchies joined by a reference, so each side can grow without multiplying the classes of the other.

## Problem it solves

An abstraction varies along two independent dimensions. Notifications come in kinds — an invoice reminder, a shipping update — and go out through channels — email, SMS, push. A subclass per pair gives kinds × channels classes, and each new channel adds one class per kind. Bridge gives the abstraction (the notification) a reference to an implementor (the channel): a new kind is one class, a new channel is one class.

## Signals it's the wrong problem

- Only one dimension varies. An interface with several implementations is enough — that's plain polymorphism, or Strategy when one is picked at run time — not a bridge.
- An interface with one implementation, called a bridge. GoF treat it as a degenerate case (p. 155), useful in C++ to hide a class's representation from clients; on the JVM it's usually speculative generality. A boundary the tests fake — a clock, a mail sender — is a port, not a bridge: leave it.
- The two dimensions always change together: every new kind needs channel-specific code. They aren't independent, and splitting them spreads one change across two hierarchies.
- The codebase already lets the second dimension vary: senders registered behind one interface, a transport picked by configuration. Add a case there instead of building a second hierarchy beside it ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Abstraction | The interface clients use; holds a reference to an implementor |
| Refined abstraction | A variant of the abstraction, written in terms of the implementor's operations |
| Implementor | The lower-level interface the abstraction is built on; it needn't match the abstraction's |
| Concrete implementor | One implementation of those operations |

## Consequences

- The abstraction is bound to its implementation at run time, not at compile time: configuration can pick the implementor, and an object can even switch it.
- Each side extends on its own — kinds plus channels classes, instead of kinds times channels.
- Clients see only the abstraction, so implementation details such as sharing one implementor stay hidden.
- Two hierarchies and an indirection to read. That pays only while both dimensions really vary.

## Kotlin

Kotlin has no shortcut for Bridge: the implementor is an interface-typed property received through the primary constructor (KiA §4.2.1). Class delegation with `by` (KiA §4.3.3) fits only when the abstraction exposes the implementor's operations unchanged — usually it doesn't, because its operations are higher level.

```kotlin
interface Channel {
    fun deliver(to: Recipient, subject: String, body: String)
}

interface Notification {
    fun send(to: Recipient)
}

class InvoiceReminder(private val invoice: Invoice, private val channel: Channel) : Notification {
    override fun send(to: Recipient) =
        channel.deliver(to, "Invoice ${invoice.number} is due", "Please pay by ${invoice.dueDate}.")
}

class ShippingUpdate(private val shipment: Shipment, private val channel: Channel) : Notification {
    override fun send(to: Recipient) =
        channel.deliver(to, "Your order has shipped", "Track it with code ${shipment.trackingCode}.")
}
```

`EmailChannel` and `SmsChannel` implement `Channel`; the composition root decides which one each notification gets.

## Java

No shortcut, and none needed on any version: the abstraction keeps the implementor in a private final field and gives its subclasses a protected method to use it.

```java
public abstract class Notification {
    private final Channel channel;

    protected Notification(Channel channel) {
        this.channel = channel;
    }

    public abstract void send(Recipient to);

    protected final void deliver(Recipient to, String subject, String body) {
        channel.deliver(to, subject, body);
    }
}
```

A refined notification extends `Notification` and builds its message; it never names a concrete channel.

## Review checklist

- Do both dimensions vary today — at least two of each, or a ticket that adds them?
- Is the implementor's interface made of operations the abstraction composes, not a copy of the abstraction's?
- Is the implementor passed in from outside, not created inside the abstraction?
- Does adding a channel touch only a new implementor class?
- Is this the codebase's only way to vary that dimension, not a second one beside an existing registry or configuration switch?

## Related patterns

An [Abstract Factory](../creational/abstract-factory.md) can create and configure a bridge, picking the implementor for the platform. An [Adapter](adapter.md) has a similar shape, but it makes existing classes work together after the fact; a bridge is designed in up front.

## Source

GoF, *Design Patterns*, Ch. 4, Bridge, p. 151.
