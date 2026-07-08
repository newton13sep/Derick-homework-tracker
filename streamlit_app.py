import streamlit as st
import pandas as pd

st.set_page_config(page_title="Derick's Homework Tracker", page_icon="📚")

SHEET_ID = "1tEVdG5jE_kGdlaOHJsCtzXgpOTDDRu3tgs2Yfgyrtz0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

st.title("📚 Derick's Homework Tracker")

# Load homework live from the Google Sheet
try:
    df = pd.read_csv(CSV_URL)
    df = df.fillna("")  # replace blank cells with empty text
except Exception as e:
    st.error("Could not load homework data.")
    st.stop()

st.write(f"**Total assignments:** {len(df)}")

STATUS_OPTIONS = ["Not started", "In progress", "Completed", "Waiting for clarification"]

# Show each assignment as a card
for index, row in df.iterrows():
    subject = row.iloc[0]
    assignment_date = row.iloc[1]
    due_date = row.iloc[2]
    details = row.iloc[3]
    status = row.iloc[4] if len(row) > 4 else ""

    st.subheader(f"{subject} — due {due_date}")
    if details:
        st.write(f"**Details:** {details}")

    # Normalize messy status values
    clean_status = status if status in STATUS_OPTIONS else "Not started"
    st.selectbox(
        "Status",
        STATUS_OPTIONS,
        index=STATUS_OPTIONS.index(clean_status),
        key=f"status_{index}"
    )
    st.text_input("Comments", key=f"comments_{index}")
    st.write("---")