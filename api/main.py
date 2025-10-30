from fastapi import FastAPI, Query, HTTPException
from typing import Optional, List
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "host": "localhost",
    "database": "DATABASE_NAME",
    "user": "USERNAME",
    "password": "PASSWORD"
}

app = FastAPI(title="Amazon Products API")

class Product(BaseModel):
    id: int
    category: str
    title: str
    brand: str
    price: Optional[float]
    original_price: Optional[float]
    discount: Optional[float]
    rating: Optional[float]
    reviews: Optional[int]
    product_link: str
    image: Optional[str]
    availability: Optional[str]

def get_connection():
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

# Product search 

@app.get("/products", response_model=List[Product])
def get_products(
    category: Optional[str] = None,
    brand: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_discount: Optional[float] = None,
    min_rating: Optional[float] = None,
    sort_by: Optional[str] = Query("id", regex="^(price|discount|rating|reviews|id)$"),
    sort_order: Optional[str] = Query("desc", regex="^(asc|desc)$"),
    page: int = 1,
    page_size: int = 10
):
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if category:
        query += " AND category ILIKE %s"
        params.append(f"%{category}%")
    if brand:
        query += " AND brand ILIKE %s"
        params.append(f"%{brand}%")
    if min_price is not None:
        query += " AND price >= %s"
        params.append(min_price)
    if max_price is not None:
        query += " AND price <= %s"
        params.append(max_price)
    if min_discount is not None:
        query += " AND discount >= %s"
        params.append(min_discount)
    if min_rating is not None:
        query += " AND rating >= %s"
        params.append(min_rating)

    query += f" ORDER BY {sort_by} {sort_order}"
    offset = (page - 1) * page_size
    query += " LIMIT %s OFFSET %s"
    params.extend([page_size, offset])

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params)
    results = cur.fetchall()
    cur.close()
    conn.close()

    return results

# Best deals 

@app.get("/best-deals", response_model=List[Product])
def best_deals(limit: int = 10):
    query = """
        SELECT * FROM products
        WHERE discount IS NOT NULL AND rating IS NOT NULL
        ORDER BY discount DESC, rating DESC
        LIMIT %s
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, (limit,))
    results = cur.fetchall()
    cur.close()
    conn.close()
    return results
