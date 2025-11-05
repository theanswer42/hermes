"""Tests for Product API endpoints."""

from fastapi.testclient import TestClient


def test_create_product(client: TestClient):
    """Test creating a new product."""
    response = client.post(
        "/api/products/",
        json={"name": "Black Beans, 8oz", "description": "Canned black beans"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Black Beans, 8oz"
    assert data["description"] == "Canned black beans"
    assert "id" in data
    assert "created_at" in data


def test_list_products(client: TestClient):
    """Test listing products."""
    # Create some products
    client.post("/api/products/", json={"name": "Product 1"})
    client.post("/api/products/", json={"name": "Product 2"})

    response = client.get("/api/products/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_product(client: TestClient):
    """Test getting a specific product."""
    # Create a product
    create_response = client.post("/api/products/", json={"name": "Test Product"})
    product_id = create_response.json()["id"]

    # Get the product
    response = client.get(f"/api/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Product"


def test_get_nonexistent_product(client: TestClient):
    """Test getting a product that doesn't exist."""
    response = client.get("/api/products/9999")
    assert response.status_code == 404


def test_update_product(client: TestClient):
    """Test updating a product."""
    # Create a product
    create_response = client.post("/api/products/", json={"name": "Original Name"})
    product_id = create_response.json()["id"]

    # Update the product
    response = client.put(
        f"/api/products/{product_id}",
        json={"name": "Updated Name", "description": "Updated description"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "Updated description"


def test_delete_product(client: TestClient):
    """Test deleting a product."""
    # Create a product
    create_response = client.post("/api/products/", json={"name": "To Delete"})
    product_id = create_response.json()["id"]

    # Delete the product
    response = client.delete(f"/api/products/{product_id}")
    assert response.status_code == 204

    # Verify it's gone
    get_response = client.get(f"/api/products/{product_id}")
    assert get_response.status_code == 404


def test_search_products_by_name(client: TestClient):
    """Test searching products by name."""
    client.post("/api/products/", json={"name": "Black Beans"})
    client.post("/api/products/", json={"name": "Kidney Beans"})
    client.post("/api/products/", json={"name": "Corn"})

    response = client.get("/api/products/?name=beans")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all("beans" in p["name"].lower() for p in data)
