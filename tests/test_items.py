"""Tests for Item API endpoints."""

from datetime import datetime, timedelta

from fastapi.testclient import TestClient


def test_create_item(client: TestClient):
    """Test creating a new item."""
    # Create a product first
    product_response = client.post("/api/products/", json={"name": "Black Beans"})
    product_id = product_response.json()["id"]

    # Create an item
    response = client.post(
        "/api/items/",
        json={
            "product_id": product_id,
            "purchase_date": "2024-01-01T00:00:00",
            "expiration_date": "2025-01-01T00:00:00",
            "status": "available",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["product_id"] == product_id
    assert data["status"] == "available"


def test_create_item_with_nonexistent_product(client: TestClient):
    """Test creating an item with a non-existent product."""
    response = client.post(
        "/api/items/",
        json={
            "product_id": 9999,
            "status": "available",
        },
    )
    assert response.status_code == 404


def test_list_items(client: TestClient):
    """Test listing items."""
    # Create product and items
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    client.post("/api/items/", json={"product_id": product_id, "status": "available"})
    client.post("/api/items/", json={"product_id": product_id, "status": "consumed"})

    response = client.get("/api/items/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_item(client: TestClient):
    """Test getting a specific item with details."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    create_response = client.post(
        "/api/items/", json={"product_id": product_id, "status": "available"}
    )
    item_id = create_response.json()["id"]

    response = client.get(f"/api/items/{item_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == item_id
    assert "product" in data
    assert data["product"]["name"] == "Test Product"


def test_filter_items_by_status(client: TestClient):
    """Test filtering items by status."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    client.post("/api/items/", json={"product_id": product_id, "status": "available"})
    client.post("/api/items/", json={"product_id": product_id, "status": "consumed"})
    client.post("/api/items/", json={"product_id": product_id, "status": "available"})

    response = client.get("/api/items/?status=available")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(item["status"] == "available" for item in data)


def test_filter_items_by_group(client: TestClient):
    """Test filtering items by group."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    group_response = client.post("/api/groups/", json={"name": "Emergency Kit"})
    group_id = group_response.json()["id"]

    # Create items with and without group
    client.post(
        "/api/items/", json={"product_id": product_id, "group_id": group_id, "status": "available"}
    )
    client.post("/api/items/", json={"product_id": product_id, "status": "available"})

    response = client.get(f"/api/items/?group_id={group_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["group"]["id"] == group_id


def test_filter_items_by_product_name(client: TestClient):
    """Test filtering items by product name."""
    product1 = client.post("/api/products/", json={"name": "Black Beans"})
    product2 = client.post("/api/products/", json={"name": "Kidney Beans"})
    product3 = client.post("/api/products/", json={"name": "Corn"})

    client.post("/api/items/", json={"product_id": product1.json()["id"], "status": "available"})
    client.post("/api/items/", json={"product_id": product2.json()["id"], "status": "available"})
    client.post("/api/items/", json={"product_id": product3.json()["id"], "status": "available"})

    response = client.get("/api/items/?product_name=beans")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_order_items_by_expiration_date(client: TestClient):
    """Test ordering items by expiration date."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    # Create items with different expiration dates
    client.post(
        "/api/items/",
        json={
            "product_id": product_id,
            "expiration_date": "2025-06-01T00:00:00",
            "status": "available",
        },
    )
    client.post(
        "/api/items/",
        json={
            "product_id": product_id,
            "expiration_date": "2025-03-01T00:00:00",
            "status": "available",
        },
    )
    client.post(
        "/api/items/",
        json={
            "product_id": product_id,
            "expiration_date": "2025-09-01T00:00:00",
            "status": "available",
        },
    )

    response = client.get("/api/items/?order_by=expiration_date&order=asc")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

    # Verify order
    dates = [datetime.fromisoformat(item["expiration_date"]) for item in data]
    assert dates == sorted(dates)


def test_get_expiring_soon(client: TestClient):
    """Test getting items expiring soon."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    now = datetime.now()
    soon = (now + timedelta(days=5)).isoformat()
    later = (now + timedelta(days=60)).isoformat()

    # Create items with different expiration dates
    client.post(
        "/api/items/",
        json={"product_id": product_id, "expiration_date": soon, "status": "available"},
    )
    client.post(
        "/api/items/",
        json={"product_id": product_id, "expiration_date": later, "status": "available"},
    )

    # Get items expiring in 30 days
    response = client.get("/api/items/expiring-soon?days=30")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_update_item(client: TestClient):
    """Test updating an item."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    create_response = client.post(
        "/api/items/", json={"product_id": product_id, "status": "available"}
    )
    item_id = create_response.json()["id"]

    # Update status
    response = client.put(f"/api/items/{item_id}", json={"status": "consumed"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "consumed"


def test_delete_item(client: TestClient):
    """Test deleting an item."""
    product_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = product_response.json()["id"]

    create_response = client.post(
        "/api/items/", json={"product_id": product_id, "status": "available"}
    )
    item_id = create_response.json()["id"]

    response = client.delete(f"/api/items/{item_id}")
    assert response.status_code == 204

    get_response = client.get(f"/api/items/{item_id}")
    assert get_response.status_code == 404
