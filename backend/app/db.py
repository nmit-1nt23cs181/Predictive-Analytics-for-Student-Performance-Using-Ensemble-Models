import sqlite3
import time
from contextlib import contextmanager
from .config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
  target_college TEXT, target_branch TEXT, category TEXT NOT NULL DEFAULT 'General', created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS predictions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id), source TEXT NOT NULL, mock_id INTEGER,
  physics REAL, chemistry REAL, mathematics REAL, pred_total REAL, pred_percentile REAL, pred_rank INTEGER,
  expected_college TEXT, category TEXT DEFAULT 'General', pred_percentage REAL, category_rank INTEGER, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS mock_attempts(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id), started_at REAL NOT NULL, duration_sec INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'in_progress', submitted_at REAL, auto_submitted INTEGER DEFAULT 0,
  correct_marks REAL NOT NULL, wrong_marks REAL NOT NULL, score REAL, max_score REAL,
  physics_score REAL, chemistry_score REAL, mathematics_score REAL, correct INTEGER, incorrect INTEGER, unattempted INTEGER, result_json TEXT);
CREATE TABLE IF NOT EXISTS attempt_questions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, attempt_id INTEGER NOT NULL REFERENCES mock_attempts(id), position INTEGER NOT NULL,
  question_id TEXT NOT NULL, subject TEXT NOT NULL, response TEXT, status TEXT NOT NULL DEFAULT 'not_visited',
  time_spent INTEGER NOT NULL DEFAULT 0, updated_at REAL, UNIQUE(attempt_id, question_id));
CREATE TABLE IF NOT EXISTS dream_goals(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id), college TEXT, branch TEXT,
  current_marks REAL, target_marks REAL, current_rank INTEGER, target_rank INTEGER, result_json TEXT, created_at REAL NOT NULL);
"""


@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH, timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()


MIGRATIONS = [("users", "category", "TEXT NOT NULL DEFAULT 'General'"), ("predictions", "category", "TEXT DEFAULT 'General'"),
              ("predictions", "pred_percentage", "REAL"), ("predictions", "category_rank", "INTEGER")]


def init():
    with conn() as c:
        c.executescript(SCHEMA)
        for table, col, decl in MIGRATIONS:  # upgrade databases created by the previous version
            have = {r["name"] for r in c.execute(f"PRAGMA table_info({table})").fetchall()}
            if col not in have:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")


def now():
    return time.time()
