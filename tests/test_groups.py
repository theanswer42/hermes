"""Tests for Group API endpoints."""

from fastapi.testclient import TestClient


def test_create_group(client: TestClient):
    """Test creating a new group."""
    response = client.post(
        "/api/groups/",
        json={"name": "Emergency Kit", "description": "Emergency supplies"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Emergency Kit"
    assert data["description"] == "Emergency supplies"
    assert "id" in data


def test_list_groups(client: TestClient):
    """Test listing groups."""
    client.post("/api/groups/", json={"name": "Group 1"})
    client.post("/api/groups/", json={"name": "Group 2"})

    response = client.get("/api/groups/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_group(client: TestClient):
    """Test getting a specific group."""
    create_response = client.post("/api/groups/", json={"name": "Test Group"})
    group_id = create_response.json()["id"]

    response = client.get(f"/api/groups/{group_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Group"


def test_update_group(client: TestClient):
    """Test updating a group."""
    create_response = client.post("/api/groups/", json={"name": "Original"})
    group_id = create_response.json()["id"]

    response = client.put(
        f"/api/groups/{group_id}", json={"name": "Updated", "description": "New desc"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated"
    assert data["description"] == "New desc"


def test_delete_group(client: TestClient):
    """Test deleting a group."""
    create_response = client.post("/api/groups/", json={"name": "To Delete"})
    group_id = create_response.json()["id"]

    response = client.delete(f"/api/groups/{group_id}")
    assert response.status_code == 204

    get_response = client.get(f"/api/groups/{group_id}")
    assert get_response.status_code == 404
