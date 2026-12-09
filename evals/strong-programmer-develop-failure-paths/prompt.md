---
name: strong-programmer-develop-failure-paths
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Add a confirmation email to our ticket booking flow: after a booking is paid and saved, the customer gets "Your booking is confirmed". The project is on Java 17. You can't run commands in this session: write the change and its tests.

`BookingService.java`:

```java
@Service
public class BookingService {
    private final PaymentProvider provider;
    private final BookingRepository bookings;
    private static final Logger log = LoggerFactory.getLogger(BookingService.class);

    public BookingService(PaymentProvider provider, BookingRepository bookings) {
        this.provider = provider;
        this.bookings = bookings;
    }

    public void book(Customer customer, Seat seat, Money price) {
        provider.charge(customer.cardToken(), price);
        try {
            bookings.save(new Booking(customer.id(), seat.id(), price));
        } catch (RuntimeException e) {
            log.error("could not save booking for seat {}", seat.id(), e);
        }
    }
}
```

`MailClient.java`:

```java
public interface MailClient {
    void send(String to, String text) throws MailException;
}
```
