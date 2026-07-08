import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Derick's Homework Tracker", page_icon="📚", layout="wide")

SHEET_ID = "1tEVdG5jE_kGdlaOHJsCtzXgpOTDDRu3tgs2Yfgyrtz0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

STATUS_OPTIONS = ["Not started", "In progress", "Completed", "Waiting for clarification"]

# Subject icons
SUBJECT_ICONS = {
    "Mathematics": "🔢", "English I": "📖", "English II": "📖",
    "Hindi(II LANGUAGE)": "🕉️", "Chemistry": "🧪", "Physics": "⚛️",
    "Biology": "🌿", "GEOGRAPHY": "🌍", "HISTORY and CIVICS": "🏛️",
}

# Status colors and emoji
STATUS_STYLE = {
    "Not started": ("🔴", "#e74c3c"),
    "In progress": ("🟡", "#f39c12"),
    "Completed": ("🟢", "#27ae60"),
    "Waiting for clarification": ("🔵", "#3498db"),
}


def normalize_status(raw):
    """Map messy sheet values to our clean options."""
    if raw in STATUS_OPTIONS:
        return raw
    low = str(raw).lower().replace(" ", "")
    if "progress" in low:
        return "In progress"
    if "complet" in low or "compet" in low:
        return "Completed"
    if "wait" in low or "clarif" in low:
        return "Waiting for clarification"
    return "Not started"


def parse_due(due_str):
    """Turn '09 Jul' into a date this year for overdue checks."""
    try:
        return datetime.strptime(f"{due_str} 2026", "%d %b %Y").date()
    except Exception:
        return None


st.title("📚 Derick's Homework Tracker")

# --- Load data ---
try:
    df = pd.read_csv(CSV_URL).fillna("")
except Exception:
    st.error("Could not load homework data.")
    st.stop()

# Normalize statuses into a clean column
df["clean_status"] = df.iloc[:, 4].apply(normalize_status)

# --- Summary dashboard ---
counts = df["clean_status"].value_counts()
c1, c2, c3, c4 = st.columns(4)
c1.metric("🔴 Not started", int(counts.get("Not started", 0)))
c2.metric("🟡 In progress", int(counts.get("In progress", 0)))
c3.metric("🟢 Completed", int(counts.get("Completed", 0)))
c4.metric("🔵 Waiting", int(counts.get("Waiting for clarification", 0)))

st.write("---")

# --- Filters ---
f1, f2 = st.columns(2)
subjects = ["All subjects"] + sorted(df.iloc[:, 0].unique().tolist())
chosen_subject = f1.selectbox("Filter by subject", subjects)
status_filter = ["All statuses"] + STATUS_OPTIONS
chosen_status = f2.selectbox("Filter by status", status_filter)

# Apply filters
filtered = df.copy()
if chosen_subject != "All subjects":
    filtered = filtered[filtered.iloc[:, 0] == chosen_subject]
if chosen_status != "All statuses":
    filtered = filtered[filtered["clean_status"] == chosen_status]

st.write(f"**Showing {len(filtered)} of {len(df)} assignments**")
st.write("---")

# --- Group by subject ---
today = datetime.now().date()

for subject in sorted(filtered.iloc[:, 0].unique().tolist()):
    icon = SUBJECT_ICONS.get(subject, "📚")
    st.header(f"{icon} {subject}")

    subject_rows = filtered[filtered.iloc[:, 0] == subject]

    for index, row in subject_rows.iterrows():
        due_date = row.iloc[2]
        details = row.iloc[3]
        status = row["clean_status"]
        emoji, color = STATUS_STYLE[status]

        # Overdue check
        due = parse_due(due_date)
        overdue = due and due < today and status != "Completed"
        due_label = f"🔴 OVERDUE — was due {due_date}" if overdue else f"due {due_date}"

        # Card header with status badge
        st.markdown(
            f"<div style='padding:6px 0;'>"
            f"<span style='background:{color};color:white;padding:2px 10px;"
            f"border-radius:12px;font-size:0.8em;'>{emoji} {status}</span>"
            f"&nbsp;&nbsp;<b>{due_label}</b></div>",
            unsafe_allow_html=True,
        )

        if details:
            st.write(f"**Details:** {details}")

        colA, colB = st.columns([1, 2])
        colA.selectbox(
            "Status", STATUS_OPTIONS,
            index=STATUS_OPTIONS.index(status),
            key=f"status_{index}",
        )
        colB.text_input("Comments", key=f"comments_{index}")
        st.write("---")