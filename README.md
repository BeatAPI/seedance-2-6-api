<p align="center"><a href="https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api"><img src="./assets/readme-hero.webp" alt="Seedance 2.6 by BeatAPI" width="100%" /></a></p>

# Seedance 2.6 & 2.6 Flash API starter kit

**[Seedance 2.6 API (Launching Soon)](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Seedance 2.5 API](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [HappyWan 45s](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Pricing](https://beatapi.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Prompt Gallery (60 Baselines)](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) · [MCP Server](https://github.com/BeatAPI/seedance-2-6-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-seedance-2-6) · [ComfyUI Nodes](https://github.com/BeatAPI/seedance-2-6-comfyui)**

> **BytePlus ModelArk specs confirmed (Seedance 2.6 Flagship `dreamina-seedance-2-6-261215`: 4–30s, 720p/1080p/native 4K, up to 50 refs, Video Edit & Extend · Seedance 2.6 Flash `dreamina-seedance-2-6-flash-261215`: 4–30s, 720p/1080p, up to 20 refs) · BeatAPI gateway & pricing Coming Soon · Live baselines on Seedance 2.5 & HappyWan.**

[![Seedance 2.6 API Preview: Official Specs & BeatAPI Migration Guide](https://i.ytimg.com/vi/Thd2qcbYQK4/maxresdefault.jpg)](https://www.youtube.com/watch?v=Thd2qcbYQK4)

**Watch & Listen (3:24 Walkthrough):** [YouTube (EN)](https://www.youtube.com/watch?v=Thd2qcbYQK4) / [日本語](https://www.youtube.com/watch?v=rcHOnrPj8CI) / [한국어](https://www.youtube.com/watch?v=SFbOhdvuQsA) / [Русский](https://www.youtube.com/watch?v=OBXK47Q3D80) / [VK Video](https://vkvideo.ru/video-243276986_456239037) · [Listen on Spotify (EP06)](https://open.spotify.com/episode/4YN3aCLXKOWS7ooVe0VbcF) · [Apple Podcasts](https://podcasts.apple.com/us/podcast/ai-agent-gateway-brief/id6845423699) · [Seedance 2.6 Guide (GitBook)](https://wmhub.gitbook.io/beatapi/model-guides/seedance-2-6-api-preview-45s-one-take-guide)

## Quick Start · submit a five-second control shot

With Python 3.10+ and `BEATAPI_API_KEY` set in your shell, run the following to submit one billable Seedance 2.5 video and poll for its result.

```sh
git clone https://github.com/BeatAPI/seedance-2-6-api.git
cd seedance-2-6-api
BEATAPI_MODEL=seedance-2.5 python3 examples/text_to_video.py
```

Or install the zero-dependency Python package (`beatapi-seedance-2-6`) to run a zero-cost `GET /v1/models` Day-1 probe and compare offline specs:

```sh
pip install -e .
beatapi-seedance-2-6 probe
beatapi-seedance-2-6 specs
```

For a HappyWan control using Node.js, run `BEATAPI_MODEL=happywan node node/quickstart.mjs`. Once Seedance 2.6 and Seedance 2.6 Flash API model IDs open on BeatAPI, switch via `BEATAPI_MODEL` without changing client code.

## More examples

- [cURL](curl/examples.sh) prints the create response. Poll the returned ID with `node node/poll.mjs TASK_ID`.
- [TypeScript client](typescript/client.ts) uses `BeatApiSeedance26Client` with `createTask` and `waitForTask`. Pass URLs in `reference_images`, `reference_videos` and `reference_audios`.
- [Reference video example](examples/reference_to_video.py) takes `REF_IMAGE_URL`. [First-frame animation](examples/image_to_video.py) takes `FIRST_FRAME_URL`. Use publicly readable HTTPS media.
- The examples default to five seconds at 720p. For a 45-second continuous camera test today, select `happywan` and set `duration` to 45. Compare it with a common 30-second cut on both live models.

## Local verification

Run `npm ci && npm test` and `python3 -m unittest discover -s tests -v`. These checks use local fixtures and need no API key.

## HappyWan vs Seedance 2.5 vs Seedance 2.6 (BytePlus ModelArk Specs · 18 Dec 2026)

| Model | Status on BeatAPI | Duration & Resolution | Reference inputs & features | Model ID / BytePlus ref |
| --- | --- | --- | --- | --- |
| [Seedance 2.5 / 2.5 Flash](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Live on BeatAPI | 4–30s · 480p / 720p / 1080p / 4K (480p low-cost drafts live here) | 50 refs (30 images + 10 videos + 10 audio) | `seedance-2.5`, `seedance-2.5-flash` |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Live on BeatAPI | 4–45s · up to 1080p (4–45s also live on Kling 4.5 Preview) | 70 refs (50 images + 10 videos + 10 audio) | `happywan` |
| [Seedance 2.6 (Flagship)](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Coming soon on BeatAPI | 4–30s (24 fps native audio) · 720p / 1080p / native 4K (no 480p) | Up to 50 refs (30 img / 10 vid / 10 aud) · Video Edit & Video Extend · BytePlus ref (no video input): ~$0.244/s (720p), ~$0.603/s (1080p), ~$0.972/s (4K) | BeatAPI ID coming soon (`dreamina-seedance-2-6-261215`) |
| [Seedance 2.6 Flash (Early Sale)](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Coming soon on BeatAPI | 4–30s (24 fps native audio) · 720p / 1080p (1080p added, no 480p) | Up to 20 refs (10 img / 5 vid / 5 aud) · BytePlus ref (no video input): ~$0.160/s (720p), ~$0.399/s (1080p) | BeatAPI ID coming soon (`dreamina-seedance-2-6-flash-261215`) |

> **Spec boundary:** Single-take **45s clips and 70 multimodal references** belong to live **HappyWan** (with 4–45s also supported on **Kling 4.5 Preview**); **480p low-cost drafts** stay on live **Seedance 2.5 / 2.5 Flash**. BeatAPI gateway routing and retail pricing for Seedance 2.6 & 2.6 Flash remain **Coming soon**.

Pick an attributed prompt and its Seedance 2.5 baseline clip in the [comparison gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) or browse 300+ live examples at [beatapi.io/seedance-2-5-prompts](https://beatapi.io/seedance-2-5-prompts?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api).
