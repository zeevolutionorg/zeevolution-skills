# Layers and hexagonal architecture

A strong programmer assumes software is built in layers, whatever the paradigm: a core that holds the rules, and an edge that talks to people, frameworks, databases and other systems. The goal is to read, test and change the rules without the edge — and to recognize when a small program needs none of this. The same idea in each of the six approaches is in [layers in every paradigm](paradigms.md); modules, visibility, automated checks and wiring are in [layers in Kotlin and Java](in-kotlin-and-java.md).

## Layers

A layer is a group of code with one kind of responsibility, arranged so that dependencies between groups go one way.

- **Logical layers, not physical tiers.** A layer is a unit of code: a file, a package, a Gradle module. A tier is where code runs: a browser, a server, a database. All three classic layers can run in one process on a laptop (Fowler).
- **Strict or relaxed.** In strict layering, each layer calls only the one directly below it; in relaxed layering, it may call any layer below. Most codebases are relaxed. What matters is that nothing calls upward.
- **Top-down or concentric.** The classic stack runs presentation → domain → data, so the domain depends on the data layer. In the concentric arrangement the data layer depends on the domain instead, by implementing an interface the domain owns; Fowler notes this variation is often called hexagonal architecture. The rest of this page describes the concentric form.
- **Every scale.** The split shows up in a system (services), a module (packages), a class (a use case that calls entities and ports) and a single function: parse the input, decide, then act. A function that decides halfway through reading and writing is the smallest layering problem there is.
- **Domain first in large systems.** Once each layer grows large, top-level packages named `web`, `service` and `repository` stop helping. Split by domain first — scheduling, patient records, prescriptions — and layer inside each part (Fowler; Graça calls the parts components).

## The dependency rule

Martin names the one rule every variant shares: "source code dependencies can only point inwards" ("The Clean Architecture", section "The Dependency Rule"). Inner code never names anything declared in an outer layer — no class, function or annotation — and doesn't use data formats an outer layer defines. In practice, the core contains none of:

- framework annotations and types: `@RestController`, `@Entity`, `@JsonProperty`, `ResponseEntity`;
- SQL and persistence types: `JdbcTemplate`, `ResultSet`, `EntityManager`, `JpaRepository`;
- HTTP clients, message-broker clients and vendor SDKs;
- configuration lookups: environment variables, property files, system properties.

The standard library is fine, and so are small libraries the team treats as part of the language, such as a date-time or units-of-measure library. One common exception: `@Service` and `@Transactional` on use-case classes where that is the codebase's convention ([wiring](in-kotlin-and-java.md#wiring)); never in the domain.

