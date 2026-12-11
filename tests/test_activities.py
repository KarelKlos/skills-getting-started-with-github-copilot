from copy import deepcopy

import pytest


def test_root_redirects_to_the_activity_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_activity_listing_returns_current_activity_details(client, activity_data):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_adds_participant_to_activity_listing(client, activity_data):
    email = "new@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})
    listing = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert listing.json()["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
        email,
    ]
    assert activity_data["Other Club"]["participants"] == ["student@example.com"]


@pytest.mark.parametrize(
    ("activity", "params", "status", "detail"),
    [
        ("Missing Club", {"email": "new@example.com"}, 404, "Activity not found"),
        ("Chess Club", {"email": "student@example.com"}, 400, "Student already signed up for this activity"),
        ("Other Club", {"email": "new@example.com"}, 400, "Activity is full"),
        ("Chess Club", {}, 422, None),
    ],
)
def test_rejected_signup_leaves_activities_unchanged(
    client, activity_data, activity, params, status, detail
):
    original = deepcopy(activity_data)

    response = client.post(f"/activities/{activity}/signup", params=params)

    assert response.status_code == status
    if detail is not None:
        assert response.json()["detail"] == detail
    else:
        assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activity_data == original
