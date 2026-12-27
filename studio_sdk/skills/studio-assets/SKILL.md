---
name: studio-assets
description: Manage Studio assets, reference items, subgroups, project bindings and shot-specific selections.
---

# Studio assets

- Search with `studio_list_assets`. Inspect the complete match with `studio_read_asset` before creating anything.
- Use `studio_create_asset` for a new reusable entity. Add variants with `studio_create_asset_subgroup`. Upload the requested reference and pass its media ID to `studio_add_asset_item`. Describe its intended use and submit it for review.
- Bind with `studio_bind_project_asset`. Shot bindings take precedence over a project binding for the same asset. When changing pins, send every intended pin together using `studio_update_asset_binding`.
- Resolve final references with `studio_resolve_project_assets` for the actual shot. Use approved eligible inputs only. Report missing or unavailable pins and leave review decisions to the authorized owner.
- Confirm the destination and authorization before sharing. Inspect attached sources and metadata first. Never assume a shared item contains only the visible image.
