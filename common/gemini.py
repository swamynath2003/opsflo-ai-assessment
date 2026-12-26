import os
import json
import math

from google import genai
from google.genai import types
from common.llm import ModelError


class GeminiClient:

    # Embedding model for Task 4
    embedding_model = "gemini-embedding-001"

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ModelError(
                "GEMINI_API_KEY is not configured."
            )

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=60000
            )
        )

        self.model = os.getenv(
            "GEMINI_CHAT_MODEL",
            "gemini-3.1-flash-lite"
        )

    # JSON response generation for Task 1 and Task 4
    def json_answer(self, system, user, schema):

        try:
            response = self.client.interactions.create(
                model=self.model,
                system_instruction=system,
                input=user,
                store=False,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": schema
                }
            )

            result = json.loads(response.output_text)

            if not isinstance(result, dict):
                raise ValueError("Expected a JSON object")

            return result

        except Exception as exc:

            raise ModelError(
                f"Gemini request failed: "
                f"{type(exc).__name__} "
                f"(status: {getattr(exc, 'code', 'unknown')})"
            ) from None

    # Embedding generation for Task 4
    def embed(self, texts, task_type="RETRIEVAL_DOCUMENT"):

        if not texts:
            return []

        try:

            response = self.client.models.embed_content(
                model=self.embedding_model,
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type=task_type
                )
            )

            vectors = []

            for item in response.embeddings:

                vector = [float(x) for x in item.values]

                norm = math.sqrt(
                    sum(x * x for x in vector)
                )

                if not norm or not math.isfinite(norm):
                    raise ValueError("Invalid embedding vector")

                normalized = [x / norm for x in vector]

                vectors.append(normalized)

            if len(vectors) != len(texts):
                raise ValueError("Embedding count mismatch")

            if len({len(v) for v in vectors}) != 1:
                raise ValueError("Embedding dimensions mismatch")

            return vectors

        except Exception as exc:

            raise ModelError(
                f"Gemini embedding failed: "
                f"{type(exc).__name__} "
                f"(status: {getattr(exc, 'code', 'unknown')})"
            ) from None
