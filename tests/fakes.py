"""Deterministic test doubles only; never used by the live CLI."""
import math


class FakeModel:
    embedding_model = "test-only"
    def __init__(self, response=None):
        self.response = response
        self.calls = []
        self.embedding_calls = 0

    def json_answer(self, system, user, schema):
        self.calls.append((system, user, schema))
        return self.response

    def embed(self, texts, task_type="RETRIEVAL_DOCUMENT"):
        self.embedding_calls += 1
        vectors = []
        for text in texts:
            text = text.lower()
            vec = [float(text.count(word)) for word in ("motor", "sensor", "pump")] + [0.01]
            norm = math.sqrt(sum(v*v for v in vec))
            vectors.append([v/norm for v in vec])
        return vectors


class FakeStore:
    def __init__(self, hits):
        self.hits = hits

    def retrieve(self, query, top_k):
        return self.hits[:top_k]
