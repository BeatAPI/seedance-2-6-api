<p align="center"><a href="https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api"><img src="./assets/readme-hero.webp" alt="Seedance 2.6 by BeatAPI" width="100%" /></a></p>

# Seedance 2.6 & 2.6 Flash API Starter Kit & Python SDK (`beatapi-seedance-2-6`)

**[Seedance 2.6 API (LIVE · 20% Off)](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [2.6 API Docs](https://docs.beatapi.io/api-reference/video-api/seedance-2-6) · [2.6 Flash Docs](https://docs.beatapi.io/api-reference/video-api/seedance-2-6-flash) · [Live Pricing](https://beatapi.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Prompt Gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) · [MCP Server](https://github.com/BeatAPI/seedance-2-6-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-seedance-2-6) · [ComfyUI Nodes](https://github.com/BeatAPI/seedance-2-6-comfyui)**

> **LIVE now on BeatAPI:** Call **`seedance-2.6`** (Flagship GA: 4–30s, `720p`/`1080p`/`4K`, up to 50 refs, `auto`/`reference`/`edit`/`extend`) and **`seedance-2.6-flash`** (Early Sale: 4–30s, `720p`/`1080p`, up to 20 refs, `auto`/`reference`/`edit`/`extend`) at **20% off official list price** across every tier with **100% refund on failed tasks**. Also compatible with live `seedance-2.5`, `seedance-2.5-flash`, and `happywan` baselines.

[![Seedance 2.6 API Walkthrough](https://i.ytimg.com/vi/Thd2qcbYQK4/maxresdefault.jpg)](https://www.youtube.com/watch?v=Thd2qcbYQK4)

**Watch & Listen (3:24 Walkthrough):** [YouTube (EN)](https://www.youtube.com/watch?v=Thd2qcbYQK4) / [日本語](https://www.youtube.com/watch?v=rcHOnrPj8CI) / [한국어](https://www.youtube.com/watch?v=SFbOhdvuQsA) / [Русский](https://www.youtube.com/watch?v=OBXK47Q3D80) / [VK Video](https://vkvideo.ru/video-243276986_456239037) · [Listen on Spotify (EP06)](https://open.spotify.com/episode/4YN3aCLXKOWS7ooVe0VbcF) · [Apple Podcasts](https://podcasts.apple.com/us/podcast/ai-agent-gateway-brief/id6845423699) · [Seedance 2.6 Guide (GitBook)](https://wmhub.gitbook.io/beatapi/model-guides/seedance-2-6-api-preview-45s-one-take-guide)

## Quick Start · Python SDK & CLI (`v0.1.2`)

Install the zero-dependency Python package from PyPI:

```sh
pip install -U beatapi-seedance-2-6
```

Inspect live specs/pricing or probe `GET /v1/models` at zero cost:

```sh
beatapi-seedance-2-6 specs
beatapi-seedance-2-6 probe
```

Generate a live **Seedance 2.6** or **Seedance 2.6 Flash** video (`POST /v1/videos/tasks` + poll `GET /v1/tasks/{task_id}`):

```sh
export BEATAPI_API_KEY="sk-..."

# Flagship 1080p
beatapi-seedance-2-6 create "Cinematic rain-soaked Kowloon alley tracking shot, 24fps native rain audio." \
  --model seedance-2.6 --duration 8 --resolution 1080p --aspect-ratio 16:9 --wait

# Flash 720p (faster, lower cost)
beatapi-seedance-2-6 create "1987 retro sci-fi animatronic salesman TV commercial one-take." \
  --model seedance-2.6-flash --duration 8 --resolution 720p --aspect-ratio 9:16 --wait
```

Or use the Python SDK directly:

```python
from beatapi_seedance_2_6 import build_video_payload, create_task, wait_for_task

payload = build_video_payload(
    prompt="Golden-hour tracking shot across coastal cliffs with natural surf audio.",
    model="seedance-2.6",           # or "seedance-2.6-flash"
    duration=8,                     # 4-30s (omit when task_type="edit")
    resolution="1080p",             # 720p / 1080p / 4K for 2.6; 720p / 1080p for 2.6-flash
    aspect_ratio="16:9",            # adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16
    generate_audio=True,
    task_type="auto",               # auto | reference | edit | extend
)
task = create_task(payload)
result = wait_for_task(task["id"])
print(result)
```

## API Endpoints & Exact 13 Request Parameters

- **Create Task:** `POST https://api.beatapi.io/v1/videos/tasks` (returns `201 Created`, `data.id`)
- **Poll Task:** `GET https://api.beatapi.io/v1/tasks/{task_id}`
- **Upload Local File:** `POST https://api.beatapi.io/v1/files` (returns `data.url`)

Exact 13 supported fields for `seedance-2.6` and `seedance-2.6-flash`:
`model`, `prompt`, `aspect_ratio`, `duration`, `resolution`, `generate_audio`, `images` (1–2 URLs; mutually exclusive with `reference_*`), `reference_images` (up to 30 / 10), `reference_videos` (up to 10 / 5), `reference_audios` (up to 10 / 5), `seed` (`-1`..`4294967295`), `task_type` (`auto`/`reference`/`edit`/`extend`; omit `duration` for `edit`; omit or `"adaptive"` `aspect_ratio` for `edit`/`extend`), `callback_url` (public HTTPS ≤ 2048 chars).

> Seedance 2.5-only parameters (`output_format`, `draft`, `draft_task_id`, `return_last_frame`) are rejected for `seedance-2.6` and `seedance-2.6-flash` by the SDK validator.

## Live BeatAPI Launch Pricing (20% Off Official List · 100% Failed-Task Refund)

| Model | Spec (8s Reference) | BeatAPI Price (USD) | Approx. Per-Sec | Reference Video Surcharge / Delta |
| --- | --- | --- | --- | --- |
| `seedance-2.6` | 8s · `720p` | **$1.570248** | `~$0.196/s` | — |
| `seedance-2.6` | 8s · `720p_v2v` (with 8s ref video) | **$1.88496** | — | `±$0.117504 / ref video sec` |
| `seedance-2.6` | 8s · `1080p` | **$3.876984** | `~$0.485/s` | — |
| `seedance-2.6` | 8s · `1080p_v2v` (with 8s ref video) | **$4.61538** | — | `±$0.287712 / ref video sec` |
| `seedance-2.6` | 8s · `4K` | **$6.2532** | `~$0.782/s` | — |
| `seedance-2.6` | 8s · `4K_v2v` (with 8s ref video) | **$7.73388** | — | `±$0.482112 / ref video sec` |
| `seedance-2.6-flash` | 8s · `720p` | **$1.028304** | `~$0.129/s` | — |
| `seedance-2.6-flash` | 8s · `720p_v2v` (with 8s ref video) | **$1.2474** | — | `±$0.07776 / ref video sec` |
| `seedance-2.6-flash` | 8s · `1080p` | **$2.563812** | `~$0.320/s` | — |
| `seedance-2.6-flash` | 8s · `1080p_v2v` (with 8s ref video) | **$3.1185** | — | `±$0.1944 / ref video sec` |

## Model Spec Comparison (All Live on BeatAPI)

| Model | BeatAPI Model ID | Duration | Resolutions | Reference Limits | Best For |
| --- | --- | --- | --- | --- | --- |
| [Seedance 2.6 (Flagship GA)](https://docs.beatapi.io/api-reference/video-api/seedance-2-6) | `seedance-2.6` | 4–30s | `720p` / `1080p` / `4K` (no `480p`) | 50 (30 img / 10 vid / 10 aud) | Native 4K, complex multi-ref, `edit` & `extend` |
| [Seedance 2.6 Flash (Early Sale)](https://docs.beatapi.io/api-reference/video-api/seedance-2-6-flash) | `seedance-2.6-flash` | 4–30s | `720p` / `1080p` (no `480p`, no `4K`) | 20 (10 img / 5 vid / 5 aud) | Faster, lower-cost 2.6 with `edit` & `extend` |
| [Seedance 2.5 / 2.5 Flash](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | `seedance-2.5`, `seedance-2.5-flash` | 4–30s | `480p` / `720p` / `1080p` / `4K` | 50 (30 img / 10 vid / 10 aud) | `480p` drafts & `draft`/`return_last_frame` fields |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | `happywan` | **4–45s** | `480p`–`1080p` | **70** (50 img / 10 vid / 10 aud) | 45s single takes & 70-reference workloads |

## Multi-Language Starters & Verification

- [cURL](curl/examples.sh) · [Node.js quickstart](node/quickstart.mjs) · [Node.js poller](node/poll.mjs) · [TypeScript client](typescript/client.ts)
- [Text-to-video](examples/text_to_video.py) · [Image-to-video](examples/image_to_video.py) · [Reference-to-video](examples/reference_to_video.py)
- Local verification: `npm ci && npm test` and `python3 -m unittest discover -s tests -v`.
