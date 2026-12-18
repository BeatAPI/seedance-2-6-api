"""Zero-dependency BeatAPI client and CLI for Seedance 2.6 / 2.6 Flash Day-1 probing and live video baselines."""
from .client import (
    BeatApiError,
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    LIVE_BASELINE_MODELS,
    MODEL_SPECS,
    VIDEOS_ENDPOINT,
    build_video_payload,
    create_task,
    get_base_url,
    get_model,
    get_specs,
    probe_models,
    validate_video_payload,
    wait_for_task,
)

__all__ = [
    "BeatApiError",
    "DEFAULT_BASE_URL",
    "DEFAULT_MODEL",
    "LIVE_BASELINE_MODELS",
    "MODEL_SPECS",
    "VIDEOS_ENDPOINT",
    "build_video_payload",
    "create_task",
    "get_base_url",
    "get_model",
    "get_specs",
    "probe_models",
    "validate_video_payload",
    "wait_for_task",
]
__version__ = "0.1.1"
