---
name: seedance-2-6-api
description: Seedance 2.6 & Seedance 2.6 Flash API starter skill via BeatAPI — run zero-cost GET /v1/models Day-1 launch probes, inspect official BytePlus ModelArk specs (4–30s, 720p/1080p/native 4K, 50/20 refs, Video Edit & Extend), and run validated video tasks on live seedance-2.5, seedance-2.5-flash, and happywan baselines until BeatAPI 2.6 routing opens.
---

# Seedance 2.6 & Seedance 2.6 Flash API Skill (BeatAPI)

Use this skill when a developer asks to test, integrate, or prepare for **Seedance 2.6 Flagship** or **Seedance 2.6 Flash** via BeatAPI (`https://api.beatapi.io`) while running live production or benchmark shots on `seedance-2.5`, `seedance-2.5-flash`, or `happywan`.

## Truthfulness Boundary
- **Official BytePlus ModelArk specs (Dec 18, 2026)**:
  - **Seedance 2.6 (Flagship)** (`dreamina-seedance-2-6-261215`): **4–30s** (24 fps native audio), **720p / 1080p / native 4K** (no 480p), up to **50 references** (30 img / 10 vid / 10 aud), plus **Video Edit & Video Extend**. BytePlus reference pricing (no video input): ~$0.244/s (720p), ~$0.603/s (1080p), ~$0.972/s (4K).
  - **Seedance 2.6 Flash (Early Sale)** (`dreamina-seedance-2-6-flash-261215`): **4–30s** (24 fps native audio), **720p / 1080p** (1080p added, no 480p), up to **20 references** (10 img / 5 vid / 5 aud). BytePlus reference pricing (no video input): ~$0.160/s (720p), ~$0.399/s (1080p).
- **BeatAPI gateway status**: BeatAPI model IDs and BeatAPI retail pricing for Seedance 2.6 & 2.6 Flash remain **Coming soon** until `GET https://api.beatapi.io/v1/models` returns them.
- **Never fabricate** a BeatAPI `seedance-2.6` or `seedance-2.6-flash` model ID or BeatAPI retail price before live `/v1/models` confirmation.
- **Spec boundaries & live baselines today**:
  - `seedance-2.5` & `seedance-2.5-flash`: 4–30s, 480p/720p/1080p/4K (use these for **480p** low-cost drafts), up to 50 references (30 images + 10 videos + 10 audio files).
  - `happywan`: **4–45s**, up to 1080p, up to **70 references** (50 images + 10 videos + 10 audio files). Note: **4–45s** is also supported on **Kling 4.5 Preview**.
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
