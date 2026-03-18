from fastapi import FastAPI, Query, Path, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

app = FastAPI(title="Fashion Store Backend")

# --- MODELS ---
class Product(BaseModel):
    id: int
    name: str = Field(..., min_length=2)
    category: str
    price: float = Field(..., gt=0)
    size: str
    stock: int = Field(..., ge=0)

class OrderRequest(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)
    customer_name: str

# --- DATABASE ---
fashion_db = [
    {"id": 1, "name": "Classic White Tee", "category": "Clothing", "price": 499.0, "size": "M", "stock": 50},
    {"id": 2, "name": "Slim Fit Denims", "category": "Clothing", "price": 1299.0, "size": "L", "stock": 20},
    {"id": 3, "name": "Leather Sneakers", "category": "Shoes", "price": 2499.0, "size": "UK-9", "stock": 10},
    {"id": 4, "name": "Silk Scarf", "category": "Accessories", "price": 899.0, "size": "Free", "stock": 0},
]
wishlist_db = []
orders_db = []

# --- HELPER FUNCTIONS ---
def find_product(pid: int):
    return next((p for p in fashion_db if p["id"] == pid), None)

# ==========================================
# PHASE 5: ADVANCED (MOVED UP TO FIX 422 ERROR)
# ==========================================

@app.get("/products/search") # Q18: Keyword Search
def search_fashion(keyword: str):
    results = [p for p in fashion_db if keyword.lower() in p['name'].lower()]
    return {"results": results}

@app.get("/products/sort") # Q19: Sorting
def sort_fashion(order: str = "asc"):
    rev = (order.lower() == "desc")
    return sorted(fashion_db, key=lambda p: p['price'], reverse=rev)

@app.get("/products/browse") # Q20: Combined Browse
def browse_fashion(keyword: Optional[str] = None, page: int = 1, limit: int = 2):
    results = fashion_db
    if keyword:
        results = [p for p in results if keyword.lower() in p['name'].lower()]
    start = (page - 1) * limit
    return {"data": results[start : start + limit], "page": page, "total": len(results)}

# ==========================================
# PHASE 1 & 2: GET & POST (Q1 - Q8)
# ==========================================

@app.get("/") # Q1: Home
def home():
    return {"message": "Welcome to Fashion Store API", "date": datetime.now()}

@app.get("/products") # Q2: List All
def list_products():
    return fashion_db

@app.get("/products/summary") # Q3: Summary
def get_inventory_summary():
    return {
        "total_items": len(fashion_db),
        "out_of_stock": len([p for p in fashion_db if p['stock'] == 0]),
        "categories": list(set(p['category'] for p in fashion_db))
    }

@app.get("/products/{product_id}") # Q4: Get by ID (NOW BELOW STATIC ROUTES)
def get_product(product_id: int):
    product = find_product(product_id)
    if not product: raise HTTPException(status_code=404)
    return product

# ... (Keep the rest of your CRUD, Workflow, and Order routes below this) ...

@app.post("/products", status_code=201) # Q5: Create Product
def create_product(product: Product):
    fashion_db.append(product.dict())
    return {"message": "Product added", "product": product}

@app.post("/wishlist") # Q7: Wishlist
def add_to_wishlist(product_id: int):
    product = find_product(product_id)
    if product:
        wishlist_db.append(product)
        return {"message": "Added to wishlist"}
    raise HTTPException(status_code=404, detail="Product not found")

@app.get("/products/{product_id}/discount") # Q8: Discount Helper
def get_discounted_price(product_id: int, percent: float = 10.0):
    product = find_product(product_id)
    if not product: raise HTTPException(status_code=404)
    discounted = product['price'] * (1 - percent/100)
    return {"original": product['price'], "discounted": discounted}

@app.get("/products/{product_id}") # Q4: Get by ID (VARIABLE ROUTE LAST)
def get_product(product_id: int):
    product = find_product(product_id)
    if not product: raise HTTPException(status_code=404)
    return product

# ==========================================
# PHASE 3: CRUD OPS (Q9 - Q12)
# ==========================================

