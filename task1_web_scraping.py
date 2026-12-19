import requests
from bs4 import BeautifulSoup
import pandas as pd

base_url = "https://books.toscrape.com/catalogue/page-{}.html"
rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
records = []

# Scrape the first 5 pages (100 books)
for page in range(1, 6):
    url = base_url.format(page)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        response.encoding = "utf-8"
    except requests.RequestException as exc:
        print(f"Skipping page {page}: {exc}")
        continue

    soup = BeautifulSoup(response.text, "html.parser")
    books = soup.find_all("article", class_="product_pod")

    for book in books:
        title = book.h3.a["title"].strip()
        price_raw = book.find("p", class_="price_color").text
        price_clean = price_raw.replace("Â", "").replace("£", "").strip()
        price_gbp = float(price_clean)

        rating_classes = book.p.get("class", [])
        rating_word = rating_classes[1] if len(rating_classes) > 1 else ""
        rating = rating_map.get(rating_word, 0)

        availability_el = book.find("p", class_="instock availability")
        availability = availability_el.text.strip() if availability_el else "Unknown"

        records.append({
            "Title": title,
            "Price_GBP": price_gbp,
            "Rating": rating,
            "Availability": availability
        })

df = pd.DataFrame(records)
output_file = "scraped_books.csv"
df.to_csv(output_file, index=False, encoding="utf-8")

print(f"Saved {len(df)} rows to {output_file}")
print(df.head())
