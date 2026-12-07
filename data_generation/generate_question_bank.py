"""Generate the ORIGINAL JEE Main-style practice question bank.

Questions are produced from parametric templates (qb_physics.py, qb_chemistry.py,
qb_mathematics.py). Every numerical answer is computed in Python from the sampled
parameters, so answer keys are consistent with the question text.

Outputs: datasets/jee_main_question_bank.json and datasets/jee_main_question_bank.csv
These are NOT previous-year JEE papers; they are labelled "Original JEE Main-style practice questions".
"""
import csv
import json
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from qb_common import fmt  # noqa: E402
import qb_physics, qb_chemistry, qb_mathematics  # noqa: E402

OUT_JSON = os.path.join(ROOT, "datasets", "jee_main_question_bank.json")
OUT_CSV = os.path.join(ROOT, "datasets", "jee_main_question_bank.csv")
SEED = 2024
PER_SUBJECT = 100
NUMERICAL_SHARE = 0.2
LABEL = "Original JEE Main-style practice questions"
SUBJECTS = {"Physics": ("PHY", qb_physics.CHAPTERS), "Chemistry": ("CHE", qb_chemistry.CHAPTERS), "Mathematics": ("MAT", qb_mathematics.CHAPTERS)}
FIELDS = ["question_id", "subject", "chapter", "topic", "category", "question_text", "question_type", "option_A", "option_B", "option_C", "option_D",
          "correct_answer", "tolerance", "unit", "detailed_explanation", "difficulty_level", "marks", "negative_marks", "source", "year", "label"]


def _distractors(r, t, correct_str):
    unit = t["unit"]; v = float(t["val"]); seen = {correct_str}; out = []

    def add(x):
        s = fmt(x, t["sig"] if t["kind"] == "num" else 6) 
        if s not in seen and len(out) < 3:
            seen.add(s); out.append(s)
    for x in (t.get("dist") or []):
        add(x)
    if t["kind"] == "int":
        pool = [v + 1, v - 1, v + 2, v - 2, v * 2, v + 3, v - 3, v + 10, v / 2 if v % 2 == 0 else v + 4]
        pool = [x for x in pool if x >= 0 or v < 0]
    else:
        pool = [v * 0.5, v * 2, v * 1.5, v * 0.75, v * 1.25, v * 0.8, v + 1, v - 1, v * 4, v / 4, v * 10, v * 0.1]
        if v == 0: pool = [1, -1, 2, 0.5]
    r.shuffle(pool)
    for x in pool: add(x)
    k = 2
    while len(out) < 3:
        add(v + k * (1 if v >= 0 else -1) * max(1, abs(v) * 0.1)); k += 1
    return out


def build_question(r, t, subject, chapter, category, qid):
    q = dict(question_id=qid, subject=subject, chapter=chapter, topic=t["topic"], category=category,
             detailed_explanation=t["expl"], difficulty_level=t["diff"], marks=4, negative_marks=1,
             source="Original Practice Question", year=None, label=LABEL, tolerance=None, unit=t.get("unit", ""))
    opts = [None] * 4
    if t["kind"] == "cat":
        pool = list(dict.fromkeys(w for w in t["wrongs"] if w != t["correct"]))
        options = [t["correct"]] + r.sample(pool, 3)
        r.shuffle(options)
        q.update(question_type="MCQ", question_text=t["text"], correct_answer="ABCD"[options.index(t["correct"])])
        opts = options
    else:
        correct_val = float(f"{float(t['val']):.4g}") if t["kind"] == "num" else float(t["val"])
        if r.random() < NUMERICAL_SHARE:
            unit_txt = f" in {t['unit']}" if t["unit"] else ""
            q.update(question_type="NUMERICAL", question_text=f"{t['text']} ____ (numerical answer type: enter the value{unit_txt}; accepted within ±1%).",
                     correct_answer=correct_val, tolerance=0.0 if t["kind"] == "int" else round(abs(correct_val) * 0.01, 8))
        else:
            c = fmt(t["val"], t["sig"] if t["kind"] == "num" else 6)
            wrong = _distractors(r, t, c)
            labels = [x + (f" {t['unit']}" if t["unit"] else "") for x in [c] + wrong]
            order = list(range(4)); r.shuffle(order)
            opts = [labels[i] for i in order]
            q.update(question_type="MCQ", question_text=t["text"], correct_answer="ABCD"[order.index(0)])
    for i, L in enumerate("ABCD"):
        q[f"option_{L}"] = opts[i]
    if q["question_type"] == "MCQ":
        q["detailed_explanation"] += f" Hence the correct option is ({q['correct_answer']}) {opts['ABCD'.index(q['correct_answer'])]}."
    else:
        q["detailed_explanation"] += f" Hence the answer is {fmt(correct_val)}{(' ' + t['unit']) if t['unit'] else ''}."
    return q


