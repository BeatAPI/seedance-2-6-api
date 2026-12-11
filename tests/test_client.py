import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import client


class TestBeatApiClient(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(client.ENDPOINT, "/v1/videos/tasks")
        self.assertTrue(client.DEFAULT_MODEL)

    def test_headers_include_idempotency(self):
        h = client._headers("sk-test", idempotency=True)
        self.assertEqual(h["Authorization"], "Bearer sk-test")
        self.assertIn("Idempotency-Key", h)

    def test_missing_key_raises(self):
        with self.assertRaises(RuntimeError):
            client.create_task({"model": client.DEFAULT_MODEL, "prompt": "hi"}, api_key="")


if __name__ == "__main__":
    unittest.main()
