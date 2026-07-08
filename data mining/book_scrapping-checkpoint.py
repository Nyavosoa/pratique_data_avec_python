sfrom bs4 import BeautifulSoup
import requests
import pandas as pd

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:144.0) Gecko/20100101 Firefox/144.0"
}

url = "https://books.toscrape.com/index.html"
base_url = "https://books.toscrape.com/"

main_doc = requests.get(url, headers).text

main_soup = BeautifulSoup(main_doc, "lxml")




def get_books_info(books_wrapper: list, category: str) -> list:
    books = []

    rating_map = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }

    for book in books_wrapper:
        title = book.h3.a["title"]

        price_text = book.find("p", class_="price_color").text.strip()
        price = float(price_text[2:])

        stock_text = book.find("p", class_="availability").text.strip()
        in_stock = "In stock" in stock_text

        # ⭐ Extract rating
        rating_class = book.find("p", class_="star-rating")["class"][1]
        rating = rating_map.get(rating_class, 0)

        books.append({
            "category": category,
            "title": title,
            "price": price,
            "in_stock": in_stock,
            "rating": rating
        })

    return books


def get_links(soup: BeautifulSoup):
    categories_wrapper = soup.find("ul", {"class": "nav nav-list"})
    categories_wrapper = categories_wrapper.select("ul > li")

    categories = []

    for categorie in categories_wrapper:
        category_name = str(categorie.a.text)
        category_name = category_name.replace(" ", "")
        category_name = category_name.replace("\n", "")
        category_link = categorie.a["href"]
        categories.append({"name": category_name, "link": category_link.replace("index.html", "")})

    return categories


categories = get_links(main_soup)
categories = categories[1:]

overal_books = []

for category in categories:

    page = 1

    empty_count = 0
    max_empty = 2

    while empty_count < max_empty:

        current_page = "index.html" if page == 1 else f"page-{page}.html"

        current_url = base_url + category["link"] + current_page
        
        try:
            doc = requests.get(current_url, headers)
        except:
            print(f"error getting: {current_url}")


        if doc.status_code == 404:
            empty_count += 1
            continue

        soup = BeautifulSoup(doc.text, "lxml")

        books_wrapper = soup.select("article.product_pod")


        print("getting: ", current_url)

        books = get_books_info(books_wrapper, category["name"])
        
        overal_books += books
        page += 1



        
df = pd.DataFrame(overal_books)

df.to_csv("books.csv", index=False, encoding="utf-8")

print("Saved to books.csv successfully.")







