# Seedance 2.6 & 2.6 Flash Launch Status Probe

> **Update (Dec 18, 2026): Specs updated from early industry rumors (45s / 70 refs / 480p) to official BytePlus ModelArk documentation.**

Read-only Day-1 availability monitor and offline specification reference for **Seedance 2.6 Flagship** (`dreamina-seedance-2-6-261215`) and **Seedance 2.6 Flash** (`dreamina-seedance-2-6-flash-261215`), maintained by **BeatAPI**. BeatAPI gateway routing and retail pricing for Seedance 2.6 / 2.6 Flash remain **Coming soon**.

## What this Actor does

1. **Read-only catalog probe**: Sends a keyless `GET https://api.beatapi.io/v1/models` check (falling back to the public read-only catalog metadata if `/v1/models` requires authentication) to report whether **Seedance 2.6 Flagship** or **Seedance 2.6 Flash** has gone live on BeatAPI yet.
2. **Offline technical specification matrix**: Outputs a structured JSON comparison between the official BytePlus ModelArk Seedance 2.6 specs and live baseline video models (`seedance-2.5`, `seedance-2.5-flash`, `happywan`).

## Official BytePlus ModelArk Specifications

| Model | BeatAPI Status | Duration | Resolutions (24 fps native audio) | Max References | Official BytePlus Ref Rate (no video input) |
| --- | --- | --- | --- | --- | --- |
| **Seedance 2.6 (Flagship)** (`dreamina-seedance-2-6-261215`) | Coming soon | **4–30s** | **720p / 1080p / Native 4K** (480p removed) | **50** (30 img / 10 vid / 10 aud) + Video Edit & Extend | 720p `~$0.244/s` · 1080p `~$0.603/s` · 4K `~$0.972/s` |
| **Seedance 2.6 Flash (Early Sale)** (`dreamina-seedance-2-6-flash-261215`) | Coming soon | **4–30s** | **720p / 1080p** (1080p added; 480p removed) | **20** (10 img / 5 vid / 5 aud) | 720p `~$0.160/s` · 1080p `~$0.399/s` |
| **HappyWan** (`happywan`) | Live | **4–45s** | 480p / 720p / 1080p | **70** (50 img / 10 vid / 10 aud) | Live at `api.beatapi.io/v1/pricing` |
| **Seedance 2.5 / 2.5 Flash** (`seedance-2.5`, `seedance-2.5-flash`) | Live | 4–30s | Standard: 480p–4K; Flash: 480p / 720p | Standard: 50; Flash: 20 | Live at `api.beatapi.io/v1/pricing` |

- **Boundary notes:** `45s / 70 refs` belongs to live **HappyWan** (`4–45s` is also available on **Kling 4.5 Preview**). `480p` draft output belongs to live **Seedance 2.5 / 2.5 Flash**.

## Scope and boundaries

- This Actor is strictly read-only and accepts **no credentials**, extra fields, or generation prompts.
- It does not proxy video generation requests or fabricate unannounced BeatAPI retail pricing.
- If the upstream probe encounters a network failure, redirect, non-2xx HTTP status, or malformed payload, `liveProbe.seedance26Status` is reported as `"unknown"` (`seedance26Detected: null`) rather than asserting a false negative.

## Input

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `probeLiveCatalog` | boolean | `true` | Run the read-only HTTP GET availability check. |
| `includeOfflineSpecs` | boolean | `true` | Attach the offline Seedance 2.6 vs 2.5 / HappyWan specification matrix. |
| `timeoutMs` | integer | `15000` | Request timeout in milliseconds (`2000` to `30000`). |

## Output

The Actor writes a single JSON record to both the default dataset and the key-value store (`OUTPUT`) containing:

- `checkedAtUtc`: ISO-8601 timestamp of the check.
- `liveProbe`: Endpoint checked, HTTP status, `seedance26Status` (`live`, `catalog_listed`, `pending`, `unknown`, or `skipped`), `seedance26Detected` (`true`, `false`, or `null`), any confirmed Seedance 2.6 IDs or public catalog display matches, and current live Seedance / HappyWan baseline entries.
- `offlineSpecs`: Structured comparison of Seedance 2.6 Flagship, Seedance 2.6 Flash, Seedance 2.5, Seedance 2.5 Flash, and HappyWan aligned to official BytePlus ModelArk documentation.

## Technical documentation

- [Seedance 2.6 API Overview](https://beatapi.io/seedance-2.6-api)
- [BeatAPI Technical Documentation](https://docs.beatapi.io)
