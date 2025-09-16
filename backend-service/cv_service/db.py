import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "candidates.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        interview_id TEXT UNIQUE,
        name TEXT,
        cv_text TEXT
    )
    """)
    conn.commit()
    conn.close()

def insert_candidate(interview_id: str, name: str, cv_text: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    INSERT OR REPLACE INTO candidates (interview_id, name, cv_text)
    VALUES (?, ?, ?)
    """, (interview_id, name, cv_text))
    conn.commit()
    conn.close()

def fetch_cv(interview_id: str) -> str:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT cv_text FROM candidates WHERE interview_id = ?", (interview_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else ""
