import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from common.llm import ModelError
from task1.agent import MaintenanceAgent
from task1.database import ComplaintRepository
from tests.fakes import FakeModel


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "complaints.db"
        self.repo = ComplaintRepository(self.path)
        self.model = FakeModel({"category": "Electrical", "priority": "High", "reason": "Smoke is reported."})
        self.agent = MaintenanceAgent(self.model, self.repo)

    def test_structured_output_and_persistence(self):
        output = self.agent.process("Smoke from the motor wiring")
        self.assertEqual(output["category"], "Electrical")
        self.assertEqual(output["priority"], "High")
        self.assertEqual(output["id"], 1)
        self.assertEqual(json.loads(json.dumps(output)), output)
        self.assertEqual(ComplaintRepository(self.path).list_all(), [output])

    def test_all_categories_and_priorities(self):
        for category, priority in [("Mechanical", "Medium"), ("Sensor", "Low"), ("Unknown", "Medium")]:
            self.model.response = {"category": category, "priority": priority, "reason": "Test"}
            output = self.agent.process("Example")
            self.assertEqual((output["category"], output["priority"]), (category, priority))
        self.assertEqual(len(self.repo.list_all()), 3)

    def test_invalid_model_outputs_not_stored(self):
        for invalid in ({"category": "Other", "priority": "High", "reason": "x"},
                        {"category": "Sensor", "priority": "Urgent", "reason": "x"},
                        {"category": "Sensor", "priority": "Low"},
                        {"category": "Sensor", "priority": "Low", "reason": ""},
                        {"category": "Sensor", "priority": "Low", "reason": "x", "sql": "DROP"}):
            with self.subTest(invalid=invalid):
                self.model.response = invalid
                with self.assertRaises(ModelError):
                    self.agent.process("Fault")
        self.assertEqual(self.repo.list_all(), [])

    def test_invalid_complaint(self):
        for text in ("", "  ", "a" * 4001):
            with self.assertRaises(ValueError):
                self.agent.process(text)
        self.assertEqual(self.model.calls, [])

    def test_sql_injection_is_stored_as_text(self):
        text = "Motor's fault'); DROP TABLE complaints; --"
        self.agent.process(text)
        self.assertEqual(self.repo.list_all()[0]["complaint"], text)
        self.assertEqual(len(self.repo.list_all()), 1)

    def test_database_constraints(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.insert("fault", {"category": "Invalid", "priority": "High", "reason": "x"})

    def test_model_failure_not_stored(self):
        class ErrorModel:
            def json_answer(self, *args):
                raise ModelError("API not available")
        with self.assertRaises(ModelError):
            MaintenanceAgent(ErrorModel(), self.repo).process("Fault")
        self.assertEqual(self.repo.list_all(), [])
