"""Text-to-video example for LIVE Seedance 2.6 & 2.6 Flash via BeatAPI."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from client import DEFAULT_MODEL, create_task, wait_for_task

if __name__ == "__main__":
    task = create_task({
        "model": DEFAULT_MODEL,
        "prompt": "Slow cinematic tracking shot across sunlit cedar cliffs and crashing surf, natural coastal audio.",
        "duration": 8,
        "resolution": "720p",
        "aspect_ratio": "16:9",
        "generate_audio": True,
        "task_type": "auto",
    })
    print("Submitted:", task["id"])
    print(json.dumps(wait_for_task(task["id"]), indent=2))
