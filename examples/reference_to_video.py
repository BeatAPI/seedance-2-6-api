"""Multi-modal reference-to-video example for Seedance 2.6 via BeatAPI (seedance-2.5)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from client import DEFAULT_MODEL, create_task, wait_for_task

if __name__ == "__main__":
    ref_image = os.environ.get("REF_IMAGE_URL", "").strip()
    if not ref_image:
        raise SystemExit("Set REF_IMAGE_URL to a public HTTPS PNG/JPEG URL (or upload a local file via POST https://api.beatapi.io/v1/files).")
    subject = "Image 1" if DEFAULT_MODEL == "happywan" else "@image1"
    payload = {
        "model": DEFAULT_MODEL,
        "prompt": f"Keep subject appearance from {subject} consistent as they walk through a sunlit market.",
        "reference_images": [ref_image],
        "duration": 5,
        "resolution": "720p",
        "aspect_ratio": "16:9",
    }
    task = create_task(payload)
    print("Submitted:", task["id"])
    print(json.dumps(wait_for_task(task["id"]), indent=2))
