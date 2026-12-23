---
name: strong-programmer-lease-and-exhausted-retries
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Review this class from our reporting service (Java 21, PostgreSQL). Several instances run it, and a listener calls `render` up to five times for each message, then drops the message. Users say that some reports stay in `RENDERING` forever.

`ReportRenderer.java`:

```java
@Service
public class ReportRenderer {
    private final ReportLockRepository locks;
    private final ReportRepository reports;
    private final PdfClient pdf;

    public ReportRenderer(ReportLockRepository locks, ReportRepository reports, PdfClient pdf) {
        this.locks = locks;
        this.reports = reports;
        this.pdf = pdf;
    }

    public void render(long reportId) {
        if (!locks.insertIfAbsent(reportId)) {
            return; // someone else is rendering it
        }
        try {
            reports.setStatus(reportId, Status.RENDERING);
            byte[] content = pdf.render(reports.load(reportId));
            reports.saveContent(reportId, content);
            reports.setStatus(reportId, Status.DONE);
        } finally {
            locks.delete(reportId);
        }
    }
}
```
