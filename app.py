import streamlit as st
import sqlite3

st.title("📚 Derick's Homework Tracker")

STATUS_OPTIONS = ["Not started", "In progress", "Completed", "Waiting for clarification"]

connection = sqlite3.connect("homework.db")
cursor = connection.cursor()
cursor.execute("SELECT * FROM assignments")
rows = cursor.fetchall()

st.write(f"Total assignments: {len(rows)}")

for row in rows:
    st.subheader(f"{row[2]} — due {row[4]}")
    st.write(f"**Details:** {row[5]}")

    current_status = row[6]
    # If the status from the sheet isn't one of our known options, default to "Not started"
    if current_status not in STATUS_OPTIONS:
        current_status = "Not started"
    new_status = st.selectbox(
        "Status",
        STATUS_OPTIONS,
        index=STATUS_OPTIONS.index(current_status),
        key=f"status_{row[0]}"
    )

    if new_status != current_status:
        cursor.execute(
            "UPDATE assignments SET status = ? WHERE id = ?",
            (new_status, row[0])
        )
        connection.commit()
        st.success(f"Status updated to {new_status}!")
    current_comments = row[7] if row[7] else ""
    new_comments = st.text_input(
        "Comments",
        value=current_comments,
        key=f"comments_{row[0]}"
    )

    if new_comments != current_comments:
        cursor.execute(
            "UPDATE assignments SET comments = ? WHERE id = ?",
            (new_comments, row[0])
        )
        connection.commit()
        st.success("Comment saved!")

    st.write("---")

connection.close()