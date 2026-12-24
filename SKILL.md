---
name: seedance-2-6-api
description: LIVE Seedance 2.6 (4–30s, 720p/1080p/4K, 50 refs, auto/reference/edit/extend) & Seedance 2.6 Flash (4–30s, 720p/1080p, 20 refs) API SDK and CLI skill via BeatAPI at 20% off official list price with 100% failed-task refund.
---

# Seedance 2.6 & Seedance 2.6 Flash API Skill (BeatAPI — LIVE)

Use this skill when building or running **Seedance 2.6** (`seedance-2.6`) or **Seedance 2.6 Flash** (`seedance-2.6-flash`) video tasks via BeatAPI (`https://api.beatapi.io`), or comparing them against live `seedance-2.5`, `seedance-2.5-flash`, and `happywan` baselines.

## Authoritative Live Contract
- **Status**: **LIVE on BeatAPI** (`seedance-2.6` Flagship GA + `seedance-2.6-flash` Early Sale)
- **Endpoints**:
  - Create task: `POST https://api.beatapi.io/v1/videos/tasks` (returns `201 Created`, `data.id`)
  - Poll task: `GET https://api.beatapi.io/v1/tasks/{task_id}`
  - Upload local file: `POST https://api.beatapi.io/v1/files` (returns `data.url`)
- **Authoritative docs & pricing**:
  - Seedance 2.6 Docs: https://beatapi.io/docs/api-reference/video-api/seedance-2-6
  - Seedance 2.6 Flash Docs: https://beatapi.io/docs/api-reference/video-api/seedance-2-6-flash
  - Product page: https://beatapi.io/seedance-2.6-api
  - Live pricing: https://beatapi.io/pricing
- **Exact 13 parameters**: `model`, `prompt`, `aspect_ratio`, `duration`, `resolution`, `generate_audio`, `images`, `reference_images`, `reference_videos`, `reference_audios`, `seed`, `task_type`, `callback_url`.
  - Never pass Seedance 2.5-only fields (`output_format`, `draft`, `draft_task_id`, `return_last_frame`) to `seedance-2.6` or `seedance-2.6-flash`.
  - `images` (1–2 URLs) cannot be combined with `reference_images`, `reference_videos`, or `reference_audios`.
  - `task_type="edit"` must omit `duration`; `task_type="edit"` and `"extend"` must omit `aspect_ratio` or pass `"adaptive"`.
  - `seedance-2.6` supports `720p`, `1080p`, `4K` (no `480p`), up to 50 refs (30 img / 10 vid / 10 aud).
  - `seedance-2.6-flash` supports `720p`, `1080p` (no `480p`, no `4K`), up to 20 refs (10 img / 5 vid / 5 aud).
  - Use `seedance-2.5` / `seedance-2.5-flash` for `480p` drafts, and `happywan` for 45s takes / 70 refs.
- **Live 10-Tier Launch Pricing (20% off official list · 100% refunded on failed tasks)**:
  - `seedance-2.6` (8s): `720p` `$1.570248` (`720p_v2v` `$1.88496`, `±$0.117504/s`), `1080p` `$3.876984` (`1080p_v2v` `$4.61538`, `±$0.287712/s`), `4K` `$6.2532` (`4K_v2v` `$7.73388`, `±$0.482112/s`).
  - `seedance-2.6-flash` (8s): `720p` `$1.028304` (`720p_v2v` `$1.2474`, `±$0.07776/s`), `1080p` `$2.563812` (`1080p_v2v` `$3.1185`, `±$0.1944/s`).

## CLI & Python SDK (`beatapi-seedance-2-6` v0.1.2)

```bash
pip install -U beatapi-seedance-2-6
beatapi-seedance-2-6 specs
beatapi-seedance-2-6 probe
beatapi-seedance-2-6 create "Golden-hour coastal cliffs tracking shot." --model seedance-2.6 --duration 8 --resolution 1080p --aspect-ratio 16:9 --wait
```

```python
from beatapi_seedance_2_6 import build_video_payload, create_task, wait_for_task

payload = build_video_payload(
    prompt="Golden-hour tracking shot across coastal cliffs with natural surf audio.",
    model="seedance-2.6",
    duration=8,
    resolution="720p",
    aspect_ratio="16:9",
    task_type="auto",
)
task = create_task(payload)
result = wait_for_task(task["id"])
```
