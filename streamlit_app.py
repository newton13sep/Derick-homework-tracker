import streamlit as st
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, text

st.set_page_config(page_title="Derick's Homework Tracker", page_icon="📚", layout="wide")

SHEET_ID = "1tEVdG5jE_kGdlaOHJsCtzXgpOTDDRu3tgs2Yfgyrtz0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

STATUS_OPTIONS = ["Not started", "In progress", "Completed", "Waiting for clarification"]

SUBJECT_ICONS = {
    "Mathematics": "🔢", "English I": "📖", "English II": "📖",
    "Hindi(II LANGUAGE)": "🕉️", "Chemistry": "🧪", "Physics": "⚛️",
    "Biology": "🌿", "GEOGRAPHY": "🌍", "HISTORY and CIVICS": "🏛️",
}

STATUS_STYLE = {
    "Not started": ("🔴", "#e74c3c"),
    "In progress": ("🟡", "#f39c12"),
    "Completed": ("🟢", "#27ae60"),
    "Waiting for clarification": ("🔵", "#3498db"),
}


# --- Database connection ---
@st.cache_resource
def get_engine():
    return create_engine(st.secrets["DB_URL"], pool_pre_ping=True)


def load_saved_status():
    """Read all saved status/comments from Supabase into a dict."""
    engine = get_engine()
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT assignment_key, status, comments FROM homework_status")).fetchall()
    return {r[0]: {"status": r[1], "comments": r[2]} for r in rows}


def save_status(key, status, comments):
    """Insert or update a row in Supabase."""
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO homework_status (assignment_key, status, comments)
            VALUES (:k, :s, :c)
            ON CONFLICT (assignment_key)
            DO UPDATE SET status = :s, comments = :c
        """), {"k": key, "s": status, "c": comments})
        conn.commit()


def make_key(subject, due_date):
    return f"{subject}_{due_date}".replace(" ", "")


def parse_due(due_str):
    try:
        return datetime.strptime(f"{due_str} 2026", "%d %b %Y").date()
    except Exception:
        return None


st.title("📚 Derick's Homework Tracker")

# --- Load homework from sheet ---
try:
    df = pd.read_csv(CSV_URL).fillna("")
except Exception:
    st.error("Could not load homework data.")
    st.stop()

# --- Load saved status from database ---
saved = load_saved_status()

# Build a combined status column: use saved value if it exists, else sheet default
def get_status(row):
    key = make_key(row.iloc[0], row.iloc[2])
    if key in saved:
        return saved[key]["status"]
    return "Not started"

df["display_status"] = df.apply(get_status, axis=1)

# --- Summary dashboard ---
counts = df["display_status"].value_counts()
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
chosen_status = f2.selectbox("Filter by status", ["All statuses"] + STATUS_OPTIONS)

filtered = df.copy()
if chosen_subject != "All subjects":
    filtered = filtered[filtered.iloc[:, 0] == chosen_subject]
if chosen_status != "All statuses":
    filtered = filtered[filtered["display_status"] == chosen_status]

st.write(f"**Showing {len(filtered)} of {len(df)} assignments**")
st.write("---")

today = datetime.now().date()

# --- Group by subject ---
for subject in sorted(filtered.iloc[:, 0].unique().tolist()):
    icon = SUBJECT_ICONS.get(subject, "📚")
    st.header(f"{icon} {subject}")

    subject_rows = filtered[filtered.iloc[:, 0] == subject]

    for index, row in subject_rows.iterrows():
        due_date = row.iloc[2]
        details = row.iloc[3]
        key = make_key(row.iloc[0], due_date)

        current_status = saved.get(key, {}).get("status", "Not started")
        current_comments = saved.get(key, {}).get("comments", "")

        emoji, color = STATUS_STYLE[current_status]
        due = parse_due(due_date)
        overdue = due and due < today and current_status != "Completed"
        due_label = f"🔴 OVERDUE — was due {due_date}" if overdue else f"due {due_date}"

        st.markdown(
            f"<div style='padding:6px 0;'>"
            f"<span style='background:{color};color:white;padding:2px 10px;"
            f"border-radius:12px;font-size:0.8em;'>{emoji} {current_status}</span>"
            f"&nbsp;&nbsp;<b>{due_label}</b></div>",
            unsafe_allow_html=True,
        )

        if details:
            st.write(f"**Details:** {details}")

        colA, colB = st.columns([1, 2])
        new_status = colA.selectbox(
            "Status", STATUS_OPTIONS,
            index=STATUS_OPTIONS.index(current_status),
            key=f"status_{key}",
        )
        new_comments = colB.text_input(
            "Comments", value=current_comments, key=f"comments_{key}",
        )

        # Save if changed
        if new_status != current_status or new_comments != current_comments:
            save_status(key, new_status, new_comments)
            st.rerun()

        st.write("---")