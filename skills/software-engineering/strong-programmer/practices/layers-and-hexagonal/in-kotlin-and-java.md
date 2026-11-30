# Layers in Kotlin and Java

How the layers look on the JVM: modules, visibility, automated checks, wiring, and the types that cross a boundary. The concepts are in [layers and hexagonal architecture](README.md). Check the project's version before using a feature: [Kotlin features by version](../../languages/kotlin/versions.md), [Java features by version](../../languages/java/versions.md).

## Module layout

A layout for a new service, or for an existing one migrating by agreement:

| Module | Holds | Depends on |
|---|---|---|
| `domain` | Entities, value objects, domain services | The standard library only: no framework dependencies |
| `application` | Use cases and the driven ports they need | `domain` |
| `adapters-web` | Controllers, request and response DTOs | `application`, `domain`, the web framework |
| `adapters-persistence` | Repository implementations, entities or row mappers, migrations | `application`, `domain`, JDBC or JPA |
| `adapters-<client>` | One module per external system, such as `adapters-calendar` | `application`, `domain`, its HTTP client or SDK |
| `bootstrap` | The composition root: `main`, configuration, wiring | Everything |

```kotlin
// settings.gradle.kts
rootProject.name = "clinic"
include("domain", "application", "adapters-web", "adapters-persistence", "adapters-calendar", "bootstrap")
```

With modules, the build enforces the dependency rule: `domain` can't import Spring when Spring isn't on its classpath. Maven lists the same modules in the parent POM's `<modules>`. Inside each module, package by feature — `…application.booking`, `…application.reminders` — rather than by kind (`services`, `repositories`). Repository interfaces may live in `domain`, next to their aggregates; a small service often merges `domain` and `application` into one `core` module.

