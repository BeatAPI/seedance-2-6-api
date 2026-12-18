"""CLI entry point for beatapi-seedance-2-6."""
from __future__ import annotations

import argparse
import json
import re
import sys

from .client import (
    BeatApiError,
    DEFAULT_MODEL,
    build_video_payload,
    create_task,
    get_specs,
    probe_models,
    wait_for_task,
)

_SECRET_RE = re.compile(r"(Bearer\s+\S+|sk-[A-Za-z0-9._-]+)", re.IGNORECASE)


def _redact(text: str) -> str:
    return _SECRET_RE.sub("[REDACTED]", text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="beatapi-seedance-2-6",
        description=(
            "Seedance 2.6 & Seedance 2.6 Flash Day-1 probe and live video baseline CLI "
            "(seedance-2.5, seedance-2.5-flash, happywan) via BeatAPI."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser(
        "probe",
        help="Zero-cost GET https://api.beatapi.io/v1/models check for Seedance 2.6 / 2.6 Flash availability.",
    )
    sub.add_parser("specs", help="Print offline BytePlus ModelArk Seedance 2.6 specs vs live BeatAPI baselines.")

    create_p = sub.add_parser("create", help="Submit a billable video task on a live baseline model.")
    create_p.add_argument("prompt", help="Video generation prompt (1-5000 chars).")
    create_p.add_argument(
        "--model",
        default=None,
        help=f"Live baseline model ID (seedance-2.5, seedance-2.5-flash, happywan; default: {DEFAULT_MODEL}).",
    )
    create_p.add_argument("--duration", type=int, default=5, help="Duration in whole seconds (4-30 for 2.5, 4-45 for happywan).")
    create_p.add_argument("--resolution", default="720p", help="Resolution (480p, 720p, 1080p, 4K for 2.5; up to 1080p for happywan).")
    create_p.add_argument("--aspect-ratio", default="16:9", help="Aspect ratio (e.g. 16:9, 9:16, 1:1, adaptive).")
    create_p.add_argument("--no-audio", action="store_true", help="Disable synchronized native audio.")
    create_p.add_argument("--wait", action="store_true", help="Poll until task finishes.")
    create_p.add_argument("--timeout", type=int, default=600, help="Polling timeout in seconds when --wait is set.")

    poll_p = sub.add_parser("poll", help="Poll an existing BeatAPI video task by task_id.")
    poll_p.add_argument("task_id", help="Task ID returned by POST /v1/videos/tasks.")
    poll_p.add_argument("--timeout", type=int, default=600, help="Polling timeout in seconds.")

    args = parser.parse_args(argv)

    try:
        if args.command == "probe":
            print(json.dumps(probe_models(), indent=2))
            return 0
        if args.command == "specs":
            print(json.dumps(get_specs(), indent=2))
            return 0
        if args.command == "create":
            payload = build_video_payload(
                prompt=args.prompt,
                model=args.model,
                duration=args.duration,
                resolution=args.resolution,
                aspect_ratio=args.aspect_ratio,
                generate_audio=not args.no_audio,
            )
            created = create_task(payload)
            if args.wait:
                task_id = created.get("id")
                if not isinstance(task_id, str) or not task_id.strip():
                    raise BeatApiError("Task creation response did not include a valid task 'id'.")
                result = wait_for_task(task_id, timeout=args.timeout)
                print(json.dumps(result, indent=2))
            else:
                print(json.dumps(created, indent=2))
            return 0
        if args.command == "poll":
            print(json.dumps(wait_for_task(args.task_id, timeout=args.timeout), indent=2))
            return 0
    except (BeatApiError, ValueError, RuntimeError, TimeoutError, OSError) as err:
        print(f"error: {_redact(str(err))}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
