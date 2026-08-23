import sqlite3
import json
from datetime import datetime

DB_PATH = "hirehound.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_description TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            score REAL NOT NULL,
            tier TEXT NOT NULL,
            skills TEXT,
            matched_skills TEXT,
            education TEXT,
            experience_years TEXT,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    """)

    conn.commit()
    conn.close()


def save_screening(job_description, ranked_results):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute(
        "INSERT INTO sessions (job_description, created_at) VALUES (?, ?)",
        (job_description, created_at)
    )
    session_id = cursor.lastrowid

    for candidate in ranked_results:
        info = candidate.get("info", {})
        cursor.execute(
            """INSERT INTO candidates
               (session_id, filename, score, tier, skills, matched_skills, education, experience_years)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                session_id,
                candidate["filename"],
                candidate["score"],
                candidate["tier"],
                json.dumps(info.get("skills", [])),
                json.dumps(info.get("matched_skills", [])),
                json.dumps(info.get("education", [])),
                info.get("experience_years")
            )
        )

    conn.commit()
    conn.close()
    return session_id


def get_all_sessions():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sessions ORDER BY id DESC")
    sessions = cursor.fetchall()
    conn.close()
    return sessions


def get_session_with_candidates(session_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
    session = cursor.fetchone()

    cursor.execute("SELECT * FROM candidates WHERE session_id = ? ORDER BY score DESC", (session_id,))
    candidates = cursor.fetchall()

    conn.close()
    return session, candidates

def delete_session(session_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates WHERE session_id = ?", (session_id,))
    cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()


def delete_all_sessions():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates")
    cursor.execute("DELETE FROM sessions")
    conn.commit()
    conn.close()