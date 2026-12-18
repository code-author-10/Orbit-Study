import os
import tempfile
import unittest
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ["APP_DB_PATH"] = str(Path(tmp.name) / "test.sqlite3")
from backend.main import app


class APITest(unittest.TestCase):
    def setUp(self):
        Path(os.environ["APP_DB_PATH"]).unlink(missing_ok=True)
        self.ctx = TestClient(app)
        self.client = self.ctx.__enter__()

    def tearDown(self):
        self.ctx.__exit__(None, None, None)

    def test_health(self):
        self.assertEqual(self.client.get("/api/health").json(), {"status": "ok"})

    def test_mutation_progress(self):
        before = self.client.get("/api/dashboard").json()["week_minutes"]
        self.assertEqual(
            self.client.post(
                "/api/goals", json={"subject": "Databases", "weekly_minutes": 120}
            ).status_code,
            201,
        )
        data = self.client.post(
            "/api/sessions",
            json={"subject": "Databases", "minutes": 30, "day": str(date.today())},
        )
        self.assertEqual(data.status_code, 201)
        d = self.client.get("/api/dashboard").json()
        self.assertEqual(d["week_minutes"], before + 30)
        self.assertEqual(d["goals"][-1]["completed"], 30)
        self.assertEqual(
            self.client.delete("/api/sessions/" + str(data.json()["id"])).status_code,
            200,
        )
        self.assertEqual(
            self.client.get("/api/dashboard").json()["week_minutes"], before
        )

    def test_invalid_session(self):
        self.assertEqual(
            self.client.post(
                "/api/sessions",
                json={"subject": "German", "minutes": -5, "day": str(date.today())},
            ).status_code,
            422,
        )
