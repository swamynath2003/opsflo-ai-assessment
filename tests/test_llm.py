import unittest
from unittest.mock import patch
from common.llm import ModelError, OpenAIClient


class ClientTests(unittest.TestCase):
    def setUp(self):
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-only"}):
            self.client = OpenAIClient()

    def test_embedding_order_and_normalization(self):
        with patch.object(self.client, "_post", return_value={"data": [
            {"index": 1, "embedding": [0, 3]}, {"index": 0, "embedding": [4, 0]}]}):
            self.assertEqual(self.client.embed(["a", "b"]), [[1.0, 0.0], [0.0, 1.0]])

    def test_invalid_embedding(self):
        with patch.object(self.client, "_post", return_value={"data": [{"index": 0, "embedding": [0, 0]}]}):
            with self.assertRaises(ModelError):
                self.client.embed(["a"])

    def test_json_schema_passed_to_api(self):
        response = {"choices": [{"finish_reason": "stop", "message": {"content": '{"ok":true}'}}]}
        with patch.object(self.client, "_post", return_value=response) as post:
            self.assertEqual(self.client.json_answer("system", "user", {"type": "object"}), {"ok": True})
            self.assertTrue(post.call_args.args[1]["response_format"]["json_schema"]["strict"])

    def test_refusal(self):
        response = {"choices": [{"finish_reason": "stop", "message": {"refusal": "refused", "content": None}}]}
        with patch.object(self.client, "_post", return_value=response):
            with self.assertRaises(ModelError):
                self.client.json_answer("system", "user", {})
