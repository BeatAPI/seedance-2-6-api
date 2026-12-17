# Seedance 2.6 & 2.6 Flash Launch Status Probe

Read-only Day-1 availability monitor and offline specification reference for **Seedance 2.6 Flagship** and **Seedance 2.6 Flash** (announced December 16, 2026 at Volcano Engine FORCE), maintained by **BeatAPI**.

## What this Actor does

1. **Read-only catalog probe**: Sends a keyless `GET https://api.beatapi.io/v1/models` check (falling back to the public read-only catalog metadata if `/v1/models` requires authentication) to report whether **Seedance 2.6 Flagship** or **Seedance 2.6 Flash** (API model IDs pending) has appeared yet.
2. **Offline technical specification matrix**: Outputs a structured JSON comparison between the announced Seedance 2.6 limits (up to 45s duration, up to 70 multimodal references; exact API model ID and pricing pending) and live baseline video models (`seedance-2.5`, `seedance-2.5-flash`, `happywan`).

## Scope and boundaries

- This Actor is strictly read-only and accepts **no API keys**, extra fields, or generation prompts.
- It does not proxy video generation requests or fabricate unannounced Seedance 2.6 model IDs or pricing.
- If the upstream probe encounters a network failure, redirect, non-2xx HTTP status, or malformed payload, `liveProbe.seedance26Status` is reported as `"unknown"` (`seedance26Detected: null`) rather than asserting a false negative.

## Input

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `probeLiveCatalog` | boolean | `true` | Run the read-only HTTP GET availability check. |
| `includeOfflineSpecs` | boolean | `true` | Attach the offline Seedance 2.6 vs 2.5 / HappyWan specification table. |
| `timeoutMs` | integer | `15000` | Request timeout in milliseconds (`2000` to `30000`). |

## Output

The Actor writes a single JSON record to both the default dataset and the key-value store (`OUTPUT`) containing:

- `checkedAtUtc`: ISO-8601 timestamp of the check.
- `liveProbe`: Endpoint checked, HTTP status, `seedance26Status` (`live`, `catalog_listed`, `pending`, `unknown`, or `skipped`), `seedance26Detected` (`true`, `false`, or `null`), any confirmed Seedance 2.6 IDs or public catalog display matches, and current live Seedance / HappyWan baseline entries.
- `offlineSpecs`: Structured comparison of Seedance 2.6 Flagship, Seedance 2.6 Flash, Seedance 2.5, Seedance 2.5 Flash, and HappyWan.

## Technical documentation

- [Seedance 2.6 API Overview](https://beatapi.io/seedance-2.6-api)
- [BeatAPI Technical Documentation](https://docs.beatapi.io)
