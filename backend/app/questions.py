"""Question bank access + automatic mock paper generation."""
import json
import random
from collections import defaultdict
from .config import MOCK, QUESTION_BANK

SUBJECT_ORDER = ["Physics", "Chemistry", "Mathematics"]
_bank = None


def bank():
    global _bank
    if _bank is None:
        data = json.load(open(QUESTION_BANK, encoding="utf-8"))
        qs = data["questions"]
        _bank = {"list": qs, "by_id": {q["question_id"]: q for q in qs}, "meta": data.get("metadata", {})}
    return _bank


def get(qid):
    return bank()["by_id"][qid]


def public_view(q):
    """What the student may see during the test: no answer, no explanation, no chapter/topic hints."""
    opts = None if q["question_type"] == "NUMERICAL" else {L: q[f"option_{L}"] for L in "ABCD"}
    return {"question_id": q["question_id"], "subject": q["subject"], "question_text": q["question_text"], "question_type": q["question_type"],
            "options": opts, "unit": q.get("unit") or ""}


def _pick(pool, n, chapter_use, rng):
    """Greedy chapter-balanced sampling without replacement."""
    chosen, pool = [], list(pool)
    for _ in range(min(n, len(pool))):
        rng.shuffle(pool)
        pool.sort(key=lambda q: chapter_use[q["chapter"]])
        q = pool.pop(0)
        chapter_use[q["chapter"]] += 1
        chosen.append(q)
    return chosen


def generate_paper(rng=None, per_subject=None):
    """Returns list of question dicts: 20 per subject, balanced by chapter and difficulty, shuffled within subject."""
    rng = rng or random.SystemRandom()
    n = per_subject or MOCK["questions_per_subject"]
    mix = MOCK["difficulty_mix"]
    quotas = {"easy": round(n * mix["easy"]), "hard": round(n * mix["hard"])}
    quotas["medium"] = n - quotas["easy"] - quotas["hard"]
    paper = []
    for subject in SUBJECT_ORDER:
        qs = [q for q in bank()["list"] if q["subject"] == subject]
        use = defaultdict(int); chosen = []; taken = set()
        for diff in ("hard", "medium", "easy"):
            pool = [q for q in qs if q["difficulty_level"] == diff and q["question_id"] not in taken]
            got = _pick(pool, quotas[diff], use, rng)
            chosen += got; taken |= {q["question_id"] for q in got}
        if len(chosen) < n:  # top up from any difficulty if a pool was short
            rest = [q for q in qs if q["question_id"] not in taken]
            chosen += _pick(rest, n - len(chosen), use, rng)
        rng.shuffle(chosen)
        paper += chosen
    return paper
