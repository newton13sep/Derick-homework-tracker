import sqlite3

connection = sqlite3.connect("homework.db")
cursor = connection.cursor()

test_assignments = [
    ("HW001", "Mathematics", "05 Jul", "09 Jul", "Complete Exercise 2-A and 2-B", "Not started", "", "Derick"),
    ("HW002", "English I", "05 Jul", "10 Jul", "Read chapter 2 and learn word meanings", "In progress", "Started reading", "Derick"),
    ("HW003", "Hindi(II LANGUAGE)", "06 Jul", "12 Jul", "Write Paryayvachi shabd in grammar notebook", "Completed", "Done and checked", "Newton"),
]

cursor.executemany("""
INSERT OR IGNORE INTO assignments
(assignment_id, subject, assignment_date, due_date, details, status, comments, accountable)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", test_assignments)

connection.commit()
connection.close()

print("Test data added!")