def validate_question(q):
    errs = []
    req = ["question_id", "subject", "chapter", "topic", "question_text", "question_type", "option_A", "option_B", "option_C", "option_D",
           "correct_answer", "detailed_explanation", "difficulty_level", "marks", "negative_marks", "source", "year"]
    for k in req:
        if k not in q: errs.append(f"missing {k}")
    if errs: return errs
    if q["subject"] not in SUBJECTS: errs.append("bad subject")
    if q["difficulty_level"] not in ("easy", "medium", "hard"): errs.append("bad difficulty")
    if len(str(q["detailed_explanation"])) < 15: errs.append("explanation too short")
    if len(str(q["question_text"])) < 20: errs.append("question too short")
    if q["source"] != "Original Practice Question" or q["year"] is not None: errs.append("source/year must mark original question")
    if q["question_type"] == "MCQ":
        opts = [q[f"option_{L}"] for L in "ABCD"]
        if any(o in (None, "") for o in opts): errs.append("empty option")
        if len(set(opts)) != 4: errs.append("duplicate options")
        if q["correct_answer"] not in list("ABCD"): errs.append("correct_answer not A-D")
    elif q["question_type"] == "NUMERICAL":
        if not isinstance(q["correct_answer"], (int, float)): errs.append("numerical answer not numeric")
        if q.get("tolerance") is None or q["tolerance"] < 0: errs.append("bad tolerance")
        if any(q[f"option_{L}"] is not None for L in "ABCD"): errs.append("numerical q must not have options")
    else:
        errs.append("bad question_type")
    return errs


def generate():
    r = random.Random(SEED)
    bank, seen = [], set()
    for subject, (prefix, chapters) in SUBJECTS.items():
        n_ch = len(chapters); base, extra = divmod(PER_SUBJECT, n_ch); n = 0
        for ci, (chapter, category, templates) in enumerate(chapters):
            target = base + (1 if ci < extra else 0)
            for i in range(target):
                for attempt in range(400):
                    f = templates[(i + attempt // 40) % len(templates)]
                    t = f(r)
                    if t is None: continue
                    key = t["text"].strip().lower()
                    if key in seen: continue
                    seen.add(key); n += 1
                    bank.append(build_question(r, t, subject, chapter, category, f"{prefix}-{n:03d}"))
                    break
                else:
                    raise RuntimeError(f"could not generate a unique question for {chapter}")
    return bank


def check_bank(bank):
    errs = []; texts = Counter(q["question_text"].strip().lower() for q in bank)
    ids = Counter(q["question_id"] for q in bank)
    errs += [f"duplicate text: {t[:60]}" for t, c in texts.items() if c > 1]
    errs += [f"duplicate id {i}" for i, c in ids.items() if c > 1]
    for q in bank:
        errs += [f"{q['question_id']}: {e}" for e in validate_question(q)]
    for s in SUBJECTS:
        if sum(1 for q in bank if q["subject"] == s) < PER_SUBJECT: errs.append(f"{s}: fewer than {PER_SUBJECT} questions")
    return errs


def main():
    bank = generate(); errs = check_bank(bank)
    if errs:
        print("VALIDATION FAILED"); [print(" -", e) for e in errs[:30]]; sys.exit(1)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    meta = {"label": LABEL, "note": "Original practice questions generated programmatically. They are NOT previous-year JEE Main papers.",
            "total_questions": len(bank), "seed": SEED}
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump({"metadata": meta, "questions": bank}, fh, ensure_ascii=False, indent=1)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); [w.writerow({k: q.get(k) for k in FIELDS}) for q in bank]
    print(f"Saved {len(bank)} questions -> {OUT_JSON}\n              and {OUT_CSV}")
    for s in SUBJECTS:
        sub = [q for q in bank if q["subject"] == s]
        print(f"\n{s}: {len(sub)} questions | difficulty {dict(Counter(q['difficulty_level'] for q in sub))} | types {dict(Counter(q['question_type'] for q in sub))}")
        for ch, c in Counter(q["chapter"] for q in sub).items():
            print(f"   {ch:32s} {c:3d}  topics: {sorted(set(q['topic'] for q in sub if q['chapter']==ch))}")


if __name__ == "__main__":
    main()
