import json
import pandas as pd
def clean_product(p):
    def parse_price(price_str):
        if not price_str:
            return None
        try:
            return float(price_str.replace("$", "").replace(",", "").strip())
        except:
            return None

    def parse_rating(rating_str):
        if not rating_str:
            return None
        try:
            return float(rating_str.split()[0])
        except:
            return None

    cleaned = {
        "category": p.get("category") or "Unknown",
        "title": p.get("title") or "Unknown",
        "brand": p.get("brand") or "Unknown",
        "price": parse_price(p.get("price")),
        "original_price": parse_price(p.get("original_price")),
        "discount": p.get("discount") or 0,
        "rating": parse_rating(p.get("rating")),
        "reviews": p.get("reviews") or 0,
        "product_link": p.get("product_link"),
        "image": p.get("image"),
        "availability": p.get("availability") or "Unknown"
    }
    return cleaned
try:
    with open("processing/results.json") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = []
except FileNotFoundError:
    data = []

cleaned_data = [clean_product(p) for p in data]

df = pd.DataFrame(cleaned_data)

df.to_csv("database/results_cleaned.csv", index=False)
print("✅ Data cleaned and saved to results_cleaned.csv")

