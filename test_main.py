import pytest
from fastapi.testclient import TestClient
from main import app
import os

client = TestClient(app)

# Clean up test database before each test
@pytest.fixture(autouse=True)
def clean_db():
    from database import get_connection
    conn = get_connection()
    conn.execute("DELETE FROM products")
    conn.commit()
    conn.close()

def test_get_all_products_empty():
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []

def test_create_product():
    response = client.post("/products", json={
        "name": "Laptop", "quantity": 10, "price": 999.99
    })
    assert response.status_code == 201
    assert "id" in response.json()

def test_get_product_by_id():
    create = client.post("/products", json={
        "name": "Mouse", "quantity": 50, "price": 25.0
    })
    product_id = create.json()["id"]
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Mouse"

def test_update_product():
    create = client.post("/products", json={
        "name": "Keyboard", "quantity": 20, "price": 49.99
    })
    product_id = create.json()["id"]
    response = client.put(f"/products/{product_id}", json={
        "name": "Mechanical Keyboard", "quantity": 15, "price": 79.99
    })
    assert response.status_code == 200
    assert response.json()["message"] == "Product updated successfully"

def test_delete_product():
    create = client.post("/products", json={
        "name": "Monitor", "quantity": 5, "price": 299.99
    })
    product_id = create.json()["id"]
    response = client.delete(f"/products/{product_id}")
    assert response.status_code == 200

def test_get_nonexistent_product():
    response = client.get("/products/99999")
    assert response.status_code == 404

def test_delete_nonexistent_product():
    response = client.delete("/products/99999")
    assert response.status_code == 404

def test_negative_quantity_rejected():
    response = client.post("/products", json={
        "name": "Tablet", "quantity": -5, "price": 199.99
    })
    assert response.status_code == 400

def test_negative_price_rejected():
    response = client.post("/products", json={
        "name": "Phone", "quantity": 10, "price": -50.0
    })
    assert response.status_code == 400