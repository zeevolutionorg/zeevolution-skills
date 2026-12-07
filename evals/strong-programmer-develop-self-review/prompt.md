---
name: strong-programmer-develop-self-review
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
I wrote this change to the order lookup endpoint and I'm about to open the pull request. Review your own work first, the way you would before opening it, tell me what you'd fix and what you would write in the PR description. The project is on Java 17; don't push anything.

The old endpoint answered `{"id": 42, "status": "SHIPPED"}`, and a locked OpenAPI spec says so. My diff:

```diff
 public class OrderController {
-    public OrderVO get(long id) {
-        return OrderVO.from(orders.find(id));
+    public OrderLookupResponse get(long id) {
+        return new OrderLookupResponse(OrderVO.from(orders.find(id)), lookups.outcomeFor(id));
     }
 }

+public record OrderLookupResponse(OrderVO order, String outcome) {}
```

```diff
 public class OrderService {
-    public OrderService(OrderRepository orders) {
+    public OrderService(OrderRepository orders, HolidayCalendar holidays) {
         this.orders = orders;
+        this.holidays = holidays;   // not used anywhere in the class yet
     }
+
+    private static final Set<OrderStatus> FINISHED = EnumSet.of(DELIVERED, CANCELLED, RETURNED);
+
+    public boolean isFinished(Order o) { return FINISHED.contains(o.status()); }
 }
```

```java
public enum OrderStatus {
    NEW, SHIPPED, DELIVERED, CANCELLED, RETURNED;

    public boolean isFinished() {
        return this == DELIVERED || this == CANCELLED || this == RETURNED;
    }
}
```
