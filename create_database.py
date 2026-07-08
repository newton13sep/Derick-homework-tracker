import sqlite3

# Connect to the database (creates the file if it doesn't exist)
connection = sqlite3.connect("homework.db")
cursor = connection.cursor()

# Create the assignments table
cursor.execute("""
CREATE TABLE IF NOT EXISTS assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assignment_id TEXT UNIQUE,
    subject TEXT,
    assignment_date TEXT,
    due_date TEXT,
    details TEXT,
    status TEXT DEFAULT 'Not started',
    comments TEXT,
    accountable TEXT
)
""")

connection.commit()
connection.close()

print("Database and table created successfully!")