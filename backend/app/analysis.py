"""Scoring, topic-wise analysis, time-management analysis and personalised suggestions."""
from collections import defaultdict
from . import questions as qb

STRONG, WEAK = 70.0, 40.0


def classify(pct):
    return "strong" if pct >= STRONG else ("weak" if pct < WEAK else "average")


def is_correct(q, response):
    if response is None or str(response).strip() == "":
        return None
    if q["question_type"] == "MCQ":
        return str(response).strip().upper() == q["correct_answer"]
    try:
        return abs(float(str(response).strip()) - float(q["correct_answer"])) <= float(q.get("tolerance") or 0) + 1e-9
    except ValueError:
        return False


def _pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def evaluate(rows, cfg, duration_sec):
    """rows: attempt_questions rows (dict-like) in paper order. cfg: {correct_marks, wrong_marks}."""
    cm, wm = cfg["correct_marks"], cfg["wrong_marks"]
    review, subj = [], {s: dict(score=0.0, correct=0, incorrect=0, unattempted=0, total=0, time=0) for s in qb.SUBJECT_ORDER}
    cat = defaultdict(lambda: dict(total=0, correct=0, attempted=0, subject=None, chapters=set()))
    chap = defaultdict(lambda: dict(total=0, correct=0, attempted=0, subject=None, category=None))
    for r in rows:
        q = qb.get(r["question_id"]); ok = is_correct(q, r["response"]); s = subj[q["subject"]]
        s["total"] += 1; s["time"] += r["time_spent"] or 0
        if ok is None:
            state, marks = "unattempted", 0.0; s["unattempted"] += 1
        elif ok:
            state, marks = "correct", cm; s["correct"] += 1
        else:
            state, marks = "incorrect", wm; s["incorrect"] += 1
        s["score"] += marks
        for store, key in ((cat, (q["subject"], q["category"])), (chap, (q["subject"], q["chapter"]))):
            d = store[key]; d["total"] += 1; d["subject"] = q["subject"]; d["attempted"] += ok is not None; d["correct"] += bool(ok)
        chap[(q["subject"], q["chapter"])]["category"] = q["category"]
        cat[(q["subject"], q["category"])]["chapters"].add(q["chapter"])
        full = {k: q.get(k) for k in ("question_id", "subject", "chapter", "topic", "category", "question_text", "question_type", "unit", "difficulty_level", "correct_answer", "detailed_explanation")}
        full["options"] = None if q["question_type"] == "NUMERICAL" else {L: q[f"option_{L}"] for L in "ABCD"}
        full.update(position=r["position"], response=r["response"], state=state, marks_awarded=marks, time_spent=r["time_spent"] or 0)
        review.append(full)

    total_q = len(rows); max_per = cm * (total_q // 3 if total_q % 3 == 0 else total_q)
    correct = sum(s["correct"] for s in subj.values()); incorrect = sum(s["incorrect"] for s in subj.values()); unatt = sum(s["unattempted"] for s in subj.values())
    score = sum(s["score"] for s in subj.values()); attempted = correct + incorrect
    subjects = {}
    for name, s in subj.items():
        att = s["correct"] + s["incorrect"]
        subjects[name] = {"score": s["score"], "max_score": s["total"] * cm, "correct": s["correct"], "incorrect": s["incorrect"], "unattempted": s["unattempted"],
                          "attempted": att, "accuracy": _pct(s["correct"], att), "time_spent": s["time"], "avg_time": round(s["time"] / s["total"], 1) if s["total"] else 0}

    def pack(store, level):
        out = []
        for (sub, name), d in store.items():
            p = _pct(d["correct"], d["total"])
            item = {"subject": sub, "name": name, "total": d["total"], "attempted": d["attempted"], "correct": d["correct"],
                    "accuracy": _pct(d["correct"], d["attempted"]), "score_pct": p, "level": classify(p)}
            if level == "category": item["chapters"] = sorted(d["chapters"])
            out.append(item)
        return sorted(out, key=lambda x: (qb.SUBJECT_ORDER.index(x["subject"]), -x["score_pct"]))

    categories, chapters = pack(cat, "category"), pack(chap, "chapter")
    timing = time_analysis(review, duration_sec, total_q)
    result = {"score": score, "max_score": total_q * cm, "correct": correct, "incorrect": incorrect, "unattempted": unatt,
              "accuracy": _pct(correct, attempted), "attempt_rate": _pct(attempted, total_q), "subjects": subjects,
              "categories": categories, "chapters": chapters, "timing": timing, "review": review,
              "strong": [c for c in categories if c["level"] == "strong"], "average": [c for c in categories if c["level"] == "average"], "weak": [c for c in categories if c["level"] == "weak"],
              "marking": {"correct": cm, "wrong": wm}}
    result["suggestions"] = suggestions(result)
    return result


def time_analysis(review, duration_sec, total_q):
    exp = duration_sec / max(total_q, 1)
    spent = sum(r["time_spent"] for r in review)
    slow = [r for r in review if r["time_spent"] > 1.5 * exp]
    quick = [r for r in review if r["state"] != "unattempted" and r["time_spent"] < 0.2 * exp]
    unatt = [r for r in review if r["state"] == "unattempted"]
    att = [r for r in review if r["state"] != "unattempted"]
    buckets = [("under 1 min", 0, 60), ("1 to 3 min", 60, 180), ("3 to 5 min", 180, 300), ("over 5 min", 300, 10 ** 9)]
    acc = []
    for label, lo, hi in buckets:
        b = [r for r in att if lo <= r["time_spent"] < hi]
        acc.append({"bucket": label, "attempted": len(b), "correct": sum(r["state"] == "correct" for r in b), "accuracy": _pct(sum(r["state"] == "correct" for r in b), len(b))})
    short = lambda r: {k: r[k] for k in ("position", "question_id", "subject", "chapter", "time_spent", "state")}
    used_pct = _pct(spent, duration_sec)
    notes = []
    if not spent:
        notes.append("No time data was recorded for this attempt.")
    else:
        if len(unatt) > 0.25 * total_q:
            notes.append(f"{len(unatt)} questions were left unattempted. Practise skipping smartly: solve the easy and medium questions first, then return to the hard ones.")
        if len(slow) >= max(3, 0.1 * total_q):
            notes.append(f"{len(slow)} questions took more than {int(1.5*exp)} s each, which eats into the time for others. Set a firm limit (about {int(exp)} s) and move on when you are stuck.")
        wrong_quick = [r for r in quick if r["state"] == "incorrect"]
        if wrong_quick:
            notes.append(f"{len(wrong_quick)} questions were answered in under {int(0.2*exp)} s and got them wrong, which suggests rushed reading or guessing.")
        if used_pct < 50 and len(unatt) > 0.15 * total_q:
            notes.append(f"You used only {used_pct}% of the available time while leaving many questions blank. You have room to attempt more.")
        if used_pct > 95:
            notes.append("You used almost the entire duration. Aim to finish the first pass in about two-thirds of the time and keep the rest for review.")
    good = len(notes) == 0 and spent > 0
    verdict = ("You are managing time effectively: pace is steady and few questions were over-run or rushed." if good
               else "Time management needs work. " + " ".join(notes[:3]) if notes else "Not enough data.")
    return {"duration_sec": duration_sec, "time_spent_sec": spent, "time_used_pct": used_pct, "expected_per_question": round(exp, 1),
            "avg_time_per_question": round(spent / total_q, 1) if total_q else 0, "avg_time_attempted": round(sum(r["time_spent"] for r in att) / len(att), 1) if att else 0,
            "slow_questions": [short(r) for r in slow], "quick_questions": [short(r) for r in quick], "unattempted_questions": [short(r) for r in unatt],
            "accuracy_vs_time": acc, "verdict": verdict, "effective": good}


def suggestions(res):
    out = []
    for c in res["weak"]:
        rev = [r for r in res["review"] if r["subject"] == c["subject"] and r["category"] == c["name"] and r["state"] != "correct"]
        chs = sorted({r["chapter"] for r in rev})
        wrong = sum(r["state"] == "incorrect" for r in rev); skipped = sum(r["state"] == "unattempted" for r in rev)
        parts = f"{c['subject']} - {c['name']} is a weak area ({c['correct']}/{c['total']} correct)."
        if chs: parts += f" Revisit: {', '.join(chs)}."
        if wrong >= skipped and wrong: parts += " Mistakes point to concept gaps: re-read theory, then solve graded problems."
        elif skipped: parts += " Many questions were skipped: practise timed sets on these chapters to build confidence."
        out.append(parts)
    for c in res["average"]:
        out.append(f"{c['subject']} - {c['name']} is average ({c['score_pct']}%). A few targeted practice sets can move it to strong.")
    if res["incorrect"] and res["incorrect"] > 0.3 * max(res["correct"] + res["incorrect"], 1):
        out.append("More than 30% of your attempted answers were wrong. With negative marking, attempt only when you can eliminate at least two options or are confident.")
    if res["attempt_rate"] < 60:
        out.append("You attempted fewer than 60% of the questions. Build speed with timed chapter tests.")
    if res["strong"]:
        out.append("Strong areas: " + ", ".join(f"{c['subject']} ({c['name']})" for c in res["strong"]) + ". Maintain them with weekly revision.")
    return out
