import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "participants": ["student@example.com", "other@example.com"],
                "max_participants": 3,
            },
            "Other Club": {
                "participants": ["student@example.com"],
                "max_participants": 3,
            },
        }
        self.patcher = patch.dict(activities, self.activities, clear=True)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_selected_activity_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])
        self.assertEqual(activities["Other Club"]["participants"], ["student@example.com"])
        self.assertEqual(
            self.client.post(
                "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
            ).status_code,
            200,
        )

    def test_unknown_activity_or_participant_returns_404(self):
        for activity, email in (
            ("Missing Club", "student@example.com"),
            ("Chess Club", "missing@example.com"),
        ):
            with self.subTest(activity=activity, email=email):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["student@example.com", "other@example.com"],
        )

    def test_unregister_removes_existing_duplicate_entries(self):
        activities["Chess Club"]["participants"].append("student@example.com")

        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])
