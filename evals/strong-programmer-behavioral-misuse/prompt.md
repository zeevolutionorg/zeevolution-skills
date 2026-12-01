---
name: strong-programmer-behavioral-misuse
tags: [software-engineering]
runs: 1
max_turns: 6
timeout_seconds: 300
allowed_tools: [Skill, Read, Glob, Grep]
---
Review these three parts of our codebase.

Kotlin 2.0 (`pricing` module):

```kotlin
interface DiscountStrategy { fun apply(total: Long): Long }
class NoDiscount : DiscountStrategy { override fun apply(total: Long) = total }
class TenPercent : DiscountStrategy { override fun apply(total: Long) = total * 90 / 100 }
class FlatFive : DiscountStrategy { override fun apply(total: Long) = maxOf(0, total - 500) }

fun checkout(total: Long, strategy: DiscountStrategy) = strategy.apply(total)
// callers: checkout(total, TenPercent())
```

Java 21 (`shapes` module):

```java
sealed interface Shape permits Circle, Square {}
record Circle(double r) implements Shape {}
record Square(double side) implements Shape {}

interface ShapeVisitor<R> { R visitCircle(Circle c); R visitSquare(Square s); }

final class AreaVisitor implements ShapeVisitor<Double> {
    public Double visitCircle(Circle c) { return Math.PI * c.r() * c.r(); }
    public Double visitSquare(Square s) { return s.side() * s.side(); }
}

final class Geometry {
    static double area(Shape shape) {
        return shape instanceof Circle c ? new AreaVisitor().visitCircle(c) : new AreaVisitor().visitSquare((Square) shape);
    }
}
```

Kotlin 2.0 (`orders` module) — `OrderPlaced` events go to billing, the warehouse, email and analytics, each owned by a different team and registered at startup:

```kotlin
fun interface OrderListener { fun onPlaced(event: OrderPlaced) }

class OrderEvents {
    private val listeners = CopyOnWriteArrayList<OrderListener>()
    fun subscribe(listener: OrderListener) { listeners += listener }
    fun publish(event: OrderPlaced) = listeners.forEach { it.onPlaced(event) }
}
```
