"""Small, injectable client for the OpenAI Chat Completions and Embeddings APIs."""
import json
import math
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ModelError(RuntimeError):
    """A model/network response could not be used safely."""


class OpenAIClient:
    def __init__(self):
        self.key = os.getenv("OPENAI_API_KEY", "").strip()
        if not self.key:
            raise ModelError("Set OPENAI_API_KEY in your terminal before running live mode.")
        self.chat_model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
        self.embedding_model = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")

    def _post(self, endpoint, payload):
        request = Request(
            "https://api.openai.com/v1/" + endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": "Bearer " + self.key,
                     "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=60) as response:
                return json.load(response)
        except HTTPError as exc:
            raise ModelError(f"OpenAI API returned HTTP {exc.code}. Check billing, credentials and model access.") from None
        except (URLError, TimeoutError, OSError, ValueError):
            raise ModelError("Could not obtain a valid API response. Check network access.") from None

    def json_answer(self, system, user, schema):
        raw = self._post("chat/completions", {
            "model": self.chat_model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "maintenance_result", "strict": True, "schema": schema}},
        })
        try:
            choice = raw["choices"][0]
            if choice["finish_reason"] != "stop" or choice["message"].get("refusal"):
                raise ValueError("unfinished or refused")
            result = json.loads(choice["message"]["content"])
            if not isinstance(result, dict):
                raise ValueError("not an object")
            return result
        except (KeyError, IndexError, TypeError, ValueError):
            raise ModelError("The model did not return a complete JSON object.") from None

    def embed(self, texts):
        """Return normalized vectors in original request order; reject bad data."""
        if not texts:
            return []
        raw = self._post("embeddings", {
            "model": self.embedding_model, "input": texts, "encoding_format": "float",
        })
        try:
            rows = sorted(raw["data"], key=lambda row: row["index"])
            if [row["index"] for row in rows] != list(range(len(texts))):
                raise ValueError("wrong indices")
            vectors = []
            for row in rows:
                vector = [float(x) for x in row["embedding"]]
                norm = math.sqrt(sum(x * x for x in vector))
                if not norm or not math.isfinite(norm):
                    raise ValueError("bad norm")
                vectors.append([x / norm for x in vector])
            if len({len(v) for v in vectors}) != 1:
                raise ValueError("different dimensions")
            return vectors
        except (KeyError, IndexError, TypeError, ValueError, OverflowError):
            raise ModelError("The embedding response was invalid.") from None
