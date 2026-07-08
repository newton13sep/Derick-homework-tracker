import csv
import io
import sqlite3
import requests

SHEET_ID = "1tEVdG5jE_kGdlaOHJsCtzXgpOTDDRu3tgs2Yfgyrtz0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"


def fetch_sheet_rows():
    response = requests.get(CSV_URL)
    response.raise_for_status()
    # Parse the CSV text into rows
    reader = csv.reader(io.StringIO(response.text))
    rows = list(reader)
    return rows


def save_to_database(rows):
    connection = sqlite3.connect("homework.db")
    cursor = connection.cursor()

    added = 0
    # Skip row 0 (the header), process the rest
    for row in rows[1:]:
        if len(row) < 5:
            continue  # skip incomplete rows

        subject = row[0].strip()
        assignment_date = row[1].strip()
        due_date = row[2].strip()
        details = row[3].strip()
        status = row[4].strip() if row[4].strip() else "Not started"

        # Build a unique ID from the content (since the sheet has no assignment_id)
        made_id = f"{subject}_{assignment_date}_{due_date}".replace(" ", "")

        cursor.execute("""
            INSERT OR IGNORE INTO assignments
            (assignment_id, subject, assignment_date, due_date, details, status, comments, accountable)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (made_id, subject, assignment_date, due_date, details, status, "", ""))

        if cursor.rowcount > 0:
            added += 1

    connection.commit()
    connection.close()
    return added


if __name__ == "__main__":
    print("Fetching sheet...")
    rows = fetch_sheet_rows()
    print(f"Got {len(rows)} rows (including header).")

    added = save_to_database(rows)
    print(f"Added {added} new assignments to the database.")