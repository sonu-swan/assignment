import sqlite3
import requests
from contextlib import closing

URL = "https://openlibrary.org/search.json"
DB = "books.db"

#books ko fetch krega openlibrary se, agar 3 attempts me fail hua to empty list return krega
def fetch_books():
    headers = {"User-Agent": "accuknox-assignment (sonupaswan9511@gmail.com)"}
    for attempt in range(1, 4):
        try:
            r = requests.get(
                URL,
                params={
                    "q": "python",
                    "limit": 10,
                    "fields": "title,author_name,first_publish_year",
                },
                headers=headers,
                timeout=30,
            )
            r.raise_for_status()
            return r.json().get("docs", [])
        except requests.RequestException as e:
            print(f"Attempt {attempt} failed:", e)
            time.sleep(2)
    return []

#books ko parse krega aur title, author, year ke tuples ki list return krega
def parse_books(docs):
    books = []
    for d in docs:
        title = d.get("title")
        if not title:
            continue
        authors = d.get("author_name") or ["Unknown"]
        books.append((title, authors[0], d.get("first_publish_year")))
    return books

#database ko initialize krega aur books table create krega agar exist nahi karta
def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER,
            UNIQUE(title, author)
        )
    """)

#books ko save krega database me, duplicate remove krega aur number of rows return krega
def save_books(conn, books):
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, year) VALUES (?, ?, ?)",
        books,
    )
    conn.commit()

#books ko show krega database me
def show_books(conn):
    rows = conn.execute("SELECT id, title, author, year FROM books").fetchall()
    for r in rows:
        print(r)
    print(f"Total: {len(rows)} books")

#main function to fetch books from openlibrary, parse, save to database and show books
def main():
    docs = fetch_books()
    books = parse_books(docs)
    if not books:
        print("No data to save.")
        return
    with closing(sqlite3.connect(DB)) as conn:
        init_db(conn)
        save_books(conn, books)
        show_books(conn)


if __name__ == "__main__":
    main()