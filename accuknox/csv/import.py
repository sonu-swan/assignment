import csv
import re
import sqlite3
from contextlib import closing

CSV_FILE = "users.csv"
DB = "users.db"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

#read users from CSV file, sanitize and clean the data, remove bad rows, and return a list of tuples (name, email)
def read_users(path):
    users = []
    bad = 0
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not {"name", "email"} <= set(reader.fieldnames):
                print("CSV must have columns: name, email")
                return [], 0
            for line_no, row in enumerate(reader, start=2):
                name = (row.get("name") or "").strip()
                email = (row.get("email") or "").strip().lower()
                if not name or not EMAIL_RE.match(email):
                    print(f"Line {line_no}: skipped bad row {row}")
                    bad += 1
                    continue
                users.append((name, email))
    except FileNotFoundError:
        print("file nahi mila:", path)
    except (OSError, csv.Error) as e:
        print("csv nahi padh sakta:", e)
    return users, bad

#initialize the database and create the users table if it doesn't exist
def init_db(conn):
    conn.execute("""
       create table if not exists users (
           id integer primary key autoincrement,
              name text not null,
                email text not null unique
         )
    """)
#users ko save krega dupicate remove krega or number of rows return krega
def save_users(conn, users):
    inserted = 0
    for user in users:
        cur = conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", user
        )
        inserted += cur.rowcount
    conn.commit()
    return inserted

#show all users in the database
def show_users(conn):
    rows = conn.execute("SELECT id, name, email FROM users").fetchall()
    for r in rows:
        print(r)
    print(f"Total in table: {len(rows)} users")

#main function to read users from CSV, clean, save to database and show users
def main():
    users, bad = read_users(CSV_FILE)
    if not users:
        print("No valid users to save.")
        return
    with closing(sqlite3.connect(DB)) as conn:
        init_db(conn)
        inserted = save_users(conn, users)
        print(f"Inserted: {inserted} | Duplicates ignored karo: {len(users) - inserted} | Bad rows skipped karo: {bad}")
        show_users(conn)


if __name__ == "__main__":
    main()