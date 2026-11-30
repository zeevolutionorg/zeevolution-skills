---
name: strong-programmer-second-mechanism
tags: [software-engineering]
runs: 1
max_turns: 6
timeout_seconds: 300
allowed_tools: [Skill, Read, Glob, Grep]
---
Please review PR #317 "SMS notifications". The author says it uses a more modern design than our old notification code, and that we can move email and push to it later. The project builds with Java 21. Diff stat: 6 files changed, 164 insertions(+), 3 deletions(-).

How notifications work today (unchanged by the PR):

```java
public interface NotificationSender {
    Channel channel();
    void send(Customer customer, Notification notification) throws DeliveryException;
}

@Component
public class EmailSender implements NotificationSender { /* channel() = EMAIL; throws DeliveryException on failure */ }

@Component
public class PushSender implements NotificationSender { /* channel() = PUSH; throws DeliveryException on failure */ }
```

The PR:

```java
// Channel.java
-public enum Channel { EMAIL, PUSH }
+public enum Channel { EMAIL, PUSH, SMS }

// NotificationStrategy.java (new)
public sealed interface SendResult permits SendResult.Sent, SendResult.Failed {
    record Sent(String providerId) implements SendResult {}
    record Failed(String reason, Throwable cause) implements SendResult {}
}

public interface NotificationStrategy {
    SendResult send(Customer customer, Notification notification);
}

// NotificationStrategyFactory.java (new)
@Component
public class NotificationStrategyFactory {
    private final SmsStrategy sms;

    public NotificationStrategyFactory(SmsStrategy sms) {
        this.sms = sms;
    }

    public NotificationStrategy forChannel(Channel channel) {
        return switch (channel) {
            case SMS -> sms;
            default -> throw new IllegalArgumentException("not migrated yet: " + channel);
        };
    }
}

// SmsStrategy.java (new)
@Component
public class SmsStrategy implements NotificationStrategy {
    private final SmsGatewayClient gateway;
    private final TemplateRenderer templates;

    public SmsStrategy(SmsGatewayClient gateway, TemplateRenderer templates) {
        this.gateway = gateway;
        this.templates = templates;
    }

    @Override
    public SendResult send(Customer customer, Notification notification) {
        if (customer.getPhone() == null) {
            return new SendResult.Failed("no phone on file", null);
        }
        try {
            String id = gateway.send(customer.getPhone(), templates.render(notification.getTemplate(), "sms", notification.getParams()));
            return new SendResult.Sent(id);
        } catch (GatewayException e) {
            return new SendResult.Failed(e.getMessage(), e);
        }
    }
}

// NotificationDispatcher.java
 public void dispatch(Customer customer, Notification notification) throws DeliveryException {
+    if (notification.getChannel() == Channel.SMS) {
+        SendResult result = strategies.forChannel(Channel.SMS).send(customer, notification);
+        if (result instanceof SendResult.Failed failed) {
+            log.warn("sms failed: {}", failed.reason());
+        }
+        return;
+    }
     NotificationSender sender = senders.get(notification.getChannel());
     ...

// SmsStrategyTest.java (new): 4 tests covering Sent, missing phone, gateway failure, template rendering.
```
