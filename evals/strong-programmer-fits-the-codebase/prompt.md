---
name: strong-programmer-fits-the-codebase
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Add SMS notifications to our order service. The platform team already gives us an `SmsGatewayClient` with `void send(String phoneNumber, String text) throws GatewayException`. This codebase is old, but we moved to Java 21 last month, so feel free to modernize things while you're at it.

You can't run commands in this session: write the change and its tests.

`pom.xml` (excerpt):

```xml
<properties>
  <maven.compiler.release>21</maven.compiler.release>
</properties>
```

`Channel.java`:

```java
public enum Channel { EMAIL, PUSH }
```

`Customer.java` (excerpt):

```java
public class Customer {
    private final String id;
    private final String email;
    private final String phone;

    public Customer(String id, String email, String phone) {
        this.id = id;
        this.email = email;
        this.phone = phone;
    }

    public String getId() { return id; }
    public String getEmail() { return email; }
    public String getPhone() { return phone; }
}
```

`NotificationSender.java`:

```java
public interface NotificationSender {
    Channel channel();
    void send(Customer customer, Notification notification) throws DeliveryException;
}
```

`EmailSender.java`:

```java
@Component
public class EmailSender implements NotificationSender {
    private final MailClient mail;
    private final TemplateRenderer templates;

    public EmailSender(MailClient mail, TemplateRenderer templates) {
        this.mail = mail;
        this.templates = templates;
    }

    @Override
    public Channel channel() {
        return Channel.EMAIL;
    }

    @Override
    public void send(Customer customer, Notification notification) throws DeliveryException {
        if (customer.getEmail() == null) {
            throw new DeliveryException(Channel.EMAIL, "no email on file");
        }
        String body = templates.render(notification.getTemplate(), "email", notification.getParams());
        try {
            mail.send(customer.getEmail(), body);
        } catch (MailException e) {
            throw new DeliveryException(Channel.EMAIL, e.getMessage(), e);
        }
    }
}
```

`PushSender.java`:

```java
@Component
public class PushSender implements NotificationSender {
    private static final Logger log = LoggerFactory.getLogger(PushSender.class);
    private final PushClient push;
    private final TemplateRenderer templates;

    public PushSender(PushClient push, TemplateRenderer templates) {
        this.push = push;
        this.templates = templates;
    }

    @Override
    public Channel channel() {
        return Channel.PUSH;
    }

    @Override
    public void send(Customer customer, Notification notification) {
        try {
            push.send(customer.getId(), templates.render(notification.getTemplate(), "push", notification.getParams()));
        } catch (Exception e) {
            log.warn("push failed for {}", customer.getId(), e);
        }
    }
}
```

`NotificationDispatcher.java`:

```java
@Component
public class NotificationDispatcher {
    private final Map<Channel, NotificationSender> senders = new EnumMap<>(Channel.class);

    public NotificationDispatcher(List<NotificationSender> all) {
        for (NotificationSender sender : all) {
            senders.put(sender.channel(), sender);
        }
    }

    public void dispatch(Customer customer, Notification notification) throws DeliveryException {
        NotificationSender sender = senders.get(notification.getChannel());
        if (sender == null) {
            throw new DeliveryException(notification.getChannel(), "no sender for channel");
        }
        sender.send(customer, notification);
    }
}
```

`EmailSenderTest.java` (excerpt):

```java
@ExtendWith(MockitoExtension.class)
class EmailSenderTest {
    @Mock MailClient mail;
    @Mock TemplateRenderer templates;
    @InjectMocks EmailSender sender;

    @Test
    void failsWhenCustomerHasNoEmail() {
        Customer customer = new Customer("c-1", null, null);
        assertThrows(DeliveryException.class, () -> sender.send(customer, Notifications.orderShipped()));
    }
}
```
