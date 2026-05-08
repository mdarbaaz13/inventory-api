from fastapi import FastAPI, HTTPException
from database import get_connection, init_db
from models import Product

app = FastAPI()

init_db()

# Get all products
@app.get("/products")
def get_products():
    conn = get_connection()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return [dict(p) for p in products]

# Get one product by ID
@app.get("/products/{product_id}")
def get_product(product_id: int):
    conn = get_connection()
    product = conn.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    conn.close()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return dict(product)

# Add a new product
@app.post("/products", status_code=201)
def create_product(product: Product):
    if product.quantity < 0:
        raise HTTPException(status_code=400, detail="Quantity cannot be negative")
    if product.price < 0:
        raise HTTPException(status_code=400, detail="Price cannot be negative")
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
        (product.name, product.quantity, product.price)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, "message": "Product created successfully"}

# Update a product
@app.put("/products/{product_id}")
def update_product(product_id: int, product: Product):
    conn = get_connection()
    existing = conn.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")
    conn.execute(
        "UPDATE products SET name=?, quantity=?, price=? WHERE id=?",
        (product.name, product.quantity, product.price, product_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Product updated successfully"}

# Delete a product
@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    conn = get_connection()
    existing = conn.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return {"message": "Product deleted successfully"}