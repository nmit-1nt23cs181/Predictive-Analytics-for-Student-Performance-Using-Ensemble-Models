import os
import secrets

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.environ.get("JEE_DATA_DIR", os.path.join(ROOT, "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.environ.get("JEE_DB", os.path.join(DATA_DIR, "app.db"))
QUESTION_BANK = os.path.join(ROOT, "datasets", "jee_main_question_bank.json")
FRONTEND_DIR = os.path.join(ROOT, "frontend")


def _secret():
    if os.environ.get("JEE_SECRET"):
        return os.environ["JEE_SECRET"]
    p = os.path.join(DATA_DIR, "secret.key")
    if not os.path.exists(p):
        with open(p, "w") as fh:
            fh.write(secrets.token_hex(32))
    return open(p).read().strip()


SECRET_KEY = _secret()
TOKEN_HOURS = int(os.environ.get("JEE_TOKEN_HOURS", "12"))

# ---- configurable mock-test settings (override with environment variables) ----
MOCK = {
    "duration_minutes": int(os.environ.get("JEE_MOCK_MINUTES", "180")),
    "correct_marks": float(os.environ.get("JEE_MARKS_CORRECT", "4")),
    "wrong_marks": float(os.environ.get("JEE_MARKS_WRONG", "-1")),
    "questions_per_subject": int(os.environ.get("JEE_Q_PER_SUBJECT", "20")),
    "difficulty_mix": {"easy": 0.30, "medium": 0.50, "hard": 0.20},
}
FORMAT_NOTE = ("This 60-question paper (20 Physics + 20 Chemistry + 20 Mathematics) is our custom mock-test format "
               "and is not an exact reproduction of the official JEE Main paper structure. Questions are original "
               "JEE Main-style practice questions, not previous-year papers.")
