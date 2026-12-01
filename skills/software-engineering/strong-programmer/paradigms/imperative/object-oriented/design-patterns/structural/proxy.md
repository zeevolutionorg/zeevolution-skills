# Proxy

## Intent

Put a stand-in with the same interface in front of an object, to control when and how the real object is reached.

## Problem it solves

Sometimes callers shouldn't reach an object directly. It may be expensive to create and often unused (a virtual proxy), live in another process (a remote proxy), need a permission check on each call (a protection proxy), or need bookkeeping on access — counting, locking, loading on first use (a smart reference). The proxy implements the subject's interface, so callers don't change, and decides when to forward.

## Signals it's the wrong problem

- The proxy changes the interface: new methods, other types. That's an [Adapter](adapter.md), or a [Facade](facade.md) over several objects; name it for what it does.
- Access checks, caching or remote calls are hidden where callers can't see the cost: what looks like a local read makes a network call, or silently refuses. When callers must plan for it, show it in the name or the type — a `suspend` function, a result type.
- It adds behavior unrelated to access, such as formatting or enrichment. That's a [Decorator](decorator.md).
- The codebase already gets this from its framework: transaction or security proxies, an ORM's lazy-loading proxies, a generated HTTP client. Use that mechanism instead of a hand-written proxy beside it ([working in an existing codebase](../../../../../practices/existing-codebase.md#extend-dont-fork)).
- See [pattern misuse](../../pattern-misuse.md).

## Structure

| Participant | Role |
|---|---|
| Subject | The interface both the real object and the proxy implement |
| Real subject | The object that does the work |
| Proxy | Implements the subject, holds or knows how to reach the real subject, and decides when to forward |
| Client | Uses the subject's interface and can't tell which one it has |

## Consequences

- One level of indirection that can do several jobs: hide that an object is remote, defer its creation, check access, keep track of use.
- Clients don't change when a proxy is added or removed.
- A proxy can also hide copy-on-write: a large object is copied only when someone changes it.
- The indirection hides cost and failure modes — latency, refused calls, a first call much slower than the rest — behind code that looks local.

## Kotlin

`by lazy` (KiA §7.5.2) is a virtual proxy for a property: the value is computed on first access and, by default, safely across threads. Class delegation with `by` (KiA §4.3.3) writes the forwarding for the methods a proxy lets through.

```kotlin
class LazyHolidayCalendar(load: () -> HolidayCalendar) : HolidayCalendar {
    private val real by lazy(load)

    override fun isHoliday(day: LocalDate): Boolean = real.isHoliday(day)
}

class GuardedAccounts(private val inner: Accounts, private val user: CurrentUser) : Accounts by inner {
    override fun close(id: AccountId) {
        if (!user.mayCloseAccounts) throw AccessDenied("user ${user.id} may not close accounts")
        inner.close(id)
    }
}
```

That is also the risk for a protection proxy: every method you don't override passes through unchecked, including ones added to the interface later. When every call must be checked, forward by hand, so a new interface method doesn't compile until it's guarded.

## Java

Java has no `by lazy`: a virtual proxy keeps the real subject in a field it fills on first use, with the holder idiom or a memoizing `Supplier`. `java.lang.reflect.Proxy` (Java 1.3) builds a proxy for any interface at run time; with a lambda as the handler (Java 8), a smart reference that counts calls fits in one method.

```java
public final class CountingProxies {
    public static <T> T counting(Class<T> type, T target, AtomicLong calls) {
        InvocationHandler handler = (proxy, method, args) -> {
            calls.incrementAndGet();
            try {
                return method.invoke(target, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        };
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[] {type}, handler));
    }
}
```

The `catch` matters: without it, callers get an `UndeclaredThrowableException` instead of the subject's own exception. Frameworks build the same kind of proxy, or a subclass through a bytecode library, to put transactions, security and caching around beans. Know when a call skips it: a call from one method of a bean to another goes through `this`, not the proxy, so in Spring a `@Transactional` method called from its own class starts no transaction. Move it to another bean; annotating the calling method instead widens the transaction to the whole call. Class-based proxies also can't override `final` methods.

## Review checklist

- Does the proxy keep the subject's interface exactly?
- Which kind is it — virtual, remote, protection, smart reference — and does its name say so?
- Can callers see the cost it hides — latency, a slow first call, refusals — and how failures reach them?
- Where the change relies on a framework proxy, does a self-call or a `final` method bypass it?
- Is it the codebase's only mechanism for this kind of access control, not a hand-written proxy beside the framework's?

## Related patterns

An [Adapter](adapter.md) gives an object a different interface; a proxy keeps the same one, though a protection proxy may refuse some calls. A protection proxy can be built exactly like a [Decorator](decorator.md); the difference is purpose — a decorator adds responsibilities, a proxy controls access.

## Source

GoF, *Design Patterns*, Ch. 4, Proxy, p. 207.
