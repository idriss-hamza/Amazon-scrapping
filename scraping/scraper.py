import time
from bs4 import BeautifulSoup
import json
import requests

SCRAPERAPI_KEY = "API_KEY_HERE"  
DELAY = 4  

headers = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; IdrissBot/1.0; +https://idriss-hamza.me)"
    )
}

def safe_select(soup, selector, attr=None):
    el = soup.select_one(selector)
    if not el:
        return None
    return el.get(attr) if attr else el.get_text(strip=True)

def fetch_with_scraperapi(url):
    params = {
        "api_key": SCRAPERAPI_KEY,
        "url": url,
        "render": "true"  
    }
    resp = requests.get("http://api.scraperapi.com", params=params, headers=headers, timeout=30)
    if resp.status_code != 200:
        print(f"⚠️ Failed to fetch via ScraperAPI: {url} ({resp.status_code})")
        return None
    return resp.text

def scrape_product(url):
    time.sleep(DELAY)  
    html = fetch_with_scraperapi(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    title = safe_select(soup, "#productTitle")
    brand = safe_select(soup, "#bylineInfo")
    price = safe_select(soup, ".a-price .a-offscreen")
    original_price = safe_select(soup, ".a-price.a-text-price .a-offscreen")
    rating = safe_select(soup, "i.a-icon-star span.a-icon-alt")
    reviews = safe_select(soup, "#acrCustomerReviewText")
    image = safe_select(soup, "#imgTagWrapperId img", "src")
    availability = safe_select(soup, "#availability span")
    category = safe_select(soup, "#nav-subnav .nav-a-content")

    discount = None
    if price and original_price:
        try:
            p = float(price.replace("$", "").replace(",", ""))
            op = float(original_price.replace("$", "").replace(",", ""))
            discount = ((op - p) * 100 )/ op
        except ValueError:
            pass

    if reviews:
        try:
            reviews = int(reviews.split()[0].replace(",", ""))
        except ValueError:
            reviews = None

    product = {
        "category": category,
        "title": title,
        "brand": brand,
        "price": price,
        "original_price": original_price,
        "discount": discount,
        "rating": rating,
        "reviews": reviews,
        "product_link": url,
        "image": image,
        "availability": availability,
    }

    print(f"✅ Scraped: {title or 'Unknown Product'}")
    return product

if __name__ == "__main__":
    with open("scraping/urls.txt") as f:
        urls = [line.strip() for line in f if line.strip()]

    results = []
    for url in urls:
        try:
            product = scrape_product(url)
            if product:
                results.append(product)
        except Exception as e:
            print(f"⚠️ Error scraping {url}: {e}")

    with open("processing/results.json", "w") as f:
        json.dump(results, f, indent=2)
