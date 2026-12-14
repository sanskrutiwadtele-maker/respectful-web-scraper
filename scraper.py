import requests
import csv
import re
from bs4 import BeautifulSoup
from collections import defaultdict

# ----------------------------------
# 1. WEBSITE DETAILS
# ----------------------------------

URL = "https://edvyro.in/datasets/source-materials/book-catalogue-practice.html"

headers = {
    "User-Agent": "Mozilla/5.0"
}

# ----------------------------------
# 2. DOWNLOAD WEBSITE
# ----------------------------------

try:
    response = requests.get(
        URL,
        headers=headers,
        timeout=(10, 60)
    )

    response.raise_for_status()
    print("Website downloaded successfully!")

except requests.exceptions.RequestException as error:
    print("Connection error:", error)
    raise SystemExit

# ----------------------------------
# 3. PARSE HTML
# ----------------------------------

soup = BeautifulSoup(response.text, "html.parser")

print("Page Title:", soup.title.get_text(strip=True))

# ----------------------------------
# 4. FIND BOOKS
# ----------------------------------

books = soup.select(".book")

print("\nTotal Books Found:", len(books))

book_data = []

# ----------------------------------
# 5. EXTRACT BOOK DETAILS
# ----------------------------------

for number, book in enumerate(books, start=1):

    def get_text(selector):
        tag = book.select_one(selector)
        return tag.get_text(" ", strip=True) if tag else ""

    details = {
        "Title": get_text("h2, h3"),
        "Author": get_text(".author"),
        "Category": get_text(".category"),
        "Price": get_text(".price"),
        "Rating": get_text(".rating"),
        "Stock status": get_text(".stock"),
        "Page count": get_text(".pages")
    }

    book_data.append(details)

    print("\nBOOK", number)

    for key, value in details.items():
        print(key + ":", value if value else "Not available")

# ----------------------------------
# 6. SAVE BOOKS TO CSV
# ----------------------------------

fieldnames = [
    "Title",
    "Author",
    "Category",
    "Price",
    "Rating",
    "Stock status",
    "Page count"
]

if book_data:

    with open(
        "books.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(book_data)

    print("\nCSV file saved successfully!")
    print("Total records saved:", len(book_data))

else:
    print("No books found.")
    raise SystemExit

# ----------------------------------
# 7. CONVERT VALUES INTO NUMBERS
# ----------------------------------

def get_number(value):

    match = re.search(r"\d+(?:\.\d+)?", value.replace(",", ""))

    if match:
        return float(match.group())

    return None

# ----------------------------------
# 8. AVERAGE PRICE PER CATEGORY
# ----------------------------------

category_prices = defaultdict(list)

for book in book_data:

    category = book["Category"]
    price = get_number(book["Price"])

    if category and price is not None:
        category_prices[category].append(price)

print("\nAVERAGE PRICE PER CATEGORY")

for category, prices in sorted(category_prices.items()):

    average = sum(prices) / len(prices)

    print(category, ":", round(average, 2))

# ----------------------------------
# 9. TOP 5 HIGHEST-RATED BOOKS IN STOCK
# ----------------------------------

in_stock_books = []

for book in book_data:

    stock = book["Stock status"].lower()
    rating = get_number(book["Rating"])

    is_in_stock = (
        "in stock" in stock
        or "available" in stock
    ) and "out of stock" not in stock

    if is_in_stock and rating is not None:

        in_stock_books.append((rating, book))

in_stock_books.sort(
    key=lambda item: item[0],
    reverse=True
)

print("\nTOP 5 HIGHEST-RATED BOOKS IN STOCK")

for rating, book in in_stock_books[:5]:

    print(
        book["Title"],
        "| Rating:", rating,
        "| Price:", book["Price"]
    )

print("\nSCRAPING AND ANALYSIS COMPLETED!")