In an existing project, keep its layout. One module with a package per layer or per feature, plus an architecture test, gives most of the benefit. Move toward the layout above only as an agreed migration, with an owner and a plan ([when the existing way is the problem](../existing-codebase.md#when-the-existing-way-is-the-problem)).

## Visibility

- **Kotlin `internal`** is visible inside one module only (KiA §4.1.3). Keep DTOs and mappers `internal` to their adapter module, or `private` to their file, and make public only what `bootstrap` needs to construct the adapters. It is public in bytecode, so Java code in another module can still reach it.
- **Java package-private** — no modifier — keeps a class inside its package. An adapter package can expose the adapter class, or one factory, and keep its DTOs and mappers package-private.
- **JPMS** (Java 9): a `module-info.java` that `exports` only the API packages hides the rest, public classes included. It's optional for applications: add it only where the project already uses modules.

```java
module com.example.clinic.application {
    requires transitive com.example.clinic.domain;    // the exported ports use domain types
    exports com.example.clinic.application.booking;    // use cases and ports; every other package stays hidden
}
```

## Enforcing the boundaries

Write the rule down as a test, so CI fails on the first violation instead of a reviewer noticing the tenth. Run it in the normal test task, from the module that sees all the code (`bootstrap`, or a dedicated architecture-test module).

**ArchUnit** reads bytecode, so it checks Java and Kotlin alike. `Architectures.layeredArchitecture()` checks top-down layers; `Architectures.onionArchitecture()` checks concentric ones: the domain doesn't depend on the application or the adapters, the application doesn't depend on the adapters, and no adapter depends on another. The composition root belongs to no layer and uses all of them, so the rule must ignore it, or every `@Bean` method is reported. Both rules are about the layers you define, so framework imports in the core need a rule of their own:

```java
@AnalyzeClasses(packages = "com.example.clinic")
class ArchitectureTest {
    @ArchTest
    static final ArchRule layers = onionArchitecture()
            .domainModels("com.example.clinic.domain.model..")
            .domainServices("com.example.clinic.domain.service..")
            .applicationServices("com.example.clinic.application..")
            .adapter("web", "com.example.clinic.adapters.web..")
            .adapter("persistence", "com.example.clinic.adapters.persistence..")
            .adapter("calendar", "com.example.clinic.adapters.calendar..")
            .ignoreDependency(resideInAPackage("com.example.clinic.bootstrap.."), alwaysTrue());

    @ArchTest
    static final ArchRule frameworkFreeDomain = noClasses()
            .that().resideInAPackage("com.example.clinic.domain..")
            .should().dependOnClassesThat()
            .resideInAnyPackage("org.springframework..", "jakarta.persistence..", "com.fasterxml.jackson..", "java.sql..");
}
```

If the project has no domain services, drop `.domainServices(…)` or add `.withOptionalLayers(true)`: ArchUnit fails on an empty layer.

On a legacy codebase, wrap a rule in `FreezingArchRule.freeze(…)`: it records today's violations and fails only on new ones, so the rule can land before the cleanup. The first run needs `freeze.store.default.allowStoreCreation=true` in `archunit.properties` (it defaults to `false`); commit the store it writes.

**Konsist** reads Kotlin source. Its `assertArchitecture` block declares layers by package and the dependencies allowed between them (`dependsOn`, `dependsOnNothing`, `doesNotDependOn`, `include`). By default every file must sit in a declared layer, which is why `bootstrap` is included below. It checks only imports between declared layers — library imports are ignored — so a Spring import in the domain needs a separate declaration check on the domain's imports.

```kotlin
class LayersTest {
    @Test
    fun `dependencies point toward the core`() {
        Konsist.scopeFromProduction().assertArchitecture {
            val domain = Layer("Domain", "com.example.clinic.domain..")
            val application = Layer("Application", "com.example.clinic.application..")
            val adapters = Layer("Adapters", "com.example.clinic.adapters..")
            domain.dependsOnNothing()
            application.dependsOn(domain)
            adapters.dependsOn(application, domain)
            Layer("Bootstrap", "com.example.clinic.bootstrap..").include()
        }
    }
}
```

## Wiring

In Spring, a `@Configuration` class in `bootstrap` creates the adapters and the use cases with `@Bean` methods, and every dependency arrives through a constructor. The domain carries no Spring, JPA or Jackson annotations, so component scanning can't find it: the configuration names each bean instead.

```kotlin
@Configuration
class ClinicWiring {
    @Bean fun clock(): Clock = Clock.systemUTC()

    @Bean fun appointments(jdbc: JdbcClient): Appointments = PostgresAppointments(jdbc)

    @Bean fun calendars(http: RestClient.Builder, @Value("\${calendar.url}") url: String): Calendars =
        HttpCalendars(http.baseUrl(url).build())

    @Bean fun bookAppointment(appointments: Appointments, calendars: Calendars, clock: Clock) =
        BookAppointment(appointments, calendars, clock)
}
```

`JdbcClient` and `RestClient` are Spring Framework 6.1; Spring Boot 3.2 auto-configures a `JdbcClient` and a `RestClient.Builder`. Core tests build the same use case from fakes, without Spring: `BookAppointment(InMemoryAppointments(), FreeCalendars(), Clock.fixed(now, ZoneOffset.UTC))`.

Many Spring codebases put `@Service` and `@Transactional` on use-case classes and let component scanning find them. Where that is the convention, follow it and don't report it: it is one framework dependency in the application layer, a common and tolerable trade-off. Keep it out of the domain, and don't let it stand in for ports: a use case that calls a database or HTTP client directly is still a finding. In a new module or a design proposal, wire in a `@Configuration` class as above; without annotations, make the unit of work a port of its own, implemented in an adapter with `TransactionTemplate`.

## Persistence and transport types

JPA `@Entity` classes, Spring Data interfaces and HTTP DTOs live in adapters. Map to and from domain types at the boundary, and return domain types from repositories.

```kotlin
// adapters-persistence: no other module uses the entity; the rest of the app sees the Appointments port
@Entity
@Table(name = "appointments")
class AppointmentEntity(                                      // kotlin-jpa and kotlin-allopen plugins
    @Id var id: UUID, var patientId: UUID, var clinicianId: UUID, var startsAt: LocalDateTime, var endsAt: LocalDateTime,
)

interface AppointmentRows : JpaRepository<AppointmentEntity, UUID>

class JpaAppointments(private val rows: AppointmentRows) : Appointments {
    override fun add(appointment: Appointment) { rows.save(appointment.toEntity()) }
    override fun find(id: AppointmentId): Appointment? = rows.findByIdOrNull(id.value)?.toDomain()
}

private fun AppointmentEntity.toDomain() =
    Appointment(AppointmentId(id), PatientId(patientId), ClinicianId(clinicianId), Slot(startsAt, endsAt))
private fun Appointment.toEntity() = AppointmentEntity(id.value, patient.value, clinician.value, slot.start, slot.end)
```

- Jackson annotations (`@JsonProperty`) and bean-validation annotations (`@NotNull`, `@Size`) go on request and response DTOs. The domain's own checks live in its constructors and factories.
- An adapter translates its library's exceptions — a `DataIntegrityViolationException` from the unique key on the slot, an HTTP 404 — into the core's terms before they cross.
- In plain CRUD with no rules, a separate domain type adds a mapping and protects nothing: the controller can map the entity it gets from the repository straight to the response DTO, and the domain type arrives with the first rule. Don't return the entity from the controller: that ties the API to the schema and can fire lazy loading during serialization.

## Kotlin

Ports are interfaces; a `fun interface` (Kotlin 1.4) when the port is one call with a name worth keeping; a function type such as `(ClinicianId, LocalDate) -> List<Slot>` when it's used in one place. When the core is coroutine-based, port functions are `suspend` (Kotlin 1.3; in a `fun interface`, Kotlin 1.5) and the adapter picks the dispatcher — `withContext(Dispatchers.IO)` (kotlinx.coroutines 1.0) around a blocking driver — so the core never names one. Expected outcomes cross a port as a sealed result, not as an adapter's exception:

```kotlin
// application: the port and its outcomes, in the core's terms
fun interface Calendars {                                 // Kotlin 1.4
    fun busySlots(clinician: ClinicianId, day: LocalDate): CalendarLookup
}

sealed interface CalendarLookup {                         // Kotlin 1.5; a sealed class before
    data class Found(val busy: List<Slot>) : CalendarLookup
    data object UnknownClinician : CalendarLookup         // Kotlin 1.9; a plain object before
}

// adapters-calendar: the vendor's types and errors stop here
class ZelvoCalendars(private val zelvo: ZelvoClient) : Calendars {
    override fun busySlots(clinician: ClinicianId, day: LocalDate): CalendarLookup = try {
        CalendarLookup.Found(zelvo.events(clinician.value, day).map { Slot(it.start, it.end) })
    } catch (e: ZelvoNotFoundException) {
        CalendarLookup.UnknownClinician
    }
}
```

Timeouts and outages still propagate as exceptions: they are failures, not outcomes the core decides on.

## Java

Ports are interfaces. Boundary data is records (Java 16) — immutable, with checks (and copies of any list) in the compact constructor; results with several outcomes are sealed interfaces (Java 17), matched with pattern matching for `switch` (Java 21). On Java 17–20, no `switch` over the cases is checked, so give the result a method or use `instanceof`; below Java 16, final classes with final fields.

```java
// application: a command and a result, in the core's terms
public record BookingCommand(PatientId patient, ClinicianId clinician, Slot slot) {     // Java 16
    public BookingCommand { Objects.requireNonNull(slot, "slot"); }
}

public sealed interface BookingResult {                                                 // Java 17
    record Booked(Appointment appointment) implements BookingResult {}
    record SlotTaken(Slot slot) implements BookingResult {}
}

// adapters-web: maps HTTP to the command, and the result back to HTTP
@RestController
class AppointmentController {
    private final BookAppointment bookAppointment;

    AppointmentController(BookAppointment bookAppointment) { this.bookAppointment = bookAppointment; }

    @PostMapping("/appointments")
    ResponseEntity<AppointmentResponse> book(@RequestBody AppointmentRequest request) {
        return switch (bookAppointment.book(request.toCommand())) {                    // Java 21
            case BookingResult.Booked booked -> ResponseEntity.status(HttpStatus.CREATED).body(AppointmentResponse.from(booked.appointment()));
            case BookingResult.SlotTaken taken -> ResponseEntity.status(HttpStatus.CONFLICT).build();
        };
    }
}
```

## Sources

- [ArchUnit user guide](https://www.archunit.org/userguide/html/000_Index.html): "Layer Checks", "Architectures" (`layeredArchitecture()`, `onionArchitecture()`), "Freezing Arch Rules"
- [Konsist docs](https://docs.konsist.lemonappdev.com/): "Architectural Checks" and "Architecture Assertion"
- Herberto Graça, ["DDD, Hexagonal, Onion, Clean, CQRS, … How I put it all together"](https://herbertograca.com/2017/11/16/explicit-architecture-01-ddd-hexagonal-onion-clean-cqrs-how-i-put-it-all-together/) (2017): ports in the application layer, components split by domain
- Alistair Cockburn, ["Hexagonal Architecture"](https://alistair.cockburn.us/hexagonal-architecture/) (2005): wiring adapters into the application through its constructor
- Dmitry Jemerov and Svetlana Isakova, *Kotlin in Action*: §4.1.3 (visibility modifiers, `internal`)
- Spring Framework reference: Java-based container configuration (`@Configuration`, `@Bean`); `JdbcClient` and `RestClient`, added in 6.1
- Language versions: `fun interface`, `sealed interface` and `data object` from *What's new in Kotlin* (1.4, 1.5, 1.9); modules, records, sealed classes and pattern matching for `switch` from the JEP index (JEP 261, 395, 409, 441)
