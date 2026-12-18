"""CLI entry point for beatapi-seedance-2-6."""
from __future__ import annotations

import argparse
import json
import re
import sys

from .client import (
    ALLOWED_TASK_TYPES,
    BeatApiError,
    DEFAULT_MODEL,
    LIVE_MODELS,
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
            "LIVE Seedance 2.6 & Seedance 2.6 Flash SDK CLI via BeatAPI "
            f"({', '.join(LIVE_MODELS)})."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser(
        "probe",
        help="Zero-cost GET https://api.beatapi.io/v1/models check for live Seedance 2.6 / 2.6 Flash catalog status.",
    )
    sub.add_parser("specs", help="Print LIVE Seedance 2.6 & 2.6 Flash specs, 10-tier pricing, and baseline models.")

    create_p = sub.add_parser("create", help="Submit a billable video task to POST /v1/videos/tasks.")
    create_p.add_argument("prompt", help="Video generation prompt (1-5000 chars).")
    create_p.add_argument(
        "--model",
        default=None,
        help=f"Live BeatAPI model ID ({', '.join(LIVE_MODELS)}; default: {DEFAULT_MODEL}).",
    )
    create_p.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Duration in whole seconds (4-30 for Seedance, 4-45 for happywan; omit for task_type=edit).",
    )
    create_p.add_argument(
        "--resolution",
        default="720p",
        help="Resolution (720p/1080p/4K for seedance-2.6; 720p/1080p for seedance-2.6-flash; 480p+ for 2.5/happywan).",
    )
    create_p.add_argument(
        "--aspect-ratio",
        default=None,
        help="Aspect ratio (adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16; omit or adaptive for edit/extend).",
    )
    create_p.add_argument(
        "--task-type",
        choices=ALLOWED_TASK_TYPES,
        default=None,
        help="Task type: auto, reference, edit, or extend.",
    )
    create_p.add_argument(
        "--image",
        action="append",
        default=None,
        help="Public HTTPS first/last frame URL (1-2 URLs; cannot combine with --reference-*).",
    )
    create_p.add_argument("--reference-image", action="append", default=None, help="Public HTTPS reference image URL.")
    create_p.add_argument("--reference-video", action="append", default=None, help="Public HTTPS reference video URL.")
    create_p.add_argument("--reference-audio", action="append", default=None, help="Public HTTPS reference audio URL.")
    create_p.add_argument("--seed", type=int, default=None, help="Deterministic seed (-1 to 4294967295).")
    create_p.add_argument("--callback-url", default=None, help="Public HTTPS webhook callback URL (<=2048 chars).")
    create_p.add_argument("--no-audio", action="store_true", help="Disable synchronized native audio.")
    create_p.add_argument("--wait", action="store_true", help="Poll GET /v1/tasks/{task_id} until task finishes.")
    create_p.add_argument("--timeout", type=int, default=600, help="Polling timeout in seconds when --wait is set.")

    poll_p = sub.add_parser("poll", help="Poll an existing BeatAPI video task via GET /v1/tasks/{task_id}.")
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
                images=args.image,
                reference_images=args.reference_image,
                reference_videos=args.reference_video,
                reference_audios=args.reference_audio,
                seed=args.seed,
                task_type=args.task_type,
                callback_url=args.callback_url,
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
