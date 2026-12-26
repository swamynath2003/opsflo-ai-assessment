import importlib.util
from pathlib import Path
import tempfile
import unittest
from common.llm import ModelError
from task4.assistant import NO_ANSWER, RAGAssistant
from task4.documents import Chunk, chunk_documents
from task4.vector_store import ChromaStore, Hit
from tests.fakes import FakeModel, FakeStore


class DocumentTests(unittest.TestCase):
    def test_chunk_overlap_and_no_duplicate_tail(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.txt").write_text("one two three four five six seven", encoding="utf-8")
            chunks = chunk_documents(d, size=4, overlap=2)
            self.assertEqual([c.text for c in chunks],
                             ["one two three four", "three four five six", "five six seven"])
            self.assertEqual(chunks[2].id, "a.txt#3")

    def test_invalid_or_empty_directory(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                chunk_documents(d)
            with self.assertRaises(ValueError):
                chunk_documents(d, size=2, overlap=2)

    def test_sample_document_corpus(self):
        chunks = chunk_documents(Path(__file__).resolve().parents[1] / "task4" / "knowledge_base")
        self.assertGreater(len(chunks), 3)
        self.assertEqual(len({c.id for c in chunks}), len(chunks))


class RAGTests(unittest.TestCase):
    def setUp(self):
        self.hit = Hit(Chunk("motor.txt#1", "motor.txt", "Record motor vibration."), 0.2)
        self.model = FakeModel({"supported": True, "answer": "Record motor vibration.",
                                "sources": ["motor.txt#1"]})
        self.assistant = RAGAssistant(self.model, FakeStore([self.hit]))

    def test_retrieved_text_and_source_visible(self):
        result = self.assistant.ask("What should I record?")
        self.assertTrue(result["supported"])
        self.assertEqual(result["sources"], ["motor.txt#1"])
        self.assertEqual(result["retrieved_chunks"][0]["text"], "Record motor vibration.")
        self.assertIn("Record motor vibration.", self.model.calls[0][1])

    def test_low_similarity_skips_llm(self):
        result = RAGAssistant(self.model, FakeStore([Hit(self.hit.chunk, 1.9)])).ask("Unrelated")
        self.assertEqual(result["answer"], NO_ANSWER)
        self.assertEqual(self.model.calls, [])

    def test_empty_retrieval(self):
        result = RAGAssistant(self.model, FakeStore([])).ask("Unknown")
        self.assertFalse(result["supported"])
        self.assertEqual(result["retrieved_chunks"], [])

    def test_fake_source_rejected(self):
        self.model.response["sources"] = ["missing.txt#99"]
        self.assertFalse(self.assistant.ask("Question")["supported"])

    def test_model_abstention(self):
        self.model.response = {"supported": False, "answer": "", "sources": []}
        self.assertEqual(self.assistant.ask("Question")["answer"], NO_ANSWER)

    def test_invalid_schema_and_question(self):
        self.model.response = {"supported": "true", "answer": "x", "sources": []}
        with self.assertRaises(ModelError):
            self.assistant.ask("Question")
        with self.assertRaises(ValueError):
            self.assistant.ask(" ")


@unittest.skipUnless(
    importlib.util.find_spec("chromadb"),
    "ChromaDB not installed"
)
class ChromaIntegrationTests(unittest.TestCase):

    def test_retrieve_and_reuse_vector_index(self):

        import subprocess
        import sys
        import textwrap

        script = textwrap.dedent("""
            import sys
            import unittest

            from task4.documents import Chunk
            from task4.vector_store import ChromaStore
            from tests.fakes import FakeModel

            check = unittest.TestCase()
            model = FakeModel()

            chunks = [
                Chunk("motor#1", "motor", "motor motor"),
                Chunk("pump#1", "pump", "pump pump")
            ]

            store = ChromaStore(sys.argv[1], chunks, model)

            check.assertEqual(
                store.retrieve("motor", 1)[0].chunk.id,
                "motor#1"
            )

            calls = model.embedding_calls

            reopened = ChromaStore(
                sys.argv[1],
                chunks,
                model
            )

            check.assertEqual(model.embedding_calls, calls)

            check.assertEqual(
                reopened.retrieve("pump", 1)[0].chunk.id,
                "pump#1"
            )
        """)

        with tempfile.TemporaryDirectory() as d:

            result = subprocess.run(
                [sys.executable, "-c", script, d],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                timeout=60
            )

            self.assertEqual(
                result.returncode,
                0,
                msg=result.stdout + result.stderr
            )
