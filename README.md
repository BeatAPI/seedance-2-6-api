<p align="center"><a href="https://beatapi.io/seedance-2.6-api"><img src="./assets/readme-hero.webp" alt="Seedance 2.6" width="100%" /></a></p>

# Seedance 2.6 and Flash API starter kit

Seedance 2.6 is ByteDance's multimodal video generation model for 4–30 second clips with synchronized audio at 720p, 1080p or 4K. Seedance 2.6 accepts up to 50 references, compared with 20 for Flash.

The Python SDK and CLI submit video tasks and poll for results. The starter kit also includes Node.js, TypeScript and cURL examples.

[Seedance 2.6 API](https://beatapi.io/seedance-2.6-api) · [Seedance 2.6 Flash API](https://beatapi.io/seedance-2.6-flash-api) · [Seedance 2.6 video examples and prompts](https://beatapi.io/seedance-2-6-prompts) · [API pricing](https://beatapi.io/pricing) · [Seedance 2.6 API docs](https://beatapi.io/docs/api-reference/video-api/seedance-2-6)

| Model | 720p · 8s, no video input | Best for |
|---|---:|---|
| [Seedance 2.6 Flash API](https://beatapi.io/seedance-2.6-flash-api) | $0.653112 | Iterating on shots at 58.4% less than standard |
| [Seedance 2.6 API](https://beatapi.io/seedance-2.6-api) | $1.570248 | Complex scenes with up to 50 references |
| [Muse Video 2 API](https://beatapi.io/muse-video-2-api) | $0.08 | Low-cost draft clips |

[Flash API guide](https://beatapi.io/docs/api-reference/video-api/seedance-2-6-flash) · Flash costs about $0.0394/s at 480p, $0.0816/s at 720p and $0.1641/s at 1080p. Use the direct API for 480p. The SDK supports Flash at 720p and 1080p. Check [current rates](https://api.beatapi.io/v1/pricing) before budgeting.

[Plan an 8-second ad on $5 (YouTube, 2:34)](https://www.youtube.com/watch?v=9qq0oqrYEpY) · [Send a cURL request (DEV)](https://dev.to/beatapi_io/seedance-26-flash-api-3-tier-video-pricing-0315-13138s-curl-setup-production-routing-5fh7) · [Budget for 100 clips (Hashnode)](https://vogueai.hashnode.dev/seedance-2-6-flash-api-cost-architecture-running-100-8-second-ads-across-480p-720p-1080p)

[![Seedance 2.6 API Walkthrough](https://i.ytimg.com/vi/Thd2qcbYQK4/maxresdefault.jpg)](https://www.youtube.com/watch?v=Thd2qcbYQK4)

**Watch & Listen (3:24 Walkthrough):** [YouTube (EN)](https://www.youtube.com/watch?v=Thd2qcbYQK4) / [日本語](https://www.youtube.com/watch?v=rcHOnrPj8CI) / [한국어](https://www.youtube.com/watch?v=SFbOhdvuQsA) / [Русский](https://www.youtube.com/watch?v=OBXK47Q3D80) / [VK Video](https://vkvideo.ru/video-243276986_456239037) · [Listen on Spotify (EP06)](https://open.spotify.com/episode/4YN3aCLXKOWS7ooVe0VbcF) · [Apple Podcasts](https://podcasts.apple.com/us/podcast/ai-agent-gateway-brief/id6845423699) · [Seedance 2.6 Guide (GitBook)](https://beatapi.gitbook.io/beatapi/model-guides/seedance-2-6-api-preview-45s-one-take-guide)

## Quick start: Python SDK and CLI

Install the zero-dependency Python package from PyPI:

```sh
pip install -U beatapi-seedance-2-6
```

Inspect the local snapshot or probe `GET /v1/models` at zero cost. The CLI embeds older Flash prices. Use the API rates above for budgeting.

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

## Launch pricing (100% Failed-Task Refund)

| Model | Spec (8s Reference) | BeatAPI Price (USD) | Approx. Per-Sec | Reference Video Surcharge / Delta |
| --- | --- | --- | --- | --- |
| `seedance-2.6` | 8s · `720p` | **$1.570248** | `~$0.196/s` | N/A |
| `seedance-2.6` | 8s · `720p_v2v` (with 8s ref video) | **$1.88496** | N/A | `±$0.117504 / ref video sec` |
| `seedance-2.6` | 8s · `1080p` | **$3.876984** | `~$0.485/s` | N/A |
| `seedance-2.6` | 8s · `1080p_v2v` (with 8s ref video) | **$4.61538** | N/A | `±$0.287712 / ref video sec` |
| `seedance-2.6` | 8s · `4K` | **$6.2532** | `~$0.782/s` | N/A |
| `seedance-2.6` | 8s · `4K_v2v` (with 8s ref video) | **$7.73388** | N/A | `±$0.482112 / ref video sec` |
| `seedance-2.6-flash` | 8s · `480p` | **$0.315005** | `~$0.0394/s` | N/A |
| `seedance-2.6-flash` | 8s · `720p` | **$0.653112** | `~$0.0816/s` | N/A |
| `seedance-2.6-flash` | 8s · `480p_v2v` (with 8s ref video) | **$0.386694** | N/A | `±$0.024106 / ref video sec` |
| `seedance-2.6-flash` | 8s · `720p_v2v` (with 8s ref video) | **$0.77616** | N/A | `±$0.048384 / ref video sec` |
| `seedance-2.6-flash` | 8s · `1080p` | **$1.313172** | `~$0.1641/s` | N/A |
| `seedance-2.6-flash` | 8s · `1080p_v2v` (with 8s ref video) | **$1.55925** | N/A | `±$0.0972 / ref video sec` |

## Model Spec Comparison

| Model | Model ID | Duration | Resolutions | Reference Limits | Best For |
| --- | --- | --- | --- | --- | --- |
| [Seedance 2.6 (Flagship GA)](https://beatapi.io/docs/api-reference/video-api/seedance-2-6) | `seedance-2.6` | 4–30s | `720p` / `1080p` / `4K` (no `480p`) | 50 (30 img / 10 vid / 10 aud) | Native 4K, complex multi-ref, `edit` & `extend` |
| [Seedance 2.6 Flash (Early Sale)](https://beatapi.io/docs/api-reference/video-api/seedance-2-6-flash) | `seedance-2.6-flash` | 4–30s | 480p / 720p / 1080p | 20 (10 img / 5 vid / 5 aud) | Faster, lower-cost 2.6 with `edit` & `extend` |
| [Seedance 2.5 / 2.5 Flash](https://beatapi.io/seedance-2.5-api) | `seedance-2.5`, `seedance-2.5-flash` | 4–30s | `480p` / `720p` / `1080p` / `4K` | 50 (30 img / 10 vid / 10 aud) | `480p` drafts & `draft`/`return_last_frame` fields |
| [HappyWan](https://beatapi.io/happywan-api) | `happywan` | **4–45s** | `480p`–`1080p` | **70** (50 img / 10 vid / 10 aud) | 45s single takes & 70-reference workloads |

## Multi-Language Starters & Verification

- [cURL](curl/examples.sh) · [Node.js quickstart](node/quickstart.mjs) · [Node.js poller](node/poll.mjs) · [TypeScript client](typescript/client.ts)
- [Text-to-video](examples/text_to_video.py) · [Image-to-video](examples/image_to_video.py) · [Reference-to-video](examples/reference_to_video.py)
- Local verification: `npm ci && npm test` and `python3 -m unittest discover -s tests -v`.

## Companion repositories

| Repository | Use |
|---|---|
| [seedance-2-6-api](https://github.com/BeatAPI/seedance-2-6-api) | Python SDK and API examples |
| [seedance-2-6-mcp](https://github.com/BeatAPI/seedance-2-6-mcp) | MCP server |
| [n8n-nodes-seedance-2-6](https://github.com/BeatAPI/n8n-nodes-seedance-2-6) | n8n workflows |
| [seedance-2-6-comfyui](https://github.com/BeatAPI/seedance-2-6-comfyui) | ComfyUI nodes |
| [awesome-seedance-2-6-prompts](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) | Prompt gallery |
