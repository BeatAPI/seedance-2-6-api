---
name: seedance-2-6-api
description: Seedance 2.6 & Seedance 2.6 Flash API starter skill via BeatAPI — run zero-cost GET /v1/models Day-1 launch probes, compare 45s/70-reference announcement specs against live baselines, and run validated video tasks on seedance-2.5, seedance-2.5-flash, and happywan until official 2.6 API model IDs launch.
---

# Seedance 2.6 & Seedance 2.6 Flash API Skill (BeatAPI)

Use this skill when a developer asks to test, integrate, or prepare for **Seedance 2.6 Flagship** or **Seedance 2.6 Flash** via BeatAPI (`https://api.beatapi.io`) while running live production or benchmark shots on `seedance-2.5`, `seedance-2.5-flash`, or `happywan`.

## Truthfulness Boundary
- **Official status**: Seedance 2.6 Flagship and Seedance 2.6 Flash were announced on December 16, 2026 at Volcano Engine FORCE (up to 45s single-generation clips and up to 70 multimodal references). Official API model IDs and pricing remain **pending** until `GET https://api.beatapi.io/v1/models` returns them.
- **Never fabricate** a `seedance-2.6` or `seedance-2.6-flash` model ID or price before live `/v1/models` confirmation.
- **Live baselines today**:
  - `seedance-2.5` & `seedance-2.5-flash`: up to 30s, 30 images + 10 videos + 10 audio files.
  - `happywan`: up to 45s, 50 images + 10 videos + 10 audio files (up to 1080p).
- **Authoritative links**:
  - Seedance 2.6 page: https://beatapi.io/seedance-2.6-api
  - Seedance 2.5 API reference: https://docs.beatapi.io/api-reference/video-api/seedance-2-5
  - HappyWan API page: https://beatapi.io/happywan-api

## Zero-Cost Day-1 Launch Probe
Run before any billable video submission to check whether Seedance 2.6 or Seedance 2.6 Flash is live on BeatAPI:

```bash
beatapi-seedance-2-6 probe
beatapi-seedance-2-6 specs
```

## Live Video Baseline SDK (`beatapi-seedance-2-6`)
Set `BEATAPI_API_KEY` from https://beatapi.io/dashboard/apikeys (and optionally set `BEATAPI_MODEL` to one of the live validated baseline models: `seedance-2.5`, `seedance-2.5-flash`, or `happywan`; upgrade the package once official Seedance 2.6 model IDs launch):

```python
from beatapi_seedance_2_6 import build_video_payload, create_task, probe_models, wait_for_task

status = probe_models()
payload = build_video_payload(
    prompt="Golden-hour tracking shot across coastal cliffs with natural surf audio.",
    model=status["recommended_live_model"],
    duration=5,
    resolution="720p",
    aspect_ratio="16:9",
)
task = create_task(payload)
result = wait_for_task(task["id"])
```

## Multi-Language Starters in This Repo
- Python CLI & package: `src/beatapi_seedance_2_6/` (`beatapi-seedance-2-6`)
- Python scripts: `examples/text_to_video.py`, `examples/image_to_video.py`, `examples/reference_to_video.py`
- Node.js & TypeScript: `node/quickstart.mjs`, `node/poll.mjs`, `typescript/client.ts`
- cURL: `curl/examples.sh`
