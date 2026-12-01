"""database.py - SQLite helpers shared by all scripts."""
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attendance.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they do not exist."""
    conn = get_conn()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS students (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no    TEXT UNIQUE NOT NULL,
            name       TEXT NOT NULL,
            course     TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date       TEXT NOT NULL,
            time       TEXT NOT NULL,
            UNIQUE (student_id, date),
            FOREIGN KEY (student_id) REFERENCES students(id)
        );
        """
    )
    conn.commit()
    conn.close()


def add_student(roll_no, name, course):
    """Insert a student (or return the existing one's id). Returns student id."""
    conn = get_conn()
    row = conn.execute("SELECT id FROM students WHERE roll_no = ?", (roll_no,)).fetchone()
    if row:
        conn.close()
        return row["id"]
    cur = conn.execute(
        "INSERT INTO students (roll_no, name, course) VALUES (?, ?, ?)",
        (roll_no, name, course),
    )
    conn.commit()
    student_id = cur.lastrowid
    conn.close()
    return student_id


def get_student(student_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    conn.close()
    return row


def mark_attendance(student_id):
    """Mark present for today. Returns True if newly marked, False if already marked."""
    now = datetime.now()
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO attendance (student_id, date, time) VALUES (?, ?, ?)",
            (student_id, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:  # UNIQUE(student_id, date) -> already present today
        return False
    finally:
        conn.close()
