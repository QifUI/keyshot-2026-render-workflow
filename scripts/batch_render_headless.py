"""KeyShot Studio 2026 headless batch renderer driven by a JSON manifest.

Usage (Windows PowerShell):
    & "C:\Program Files\KeyShot Studio\bin\keyshot_headless.exe" `
      -script scripts/batch_render_headless.py `
      -- configs/render_jobs.json

Or via the helper launcher:
    .\scripts\run_batch.ps1 -Config .\configs\render_jobs.json
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

try:
    import lux  # type: ignore
except ImportError:
    lux = None


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\s]+', "_", name.strip())
    return cleaned.strip("_") or "camera"


def resolve_config_path(argv: list[str]) -> Path:
    env_path = os.environ.get("KS_BATCH_CONFIG")
    if env_path:
        return Path(env_path).expanduser().resolve()

    args = [a for a in argv[1:] if a != "--"]
    if not args:
        raise SystemExit(
            "Missing config path. Pass a JSON manifest path or set KS_BATCH_CONFIG."
        )
    return Path(args[0]).expanduser().resolve()


def build_render_options(
    preset: dict,
    job: dict,
):
    opts = lux.getRenderOptions()
    samples = job.get("samples", preset.get("samples"))
    max_time = job.get("max_time_seconds", preset.get("max_time_seconds"))

    if samples is not None and max_time is not None:
        raise ValueError(
            "Do not combine 'samples' and 'max_time_seconds' in the same job."
        )

    if samples is not None:
        opts.setMaxSamplesRendering(int(samples))
    elif max_time is not None:
        opts.setMaxTimeRendering(float(max_time))
    else:
        opts.setMaxSamplesRendering(64)

    ray_bounces = job.get("ray_bounces", preset.get("ray_bounces"))
    if ray_bounces is not None:
        opts.setRayBounces(int(ray_bounces))

    alpha = job.get("alpha", preset.get("alpha"))
    if alpha is not None:
        opts.setOutputAlphaChannel(bool(alpha))

    return opts


def run_batch(config_path: Path) -> None:
    if lux is None:
        raise SystemExit(
            "This script must be executed inside KeyShot headless: "
            "keyshot_headless.exe -script scripts/batch_render_headless.py -- <config.json>"
        )

    with config_path.open("r", encoding="utf-8") as fh:
        manifest = json.load(fh)

    base_dir = config_path.parent
    output_root = Path(manifest.get("output_dir", "./outputs"))
    if not output_root.is_absolute():
        output_root = (base_dir / output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    presets = manifest.get("presets", {})
    default_quality = manifest.get("default_quality", "standard")
    jobs = manifest.get("jobs", [])

    if not jobs:
        print("[WARN] No jobs found in manifest.")
        return

    summary = []

    for idx, job in enumerate(jobs, start=1):
        job_name = sanitize_filename(job.get("name", f"job_{idx}"))
        scene_path = Path(job["scene"]).expanduser()
        if not scene_path.is_absolute():
            scene_path = (base_dir / scene_path).resolve()

        if not scene_path.exists():
            print(f"[ERROR] Scene not found: {scene_path}")
            summary.append({"job": job_name, "status": "missing_scene", "scene": str(scene_path)})
            continue

        quality_key = job.get("quality", default_quality)
        preset = presets.get(quality_key, {})
        width = int(job.get("width", preset.get("width", 1920)))
        height = int(job.get("height", preset.get("height", 1440)))
        ext = str(job.get("format", "png")).lower().lstrip(".")

        print(f"\n=== [{idx}/{len(jobs)}] Opening {scene_path} ===")
        lux.openFile(str(scene_path), dontAsk=True)

        available_cameras = list(lux.getCameras() or [])
        requested_cameras = job.get("cameras", ["ALL"])

        if requested_cameras == ["ALL"] or requested_cameras == "ALL":
            target_cameras = available_cameras or ["default_view"]
        else:
            target_cameras = [c for c in requested_cameras if c in available_cameras]
            missing = [c for c in requested_cameras if c not in available_cameras]
            if missing:
                print(f"[WARN] Cameras not found in scene: {missing}")

        if not target_cameras:
            print(f"[WARN] No matching cameras to render for job '{job_name}'.")
            continue

        opts = build_render_options(preset, job)
        job_out_dir = output_root / job_name
        job_out_dir.mkdir(parents=True, exist_ok=True)

        for cam in target_cameras:
            if cam in available_cameras:
                lux.setCamera(cam)

            out_file = job_out_dir / f"{job_name}_{sanitize_filename(cam)}_{quality_key}.{ext}"
            t0 = time.time()
            print(f"[RENDER] {cam} -> {out_file} ({width}x{height})")
            lux.renderImage(path=str(out_file), width=width, height=height, opts=opts)
            elapsed = round(time.time() - t0, 2)
            print(f"[DONE] {out_file.name} in {elapsed}s")
            summary.append(
                {
                    "job": job_name,
                    "camera": cam,
                    "quality": quality_key,
                    "output": str(out_file),
                    "seconds": elapsed,
                    "status": "ok",
                }
            )

    report_path = output_root / "batch_render_report.json"
    with report_path.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(f"\n[SUMMARY] Wrote report to {report_path}")


if __name__ == "__main__":
    cfg = resolve_config_path(sys.argv)
    run_batch(cfg)
