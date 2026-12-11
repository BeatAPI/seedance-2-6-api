import json
import unittest
from unittest.mock import patch, MagicMock
from python import client


class BaselineTransportTests(unittest.TestCase):
    def test_create_and_poll(self):
        def response(data):
            obj = MagicMock()
            obj.__enter__.return_value.read.return_value = json.dumps({"data": data}).encode()
            return obj
        refs = ["https://example.org/frame/%d" % index for index in range(50)]
        payload = {"model": "happywan", "prompt": "Orbit the same ceramic cup", "duration": 45,
                   "reference_images": refs, "reference_videos": refs[:10], "reference_audios": refs[:10]}
        with patch.object(client.urllib.request, "urlopen", side_effect=[
            response({"id": "fixture"}), response({"id": "fixture", "status": "succeeded"})
        ]) as transport:
            task = client.create_task(payload, api_key="fixture-only")
            result = client.wait_for_task(task["id"], api_key="fixture-only")
        req = transport.call_args_list[0].args[0]
        self.assertTrue(req.full_url.endswith("/v1/videos/tasks"))
        self.assertEqual(json.loads(req.data), payload)
        self.assertTrue(transport.call_args_list[1].args[0].full_url.endswith("/v1/tasks/fixture"))
        self.assertEqual(result["status"], "succeeded")
