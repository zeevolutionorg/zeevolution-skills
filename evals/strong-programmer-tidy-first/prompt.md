---
name: strong-programmer-tidy-first
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Add a "same-day" delivery option to this method: it costs 25.00 and is only available inside the city. The project is on Java 11. Show me the commits you'd make — don't push anything.

```java
public double calculate(Order o, boolean express, boolean intl) {
    double c = 0;
    if (o != null) {
        if (o.getItems() != null && o.getItems().size() > 0) {
            if (intl) {
                c = 30;
                if (express) {
                    c = c + 20;
                }
            } else {
                c = 7.5;
                if (express) {
                    c = c + 10;
                }
            }
            // old promo, ended 2021
            // if (o.getCoupon() != null && o.getCoupon().equals("FREESHIP")) { c = 0; }
            if (o.getTotal() > 200) {
                c = 0;
            }
        }
    }
    return c;
}
```
