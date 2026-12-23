---
name: strong-programmer-diagnoses-before-fixing
tags: [software-engineering]
runs: 1
max_turns: 8
timeout_seconds: 600
allowed_tools: [Skill, Read, Glob, Grep]
---
Thumbnails stopped appearing in our photo service's test environment. Fix the worker. You can't run commands in this session.

What we know:

- Photo 81 was uploaded at 14:02 UTC. The API answered `201`, and its row is in the `photo` table with `status = 'UPLOADED'`.
- Saving a photo also writes a row to an `outbox` table. A separate relay process reads that table and publishes to the `photo-uploaded` topic.
- The relay's pod is `Running` and passes its liveness check.
- The topic's latest offset hasn't moved since 11:40 UTC.
- The worker has logged nothing since 11:40 UTC, and it shows no errors.
- Production runs the same code, and nobody has complained there.

`ThumbnailWorker.kt`:

```kotlin
class ThumbnailWorker(private val photos: PhotoRepository, private val resizer: Resizer) {
    fun onPhotoUploaded(event: PhotoUploaded) {
        val photo = photos.find(event.photoId) ?: return
        photos.saveThumbnail(photo.id, resizer.resize(photo.bytes, 256))
    }
}
```
