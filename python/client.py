"""Zero-dependency Python starter client for LIVE Seedance 2.6 & 2.6 Flash via BeatAPI."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
import uuid
from typing import Any, Dict

BASE_URL = os.environ.get("BEATAPI_BASE_URL", "https://api.beatapi.io").rstrip("/")
DEFAULT_MODEL = os.environ.get("BEATAPI_MODEL", "seedance-2.6")
ENDPOINT = "/v1/videos/tasks"


def _headers(api_key: str, idempotency: bool = False) -> Dict[str, str]:
    h = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "beatapi-seedance-2-6/0.1.2",
    }
    if idempotency:
        h["Idempotency-Key"] = str(uuid.uuid4())
    return h


def create_task(payload: Dict[str, Any], api_key: str | None = None) -> Dict[str, Any]:
    key = (api_key or os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys")
    req = urllib.request.Request(
        f"{BASE_URL}{ENDPOINT}",
        data=json.dumps(payload).encode("utf-8"),
        headers=_headers(key, idempotency=True),
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8"))["data"]


def wait_for_task(task_id: str, api_key: str | None = None, timeout: int = 600) -> Dict[str, Any]:
    key = (api_key or os.environ.get("BEATAPI_API_KEY", "")).strip()
    deadline = time.time() + timeout
    while True:
        req = urllib.request.Request(f"{BASE_URL}/v1/tasks/{task_id}", headers=_headers(key), method="GET")
        with urllib.request.urlopen(req, timeout=30) as resp:
            task = json.loads(resp.read().decode("utf-8"))["data"]
        if task.get("status") in ("succeeded", "failed", "canceled"):
            return task
        if time.time() >= deadline:
            raise TimeoutError(f"Task {task_id} still {task.get('status')} after {timeout}s")
        time.sleep(max(4, min(15, int(task.get("poll_after_seconds") or 6))))


if __name__ == "__main__":
    sample: Dict[str, Any] = {
        "model": DEFAULT_MODEL,
        "prompt": "Golden-hour drone shot sweeping over emerald coastal cliffs, crisp natural ocean sound.",
        "duration": 5,
        "resolution": "720p",
        "aspect_ratio": "16:9",
        "generate_audio": True,
        "task_type": "auto",
    }
    created = create_task(sample)
    print("Submitted task:", created["id"])
    result = wait_for_task(created["id"])
    print(json.dumps(result, indent=2))
