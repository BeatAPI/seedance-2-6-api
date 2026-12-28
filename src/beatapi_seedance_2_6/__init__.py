# [INPUT]: 同包客户端实现
# [OUTPUT]: SDK 公共接口和发行版本
# [POS]: Python 包入口
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""Zero-dependency BeatAPI client and CLI for LIVE Seedance 2.6 & Seedance 2.6 Flash plus video baselines."""
from .client import (
    ALLOWED_ASPECT_RATIOS,
    ALLOWED_RESOLUTIONS,
    ALLOWED_TASK_TYPES,
    BeatApiError,
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    FILES_ENDPOINT,
    LIVE_BASELINE_MODELS,
    LIVE_MODELS,
    LIVE_SEEDANCE_26_MODELS,
    MODEL_SPECS,
    SEEDANCE_26_FIELDS,
    TASKS_ENDPOINT,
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
    "ALLOWED_ASPECT_RATIOS",
    "ALLOWED_RESOLUTIONS",
    "ALLOWED_TASK_TYPES",
    "BeatApiError",
    "DEFAULT_BASE_URL",
    "DEFAULT_MODEL",
    "FILES_ENDPOINT",
    "LIVE_BASELINE_MODELS",
    "LIVE_MODELS",
    "LIVE_SEEDANCE_26_MODELS",
    "MODEL_SPECS",
    "SEEDANCE_26_FIELDS",
    "TASKS_ENDPOINT",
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
__version__ = "0.1.3"
