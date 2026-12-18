# Seedance 2.6 & 2.6 Flash Live Pricing, Contract & Payload Validator

> **LIVE on BeatAPI (Dec 19, 2026):** Both **`seedance-2.6`** (Flagship GA) and **`seedance-2.6-flash`** (Flash Early Sale) are live on `https://api.beatapi.io` with limited-time launch pricing (**20% off official list price**, **100% refunded on failed tasks** including moderation refusal).

Keyless, read-only developer utility maintained by **BeatAPI** that:
1. **Probes live BeatAPI catalog & pricing**: Sends a keyless read-only `GET https://api.beatapi.io/v1/pricing` (and `/v1/models` availability check) to return verified live Seedance 2.6 & 2.6 Flash tiers and USD pricing.
2. **Validates the exact 13-field task contract offline**: Checks request payloads for `seedance-2.6` and `seedance-2.6-flash` against duration (`4–30s`), resolution (`720p`/`1080p`/`4K` for Flagship, `720p`/`1080p` for Flash, no `480p`), reference caps (50 vs 20), `images` vs `reference_*` mutual exclusion, `task_type` (`auto`/`reference`/`edit`/`extend`) rules, and rejects legacy `seedance-2.5`-only fields (`output_format`, `draft`, `draft_task_id`, `return_last_frame`).
3. **Returns copy-ready integration snippets**: Outputs live `cURL`, Python, and Node.js examples for `POST /v1/videos/tasks` and `GET /v1/tasks/{task_id}`.

## Live API Contract

- **Create Task:** `POST https://api.beatapi.io/v1/videos/tasks` (returns HTTP `201 Created` with `data.id`)
- **Poll Task:** `GET https://api.beatapi.io/v1/tasks/{task_id}` (note: `/v1/tasks/{task_id}`, not `/v1/videos/tasks/{task_id}`)
- **Upload Local File:** `POST https://api.beatapi.io/v1/files` (returns `data.url`)
- **Auth Header:** `Authorization: Bearer $BEATAPI_API_KEY` · `Content-Type: application/json` · optional `Idempotency-Key` (≤255 chars)

### Exact 13 Request Fields

`model`, `prompt`, `aspect_ratio`, `duration`, `resolution`, `generate_audio`, `images`, `reference_images`, `reference_videos`, `reference_audios`, `seed`, `task_type`, `callback_url`.

- `images` (1–2 public HTTPS URLs for first/last frame) cannot be combined with `reference_images`, `reference_videos`, or `reference_audios`.
- For `task_type: "edit"`, omit `duration` and omit or set `aspect_ratio: "adaptive"`.
- For `task_type: "extend"`, omit or set `aspect_ratio: "adaptive"` and set `duration` (`4–30`) to the added extension seconds.
- `generate_audio` defaults to `true` (native 24 fps audio included at no extra cost).

## Live 10-Tier BeatAPI Pricing (20% Off Launch Pricing · 100% Failed-Task Refund)

### `seedance-2.6` (Flagship GA · 4–30s · up to 50 refs: 30 img / 10 vid / 10 aud · `auto`/`reference`/`edit`/`extend`)

| Spec | BeatAPI List Price (USD) | Reference Video Surcharge / Delta |
| --- | --- | --- |
| 8 sec · `720p` | **$1.570248** (~$0.196/s) | — |
| 8 sec · `720p_v2v` (with 8s ref video) | **$1.88496** | ±$0.117504 / ref video sec |
| 8 sec · `1080p` | **$3.876984** (~$0.485/s) | — |
| 8 sec · `1080p_v2v` (with 8s ref video) | **$4.61538** | ±$0.287712 / ref video sec |
| 8 sec · `4K` | **$6.2532** (~$0.782/s) | — |
| 8 sec · `4K_v2v` (with 8s ref video) | **$7.73388** | ±$0.482112 / ref video sec |

### `seedance-2.6-flash` (Flash Early Sale · 4–30s · up to 20 refs: 10 img / 5 vid / 5 aud · `auto`/`reference`/`edit`/`extend`)

| Spec | BeatAPI List Price (USD) | Reference Video Surcharge / Delta |
| --- | --- | --- |
| 8 sec · `720p` | **$1.028304** (~$0.129/s) | — |
| 8 sec · `720p_v2v` (with 8s ref video) | **$1.2474** | ±$0.07776 / ref video sec |
| 8 sec · `1080p` | **$2.563812** (~$0.320/s) | — |
| 8 sec · `1080p_v2v` (with 8s ref video) | **$3.1185** | ±$0.1944 / ref video sec |

### Baseline Boundary Reference

- **Need `480p` draft output or `draft` / `return_last_frame`?** Use live `seedance-2.5` or `seedance-2.5-flash` (`480p` is not offered on Seedance 2.6 or 2.6 Flash).
- **Need 45s clips or up to 70 references?** Use live `happywan` (`4–45s`, up to 70 refs: 50 img / 10 vid / 10 aud).

## Quick Runnable Example (`cURL`)

```bash
# 1. Create a Seedance 2.6 720p video task (HTTP 201 -> data.id)
curl --fail-with-body -sS https://api.beatapi.io/v1/videos/tasks \
  -H "Authorization: Bearer ${BEATAPI_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6",
    "prompt": "One continuous tracking shot following a cyclist down a rain-slicked neon alley at dusk, 24fps film grain, natural city ambience.",
    "aspect_ratio": "16:9",
    "duration": 8,
    "resolution": "720p",
    "generate_audio": true,
    "task_type": "auto"
  }'

# 2. Poll task status (note: /v1/tasks/{task_id})
curl --fail-with-body -sS "https://api.beatapi.io/v1/tasks/${TASK_ID}" \
  -H "Authorization: Bearer ${BEATAPI_API_KEY}"
```

## Scope and Boundaries

- Strictly read-only and keyless: accepts **no API keys or credentials** and does not submit billable video generation tasks.
- If the live pricing endpoint encounters a network failure, redirect, non-2xx HTTP status, or malformed payload, `liveProbe.seedance26Status` is reported as `"unknown"` (`seedance26Detected: null`) rather than asserting a false negative.

## Input

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `probeLiveCatalog` | boolean | `true` | Run the keyless read-only HTTP GET check against `api.beatapi.io/v1/pricing` and `/v1/models`. |
| `includeOfflineSpecs` | boolean | `true` | Include the full 10-tier live pricing table, 13-field contract, runnable snippets, and baseline comparison. |
| `validatePayload` | object | *(optional)* | Optional Seedance 2.6 / 2.6 Flash request JSON object to validate offline against the exact 13-field schema. |
| `timeoutMs` | integer | `15000` | Request timeout in milliseconds (`2000` to `30000`). |

## Output

Writes one structured JSON record to the default dataset and key-value store (`OUTPUT`) containing `checkedAtUtc`, `liveProbe`, optional `payloadValidation`, and optional `offlineSpecs`.

## Documentation & Live Pricing

- [Seedance 2.6 API Reference](https://docs.beatapi.io/api-reference/video-api/seedance-2-6)
- [Seedance 2.6 Flash API Reference](https://docs.beatapi.io/api-reference/video-api/seedance-2-6-flash)
- [Seedance 2.6 API Overview](https://beatapi.io/seedance-2.6-api)
- [BeatAPI Live Pricing](https://beatapi.io/pricing)