Control still flows outward: the use case calls the repository, which calls the database. Only the source dependency is reversed — the core declares the interface and the outer layer implements it. That is dependency inversion at the scale of a whole application ([principles](../../paradigms/imperative/object-oriented/principles.md#solid)).

**How to check:** read the imports of the core files. One `import org.springframework…` or `import java.sql…` in the domain is a finding; so is a core package that imports an adapter package. A test can make the check permanent ([enforcing the boundaries](in-kotlin-and-java.md#enforcing-the-boundaries)).

## Ports and adapters

Cockburn's observation is that the asymmetry that matters is inside versus outside, not top versus bottom: the user interface and the database leak into business logic the same way, and are kept out the same way ("Hexagonal Architecture", "Nature of the Solution").

- **A port** is a purposeful conversation between the core and something outside it — "store appointments", "check a clinician's calendar". The core owns it and defines it in its own vocabulary, shaped by what the core needs rather than by what a tool happens to offer (Graça). In code it is usually an interface, or a function type when the conversation is a single call.
- **An adapter** converts between one technology and one port: a JDBC class implementing `Appointments`, an HTTP client implementing `Calendars`, an in-memory fake implementing either in tests. A port usually has several adapters.
- Ports and Adapters is, in Cockburn's words, "a particular use of the Adapter pattern": the GoF [Adapter](../../paradigms/imperative/object-oriented/design-patterns/structural/adapter.md) applied at the boundary of a whole application.
- **The core runs headless.** A test drives it through the same entry points the user interface uses, with in-memory adapters on the other side: no web server, database or network. Cockburn's suggested sequence of work starts there — a test harness and an in-memory database first, then the user interface, then the real database.
- **A pure function needs no port.** It talks to nothing outside, so it already belongs to the core: call it directly and test it with plain asserts. `fitsIn` below is one.

```kotlin
// core: the port, named for what the core needs
fun interface Calendars {                                    // Kotlin 1.4
    fun busySlots(clinician: ClinicianId, day: LocalDate): List<Slot>
}

// core: a pure rule; it talks to nothing outside, so it needs no port
fun fitsIn(slot: Slot, hours: WorkingHours): Boolean =
    slot.start.toLocalTime() >= hours.opens && slot.end.toLocalTime() <= hours.closes

// adapter: the HTTP API of Zelvo, a fictional calendar provider; RestClient is Spring Framework 6.1
class HttpCalendars(private val http: RestClient) : Calendars {
    override fun busySlots(clinician: ClinicianId, day: LocalDate): List<Slot> {
        val events = http.get().uri("/calendars/{id}/events?day={day}", clinician.value, day)
            .retrieve().body(ZelvoEvents::class.java)
        return requireNotNull(events).items.map { Slot(it.start, it.end) }   // the vendor's types stop here
    }
}

// test adapter: the same port, no network
val freeAllDay = Calendars { _, _ -> emptyList() }
```

## Driving and driven sides

Cockburn borrows a distinction from use cases: a primary actor drives the application, and the application drives secondary actors. Adapters come in the same two kinds; he calls them primary and secondary, and also driving and driven ("The Left-Right Asymmetry").

| Side | Who starts the conversation | Examples | Interface needed? | Test it with |
|---|---|---|---|---|
| Driving (primary) | The outside calls the core | Controllers, message listeners, CLI commands, scheduled jobs, tests | Usually not: the adapter calls the use-case class | Tests that call the use case the way the controller does |
| Driven (secondary) | The core calls the outside | Repositories, clients for other services, publishers, clocks, id generators | Yes: the core owns the port, the adapter implements it | In-memory fakes in core tests; the real infrastructure in the adapter's own tests |

- On the driving side, the port and the use case that implements it both live in the core. An interface in front of the use case buys little when nobody swaps it: you refactor a use case, you don't replace it (Graça). Add one when several implementations really exist, or when the codebase's convention already has them.
- On the driven side, the port is what keeps the core independent: the core compiles against the interface, and the adapter outside implements it.
- Test each driven adapter against the real thing — a database in a container, a stub HTTP server — not with mocks of the library it wraps. Freeman and Pryce's rule is to mock only types you own.

### Temporary checks stay at the entry

Parnas's rule for splitting a program is to hide each decision that is likely to change. A rollout check is the decision most certain to change: it is written to be deleted. Put it in the driving adapter, before the call into the core, and return early. The domain never learns that a rollout exists, so deleting the check leaves the domain and its tests as they were.

```kotlin
@PostMapping("/transcripts")
fun request(@RequestBody body: TranscriptRequest): TranscriptResponse {
    // Temporary: transcripts open one faculty at a time, while each office learns the process.
    // Delete this line when every faculty is open.
    rollout.requireOpen(body.faculty)
    return transcripts.request(body.toCommand()).toResponse()
}
```

- **Cover every way in.** The endpoint, the message listener and the nightly import can all start a transcript. List the callers of the use case; a check on one of them is a gap, not a rollout.
- **Guard the start, not the middle.** A request accepted while the faculty was open must finish after it closes. A retry of accepted work isn't a new entry.
- **Say why, and until when.** The comment gives the reason and the condition that removes the check. Without both, it becomes a fence nobody dares to take down ([legacy code](../existing-codebase.md#legacy-code)).
- **Share it at the second entry.** One caller doesn't need an abstraction. When a second entry needs the same check, extract it, inside the entry layer.
- **Keep real rules in the core.** "Only enrolled students may ask for a transcript" is true with or without a rollout. If the check would survive the rollout, it belongs to the domain.

## Composition root

One place, at the edge, creates the adapters, hands them to the core and starts it: `main`, a Spring `@Configuration` class, a dependency-injection module. Seemann calls it the composition root; Cockburn and Garrido de Paz call the part that does the wiring the configurator.

- The core never looks up its dependencies: no `PostgresAppointments()` constructed inside a use case, no service locator, no static registry, no `System.getenv` in the domain. Dependencies arrive through constructors or parameters.
- Configuration — URLs, credentials, timeouts, feature switches — is read in the composition root and passed to the adapters that need it.
- Each way of running the application can have its own root: production wires JDBC and HTTP adapters, a test wires fakes, a batch job wires only what it uses. The core is the same in all of them.
- The root is the only code that knows every concrete class. It sits in the outermost layer, so it may depend on everything.

## How many ports

Group the conversations by purpose. Cockburn favors two, three or four ports, and rejects both extremes: a port per use case, which gives hundreds, and a single port per side, which says nothing. He also notes that picking the "wrong" number does little damage, so don't spend a review on it ("How Many Ports?").

- One port per external *reason to talk*: "store appointments", "check a clinician's calendar", "notify patients", "tell the time".
- In code, one conversation can be a few small interfaces — "store appointments" might be one repository per aggregate root ([domain-driven design](../../paradigms/imperative/object-oriented/domain-driven-design.md)) — and a single-call port can be a function type.
- Not one per table, and not one catch-all `ExternalServices` every use case depends on: it hides which use case talks to what, and every fake must stub all of it.
- Not a port for what is already inside: pure functions, domain objects, value objects.
- The JDK already ships one port: `java.time.Clock` is "tell the time". Inject it instead of calling `Instant.now()` in the core.

## What crosses a boundary

Data that crosses a boundary is "always in the form that is most convenient for the inner circle" (Martin, section "What data crosses the boundaries").

- **In:** commands and values in core types — `BookingCommand(patient, clinician, slot)`, `Slot`, `AppointmentId` — or plain values.
- **Out:** domain objects and results the core defines — `Appointment`, a sealed `BookingResult` with `Booked` and `SlotTaken`.
- **Never:** ORM entities, database rows, framework request and response objects, JSON trees or vendor DTOs. Each one ties the core to an outer layer, and an entity returned from a controller can fire lazy loading in the web layer ([database](../../paradigms/declarative/database.md#common-failure-modes)).
- **Mapping happens in the adapter:** request DTO to command in the controller, domain object to entity and back in the repository, vendor DTO to core value in the client.
- **Errors cross too.** An adapter translates `SQLException`, an HTTP 404 or a vendor error code into the core's terms — a result case or a core exception — and lets real infrastructure failures, such as timeouts, surface as exceptions.
- **Reads without rules may skip the domain model.** A screen that lists today's appointments can get a read-only DTO shaped for the view from a query adapter (Graça's query objects). The rule protects the business rules; a list of rows has none.

## Variants

| Variant | What it adds |
|---|---|
| Layered (Evans, *Domain-Driven Design*, ch. 4) | User interface, application, domain and infrastructure layers stacked top-down, with the domain isolated so the model can be read and changed on its own |
| Hexagonal, or ports and adapters (Cockburn, 2005) | Inside versus outside instead of top versus bottom; ports by purpose; driving and driven sides; running headless with test adapters |
| Onion (Palermo, 2008) | Concentric layers around a domain model; repository interfaces in the core, their implementations at the edge; the database is not the center |
| Clean (Martin, 2012) | Named circles — entities, use cases, interface adapters, frameworks and drivers — held together by the dependency rule |
| Explicit architecture (Graça, 2017) | Hexagonal on the outside, onion and DDD layers inside the core, components split by domain across them, commands and queries |
| Functional core, imperative shell (Bernhardt, 2012) | Pure functions over values in the core, effects in a thin shell around it ([functional](paradigms.md#functional)) |

The dependency rule is what they share. The one real difference: in the classic layered form the domain may depend on the infrastructure layer below it, and in the concentric forms it may not. In a review, don't argue about which name fits; check which way the dependencies point, and whether the rules can run without the edge.

## Signals it's overkill

Layers cost types, mappings and indirection. They pay where there are rules to protect and more than one way in or out. Palermo says his onion is not meant for small websites, and Fowler rarely hears of anyone actually swapping the data source that the data layer was abstracted for. Watch for:

- **A port for every class.** `AppointmentScheduler` plus `AppointmentSchedulerImpl`, an interface over a pure function such as `fitsIn`, a port between two classes of the core. Ports go where the core meets the outside.
- **Driving-side interfaces with one implementation that will never change.** `BookAppointmentUseCase`, implemented only by `BookAppointmentService` and called only by one controller. Let the controller call the class.
- **Four copies of the same data in plain CRUD.** `AppointmentRequest` → `Appointment` → `AppointmentEntity` → `AppointmentResponse`, mapped field by field, with no rule anywhere. For a form over a table, the request and response DTOs and an entity behind a repository are enough; add the domain type when the first rule arrives.
- **A service layer that only forwards.** `AppointmentService.find(id)` returns `repository.find(id)`, layer after layer: the Middle Man smell ([pattern misuse](../../paradigms/imperative/object-oriented/pattern-misuse.md#overkill)). A layer earns its place by holding a rule, a transaction or a boundary.
- **Layering a script or a small tool.** A one-off migration, a 200-line CLI, a job that copies a file. Parse, decide, act — three functions in one file — is the whole architecture.
- **Mocking every port.** Core tests that only verify calls on mocks pass while the SQL is broken, and fail on every refactoring. Use in-memory fakes or plain values for the core, and test each driven adapter against the real infrastructure.
- **Abstracting the framework on the driving side.** A home-made layer so controllers don't know they run in Spring. The controller *is* the adapter; let it use the framework.
- **Re-layering a working legacy module inside a feature PR.** Moving packages and adding ports and mappers across a module the feature touches in one place: a huge diff, hidden behavior changes, and a review nobody can do well.

The fix is usually subtraction: fewer ports, named by purpose; collapse layers that only forward; leave pure code as it is. In legacy code, introduce a port at the seam you're already touching — the one call to the framework or the database your change goes through — and follow the codebase's existing layout for everything else ([working in an existing codebase](../existing-codebase.md)). Introducing a port where code called a framework directly is a behavior-preserving `refactor:` commit, made before the feature commit ([commit messages](../pull-requests.md#commit-messages-and-titles)).

## Review checklist

- Imports point inward: no framework, SQL, HTTP or ORM types in core files, and no core package imports an adapter package.
- Business rules aren't in controllers, SQL, listeners or adapters.
- The core runs in a test without a framework, a database or a network.
- Data that crosses a boundary is core-shaped: no entities, rows, framework objects or vendor DTOs.
- Driven ports are owned by the core, named for their purpose, and few.
- Wiring lives in the composition root; the core never looks up a dependency or reads configuration.
- Adapters are named by technology and purpose: `PostgresAppointments`, `HttpCalendars`, `InMemoryAppointments`.
- The change follows the codebase's existing layout; no new layers inside a feature.
- Pure functions are left alone: no port needed.

In `review-pr`, new core code that imports a framework or database type is a major; a port or mapper added where nothing crosses a boundary is a `suggestion:` to remove it; a rollout check that misses one of the entries is a major, and one placed in the domain is a `suggestion:` to move it out; older code the PR didn't touch is not this PR's finding. In `review-code`, describe the target — the core, the few driven ports it needs, the adapters, where the wiring goes — then order the steps by where upcoming changes will reach them; never prescribe re-layering the whole module in one change.

## Sources

- Alistair Cockburn, ["Hexagonal Architecture"](https://alistair.cockburn.us/hexagonal-architecture/) (2005): "Nature of the Solution" (inside versus outside, ports by purpose), "The Left-Right Asymmetry" (primary and secondary actors), "How Many Ports?", and the note that ports and adapters is a use of the Adapter pattern
- Alistair Cockburn and Juan Manuel Garrido de Paz, *Hexagonal Architecture Explained* (2024): the terminology — driving and driven actors and ports, the configurator
- Herberto Graça, ["Ports & Adapters Architecture"](https://herbertograca.com/2017/09/14/ports-adapters-architecture/) (2017): what a port and an adapter are; the two kinds of adapter
- Herberto Graça, ["DDD, Hexagonal, Onion, Clean, CQRS, … How I put it all together"](https://herbertograca.com/2017/11/16/explicit-architecture-01-ddd-hexagonal-onion-clean-cqrs-how-i-put-it-all-together/) (2017): ports fit the core's needs, not the tool's API; components; query objects; the optional interface in front of an application service ("Flow of control")
- Robert C. Martin, ["The Clean Architecture"](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html) (2012): "The Dependency Rule", "Crossing boundaries", "What data crosses the boundaries"
- Jeffrey Palermo, ["The Onion Architecture: part 1"](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/) (2008): concentric layers, infrastructure at the edge, not for small websites
- Mark Seemann, ["Functional architecture is Ports and Adapters"](https://blog.ploeh.dk/2016/03/18/functional-architecture-is-ports-and-adapters/) (2016): a pure core, impure code at the edge, composed in the composition root
- Gary Bernhardt, ["Boundaries"](https://www.destroyallsoftware.com/talks/boundaries) (SCNA 2012), and the screencast "Functional Core, Imperative Shell" (Destroy All Software, season 4)
- Martin Fowler, ["Presentation Domain Data Layering"](https://martinfowler.com/bliki/PresentationDomainDataLayering.html) (2015): logical layers versus physical tiers; domain-oriented modules at the top of larger systems
- D. L. Parnas, "On the Criteria To Be Used in Decomposing Systems into Modules" (*Communications of the ACM*, 1972): hide each decision that is likely to change
- Steve Freeman and Nat Pryce, *Growing Object-Oriented Software, Guided by Tests* (2009), ch. 8 "Building on Third-Party Code": mock only types you own; test adapters with focused integration tests
- Eric Evans, *Domain-Driven Design* (2003), ch. 4 "Isolating the Domain": the layered architecture
- [ArchUnit user guide](https://www.archunit.org/userguide/html/000_Index.html) and [Konsist docs](https://docs.konsist.lemonappdev.com/): see [layers in Kotlin and Java](in-kotlin-and-java.md)
