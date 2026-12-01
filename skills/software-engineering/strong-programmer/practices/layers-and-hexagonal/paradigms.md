# Layers in every paradigm

The idea doesn't depend on the language or the approach: keep the decisions in a core that doesn't know how it is called or what it calls, and put everything that talks to the outside at the edge. Only the mechanism changes — an interface, a record of functions, a set of facts, a value passed in. The concepts are in [layers and hexagonal architecture](README.md); each approach's own failure modes are in its node under [paradigms](../../paradigms/README.md).

| Approach | Core | Port | Driving adapter | Driven adapter | Wiring |
|---|---|---|---|---|---|
| Procedural | Procedures that decide, over plain records | An interface module (a header), or a record of function references | `main`, a batch entry point, a command-line parser | Procedures that read and write files, databases, the network | `main` passes the implementations in |
| Object-oriented | Entities, value objects, use-case classes | An interface the core owns, in its vocabulary | Controllers, listeners, scheduled jobs | Classes implementing the interface over a library | A composition root or a DI container |
| Parallel | Sequential, deterministic rules that behave the same on any thread | The same interfaces, unaware of threads | Queue consumers, actors, schedulers | Async clients, publishers, atomic updates in the database | Executors, dispatchers and pool sizes chosen at the edge |
| Logic | Rules plus the schema of the facts they reason over | The query the engine answers; one narrow interface for the rest of the application | The enforcement point that asks for a decision and acts on it | Fact loaders that turn requests and external data into facts | The engine and its rule set loaded at the edge |
| Functional | Pure functions over immutable values | Values passed in and returned; a function parameter only when unavoidable | The impure shell that reads the input | Effectful functions the shell runs before and after the core | Partial application, or closures, at the composition root |
| Database | Usually the domain, with the database outside it; deliberately, the schema and its procedures | A repository or query interface in core vocabulary | The application's usual ones; when the database is the core, the service that calls its procedures | SQL, ORM mappings and migrations behind the port | The data source and transactions configured at the edge |

## Procedural

Procedural code layers the same way, with procedures instead of objects. The decisions live in procedures that take plain records and return results; the I/O lives in other procedures. The boundary is an interface module — a C header, a file of signatures — or a record of function references the core receives. `main` is the composition root: it picks the implementations and passes them in.

```kotlin
// core: decides which patients to remind; never touches the database or the SMS gateway
class ReminderIo(val upcoming: () -> List<Appointment>, val send: (Reminder) -> Unit)

fun sendReminders(now: LocalDateTime, io: ReminderIo) {
    io.upcoming().filter { it.slot.start < now.plusHours(24) }.map { Reminder(it.patient, it.slot) }.forEach(io.send)
}

// Main.kt: the composition root picks the implementations
fun main() {
    val db = openDatabase(System.getenv("CLINIC_DB"))
    sendReminders(LocalDateTime.now(), ReminderIo(upcoming = { loadUpcomingAppointments(db) }, send = ::textReminder))
}
```

