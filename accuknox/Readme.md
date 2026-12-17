This repo has 3 small Python scripts. Each one reads data, cleans it, and then stores it or shows it.

Files
task1_books.py - get books from an API and save them in SQLite
task2_scores.py - get student scores from an API, find the average, draw a bar chart
task3_csv_import.py - read users from a CSV file and save them in SQLite
users.csv - sample data for Task 3
students.json - sample data for Task 2 (also hosted on GitHub)
requirements.txt - libraries needed
scores_chart.png - chart made by Task 2
Setup
Python 3 is needed.
Install libraries:
pip install -r requirements.txt
SQLite, csv and re come with Python. No install needed.
Task 1: API data to SQLite

What it does

Gets a list of books from the Open Library API.
Keeps only 3 fields: title, author, first publish year.
Saves them in a SQLite table books.
Prints all rows from the table.

How to run

python task1_books.py

How it works

fetch_books() calls the API with requests.
parse_books() cleans the data. A book with no title is skipped. A missing author becomes "Unknown". A missing year is stored as NULL.
init_db() creates the table. UNIQUE(title, author) stops repeated books.
save_books() uses INSERT OR IGNORE with ? placeholders.
closing() makes sure the database connection is closed.

Problems we faced and how we fixed them

Indentation error.
Problem: some def lines had extra spaces, so Python could not read the file.
Fix: all def lines start at the left edge. Code inside a function uses 4 spaces.
DB was not defined.
Problem: the file name constant was missing.
Fix: added DB = "books.db" at the top.
API timeout.
Problem: Open Library was slow and the request timed out after 10 seconds.
Fix: timeout increased to 30 seconds, retry up to 3 times, added a User-Agent header, and reduced the limit to 10 books.
Duplicates on a second run.
Fix: UNIQUE(title, author) plus INSERT OR IGNORE. Year is not part of UNIQUE because NULL values are never equal in SQLite, so books with no year would be saved again.

Known limits

Only the first author of each book is saved.
Search word (python) and limit (10) are written in the code.
Retry waits a fixed 2 seconds. It does not wait longer after each failure.
Task 2: Student scores, average and bar chart

What it does

Gets student data (name and score) from an API.
Removes bad rows.
Calculates the average score.
Draws a bar chart with a red line for the average.
Saves the chart as scores_chart.png and also shows it.

Data source

No standard public API gives student scores.
So I made my own students.json and hosted it on GitHub.
The script fetches it over HTTP with requests, like any REST API.
The file has 2 bad rows on purpose ("abc" and null) to test error handling.

How to run

python task2_scores.py
Close the chart window to let the script finish.

How it works

fetch_students() gets the JSON and checks that it is a list.
clean_students() skips rows with no name, a non-number score, or a score outside 0 to 100.
calculate_average() finds the average of the good rows only.
draw_chart() makes the chart with title, axis names, and the average line.
savefig is called before show. Otherwise the saved image is blank.

Problems we faced and how we fixed them

Wrong URL.
Problem: I first used the GitHub API URL (api.github.com/repos/.../contents/...). It does not return the file. It returns information about the file, with the content encoded.
Error seen: Expecting value: line 7 column 1.
Fix: use the raw URL (raw.githubusercontent.com/.../students.json).
Bad rows in the data.
Fix: float() inside try/except, and a 0 to 100 range check. Bad rows are printed and skipped.
Empty data would crash the average (division by zero).
Fix: main() stops with "No valid data." before calculating.
API returning the wrong shape.
Fix: added a check that the response is a list.

Result

Valid students: 6
Average score: 74.67 (fill in your own number if you changed the data)

Known limits

No retry logic in this script.
Score range is fixed at 0 to 100.
Task 3: CSV to SQLite

What it does

Reads users.csv (columns: name, email).
Skips bad rows and prints why.
Saves good rows in a SQLite table users.
Prints a summary and the full table.

How to run

python task3_csv_import.py

How it works

read_users() uses csv.DictReader. It checks the header, then checks each row.
A row is bad if the name is empty or the email does not look like an email.
Emails are changed to lowercase, so AARAV@example.com and aarav@example.com count as the same.
init_db() creates the table with email UNIQUE.
save_users() inserts one row at a time with INSERT OR IGNORE and ? placeholders. It counts how many were really inserted.
closing() closes the database connection.

Problems we faced and how we fixed them

Duplicate emails with different capital letters.
Problem: SQLite UNIQUE is case sensitive.
Fix: lowercase the email before saving.
Excel hidden marker in CSV files.
Problem: the first column name can become \ufeffname.
Fix: open the file with encoding="utf-8-sig".
Wrong line breaks on Windows.
Fix: open the file with newline="".
Knowing how many rows were ignored.
Problem: executemany cannot tell which rows were ignored.
Fix: a loop with cursor.rowcount.
Unsafe input.
A CSV file is untrusted data. Every value goes in through ? placeholders, so text like '); DROP TABLE users;-- is saved as plain text and does nothing.

Result on my users.csv

Inserted: 11
Bad rows skipped: 3 (missing email, email without @, missing name)
Total in table: 11

Known limits

The email check is basic. It catches obvious mistakes, not every invalid email.
Names are not checked for length or odd characters.
If two rows have the same email, the first one is kept.
The database file is not encrypted and has no access control.