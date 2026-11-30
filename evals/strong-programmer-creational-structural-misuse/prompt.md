---
name: strong-programmer-creational-structural-misuse
tags: [software-engineering]
runs: 1
max_turns: 6
timeout_seconds: 300
allowed_tools: [Skill, Read, Glob, Grep]
---
Review the design of these classes. Kotlin 2.0, JVM 21.

```kotlin
class FeatureFlags private constructor() {
    companion object {
        @Volatile private var instance: FeatureFlags? = null
        fun getInstance(): FeatureFlags =
            instance ?: synchronized(this) { instance ?: FeatureFlags().also { instance = it } }
    }

    private val flags = mutableMapOf<String, Boolean>()
    fun isOn(name: String) = flags[name] ?: false
    fun set(name: String, on: Boolean) { flags[name] = on }
}

class Money private constructor(val amount: Long, val currency: String) {
    class Builder {
        private var amount: Long = 0
        private var currency: String = "EUR"
        fun amount(a: Long) = apply { amount = a }
        fun currency(c: String) = apply { currency = c }
        fun build() = Money(amount, currency)
    }
}

interface PaymentGateway {
    fun charge(amount: Money): String
}

class AcmePayGateway : PaymentGateway {
    override fun charge(amount: Money): String = "ch_123"
}

class AcmePayGatewayAdapter(private val inner: AcmePayGateway) : PaymentGateway {
    override fun charge(amount: Money): String = inner.charge(amount)
}
```
