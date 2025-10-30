## Amazon Deals Scraper • Cleaner • Database • API • UI

A small end-to-end project that scrapes Amazon product pages, cleans and normalizes the data, stores it in PostgreSQL, exposes it via a FastAPI service, and visualizes it with a Streamlit app.

### Features
- **Scraping**: Fetches product details (title, brand, price, discount, rating, reviews, image, availability, category) from provided Amazon URLs using ScraperAPI.
- **Cleaning**: Normalizes strings and numbers, parses ratings and prices, computes discount.
- **Storage**: Creates a `products` table and imports cleaned data into PostgreSQL.
- **API**: Query products with filters, sorting, and pagination. “Best deals” endpoint.
- **UI**: Streamlit app to browse and filter products and highlight best deals.

### Project Structure
```text
api/
  main.py                # FastAPI app exposing /products and /best-deals
app/
  app.py                 # Streamlit UI that consumes the API
database/
  integrating.py         # Imports CSV into PostgreSQL (creates table if missing)
  results_cleaned.csv    # Cleaned dataset output
orchestrator/
  pipeline.py            # Runs scraping -> cleaning -> import sequence
processing/
  cleaner.py             # Cleans and normalizes scraped JSON into CSV
  results.json           # Raw scraped results output
scraping/
  scraper.py             # Scrapes product pages via ScraperAPI
  urls.txt               # One Amazon product URL per line
README.md
requirements.txt
venv/                    # (Optional) Python virtual environment
```

### Data Flow
1) `scraping/scraper.py` reads `scraping/urls.txt` → writes raw JSON to `processing/results.json`
2) `processing/cleaner.py` reads JSON → writes cleaned CSV to `database/results_cleaned.csv`
3) `database/integrating.py` reads CSV → upserts rows into PostgreSQL `products` table
4) `api/main.py` serves the data → `app/app.py` (Streamlit) consumes it

---

## Prerequisites
- Python 3.10+ (tested with 3.13)
- PostgreSQL 13+ running locally (or accessible remotely)
- A ScraperAPI key

Optional but recommended:
- A virtual environment (repo includes `venv/`, but you can create your own)

---

## Setup

### 1) Clone and enter the project
```bash
git clone <this-repo-url>
cd "Amazon scrapping"
```

### 2) Create/activate a virtual environment
Use the bundled `venv/` or create a new one.

Activate the existing venv (Linux/macOS):
```bash
source venv/bin/activate
```

Or create a fresh one:
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies
```bash
pip install -r requirements.txt
```

Note: If `psycopg2-binary` raises build issues, install PostgreSQL client headers or use a precompiled wheel appropriate for your platform.

### 4) Configure secrets and connection settings
Edit the following files:

- `scraping/scraper.py`
  - Set `SCRAPERAPI_KEY = "YOUR_KEY"`
  - Optional: adjust `DELAY` to respect rate limits

- `database/integrating.py`
  - Set PostgreSQL connection params: `host`, `database`, `user`, `password`

- `api/main.py`
  - Update `DB_CONFIG` with the same PostgreSQL settings

### 5) Add product URLs to scrape
Add one Amazon product URL per line in `scraping/urls.txt`.

---

## Run the ETL Pipeline (Scrape → Clean → Import)

```bash
python orchestrator/pipeline.py
```

Expected outputs:
- Raw scraped data: `processing/results.json`
- Cleaned CSV: `database/results_cleaned.csv`
- PostgreSQL table `products` (created if missing) and populated rows

If you only want to run individual steps:
```bash
python scraping/scraper.py
python processing/cleaner.py
python database/integrating.py
```

---

## Start the API

```bash
uvicorn api.main:app --reload
```

The API will run on `http://127.0.0.1:8000` by default.

### Endpoints
- `GET /products`
  - Query params (all optional):
    - `category`, `brand` (string, partial matches)
    - `min_price`, `max_price` (float)
    - `min_discount` (float)
    - `min_rating` (float)
    - `sort_by` in {`price`,`discount`,`rating`,`reviews`,`id`} (default `id`)
    - `sort_order` in {`asc`,`desc`} (default `desc`)
    - `page` (int, default 1), `page_size` (int, default 10)

- `GET /best-deals`
  - Query params: `limit` (int, default 10)

Example requests:
```bash
curl "http://127.0.0.1:8000/products?brand=Dreo&min_discount=10&sort_by=discount&sort_order=desc"

curl "http://127.0.0.1:8000/best-deals?limit=5"
```

---

## Start the Streamlit UI

```bash
streamlit run app/app.py
```

By default the UI expects the API at `http://127.0.0.1:8000` (see `app/app.py` → `API_URL`). Use the sidebar to filter by category, brand, price range, discount, rating, and to sort/paginate results. You can also list the “Best Deals”.

---

## Troubleshooting

- **No data returned**: Ensure you ran the pipeline and that `database/results_cleaned.csv` exists and is not empty. Confirm rows are in the `products` table.
- **Database connection errors**: Double-check DB credentials in both `database/integrating.py` and `api/main.py`. Ensure PostgreSQL is running and accessible.
- **Scraping errors or empty fields**: Verify `SCRAPERAPI_KEY` is correct and active. Reduce request rate via `DELAY`. Amazon pages change often—CSS selectors might need updates.
- **psycopg2 build issues**: Install PostgreSQL client libraries or use `psycopg2-binary` wheels suitable for your OS/arch.
- **CORS/UI can’t reach API**: The Streamlit app and API both run locally by default. If you change hosts/ports, update `API_URL` in `app/app.py`.

---

## Notes and Limitations
- Use responsibly and comply with Amazon’s Terms of Service and robots.txt. This project is for educational purposes only.
- Scraping dynamic pages is brittle; selectors and structure can change.
- Respect rate limits and legal constraints when scraping third-party sites.




