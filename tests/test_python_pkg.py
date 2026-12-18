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
    def test_specs_do_not_fabricate_2_6_id_or_pricing(self):
        specs = get_specs()
        s26 = specs["models"]["seedance-2.6"]
        s26f = specs["models"]["seedance-2.6-flash"]
        self.assertIsNone(s26["api_model_id"])
        self.assertIsNone(s26f["api_model_id"])
        self.assertEqual(s26["pricing"], "pending_official_api_release")
        self.assertEqual(s26f["pricing"], "pending_official_api_release")
        self.assertEqual(s26["byteplus_model_id"], "dreamina-seedance-2-6-261215")
        self.assertEqual(s26["duration_seconds"], {"min": 4, "max": 30})
        self.assertEqual(s26["resolutions"], ["720p", "1080p", "4K"])
        self.assertFalse(s26["supports_480p"])
        self.assertEqual(s26["max_references"], 50)
        self.assertEqual(s26["reference_limits"], {"images": 30, "videos": 10, "audios": 10})
        self.assertIn("video_edit", s26["features"])
        self.assertIn("video_extend", s26["features"])
        self.assertEqual(s26f["byteplus_model_id"], "dreamina-seedance-2-6-flash-261215")
        self.assertEqual(s26f["duration_seconds"], {"min": 4, "max": 30})
        self.assertEqual(s26f["resolutions"], ["720p", "1080p"])
        self.assertFalse(s26f["supports_480p"])
        self.assertEqual(s26f["max_references"], 20)
        self.assertEqual(s26f["reference_limits"], {"images": 10, "videos": 5, "audios": 5})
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
                        {"model": "seedance-2.5", "prompt": "test", "duration": 5},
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
        sample = json.dumps({"data": [{"id": "seedance-2.5"}]}).encode("utf-8")
        with mock.patch.dict("os.environ", {"BEATAPI_API_KEY": "sk-ambient-secret"}, clear=False):
            with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(sample)) as mocked_open:
                probe_models()
        sent_req = mocked_open.call_args.args[0]
        self.assertIsNone(sent_req.get_header("Authorization"))

    def test_probe_models_strict_version_boundary_rejects_2_60_and_keeps_pricing_pending(self):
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
        self.assertEqual(out["pricing_status"], "pending_official_api_release")
        self.assertEqual(out["recommended_live_model"], DEFAULT_MODEL)

    def test_probe_models_when_2_6_detected_on_v1_models_keeps_pricing_pending(self):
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
        self.assertEqual(out["pricing_status"], "pending_official_api_release")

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
        self.assertEqual(out["catalog_display_matches"], [])
        self.assertEqual(out["recommended_live_model"], DEFAULT_MODEL)
        self.assertEqual(out["pricing_status"], "pending_official_api_release")

        # Even if public /v1/pricing lists a 2.6 display label without numeric price, do NOT infer a callable ID or live price.
        pricing_26_unpriced = json.dumps(
            {
                "data": {
                    "groups": [
                        {"model": "Seedance 2.6 Flagship", "category": "video", "price": None},
                    ]
                }
            }
        ).encode("utf-8")
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=[http_401, _fake_resp(pricing_26_unpriced)],
        ):
            out2 = probe_models()
        self.assertTrue(out2["seedance_2_6_detected"])
        self.assertEqual(out2["seedance_2_6_models"], [])
        self.assertEqual(out2["catalog_display_matches"], ["Seedance 2.6 Flagship"])
        self.assertEqual(out2["recommended_live_model"], DEFAULT_MODEL)
        self.assertEqual(out2["pricing_status"], "pending_official_api_release")

    def test_build_and_create_task_strict_model_and_type_validation(self):
        payload = build_video_payload(
            prompt="Coastal drone shot",
            model="happywan",
            duration=45,
            resolution="1080p",
            reference_images=["https://example.org/1.jpg"],
        )
        self.assertEqual(payload["model"], "happywan")
        self.assertEqual(payload["duration"], 45)

        for bad_model in ("seedance-2.6", "seedance-2.6-flash", "invalid", "", "   "):
            with self.assertRaises(ValueError):
                build_video_payload("x", model=bad_model)
            with self.assertRaises(ValueError):
                create_task({"model": bad_model, "prompt": "x", "duration": 5}, api_key="sk-dummy")

        for bad_duration in (4.5, True, "5", 3, 31):
            with self.assertRaises(ValueError):
                build_video_payload("x", model="seedance-2.5", duration=bad_duration)  # type: ignore[arg-type]

        with self.assertRaises(ValueError):
            build_video_payload("   ", model="seedance-2.5")
        with self.assertRaises(ValueError):
            build_video_payload("x", model="happywan", resolution="4K")
        with self.assertRaises(ValueError):
            validate_video_payload(
                {"model": "seedance-2.5", "prompt": "x", "duration": 5, "reference_images": ["http://insecure.example/1.jpg"]}
            )

    def test_non_price_fields_infinity_and_malformed_catalog_entries(self):
        http_401 = urllib.error.HTTPError(
            "https://api.beatapi.io/v1/models", 401, "Unauthorized", hdrs=None, fp=None
        )
        # frame_rate, rate_limit, string "Infinity", and non-finite beatapiUsd must NOT mark pricing live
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
            self.assertEqual(out["pricing_status"], "pending_official_api_release")

        # Verified finite positive specs[].beatapiUsd marks pricing live
        priced_payload = json.dumps(
            {"data": {"groups": [{"model": "Seedance 2.6", "specs": [{"id": "s26-720p", "beatapiUsd": 0.42}]}]}}
        ).encode("utf-8")
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=[http_401, _fake_resp(priced_payload)],
        ):
            out_priced = probe_models()
        self.assertEqual(out_priced["pricing_status"], "live")

        # Valid empty arrays are permitted and report not detected
        with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(b'{"data": []}')):
            out_empty = probe_models()
        self.assertFalse(out_empty["seedance_2_6_detected"])

        # Malformed non-empty catalog entries raise BeatApiError rather than false negative
        for bad_models in (b'{"data": [{}]}', b'{"data": [{"id": "seedance-2.5"}, {}]}'):
            with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(bad_models)):
                with self.assertRaises(BeatApiError):
                    probe_models()
        for bad_pricing in (
            b'{"data": {"groups": [{}]}}',
            b'{"data": {"groups": [{"model": "Seedance 2.5"}, {}]}}',
        ):
            with mock.patch(
                "beatapi_seedance_2_6.client._OPENER.open",
                side_effect=[http_401, _fake_resp(bad_pricing)],
            ):
                with self.assertRaises(BeatApiError):
                    probe_models()

    def test_non_json_html_and_array_responses_raise_clean_error(self):
        with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(b"<html>502</html>")):
            with self.assertRaises(BeatApiError):
                probe_models()
        with mock.patch("beatapi_seedance_2_6.client._OPENER.open", return_value=_fake_resp(b"[1, 2, 3]")):
            with self.assertRaises(BeatApiError):
                probe_models()

    def test_create_and_poll_transport_and_monotonic_timeout(self):
        payload = build_video_payload(prompt="Orbit tea cup", model="seedance-2.5", duration=5)
        with mock.patch(
            "beatapi_seedance_2_6.client._OPENER.open",
            side_effect=[
                _fake_resp(json.dumps({"data": {"id": "task_123", "status": "queued"}}).encode("utf-8")),
                _fake_resp(
                    json.dumps({"data": {"id": "task_123", "status": "succeeded", "output": {"url": "https://cdn.beatapi.io/v.mp4"}}}).encode("utf-8")
                ),
            ],
        ) as transport:
            created = create_task(payload, api_key="sk-fixture")
            done = wait_for_task(created["id"], api_key="sk-fixture", timeout=1)
        self.assertEqual(created["id"], "task_123")
        self.assertEqual(done["status"], "succeeded")
        first_req = transport.call_args_list[0].args[0]
        self.assertTrue(first_req.get_header("Idempotency-key"))
        self.assertTrue(first_req.full_url == "https://api.beatapi.io/v1/videos/tasks")
        poll_timeout = transport.call_args_list[1].kwargs["timeout"]
        self.assertLessEqual(poll_timeout, 1.0)
        self.assertGreater(poll_timeout, 0.0)

    def test_cli_catches_errors_and_redacts_secrets(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["specs"])
        self.assertEqual(rc, 0)
        self.assertIn("seedance-2.6", json.loads(buf.getvalue())["models"])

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
