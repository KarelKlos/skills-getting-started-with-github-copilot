from copy import deepcopy

import pytest


def test_unregister_removes_only_the_selected_activity_participant(client, activity_data):
    email = "student@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]
    assert activity_data["Other Club"]["participants"] == [email]


def test_student_can_sign_up_again_after_unregistering(client, activity_data):
    email = "student@example.com"

    unregister = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert unregister.status_code == 200
    assert response.status_code == 200
    assert email in activity_data["Chess Club"]["participants"]


@pytest.mark.parametrize(
    ("activity", "params", "status", "detail"),
    [
        ("Missing Club", {"email": "student@example.com"}, 404, "Activity not found"),
        ("Chess Club", {"email": "missing@example.com"}, 404, "Student is not signed up for this activity"),
        ("Chess Club", {}, 422, None),
    ],
)
def test_rejected_unregister_leaves_activities_unchanged(
    client, activity_data, activity, params, status, detail
):
    original = deepcopy(activity_data)

    response = client.delete(f"/activities/{activity}/signup", params=params)

    assert response.status_code == status
    if detail is not None:
        assert response.json()["detail"] == detail
    else:
        assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activity_data == original


def test_unregister_removes_existing_duplicate_entries(client, activity_data):
    email = "student@example.com"
    activity_data["Chess Club"]["participants"].append(email)

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]
