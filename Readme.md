# 📚 Derick's Homework Tracker

A full-stack Python web application that tracks school homework assignments, letting a student update completion status and add comments — turning a passive school portal into an active accountability tool.

## What it does

The school portal only *shows* homework; it can't track progress. This app pulls homework data into a database and lets the student:
- See all assignments with subject, dates, and details
- Update status (Not started / In progress / Completed / Waiting for clarification)
- Add comments on each assignment

## Tech stack

- **Frontend & Backend:** Streamlit (Python)
- **Database:** SQLite
- **Data ingestion:** Google Sheets CSV export via the `requests` library

## Architecture
```
School Portal → Google Apps Script (login + scrape) → Google Sheet
    → Python (sheet_reader.py) → SQLite database → Streamlit app → Browser
```
## Files

- `create_database.py` — sets up the SQLite database and table schema
- `sheet_reader.py` — fetches homework from Google Sheets and loads it into the database
- `app.py` — the Streamlit web application
- `add_test_data.py` — inserts sample data for testing
- `view_data.py` — utility to inspect database contents

## How to run

​```bash
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
python3 create_database.py
python3 sheet_reader.py
streamlit run app.py
​```

## Known limitations / next steps

- **Direct portal scraping** (`scraper.py`) is partially implemented. The login handshake succeeds (credentials accepted, session cookie set) but the OAuth/SSO flow doesn't fully complete for a scripted client. Current workaround: a Google Apps Script handles login and writes to a Google Sheet, which this app reads.
- Some Hindi text shows character-encoding artifacts (UTF-8/Latin-1 mismatch) from the source sheet.
- Deployment to a cloud host (Render / Railway) is planned.

## Author

Newton Paul