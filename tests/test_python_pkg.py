# [INPUT]: 本地 SDK 与模拟响应
# [OUTPUT]: 版本与客户端行为断言
# [POS]: 离线回归测试
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
import io
import json
import sys
import unittest
import urllib.error
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from beatapi_seedance_2_6 import (
    BeatApiError,
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    __version__,
    build_video_payload,
    create_task,
    get_base_url,
    get_specs,
    probe_models,
    validate_video_payload,
    wait_for_task,
)
from beatapi_seedance_2_6.cli import main as cli_main
from beatapi_seedance_2_6.client import _NoRedirectHandler


def _fake_resp(payload_bytes: bytes, status: int = 200):
    obj = mock.MagicMock()
    obj.status = status
    obj.__enter__.return_value = obj
    obj.read.return_value = payload_bytes
    return obj


class TestBeatApiSeedance26Package(unittest.TestCase):
    def test_version_and_live_specs_and_10_tier_pricing(self):
        self.assertEqual(__version__, "0.1.3")
        self.assertEqual(DEFAULT_MODEL, "seedance-2.6")
        specs = get_specs()
        self.assertEqual(specs["status"], "live")
        self.assertEqual(specs["endpoints"]["create_task"], "POST https://api.beatapi.io/v1/videos/tasks")
        self.assertEqual(specs["endpoints"]["poll_task"], "GET https://api.beatapi.io/v1/tasks/{task_id}")
        self.assertEqual(specs["endpoints"]["upload_file"], "POST https://api.beatapi.io/v1/files")
        self.assertEqual(len(specs["request_fields"]), 13)

        s26 = specs["models"]["seedance-2.6"]
        s26f = specs["models"]["seedance-2.6-flash"]
        self.assertEqual(s26["status"], "live")
        self.assertEqual(s26["api_model_id"], "seedance-2.6")
        self.assertEqual(s26["duration_seconds"], {"min": 4, "max": 30, "default": 5})
        self.assertEqual(s26["resolutions"], ["720p", "1080p", "4K"])
        self.assertFalse(s26["supports_480p"])
        self.assertEqual(s26["max_references"], 50)
        self.assertEqual(s26["reference_limits"], {"images": 30, "videos": 10, "audios": 10})
        self.assertEqual(s26["task_types"], ["auto", "reference", "edit", "extend"])
        self.assertEqual(s26["pricing_usd_8s"]["720p"], 1.570248)
        self.assertEqual(s26["pricing_usd_8s"]["720p_v2v"], 1.88496)
        self.assertEqual(s26["pricing_usd_8s"]["1080p"], 3.876984)
        self.assertEqual(s26["pricing_usd_8s"]["1080p_v2v"], 4.61538)
        self.assertEqual(s26["pricing_usd_8s"]["4K"], 6.2532)
        self.assertEqual(s26["pricing_usd_8s"]["4K_v2v"], 7.73388)

        self.assertEqual(s26f["status"], "live")
        self.assertEqual(s26f["api_model_id"], "seedance-2.6-flash")
        self.assertEqual(s26f["duration_seconds"], {"min": 4, "max": 30, "default": 5})
        self.assertEqual(s26f["resolutions"], ["720p", "1080p"])
        self.assertFalse(s26f["supports_480p"])
        self.assertEqual(s26f["max_references"], 20)
        self.assertEqual(s26f["reference_limits"], {"images": 10, "videos": 5, "audios": 5})
        self.assertEqual(s26f["task_types"], ["auto", "reference", "edit", "extend"])
        self.assertEqual(s26f["pricing_usd_8s"]["720p"], 1.028304)
        self.assertEqual(s26f["pricing_usd_8s"]["720p_v2v"], 1.2474)
        self.assertEqual(s26f["pricing_usd_8s"]["1080p"], 2.563812)
        self.assertEqual(s26f["pricing_usd_8s"]["1080p_v2v"], 3.1185)

        self.assertEqual(specs["models"]["seedance-2.5"]["api_model_id"], "seedance-2.5")
        self.assertEqual(specs["models"]["seedance-2.5-flash"]["api_model_id"], "seedance-2.5-flash")
        self.assertEqual(specs["models"]["happywan"]["api_model_id"], "happywan")
        self.assertEqual(specs["models"]["happywan"]["max_duration_seconds"], 45)
        self.assertEqual(specs["models"]["happywan"]["max_references"], 70)

    def test_origin_lock_rejects_arbitrary_base_url_with_zero_requests(self):
        self.assertEqual(get_base_url("https://api.beatapi.io/"), DEFAULT_BASE_URL)
        bad_urls = [
            "http://first.invalid",
            "https://evil.example",
            "https://api.beatapi.io:8443",
            "https://api.beatapi.io/extra",
            "http://api.beatapi.io",
            "https://user:pass@api.beatapi.io",
        ]
        with mock.patch("beatapi_seedance_2_6.client._OPENER.open") as mocked_open:
            for bad in bad_urls:
                with self.assertRaises(ValueError):
                    probe_models(base_url=bad, api_key="sk-dummy-test")
                with self.assertRaises(ValueError):
                    create_task(
                        {"model": "seedance-2.6", "prompt": "test", "duration": 5},
                        base_url=bad,
                        api_key="sk-dummy-test",
                    )
                with self.assertRaises(ValueError):
                    wait_for_task("task_123", base_url=bad, api_key="sk-dummy-test")
                with mock.patch.dict("os.environ", {"BEATAPI_BASE_URL": bad}, clear=False):
                    with self.assertRaises(ValueError):
                        probe_models()
            mocked_open.assert_not_called()

    def test_redirect_handler_rejects_302_without_second_hop(self):
        handler = _NoRedirectHandler()
        req = urllib.request.Request(
            "https://api.beatapi.io/v1/models",
            headers={"Authorization": "Bearer sk-dummy"},
            method="GET",
        )
        with self.assertRaises(BeatApiError):
            handler.redirect_request(req, None, 302, "Found", {}, "https://second.invalid/")

    def test_probe_does_not_auto_read_ambient_api_key(self):
        sample = json.dumps({"data": [{"id": "seedance-2.6"}]}).encode("utf-8")
        with mock.patch.dict("os.environ", {"BEATAPI_API_KEY": "sk-ambient-secret"}, clear=False):
            with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(sample)) as mocked_open:
                probe_models()
        sent_req = mocked_open.call_args.args[0]
        self.assertIsNone(sent_req.get_header("Authorization"))

    def test_probe_models_strict_version_boundary_rejects_2_60(self):
        sample = json.dumps(
            {
                "data": [
                    {"id": "seedance-2.60"},
                    {"id": "seedance-2.5"},
                    {"id": "happywan"},
                ]
            }
        ).encode("utf-8")
        with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(sample)):
            out = probe_models()
        self.assertFalse(out["seedance_2_6_detected"])
        self.assertEqual(out["seedance_2_6_models"], [])
        self.assertEqual(out["recommended_live_model"], "seedance-2.5")

    def test_probe_models_detects_live_2_6_and_flash(self):
        sample = json.dumps(
            {
                "data": [
                    {"id": "seedance-2.6"},
                    {"id": "seedance-2.6-flash"},
                    {"id": "seedance-2.5"},
                ]
            }
        ).encode("utf-8")
        with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(sample)):
            out = probe_models()
        self.assertTrue(out["seedance_2_6_detected"])
        self.assertEqual(out["seedance_2_6_models"], ["seedance-2.6", "seedance-2.6-flash"])
        self.assertEqual(out["seedance_2_6_flash_models"], ["seedance-2.6-flash"])
        self.assertEqual(out["recommended_live_model"], "seedance-2.6")

    def test_probe_models_keyless_401_fallback_never_infers_model_ids_from_display_names(self):
        pricing_payload = json.dumps(
            {
                "data": {
                    "groups": [
                        {"model": "Seedance 2.60", "category": "video"},
                        {"model": "Seedance 2.5", "category": "video"},
                        {"model": "HappyWan", "category": "video"},
                    ]
                }
            }
        ).encode("utf-8")
        http_401 = urllib.error.HTTPError(
            "https://api.beatapi.io/v1/models", 401, "Unauthorized", hdrs=None, fp=None
        )
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=[http_401, _fake_resp(pricing_payload)],
        ):
            out = probe_models()
        self.assertEqual(out["probe_source"], "v1/pricing_public_fallback")
        self.assertTrue(out["models_endpoint_requires_key"])
        self.assertFalse(out["seedance_2_6_detected"])
        self.assertEqual(out["seedance_2_6_models"], [])
        self.assertEqual(out["recommended_live_model"], "seedance-2.5")
        self.assertEqual(out["pricing_status"], "unverified")

        pricing_26_priced = json.dumps(
            {
                "data": {
                    "groups": [
                        {"model": "Seedance 2.6", "specs": [{"id": "s26-720p", "beatapiUsd": 1.570248}]},
                    ]
                }
            }
        ).encode("utf-8")
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=[http_401, _fake_resp(pricing_26_priced)],
        ):
            out2 = probe_models()
        self.assertTrue(out2["seedance_2_6_detected"])
        self.assertEqual(out2["seedance_2_6_models"], [])
        self.assertEqual(out2["catalog_display_matches"], ["Seedance 2.6"])
        self.assertEqual(out2["recommended_live_model"], "seedance-2.6")
        self.assertEqual(out2["pricing_status"], "live")

    def test_seedance_26_and_flash_strict_13_field_validation(self):
        # Valid Seedance 2.6 4K flagship payload
        p26 = build_video_payload(
            prompt="Rain-soaked neon alley tracking shot",
            model="seedance-2.6",
            duration=8,
            resolution="4K",
            aspect_ratio="16:9",
            reference_images=[f"https://example.org/img/{i}.png" for i in range(30)],
            reference_videos=[f"https://example.org/vid/{i}.mp4" for i in range(10)],
            reference_audios=[f"https://example.org/aud/{i}.mp3" for i in range(10)],
            seed=42,
            task_type="reference",
            callback_url="https://hooks.example.org/beatapi",
        )
        self.assertEqual(p26["model"], "seedance-2.6")
        self.assertEqual(p26["resolution"], "4K")
        self.assertEqual(p26["task_type"], "reference")

        # Valid Seedance 2.6 Flash 1080p edit payload (duration omitted, aspect_ratio adaptive/omitted)
        p_edit = build_video_payload(
            prompt="Replace the red umbrella with a paper lantern",
            model="seedance-2.6-flash",
            resolution="1080p",
            reference_videos=["https://example.org/input.mp4"],
            task_type="edit",
        )
        self.assertEqual(p_edit["model"], "seedance-2.6-flash")
        self.assertNotIn("duration", p_edit)
        self.assertNotIn("aspect_ratio", p_edit)

        # Valid Seedance 2.6 Flash extend payload with adaptive aspect_ratio
        p_ext = build_video_payload(
            prompt="Continue camera pull-back into the courtyard",
            model="seedance-2.6-flash",
            duration=6,
            resolution="720p",
            aspect_ratio="adaptive",
            reference_videos=["https://example.org/input.mp4"],
            task_type="extend",
        )
        self.assertEqual(p_ext["duration"], 6)
        self.assertEqual(p_ext["aspect_ratio"], "adaptive")

        # Valid images-only (1-2 frames)
        p_i2v = build_video_payload(
            prompt="Slow dolly-in",
            model="seedance-2.6",
            images=["https://example.org/first.png", "https://example.org/last.png"],
        )
        self.assertEqual(len(p_i2v["images"]), 2)

        # Reject 480p for both 2.6 and 2.6-flash
        for m in ("seedance-2.6", "seedance-2.6-flash"):
            with self.assertRaises(ValueError):
                build_video_payload("x", model=m, resolution="480p")

        # Reject 4K for 2.6-flash
        with self.assertRaises(ValueError):
            build_video_payload("x", model="seedance-2.6-flash", resolution="4K")

        # Reject images combined with reference_*
        with self.assertRaises(ValueError):
            build_video_payload(
                "x",
                model="seedance-2.6",
                images=["https://example.org/first.png"],
                reference_images=["https://example.org/ref.png"],
            )

        # Reject >2 images for 2.6
        with self.assertRaises(ValueError):
            build_video_payload(
                "x",
                model="seedance-2.6",
                images=["https://example.org/1.png", "https://example.org/2.png", "https://example.org/3.png"],
            )

        # Reject >10 ref images / >5 ref videos / >5 ref audios for 2.6-flash
        with self.assertRaises(ValueError):
            build_video_payload(
                "x",
                model="seedance-2.6-flash",
                reference_images=[f"https://example.org/{i}.png" for i in range(11)],
            )
        with self.assertRaises(ValueError):
            build_video_payload(
                "x",
                model="seedance-2.6-flash",
                reference_videos=[f"https://example.org/{i}.mp4" for i in range(6)],
            )
        with self.assertRaises(ValueError):
            build_video_payload(
                "x",
                model="seedance-2.6-flash",
                reference_audios=[f"https://example.org/{i}.mp3" for i in range(6)],
            )

        # Reject duration when task_type == "edit"
        with self.assertRaises(ValueError):
            validate_video_payload(
                {"model": "seedance-2.6", "prompt": "edit", "task_type": "edit", "duration": 5}
            )

        # Reject non-adaptive aspect_ratio for edit / extend
        for tt in ("edit", "extend"):
            with self.assertRaises(ValueError):
                validate_video_payload(
                    {"model": "seedance-2.6", "prompt": "x", "task_type": tt, "aspect_ratio": "16:9"}
                )

        # Reject Seedance 2.5-only fields on 2.6 / 2.6-flash
        for bad_field, val in (
            ("output_format", "mp4"),
            ("draft", True),
            ("draft_task_id", "task_1"),
            ("return_last_frame", True),
        ):
            with self.assertRaises(ValueError):
                validate_video_payload({"model": "seedance-2.6", "prompt": "x", bad_field: val})
            with self.assertRaises(ValueError):
                validate_video_payload({"model": "seedance-2.6-flash", "prompt": "x", bad_field: val})

        # Reject private/local/http/too-long callback_url
        for bad_cb in (
            "http://hooks.example.org/cb",
            "https://localhost/cb",
            "https://127.0.0.1/cb",
            "https://192.168.1.5/cb",
            "https://example.org/" + "a" * 2048,
        ):
            with self.assertRaises(ValueError):
                build_video_payload("x", model="seedance-2.6", callback_url=bad_cb)

        # Reject out-of-range seed
        for bad_seed in (-2, 4294967296, True):
            with self.assertRaises(ValueError):
                build_video_payload("x", model="seedance-2.6", seed=bad_seed)  # type: ignore[arg-type]

        # Retain backward compatibility for seedance-2.5 & happywan
        p_hw = build_video_payload(
            prompt="Coastal drone shot",
            model="happywan",
            duration=45,
            resolution="1080p",
            reference_images=["https://example.org/1.jpg"],
        )
        self.assertEqual(p_hw["model"], "happywan")
        self.assertEqual(p_hw["duration"], 45)
        p_25 = build_video_payload(prompt="Draft", model="seedance-2.5", duration=5, resolution="480p")
        self.assertEqual(p_25["resolution"], "480p")

        for bad_model in ("invalid", "", "   "):
            with self.assertRaises(ValueError):
                build_video_payload("x", model=bad_model)

    def test_non_price_fields_infinity_and_malformed_catalog_entries(self):
        http_401 = urllib.error.HTTPError(
            "https://api.beatapi.io/v1/models", 401, "Unauthorized", hdrs=None, fp=None
        )
        for group in (
            {"model": "Seedance 2.6", "frame_rate": 24},
            {"model": "Seedance 2.6", "rate_limit": 10},
            {"model": "Seedance 2.6", "specs": [{"id": "s26", "beatapiUsd": "Infinity"}]},
            {"model": "Seedance 2.6", "specs": [{"id": "s26", "beatapiUsd": 0}]},
            {"model": "Seedance 2.6", "specs": [{"id": "s26", "beatapiUsd": 10**310}]},
        ):
            payload = json.dumps({"data": {"groups": [group]}}).encode("utf-8")
            with mock.patch(
                "beatapi_seedance_2_6.client._OPENER.open",
                side_effect=[http_401, _fake_resp(payload)],
            ):
                out = probe_models()
            self.assertEqual(out["pricing_status"], "unverified")

        with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(b'{"data": []}')):
            out_empty = probe_models()
        self.assertFalse(out_empty["seedance_2_6_detected"])

        for bad_models in (b'{"data": [{}]}', b'{"data": [{"id": "seedance-2.5"}, {}]}'):
            with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(bad_models)):
                with self.assertRaises(BeatApiError):
                    probe_models()

    def test_create_and_poll_seedance_26_transport_and_monotonic_timeout(self):
        payload = build_video_payload(prompt="Orbit tea cup", model="seedance-2.6", duration=8, resolution="1080p")
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=[
                _fake_resp(json.dumps({"data": {"id": "task_26_123", "status": "queued"}}).encode("utf-8"), status=201),
                _fake_resp(
                    json.dumps(
                        {"data": {"id": "task_26_123", "status": "succeeded", "output": {"url": "https://cdn.beatapi.io/v.mp4"}}}
                    ).encode("utf-8")
                ),
            ],
        ) as transport:
            created = create_task(payload, api_key="sk-fixture")
            done = wait_for_task(created["id"], api_key="sk-fixture", timeout=1)
        self.assertEqual(created["id"], "task_26_123")
        self.assertEqual(done["status"], "succeeded")
        first_req = transport.call_args_list[0].args[0]
        self.assertTrue(first_req.get_header("Idempotency-key"))
        self.assertEqual(first_req.full_url, "https://api.beatapi.io/v1/videos/tasks")
        second_req = transport.call_args_list[1].args[0]
        self.assertEqual(second_req.full_url, "https://api.beatapi.io/v1/tasks/task_26_123")
        poll_timeout = transport.call_args_list[1].kwargs["timeout"]
        self.assertLessEqual(poll_timeout, 1.0)
        self.assertGreater(poll_timeout, 0.0)

    def test_cli_specs_and_redacts_secrets(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["specs"])
        self.assertEqual(rc, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["models"]["seedance-2.6"]["api_model_id"], "seedance-2.6")
        self.assertEqual(parsed["models"]["seedance-2.6-flash"]["api_model_id"], "seedance-2.6-flash")

        err_buf = io.StringIO()
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=OSError("Bearer sk-super-secret-123 failed"),
        ):
            with redirect_stderr(err_buf):
                rc_err = cli_main(["probe"])
        self.assertEqual(rc_err, 1)
        self.assertNotIn("sk-super-secret-123", err_buf.getvalue())
        self.assertIn("[REDACTED]", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
