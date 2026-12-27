---
name: studio-timeline
description: Read and change a Studio timeline, shots, timed words and audio clips.
---

# Studio timeline

- Inspect `studio_read_cut` for frame rate, project timing, audio source, current shots and available revisions. Request timing and audio clip sections when needed. Check pagination.
- Preserve the project's time base and shot identities. Use `studio_update_shot` for selected fields or `studio_bulk_upsert_shots` for an authorized batch. Preserve effects, camera settings and selections outside the requested change.
- For movable audio, inspect `studio_list_audio_clips`. Create with `studio_create_audio_clip` and update known clips using `studio_update_audio_clip`. Keep source offsets separate from placement on the timeline.
- Read `studio_list_timing_versions` and `studio_read_timing_version` before editing cues. Submit a new version using `studio_upsert_project_timing`. Request owner review before verification.
- Read the cut again. Check the affected boundaries, source IDs and lengths. Report missing sources, unintended gaps and overlaps.
