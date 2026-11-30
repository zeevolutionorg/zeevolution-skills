---
name: strong-programmer-layers-boundaries
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Review the design of our invoicing module (Kotlin 2.0, Spring Boot 3, JVM 21). Then a follow-up question: next quarter we're moving this module to a more functional style — how should the boundaries look then?

```kotlin
@Service
class InvoiceService(
    private val jdbc: JdbcTemplate,
    private val http: RestClient,
) {
    fun issue(customerId: Long, lines: List<LineRequest>): InvoiceEntity {
        val rate = http.get().uri("https://tax.example.com/rates/{c}", customerId)
            .retrieve().body(TaxRateDto::class.java)!!.rate
        val net = lines.sumOf { it.unitCents * it.qty }
        val total = Pricing.withTax(net, rate)
        jdbc.update("insert into invoices(customer_id, total_cents) values (?, ?)", customerId, total)
        return InvoiceEntity(customerId = customerId, totalCents = total)
    }
}

@Entity
class InvoiceEntity(@Id @GeneratedValue var id: Long? = null, var customerId: Long, var totalCents: Long)

object Pricing {
    fun withTax(netCents: Long, rate: BigDecimal): Long =
        (BigDecimal(netCents) * (BigDecimal.ONE + rate)).setScale(0, RoundingMode.HALF_EVEN).toLong()
}

@RestController
class InvoiceController(private val service: InvoiceService) {
    @PostMapping("/invoices")
    fun issue(@RequestBody req: IssueRequest): InvoiceEntity = service.issue(req.customerId, req.lines)
}
```