Watch for procedures that read a global — a static connection, a mutable settings object — instead of receiving it: each one is an adapter in disguise ([procedural](../../paradigms/imperative/procedural.md#common-failure-modes)). Going one step further, `remindersDue(appointments, now)` can be pure, with `main` loading before and sending after: the functional shape below.

## Object-oriented

The canonical form. The core holds entities, value objects and use-case classes; driven ports are interfaces it owns; adapters are classes that implement them over a library; a composition root or a DI container connects them. This is dependency inversion at the scale of a whole application ([principles](../../paradigms/imperative/object-oriented/principles.md#solid)), and each adapter class is a GoF [Adapter](../../paradigms/imperative/object-oriented/design-patterns/structural/adapter.md).

```java
// core: the port, owned by the core; BookAppointment takes it in its constructor with Appointments and a Clock
public interface Calendars {
    List<Slot> busySlots(ClinicianId clinician, LocalDate day);
}

// adapter: wraps the SDK of Zelvo, a fictional calendar provider
final class ZelvoCalendars implements Calendars {
    private final ZelvoClient zelvo;
    ZelvoCalendars(ZelvoClient zelvo) { this.zelvo = zelvo; }
    @Override public List<Slot> busySlots(ClinicianId clinician, LocalDate day) {
        return zelvo.events(clinician.value(), day).stream().map(e -> new Slot(e.start(), e.end())).toList();   // Java 16
    }
}
```

Watch for the interface living next to its only implementation in the infrastructure package: the names say inversion, the dependencies don't.

## Parallel

Concurrency is an adapter concern. The core stays sequential and deterministic — given the same inputs it makes the same decision, on whatever thread runs it — so it is tested without timing. Queues, actors, schedulers and async clients are adapters; executors, coroutine dispatchers and pool sizes are chosen at the edge, where they can be tuned without touching a rule. Goetz et al. draw the same line inside a program: an executor separates submitting a task from the policy that runs it (*Java Concurrency in Practice*, ch. 6).

```kotlin
// core: books one request at a time; knows nothing about threads or dispatchers
class BookAppointment(private val appointments: Appointments, private val calendars: Calendars, private val clock: Clock) {
    fun book(command: BookingCommand): BookingResult { /* ... */ }
}

// driving adapter: drains a queue with a fixed number of workers (Kotlin 1.3, kotlinx.coroutines 1.0)
class BookingWorkers(private val booking: BookAppointment, private val workers: Int, private val io: CoroutineDispatcher) {
    suspend fun drain(requests: ReceiveChannel<BookingCommand>) = coroutineScope {
        repeat(workers) {
            launch(io) { for (command in requests) booking.book(command) }
        }
    }
}
```

`workers` and `io` come from the composition root. Coordination the rules need — never two patients in one clinician's slot — is a rule in the core and a guarantee in the driven adapter: a unique key on `(clinician_id, starts_at)`, an exclusion constraint on the time range, a version column. `PostgresAppointments` reports the violation in the core's terms, and the use case returns `SlotTaken`. A lock inside the core would tie the rule to one threading model ([parallel](../../paradigms/imperative/parallel.md#common-failure-modes)).

## Logic

The rules plus the schema of the facts they reason over are the core — the closest thing to a pure core any approach has. Adapters on the way in turn requests and external data into facts before evaluation; the engine is wired at the edge. Access-control standards name the parts: the policy decision point evaluates the rules, the policy information point supplies the facts, and the policy enforcement point — a filter, an interceptor, a use case — asks for a decision and acts on it (XACML).

```prolog
% core: rules over the fact schema role/2 and treats/2; no I/O
can_view_record(Staff, Patient) :- role(Staff, clinician), treats(Staff, Patient).
can_view_record(Staff, _)       :- role(Staff, records_officer).
```

```kotlin
// the rest of the application sees one narrow driven port
fun interface RecordAccess {                                   // Kotlin 1.4
    fun canView(staff: StaffId, patient: PatientId): Boolean
}
```

The adapter behind `RecordAccess` loads `role` from the staff directory and `treats` from the appointments database, asserts them as facts, then runs the query. Watch for rules that call services themselves — fact loading inside the rules is an adapter in the core — and for the "no rule matched" default decided in the adapter instead of in the rules ([logic](../../paradigms/declarative/logic.md#common-failure-modes)).

## Functional

Functional core, imperative shell (Bernhardt): pure functions over immutable values inside; effects — input, output, the clock, randomness — only in a thin shell around them. Seemann shows that this is ports and adapters: the pure functions are the core, and the impure code at the edge holds the ports. His lesson from Haskell is not to inject an effectful function into the core so it can fetch data mid-calculation: fetch the value in the shell and pass it in. He later called this "dependency rejection". The shell reads, the core decides, the shell writes.

```kotlin
// core: pure — the same request, working hours and busy slots always give the same result
fun decide(command: BookingCommand, hours: WorkingHours, busy: List<Slot>): BookingResult { /* fitsIn, overlaps */ }

// shell: impure — reads, calls the core, writes
fun handleBooking(command: BookingCommand, hours: WorkingHours, calendars: Calendars, appointments: Appointments): BookingResult {
    val busy = calendars.busySlots(command.clinician, command.slot.start.toLocalDate())   // effect before
    val result = decide(command, hours, busy)                                             // values in
    if (result is BookingResult.Booked) appointments.add(result.appointment)              // effect after
    return result
}

// composition root: build the adapters once and fix the other arguments; a lambda is Kotlin's partial application
val calendars = HttpCalendars(http)
val appointments = PostgresAppointments(db)
val bookingEndpoint: (BookingCommand) -> BookingResult = { handleBooking(it, clinicHours, calendars, appointments) }
```

Kotlin and Java can't mark purity in a type, so the boundary is a convention: keep the pure functions in a module without I/O dependencies and let the build enforce it ([module layout](in-kotlin-and-java.md#module-layout)). Pass an effectful function into the core only when the core must decide mid-computation what to fetch, and say why ([functional](../../paradigms/declarative/functional.md)).

## Database

In most applications the database is a driven adapter: SQL, ORM mappings and migrations live behind a port in core vocabulary — `missedBefore(time)`, not `findByStatusAndEndsAtBefore`. Palermo puts it bluntly: the database is not the center. The port can still be set-based: `markNoShows(before)` runs one `UPDATE … WHERE` in the adapter instead of loading every appointment into the domain to loop over it ([database](../../paradigms/declarative/database.md#common-failure-modes)). The port names the rule and the core picks the cutoff; the `WHERE` clause only translates that contract and decides nothing the port doesn't name.

```kotlin
// core: the port speaks appointments, and stays set-based
interface MissedAppointments {
    fun markNoShows(before: LocalDateTime): Int
}

// adapter: the SQL stays here; JdbcClient is Spring Framework 6.1
class PostgresMissedAppointments(private val jdbc: JdbcClient) : MissedAppointments {
    override fun markNoShows(before: LocalDateTime): Int =
        jdbc.sql("update appointments set status = 'NO_SHOW' where status = 'BOOKED' and ends_at < ?").param(before).update()
}
```

Sometimes the database is deliberately the core: a data-centric system whose rules live in constraints, views and stored procedures, owned by the people who own the schema. Then say so explicitly — in the README or an ADR: the schema and its procedures are the core, and the service is an adapter over them that validates and maps but doesn't repeat the rules. Keep the dependency rule for everything else, and never split one decision between a procedure and application code.

## Sources

- Alistair Cockburn, ["Hexagonal Architecture"](https://alistair.cockburn.us/hexagonal-architecture/) (2005): the core and its ports, independent of what drives it and what it drives
- Mark Seemann, ["Functional architecture is Ports and Adapters"](https://blog.ploeh.dk/2016/03/18/functional-architecture-is-ports-and-adapters/) (2016): pure functions as the core, impure code at the edge, passing values instead of effectful functions; "Dependency rejection" (2017), on the same blog, names the idea
- Gary Bernhardt, ["Boundaries"](https://www.destroyallsoftware.com/talks/boundaries) (SCNA 2012), and the screencast "Functional Core, Imperative Shell" (Destroy All Software, season 4)
- Jeffrey Palermo, ["The Onion Architecture: part 1"](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/) (2008): the database is external, reached through interfaces the core defines
- Robert C. Martin, ["The Clean Architecture"](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html) (2012): the dependency rule, whatever the circles are made of
- Brian Goetz et al., *Java Concurrency in Practice* (2006), ch. 6 "Task Execution": executors and execution policies
- OASIS, *eXtensible Access Control Markup Language (XACML) Version 3.0* (2013): policy decision, information and enforcement points
