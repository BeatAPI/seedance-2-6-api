# [INPUT]: 标准库与 BeatAPI 请求参数
# [OUTPUT]: 请求构造与响应处理
# [POS]: beatapi-seedance-2-6 的 HTTP 客户端
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""Zero-dependency BeatAPI client for LIVE Seedance 2.6 & Seedance 2.6 Flash plus live video baselines."""
from __future__ import annotations

import ipaddress
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any

DEFAULT_BASE_URL = "https://api.beatapi.io"
DEFAULT_MODEL = "seedance-2.6"
VIDEOS_ENDPOINT = "/v1/videos/tasks"
TASKS_ENDPOINT = "/v1/tasks"
FILES_ENDPOINT = "/v1/files"

LIVE_SEEDANCE_26_MODELS = ("seedance-2.6", "seedance-2.6-flash")
LIVE_BASELINE_MODELS = (
    "seedance-2.6",
    "seedance-2.6-flash",
    "seedance-2.5",
    "seedance-2.5-flash",
    "happywan",
)
LIVE_MODELS = LIVE_BASELINE_MODELS

ALLOWED_RESOLUTIONS: dict[str, tuple[str, ...]] = {
    "seedance-2.6": ("720p", "1080p", "4K"),
    "seedance-2.6-flash": ("720p", "1080p"),
    "seedance-2.5": ("480p", "720p", "1080p", "4K"),
    "seedance-2.5-flash": ("480p", "720p", "1080p", "4K"),
    "happywan": ("480p", "720p", "1080p"),
}

ALLOWED_ASPECT_RATIOS: tuple[str, ...] = (
    "adaptive",
    "21:9",
    "16:9",
    "4:3",
    "1:1",
    "3:4",
    "9:16",
)

ALLOWED_TASK_TYPES: tuple[str, ...] = ("auto", "reference", "edit", "extend")

SEEDANCE_26_FIELDS: tuple[str, ...] = (
    "model",
    "prompt",
    "aspect_ratio",
    "duration",
    "resolution",
    "generate_audio",
    "images",
    "reference_images",
    "reference_videos",
    "reference_audios",
    "seed",
    "task_type",
    "callback_url",
)

SEEDANCE_25_ONLY_FIELDS: frozenset[str] = frozenset(
    ("output_format", "draft", "draft_task_id", "return_last_frame")
)

MODEL_LIMITS: dict[str, dict[str, int]] = {
    "seedance-2.6": {"max_duration": 30, "first_last_images": 2, "images": 30, "videos": 10, "audios": 10},
    "seedance-2.6-flash": {"max_duration": 30, "first_last_images": 2, "images": 10, "videos": 5, "audios": 5},
    "seedance-2.5": {"max_duration": 30, "first_last_images": 2, "images": 30, "videos": 10, "audios": 10},
    "seedance-2.5-flash": {"max_duration": 30, "first_last_images": 2, "images": 30, "videos": 10, "audios": 10},
    "happywan": {"max_duration": 45, "first_last_images": 2, "images": 50, "videos": 10, "audios": 10},
}

SEEDANCE_26_RE = re.compile(r"(?<![a-z0-9])seedance[-_\s.]?2[.\-]6(?![0-9])", re.IGNORECASE)
SAFE_TASK_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
MAX_SEED = 4294967295
MAX_CALLBACK_URL_LEN = 2048


class BeatApiError(RuntimeError):
    """Raised when BeatAPI returns a transport, redirect, HTTP, or response-schema error."""


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject all HTTP 3xx redirects so credentials and origin boundaries cannot leak."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        raise BeatApiError(f"HTTP redirect ({code}) rejected to protect origin and credentials.")


_OPENER = urllib.request.build_opener(_NoRedirectHandler)


MODEL_SPECS: dict[str, Any] = {
    "as_of": "2026-12-19",
    "status": "live",
    "announcement": (
        "Seedance 2.6 Flagship GA (seedance-2.6) and Seedance 2.6 Flash Early Sale (seedance-2.6-flash) "
        "are LIVE on BeatAPI at 20% off official list price across every tier with 100% refund on failed tasks."
    ),
    "endpoints": {
        "create_task": "POST https://api.beatapi.io/v1/videos/tasks",
        "poll_task": "GET https://api.beatapi.io/v1/tasks/{task_id}",
        "upload_file": "POST https://api.beatapi.io/v1/files",
    },
    "request_fields": list(SEEDANCE_26_FIELDS),
    "pricing_policy": {
        "discount": "20% off official list price (80% of list) across every resolution tier",
        "failed_task_refund": "100% refunded on failed tasks (including moderation refusal)",
        "native_audio_cost": "Included at no extra cost",
    },
    "boundaries": {
        "45s_and_70_refs": "Single-take 45s duration and 70 multimodal references belong to live HappyWan (happywan), not Seedance 2.6.",
        "480p_drafts": "480p drafts and draft/draft_task_id/output_format/return_last_frame fields belong to Seedance 2.5 / 2.5 Flash; Seedance 2.6 and 2.6 Flash start at 720p.",
    },
    "docs": {
        "seedance_2_6_docs": "https://beatapi.io/docs/api-reference/video-api/seedance-2-6",
        "seedance_2_6_flash_docs": "https://beatapi.io/docs/api-reference/video-api/seedance-2-6-flash",
        "seedance_2_6_page": "https://beatapi.io/seedance-2.6-api",
        "pricing_page": "https://beatapi.io/pricing",
        "seedance_2_5_reference": "https://beatapi.io/docs/api-reference/video-api/seedance-2-5",
        "happywan_page": "https://beatapi.io/happywan-api",
    },
    "models": {
        "seedance-2.6": {
            "name": "Seedance 2.6 (Flagship GA)",
            "status": "live",
            "api_model_id": "seedance-2.6",
            "duration_seconds": {"min": 4, "max": 30, "default": 5},
            "fps": 24,
            "native_audio": True,
            "resolutions": ["720p", "1080p", "4K"],
            "supports_480p": False,
            "max_references": 50,
            "reference_limits": {"images": 30, "videos": 10, "audios": 10},
            "task_types": ["auto", "reference", "edit", "extend"],
            "features": ["text_to_video", "image_to_video", "reference_to_video", "video_edit", "video_extend"],
            "pricing_usd_8s": {
                "720p": 1.570248,
                "720p_v2v": 1.88496,
                "720p_v2v_ref_video_delta_per_sec": 0.117504,
                "1080p": 3.876984,
                "1080p_v2v": 4.61538,
                "1080p_v2v_ref_video_delta_per_sec": 0.287712,
                "4K": 6.2532,
                "4K_v2v": 7.73388,
                "4K_v2v_ref_video_delta_per_sec": 0.482112,
                "discount": "20% off official list price",
                "failed_task_refund": "100%",
            },
            "docs_url": "https://beatapi.io/docs/api-reference/video-api/seedance-2-6",
        },
        "seedance-2.6-flash": {
            "name": "Seedance 2.6 Flash (Early Sale)",
            "status": "live",
            "api_model_id": "seedance-2.6-flash",
            "duration_seconds": {"min": 4, "max": 30, "default": 5},
            "fps": 24,
            "native_audio": True,
            "resolutions": ["720p", "1080p"],
            "supports_480p": False,
            "supports_4k": False,
            "max_references": 20,
            "reference_limits": {"images": 10, "videos": 5, "audios": 5},
            "task_types": ["auto", "reference", "edit", "extend"],
            "features": ["text_to_video", "image_to_video", "reference_to_video", "video_edit", "video_extend"],
            "pricing_usd_8s": {
                "720p": 1.028304,
                "720p_v2v": 1.2474,
                "720p_v2v_ref_video_delta_per_sec": 0.07776,
                "1080p": 2.563812,
                "1080p_v2v": 3.1185,
                "1080p_v2v_ref_video_delta_per_sec": 0.1944,
                "discount": "20% off official list price",
                "failed_task_refund": "100%",
            },
            "docs_url": "https://beatapi.io/docs/api-reference/video-api/seedance-2-6-flash",
        },
        "seedance-2.5": {
            "name": "Seedance 2.5",
            "status": "live",
            "api_model_id": "seedance-2.5",
            "max_duration_seconds": 30,
            "resolutions": ["480p", "720p", "1080p", "4K"],
            "reference_limits": {"images": 30, "videos": 10, "audios": 10},
        },
        "seedance-2.5-flash": {
            "name": "Seedance 2.5 Flash",
            "status": "live",
            "api_model_id": "seedance-2.5-flash",
            "max_duration_seconds": 30,
            "resolutions": ["480p", "720p", "1080p", "4K"],
            "reference_limits": {"images": 30, "videos": 10, "audios": 10},
        },
        "happywan": {
            "name": "HappyWan",
            "status": "live",
            "api_model_id": "happywan",
            "max_duration_seconds": 45,
            "max_resolution": "1080p",
            "max_references": 70,
            "reference_limits": {"images": 50, "videos": 10, "audios": 10},
        },
    },
}


def get_base_url(base_url: str | None = None) -> str:
    """Validate and return the pinned BeatAPI origin (https://api.beatapi.io only)."""
    raw = base_url if base_url is not None else os.environ.get("BEATAPI_BASE_URL")
    if raw is None or not str(raw).strip():
        return DEFAULT_BASE_URL
    candidate = str(raw).strip().rstrip("/")
    parsed = urllib.parse.urlsplit(candidate)
    if (
        parsed.scheme != "https"
        or (parsed.hostname or "").lower() != "api.beatapi.io"
        or parsed.port is not None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path not in ("", "/")
        or parsed.query != ""
        or parsed.fragment != ""
    ):
        raise ValueError(
            "Custom base_url overrides are not permitted; only https://api.beatapi.io is allowed."
        )
    return DEFAULT_BASE_URL


def get_model(model: str | None = None) -> str:
    resolved = model if model is not None else (os.environ.get("BEATAPI_MODEL") or DEFAULT_MODEL)
    if not isinstance(resolved, str):
        raise ValueError("model must be a string.")
    resolved = resolved.strip()
    if resolved not in LIVE_MODELS:
        raise ValueError(
            f"Unsupported live model {resolved!r}. Permitted live models: {', '.join(LIVE_MODELS)}."
        )
    return resolved


def get_specs() -> dict[str, Any]:
    """Return LIVE Seedance 2.6 & 2.6 Flash specs, 10-tier pricing, and live video baselines."""
    return json.loads(json.dumps(MODEL_SPECS))


def _headers(api_key: str | None = None, idempotency: bool = False) -> dict[str, str]:
    headers: dict[str, str] = {
        "Accept": "application/json",
        "User-Agent": "beatapi-seedance-2-6/0.1.3",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if idempotency:
        headers["Content-Type"] = "application/json"
        headers["Idempotency-Key"] = str(uuid.uuid4())
    return headers


def _request_json(req: urllib.request.Request, timeout: float) -> dict[str, Any]:
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
        raise ValueError("timeout must be a positive number.")
    try:
        with _OPENER.open(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            if isinstance(status, int) and 300 <= status < 400:
                raise BeatApiError(f"HTTP redirect ({status}) rejected.")
            raw = resp.read()
    except BeatApiError:
        raise
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as err:
        raise BeatApiError(f"Network error contacting BeatAPI: {err.reason}") from err
    except OSError as err:
        raise BeatApiError(f"Transport error contacting BeatAPI: {err}") from err

    try:
        decoded = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        raise BeatApiError("BeatAPI returned a non-JSON response.") from err
    if not isinstance(decoded, dict):
        raise BeatApiError("BeatAPI returned an unexpected non-object JSON payload.")
    return decoded


def _extract_models_endpoint_ids(payload: dict[str, Any]) -> list[str]:
    data = payload.get("data")
    if not isinstance(data, list):
        raise BeatApiError("Unexpected /v1/models response shape: expected list in 'data'.")
    valid_ids: list[str] = []
    malformed_count = 0
    for item in data:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"].strip():
            valid_ids.append(item["id"].strip())
        else:
            malformed_count += 1
    if data and (not valid_ids or (malformed_count > 0 and not any(SEEDANCE_26_RE.search(m) for m in valid_ids))):
        raise BeatApiError("Malformed /v1/models catalog entries; cannot reliably assert model availability.")
    return sorted(valid_ids)


def _has_verified_spec_price(group: dict[str, Any]) -> bool:
    """Check strictly for BeatAPI /v1/pricing schema: specs[].beatapiUsd as a finite positive number."""
    specs = group.get("specs")
    if not isinstance(specs, list):
        return False
    for spec in specs:
        if not isinstance(spec, dict):
            continue
        usd = spec.get("beatapiUsd")
        if isinstance(usd, (int, float)) and not isinstance(usd, bool):
            try:
                if math.isfinite(usd) and usd > 0:
                    return True
            except OverflowError:
                continue
    return False


def _extract_pricing_catalog(payload: dict[str, Any]) -> tuple[list[str], list[str], bool]:
    """Extract display names and contract-verified priced Seedance 2.6 matches from /v1/pricing."""
    data = payload.get("data")
    if not isinstance(data, dict) or not isinstance(data.get("groups"), list):
        raise BeatApiError("Unexpected /v1/pricing response shape: expected 'data.groups' list.")

    groups = data["groups"]
    display_names: set[str] = set()
    s26_display_matches: set[str] = set()
    s26_has_verified_price = False
    malformed_count = 0

    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("model"), str) or not group["model"].strip():
            malformed_count += 1
            continue
        label = group["model"].strip()
        display_names.add(label)
        if SEEDANCE_26_RE.search(label):
            s26_display_matches.add(label)
            if _has_verified_spec_price(group):
                s26_has_verified_price = True

    if groups and (not display_names or (malformed_count > 0 and not s26_display_matches)):
        raise BeatApiError("Malformed /v1/pricing catalog entries; cannot reliably assert model availability.")

    return sorted(display_names), sorted(s26_display_matches), s26_has_verified_price


def probe_models(
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: float = 30,
) -> dict[str, Any]:
    """Zero-cost live availability check via GET https://api.beatapi.io/v1/models (with public /v1/pricing fallback)."""
    root = get_base_url(base_url)
    endpoint = f"{root}/v1/models"
    # Never auto-read ambient BEATAPI_API_KEY during probe unless caller explicitly passes api_key.
    key = api_key.strip() if isinstance(api_key, str) else ""
    probe_source = "v1/models"
    models_requires_key = False

    req = urllib.request.Request(endpoint, headers=_headers(key or None), method="GET")
    try:
        payload = _request_json(req, timeout=timeout)
    except urllib.error.HTTPError as err:
        if err.code in (401, 403) and not key:
            models_requires_key = True
            probe_source = "v1/pricing_public_fallback"
            endpoint = f"{root}/v1/pricing"
            fallback_req = urllib.request.Request(endpoint, headers=_headers(None), method="GET")
            try:
                payload = _request_json(fallback_req, timeout=timeout)
            except urllib.error.HTTPError as ferr:
                raise BeatApiError(f"Public catalog fallback failed with HTTP {ferr.code}.") from ferr
        else:
            raise BeatApiError(f"Model probe failed with HTTP {err.code}.") from err

    if probe_source == "v1/models":
        ids = _extract_models_endpoint_ids(payload)
        seedance_ids = [m for m in ids if "seedance" in m.lower()]
        happywan_ids = [m for m in ids if "happywan" in m.lower()]
        s26_ids = [m for m in seedance_ids if SEEDANCE_26_RE.search(m)]
        s26_flash_ids = [m for m in s26_ids if "flash" in m.lower()]
        recommended = "seedance-2.6" if "seedance-2.6" in s26_ids else (s26_ids[0] if s26_ids else "seedance-2.5")
        pricing_status = "verify_via_v1_pricing"
        note = (
            "Seedance 2.6 machine model IDs verified on GET /v1/models (verify live tiers via GET /v1/pricing)."
            if s26_ids
            else (
                "No Seedance 2.6 model IDs returned by this /v1/models response; falling back to seedance-2.5."
            )
        )
        return {
            "endpoint": endpoint,
            "probe_source": probe_source,
            "models_endpoint_requires_key": models_requires_key,
            "seedance_2_6_detected": len(s26_ids) > 0,
            "seedance_2_6_models": s26_ids,
            "seedance_2_6_flash_models": s26_flash_ids,
            "catalog_display_matches": [],
            "recommended_live_model": recommended,
            "live_seedance_models": seedance_ids,
            "live_happywan_models": happywan_ids,
            "pricing_status": pricing_status,
            "status_note": note,
        }

    # Public /v1/pricing fallback: display labels must NEVER be inferred as callable model IDs.
    display_names, s26_display, s26_has_price = _extract_pricing_catalog(payload)
    seedance_labels = [n for n in display_names if "seedance" in n.lower()]
    happywan_labels = [n for n in display_names if "happywan" in n.lower()]
    pricing_status = "live" if (s26_display and s26_has_price) else "unverified"
    note = (
        "Public /v1/pricing confirms live Seedance 2.6 pricing entries; pass api_key to confirm machine IDs on GET /v1/models."
        if (s26_display and s26_has_price)
        else (
            "Public /v1/pricing lists a Seedance 2.6 display entry without verified numeric tier prices."
            if s26_display
            else "No Seedance 2.6 entries found in this /v1/pricing response."
        )
    )
    return {
        "endpoint": endpoint,
        "probe_source": probe_source,
        "models_endpoint_requires_key": models_requires_key,
        "seedance_2_6_detected": len(s26_display) > 0,
        "seedance_2_6_models": [],
        "seedance_2_6_flash_models": [],
        "catalog_display_matches": s26_display,
        "recommended_live_model": DEFAULT_MODEL if (s26_display and s26_has_price) else "seedance-2.5",
        "live_seedance_models": seedance_labels,
        "live_happywan_models": happywan_labels,
        "pricing_status": pricing_status,
        "status_note": note,
    }


def _is_public_hostname(hostname: str) -> bool:
    host = hostname.strip().lower().rstrip(".")
    if not host or host == "localhost" or host.endswith(".local") or host.endswith(".internal"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_global
    except ValueError:
        return "." in host


def _validate_https_urls(name: str, urls: Any, max_count: int, *, min_count: int = 1) -> list[str]:
    if not isinstance(urls, list):
        raise ValueError(f"{name} must be a list of HTTPS URLs.")
    if len(urls) < min_count:
        raise ValueError(f"{name} must contain at least {min_count} HTTPS URL(s).")
    if len(urls) > max_count:
        raise ValueError(f"{name} supports at most {max_count} URLs.")
    cleaned: list[str] = []
    for item in urls:
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{name} entries must be non-empty HTTPS URL strings.")
        u = item.strip()
        parsed = urllib.parse.urlsplit(u)
        if parsed.scheme != "https" or not parsed.hostname or not _is_public_hostname(parsed.hostname):
            raise ValueError(f"{name} entries must use valid public https:// URLs.")
        cleaned.append(u)
    return cleaned


def validate_video_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate a billable /v1/videos/tasks payload against live BeatAPI model contracts."""
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dict.")
    model = get_model(payload.get("model"))
    is_s26 = model in LIVE_SEEDANCE_26_MODELS
    limits = MODEL_LIMITS[model]

    if is_s26:
        disallowed_25 = sorted(k for k in payload if k in SEEDANCE_25_ONLY_FIELDS and payload[k] is not None)
        if disallowed_25:
            raise ValueError(
                f"{model} does not support Seedance 2.5-only field(s): {', '.join(disallowed_25)}. "
                "Use seedance-2.5 or seedance-2.5-flash for those parameters."
            )
        unknown = sorted(k for k in payload if k not in SEEDANCE_26_FIELDS)
        if unknown:
            raise ValueError(
                f"Unsupported parameter(s) for {model}: {', '.join(unknown)}. "
                f"Permitted fields: {', '.join(SEEDANCE_26_FIELDS)}."
            )

    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt.strip()) > 5000:
        raise ValueError("prompt must be a non-empty string between 1 and 5000 characters.")

    task_type: str | None = None
    if "task_type" in payload and payload["task_type"] is not None:
        tt = payload["task_type"]
        if not isinstance(tt, str) or tt not in ALLOWED_TASK_TYPES:
            raise ValueError(f"task_type must be one of: {', '.join(ALLOWED_TASK_TYPES)}.")
        task_type = tt

    resolution = payload.get("resolution", "720p")
    if not isinstance(resolution, str) or resolution not in ALLOWED_RESOLUTIONS[model]:
        raise ValueError(
            f"{model} supports resolutions: {', '.join(ALLOWED_RESOLUTIONS[model])}."
        )

    generate_audio = payload.get("generate_audio", True)
    if not isinstance(generate_audio, bool):
        raise ValueError("generate_audio must be a boolean.")

    out: dict[str, Any] = {
        "model": model,
        "prompt": prompt.strip(),
        "resolution": resolution,
        "generate_audio": generate_audio,
    }

    if task_type == "edit":
        if "duration" in payload and payload["duration"] is not None:
            raise ValueError("duration must be omitted when task_type is 'edit'.")
    else:
        duration = payload.get("duration", 5)
        if duration is None:
            duration = 5
        if not isinstance(duration, int) or isinstance(duration, bool):
            raise ValueError("duration must be a whole integer.")
        if duration < 4 or duration > limits["max_duration"]:
            raise ValueError(f"{model} supports integer duration between 4 and {limits['max_duration']} seconds.")
        out["duration"] = duration

    if task_type is not None:
        out["task_type"] = task_type

    if "aspect_ratio" in payload and payload["aspect_ratio"] is not None:
        ar = payload["aspect_ratio"]
        if not isinstance(ar, str) or not ar.strip():
            raise ValueError("aspect_ratio must be a non-empty string.")
        ar = ar.strip()
        if is_s26 and ar not in ALLOWED_ASPECT_RATIOS:
            raise ValueError(
                f"{model} supports aspect_ratio values: {', '.join(ALLOWED_ASPECT_RATIOS)}."
            )
        if task_type in ("edit", "extend") and ar != "adaptive":
            raise ValueError(
                f"aspect_ratio must be omitted or 'adaptive' when task_type is '{task_type}'."
            )
        out["aspect_ratio"] = ar

    has_images = "images" in payload and payload["images"] is not None
    has_refs = any(
        k in payload and payload[k] is not None
        for k in ("reference_images", "reference_videos", "reference_audios")
    )
    if has_images and has_refs:
        raise ValueError("images cannot be combined with reference_images, reference_videos, or reference_audios.")

    if has_images:
        max_img = limits["first_last_images"] if is_s26 else limits["images"]
        out["images"] = _validate_https_urls("images", payload["images"], max_img, min_count=1)
    if "reference_images" in payload and payload["reference_images"] is not None:
        out["reference_images"] = _validate_https_urls(
            "reference_images", payload["reference_images"], limits["images"], min_count=1
        )
    if "reference_videos" in payload and payload["reference_videos"] is not None:
        out["reference_videos"] = _validate_https_urls(
            "reference_videos", payload["reference_videos"], limits["videos"], min_count=1
        )
    if "reference_audios" in payload and payload["reference_audios"] is not None:
        out["reference_audios"] = _validate_https_urls(
            "reference_audios", payload["reference_audios"], limits["audios"], min_count=1
        )

    if "seed" in payload and payload["seed"] is not None:
        seed = payload["seed"]
        if not isinstance(seed, int) or isinstance(seed, bool) or seed < -1 or seed > MAX_SEED:
            raise ValueError(f"seed must be an integer between -1 and {MAX_SEED}.")
        out["seed"] = seed

    if "callback_url" in payload and payload["callback_url"] is not None:
        cb = payload["callback_url"]
        if not isinstance(cb, str) or not cb.strip():
            raise ValueError("callback_url must be a valid public https:// URL.")
        cb_clean = cb.strip()
        if len(cb_clean) > MAX_CALLBACK_URL_LEN:
            raise ValueError(f"callback_url must be at most {MAX_CALLBACK_URL_LEN} characters.")
        parsed = urllib.parse.urlsplit(cb_clean)
        if parsed.scheme != "https" or not parsed.hostname or not _is_public_hostname(parsed.hostname):
            raise ValueError("callback_url must use a valid public https:// URL.")
        out["callback_url"] = cb_clean

    return out


def build_video_payload(
    prompt: str,
    *,
    model: str | None = None,
    duration: int | None = None,
    resolution: str = "720p",
    aspect_ratio: str | None = None,
    generate_audio: bool = True,
    images: list[str] | None = None,
    reference_images: list[str] | None = None,
    reference_videos: list[str] | None = None,
    reference_audios: list[str] | None = None,
    seed: int | None = None,
    task_type: str | None = None,
    callback_url: str | None = None,
) -> dict[str, Any]:
    """Validate and construct a BeatAPI /v1/videos/tasks payload for live models."""
    raw: dict[str, Any] = {
        "model": get_model(model),
        "prompt": prompt,
        "resolution": resolution,
        "generate_audio": generate_audio,
    }
    if task_type is not None:
        raw["task_type"] = task_type
    if duration is not None:
        raw["duration"] = duration
    elif task_type != "edit":
        raw["duration"] = 5
    if aspect_ratio is not None:
        raw["aspect_ratio"] = aspect_ratio
    elif task_type not in ("edit", "extend"):
        raw["aspect_ratio"] = "adaptive"
    if images is not None:
        raw["images"] = list(images)
    if reference_images is not None:
        raw["reference_images"] = list(reference_images)
    if reference_videos is not None:
        raw["reference_videos"] = list(reference_videos)
    if reference_audios is not None:
        raw["reference_audios"] = list(reference_audios)
    if seed is not None:
        raw["seed"] = seed
    if callback_url is not None:
        raw["callback_url"] = callback_url
    return validate_video_payload(raw)


def create_task(
    payload: dict[str, Any],
    *,
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: float = 45,
) -> dict[str, Any]:
    """Submit a billable video task to POST https://api.beatapi.io/v1/videos/tasks."""
    validated = validate_video_payload(payload)
    root = get_base_url(base_url)
    key = (api_key if api_key is not None else os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys before creating a video task.")
    req = urllib.request.Request(
        f"{root}{VIDEOS_ENDPOINT}",
        data=json.dumps(validated).encode("utf-8"),
        headers=_headers(key, idempotency=True),
        method="POST",
    )
    try:
        body = _request_json(req, timeout=timeout)
    except urllib.error.HTTPError as err:
        raise BeatApiError(f"Task creation failed with HTTP {err.code}.") from err
    data = body.get("data")
    if not isinstance(data, dict):
        raise BeatApiError("Unexpected task creation response shape: expected object in 'data'.")
    return data


def wait_for_task(
    task_id: str,
    *,
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: float = 600,
) -> dict[str, Any]:
    """Poll GET https://api.beatapi.io/v1/tasks/{task_id} using a monotonic deadline."""
    if not isinstance(task_id, str) or not SAFE_TASK_ID_RE.match(task_id.strip()):
        raise ValueError("task_id must be a non-empty alphanumeric identifier.")
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
        raise ValueError("timeout must be a positive number of seconds.")

    root = get_base_url(base_url)
    key = (api_key if api_key is not None else os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys before polling a task.")

    clean_id = task_id.strip()
    deadline = time.monotonic() + float(timeout)
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Task {clean_id} timed out after {timeout}s.")
        req = urllib.request.Request(
            f"{root}{TASKS_ENDPOINT}/{urllib.parse.quote(clean_id, safe='')}",
            headers=_headers(key),
            method="GET",
        )
        try:
            body = _request_json(req, timeout=min(30.0, remaining))
        except urllib.error.HTTPError as err:
            raise BeatApiError(f"Task polling failed with HTTP {err.code}.") from err
        task = body.get("data")
        if not isinstance(task, dict):
            raise BeatApiError("Unexpected task polling response shape: expected object in 'data'.")
        if task.get("status") in ("succeeded", "failed", "canceled"):
            return task
        remaining_after = deadline - time.monotonic()
        if remaining_after <= 0:
            raise TimeoutError(f"Task {clean_id} still {task.get('status')} after {timeout}s.")
        raw_poll = task.get("poll_after_seconds")
        poll_sec = raw_poll if isinstance(raw_poll, (int, float)) and not isinstance(raw_poll, bool) else 6
        sleep_for = min(remaining_after, max(4.0, min(15.0, float(poll_sec))))
        time.sleep(sleep_for)
