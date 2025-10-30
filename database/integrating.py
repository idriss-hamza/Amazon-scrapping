import pandas as pd
import psycopg2

try:
    df = pd.read_csv("database/results_cleaned.csv")
except pd.errors.EmptyDataError:
    print("⚠️ CSV file is empty. No data to process.")
    df = pd.DataFrame()

conn = psycopg2.connect(
    host="localhost",     
    database="DATABASE_NAME",  
    user="USERNAME",
    password="PASSWORD"
)
cur = conn.cursor()

create_table = """
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    category TEXT,
    title TEXT,
    brand TEXT,
    price NUMERIC,
    original_price NUMERIC,
    discount NUMERIC,
    rating NUMERIC,
    reviews INTEGER,
    product_link TEXT,
    image TEXT,
    availability TEXT
);
"""
cur.execute(create_table)
conn.commit()

for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO products (
            category, title, brand, price, original_price, discount,
            rating, reviews, product_link, image, availability
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            row['category'], row['title'], row['brand'], row['price'],
            row['original_price'], row['discount'], row['rating'],
            row['reviews'], row['product_link'], row['image'], row['availability']
        )
    )

conn.commit()
cur.close()
conn.close()
print("✅ CSV imported into PostgreSQL successfully")
