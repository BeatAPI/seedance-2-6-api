<p align="center"><a href="https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api"><img src="https://raw.githubusercontent.com/BeatAPI/awesome-seedance-2-6-prompts/main/assets/readme-hero.webp" alt="Seedance 2.6 by BeatAPI" width="100%" /></a></p>

# Seedance 2.6 API starter kit

**[Prompt Gallery (60 Clips)](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) · [API Starter Kit](https://github.com/BeatAPI/seedance-2-6-api) · [MCP Server](https://github.com/BeatAPI/seedance-2-6-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-seedance-2-6) · [ComfyUI Nodes](https://github.com/BeatAPI/seedance-2-6-comfyui) · [Live HF MCP Explorer](https://huggingface.co/spaces/karmen-beatapi/seedance-2-6-mcp?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) · [BeatAPI HappyWan 45s](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) & [Seedance 2.5 API](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api)**

## Quick Start · submit a five-second control shot

With Python 3.10+ and `BEATAPI_API_KEY` set in your shell, run the following to submit one billable Seedance 2.5 video and poll for its result.

```sh
git clone https://github.com/BeatAPI/seedance-2-6-api.git
cd seedance-2-6-api
BEATAPI_MODEL=seedance-2.5 python3 examples/text_to_video.py
```

For a HappyWan control using Node.js, run `BEATAPI_MODEL=happywan node node/quickstart.mjs`.

## More examples

**Pre-Release / Partner Teaser Tracker · Pre-Release Watchlist · 11 December 2026.** [Renoise's partner teaser](https://x.com/renoiseai/status/2131021912281338347) describes 45-second takes, 70 reference files and character continuity across styles. ByteDance has yet to confirm a public Seedance 2.6 API ID.

- [cURL](curl/examples.sh) prints the create response. Poll the returned ID with `node node/poll.mjs TASK_ID`.
- [TypeScript client](typescript/client.ts) uses `BeatApiSeedance26Client` with `createTask` and `waitForTask`. Pass URLs in `reference_images`, `reference_videos` and `reference_audios`.
- [Reference video example](examples/reference_to_video.py) takes `REF_IMAGE_URL`. [First-frame animation](examples/image_to_video.py) takes `FIRST_FRAME_URL`. Use publicly readable HTTPS media.
- The examples default to five seconds at 720p. For a 45-second continuous camera test, select `happywan` and set `duration` to 45. Compare it with a common 30-second cut on both models. Configure a future ID through `BEATAPI_MODEL` after its public contract is verified.

## Local verification

Run `npm ci && npm test` and `python3 -m unittest discover -s tests -v`. These checks use local fixtures and need no API key.

## HappyWan vs Seedance 2.6

| Model | Evidence on 11 Dec 2026 | Maximum single generation | Reference inputs | API model ID |
| --- | --- | --- | --- | --- |
| [Seedance 2.5](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Live on BeatAPI | 30 seconds | 30 images + 10 videos + 10 audio files | `seedance-2.5` |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-api) | Live on BeatAPI | 45 seconds | 50 images + 10 videos + 10 audio files | `happywan` |
| [Seedance 2.6](https://x.com/renoiseai/status/2131021912281338347) | Renoise partner teaser | 45 seconds claimed | 70 total claimed. Media split unconfirmed. | Awaiting official ID |

Pick an attributed prompt and its Seedance 2.5 baseline clip in the [comparison gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts). The teaser supplies no matched 2.6 output for measuring quality.
