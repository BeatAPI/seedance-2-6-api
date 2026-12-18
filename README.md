<p align="center"><a href="https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api"><img src="./assets/readme-hero.webp" alt="Seedance 2.6 by BeatAPI" width="100%" /></a></p>

# Seedance 2.6 & 2.6 Flash API starter kit

**[Seedance 2.6 API (Launching Soon)](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Seedance 2.5 API](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [HappyWan 45s](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Pricing](https://beatapi.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [Prompt Gallery (60 Baselines)](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) · [MCP Server](https://github.com/BeatAPI/seedance-2-6-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-seedance-2-6) · [ComfyUI Nodes](https://github.com/BeatAPI/seedance-2-6-comfyui)**

> **Officially announced Dec 16, 2026 at Volcano Engine FORCE (Seedance 2.6 flagship + Seedance 2.6 Flash confirmed) · Official API launching soon · Live baseline on Seedance 2.5 & HappyWan.**

[![Seedance 2.6 API Preview: How to Plan a 45-Second One-Take Ad](https://i.ytimg.com/vi/Thd2qcbYQK4/maxresdefault.jpg)](https://www.youtube.com/watch?v=Thd2qcbYQK4)

**Watch & Listen (3:24 Walkthrough):** [YouTube (EN)](https://www.youtube.com/watch?v=Thd2qcbYQK4) / [日本語](https://www.youtube.com/watch?v=rcHOnrPj8CI) / [한국어](https://www.youtube.com/watch?v=SFbOhdvuQsA) / [Русский](https://www.youtube.com/watch?v=OBXK47Q3D80) / [VK Video](https://vkvideo.ru/video-243276986_456239037) · [Listen on Spotify (EP06)](https://open.spotify.com/episode/4YN3aCLXKOWS7ooVe0VbcF) · [Apple Podcasts](https://podcasts.apple.com/us/podcast/ai-agent-gateway-brief/id6845423699) · [45s One-Take Guide (GitBook)](https://wmhub.gitbook.io/beatapi/model-guides/seedance-2-6-api-preview-45s-one-take-guide)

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

## HappyWan vs Seedance 2.5 vs Seedance 2.6 (16 Dec 2026)

| Model | Status (16 Dec 2026) | Maximum single generation | Reference inputs | API model ID |
| --- | --- | --- | --- | --- |
| [Seedance 2.5](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Live on BeatAPI | 30 seconds | 30 images + 10 videos + 10 audio files | `seedance-2.5` |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Live on BeatAPI | 45 seconds | 50 images + 10 videos + 10 audio files | `happywan` |
| [Seedance 2.6 & 2.6 Flash](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Announced Dec 16 at Volcano Engine FORCE · API launching soon | Up to 45 seconds (announced) | Up to 70 references (exact API split pending) | Launching soon (pending) |

Pick an attributed prompt and its Seedance 2.5 baseline clip in the [comparison gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) or browse 300+ live examples at [beatapi.io/seedance-2-5-prompts](https://beatapi.io/seedance-2-5-prompts?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api).
