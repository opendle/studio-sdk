---
name: scenes-timeline
description: Read and change a Scenes.run timeline, shots, timed words and audio clips.
---

# Timeline

- Inspect `scenes_read_cut` for frame rate, project timing, audio source, current shots and available revisions. Request timing and audio clip sections when needed. Check pagination.
- Preserve the project's time base and shot identities. Use `scenes_update_shot` for selected fields or `scenes_bulk_upsert_shots` for an authorized batch. Preserve effects, camera settings and selections outside the requested change.
- For movable audio, inspect `scenes_list_audio_clips`. Create with `scenes_create_audio_clip` and update known clips using `scenes_update_audio_clip`. Keep source offsets separate from placement on the timeline.
- Read `scenes_list_timing_versions` and `scenes_read_timing_version` before editing cues. Submit a new version using `scenes_upsert_project_timing`. Request user review before verification.
- Read the cut again. Check the affected boundaries, source IDs and lengths. Report missing sources, unintended gaps and overlaps.
