import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activity_data(monkeypatch):
    activities = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "participants": ["student@example.com", "other@example.com"],
            "max_participants": 3,
        },
        "Other Club": {
            "description": "Another activity",
            "schedule": "Mondays",
            "participants": ["student@example.com"],
            "max_participants": 1,
        },
    }
    monkeypatch.setattr(app_module, "activities", activities)
    return activities


@pytest.fixture
def client(activity_data):
    with TestClient(app_module.app) as test_client:
        yield test_client
