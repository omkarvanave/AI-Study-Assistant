import sqlite3

conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()

# ==========================
# Users
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT,
    email TEXT UNIQUE,
    password TEXT
)
""")

# ==========================
# Planner
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS planner(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    task TEXT,
    due_date TEXT
)
""")
# ============================================================
# PLANNER STATUS MIGRATION
# ============================================================

try:
    cursor.execute("PRAGMA table_info(planner)")
    planner_columns = [row[1] for row in cursor.fetchall()]

    if "status" not in planner_columns:
        cursor.execute("""
            ALTER TABLE planner
            ADD COLUMN status TEXT NOT NULL DEFAULT 'Pending'
        """)

        conn.commit()

        print("✅ Planner status column added successfully.")

    else:
        print("✅ Planner status column already exists.")

except Exception as e:
    conn.rollback()
    print("❌ PLANNER MIGRATION ERROR:", e)
# ==========================
# Notes
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS notes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    topic TEXT NOT NULL,
    notes TEXT NOT NULL
)
""")

# ==========================
# Quiz
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    score INTEGER,
    total INTEGER,
    percentage REAL
)
""")

# ==========================
# Flashcards
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS flashcards(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    question TEXT NOT NULL,
    answer TEXT NOT NULL
)
""")

# ==========================
# Chat
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS chat(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    question TEXT,
    answer TEXT
)
""")

conn.commit()

print("Database Created Successfully")