@app.put("/products/{product_id}") # Q9: Update Full
def update_product(product_id: int, updated: Product):
    for i, p in enumerate(fashion_db):
        if p["id"] == product_id:
            fashion_db[i] = updated.dict()
            return {"message": "Product updated"}
    raise HTTPException(status_code=404)

@app.patch("/products/{product_id}/stock") # Q10: Patch Stock
def update_stock(product_id: int, new_stock: int = Query(..., ge=0)):
    product = find_product(product_id)
    if not product: raise HTTPException(status_code=404)
    product['stock'] = new_stock
    return {"message": "Stock updated", "current_stock": product['stock']}

@app.delete("/products/cleanup") # Q12: Bulk Delete (FIXED ROUTE)
def delete_out_of_stock():
    global fashion_db
    fashion_db = [p for p in fashion_db if p['stock'] > 0]
    return {"message": "Out of stock items removed"}

@app.delete("/products/{product_id}") # Q11: Delete Single
def delete_product(product_id: int):
    product = find_product(product_id)
    if not product: raise HTTPException(status_code=404)
    fashion_db.remove(product)
    return {"message": "Product deleted"}

# ==========================================
# PHASE 4: WORKFLOW (Q13 - Q17)
# ==========================================

@app.get("/checkout/check-stock") # Q13: Step 1
def check_stock(pid: int, qty: int):
    product = find_product(pid)
    if not product: raise HTTPException(404)
    available = product['stock'] >= qty
    return {"product": product['name'], "available": available}

@app.post("/checkout/calculate-bill") # Q14: Step 2
def calculate_bill(order: OrderRequest):
    product = find_product(order.product_id)
    if not product: raise HTTPException(404)
    total = product['price'] * order.quantity
    return {"customer": order.customer_name, "total_bill": total, "tax": total * 0.05}

@app.post("/checkout/place-order") # Q15: Step 3
def place_order(order: OrderRequest):
    product = find_product(order.product_id)
    if not product or product['stock'] < order.quantity:
        raise HTTPException(400, detail="Insufficient stock or invalid product")
    
    product['stock'] -= order.quantity
    order_data = {"order_id": len(orders_db)+1, "item": product['name'], "customer": order.customer_name, "status": "Shipped"}
    orders_db.append(order_data)
    return {"message": "Order placed successfully", "order_details": order_data}

@app.get("/orders/history") # Q16: History
def get_orders():
    return orders_db

@app.get("/orders/track/{order_id}") # Q17: Track
def track_order(order_id: int):
    order = next((o for o in orders_db if o["order_id"] == order_id), None)
    return order if order else {"error": "Order ID not found"}

# ==========================================
# PHASE 5: ADVANCED (Q18 - Q20)
# ==========================================

# --- Move this ABOVE @app.get("/products/{product_id}") ---
@app.get("/products/search") # Q18: Keyword Search
def search_fashion(keyword: str):
    """Filters products by name using a keyword."""
    results = [p for p in fashion_db if keyword.lower() in p['name'].lower()]
    
    if not results:
        return {"message": f"No products found matching '{keyword}'", "results": []}
        
    return {"results": results}

@app.get("/products/sort") # Q19: Sorting
def sort_fashion(order: str = "asc"):
    """Sorts products by price in ascending or descending order."""
    rev = (order.lower() == "desc")
    sorted_list = sorted(fashion_db, key=lambda p: p['price'], reverse=rev)
    return sorted_list

@app.get("/products/browse") # Q20: Combined Browse
def browse_fashion(
    keyword: Optional[str] = None, 
    page: int = 1, 
    limit: int = 2
):
    """Combined search (name/category), pagination, and limiting."""
    results = fashion_db
    
    if keyword:
        # UPDATED: This checks BOTH the name and the category for the keyword
        results = [p for p in results if 
                   keyword.lower() in p['name'].lower() or 
                   keyword.lower() in p['category'].lower()]
    
    # 2. Handle Pagination logic
    start = (page - 1) * limit
    end = start + limit
    
    return {
        "data": results[start : end],
        "page": page,
        "limit": limit,
        "total": len(results)
    }