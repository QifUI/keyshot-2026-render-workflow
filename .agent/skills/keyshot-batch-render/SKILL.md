---
name: keyshot-batch-render
description: Run KeyShot Studio 2026 headless batch rendering workflows in Antigravity via keyshot-mcp or local PowerShell/Python headless scripts. Use when inspecting saved .bip scenes, adjusting materials or cameras on a safe copy, previewing product shots, or batch rendering multiple cameras and scenes.
---

# keyshot-batch-render

Use this skill in Antigravity to execute safe, repeatable **KeyShot Studio 2026** headless batch rendering workflows without overwriting source `.bip` files.

## Modes of Execution

1. **Interactive Agent Mode (via `keyshot-mcp`)**: Use when the `keyshot` MCP server is connected in Antigravity. Best for inspecting a scene, swapping materials, previewing PNGs inline, and running `keyshot_batch_render` / `keyshot_render_all_cameras` / `keyshot_render_queue`.
2. **Manifest Batch Mode (via `scripts/run_batch.ps1`)**: Use when rendering a large unattended queue across multiple `.bip` scenes and cameras directly through `keyshot_headless.exe`.

## Safety Boundaries

- Always operate on saved `.bip` scenes and write outputs into a dedicated output folder; never overwrite original customer/project `.bip` files.
- Never request, print, or commit KeyShot license keys or credentials.
- Never combine `samples` and `maxTimeSeconds` (or `max_time_seconds`) in the same render job.
- Keep preview and final renders at the same aspect ratio. If the aspect ratio changes, generate a new preview and confirm framing before final output.

## Standard Workflow (Preview -> Confirm -> Batch Final)

1. **Verify environment**: Call `keyshot_status` (MCP mode) or run `.\scripts\check_env.ps1` (Manifest mode).
2. **Inspect scene & cameras**: Call `keyshot_inspect_scene` and `keyshot_list_cameras` to get exact part paths and camera names.
3. **Preview first**: Render a `preview` pass (32 samples, ~1024x768) and review composition, lighting, and materials.
4. **Confirm edits**: State exact target part, material/camera parameters, and expected visual change before modifying a scene copy.
5. **Batch render final**:
   - In MCP mode: use `keyshot_batch_render` (selected cameras), `keyshot_render_all_cameras` (all cameras), or `keyshot_render_queue` (multiple scenes).
   - In Manifest mode: update `configs/render_jobs.json` and run `.\scripts\run_batch.ps1 -Config .\configs\render_jobs.json`.
6. **Verify outputs**: Report all generated image paths and any warnings from `outputFiles` or `batch_render_report.json`.

## Quality Presets

| Preset | Resolution | Samples | Use Case |
| --- | --- | --- | --- |
| `preview` | 1024x768 | 32 | Fast framing, lighting, and material check |
| `standard` | 1920x1440 | 128 | Daily design review and presentation |
| `final` | 3840x2880 | 256 | Final delivery (optional alpha channel) |
