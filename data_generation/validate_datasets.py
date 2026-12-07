"""Validate all generated datasets (student, question bank, colleges). Exit code 1 on failure."""
import json
import os
import sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import generate_student_dataset as gs  # noqa: E402
import generate_question_bank as gq  # noqa: E402
D = os.path.join(ROOT, "datasets")


def main():
    failures = []
    # 1. students
    df = pd.read_csv(os.path.join(D, "student_performance_dataset.csv"))
    e = gs.validate(df); failures += [f"students: {x}" for x in e]
    print(f"[students] {len(df)} rows -> {'OK' if not e else e}")
    # 2. colleges
    col = pd.read_csv(os.path.join(D, "college_cutoffs.csv"))
    need = {"college_name", "branch", "closing_rank", "closing_rank_ews", "closing_rank_obc_ncl", "closing_rank_sc", "closing_rank_st", "location", "college_type", "data_source"}
    e = [] if need <= set(col.columns) else ["missing columns"]
    if col.isnull().any().any(): e.append("missing values")
    if not col["data_source"].str.contains("Illustrative").all(): e.append("rows not labelled illustrative")
    failures += [f"colleges: {x}" for x in e]; print(f"[colleges] {len(col)} rows -> {'OK' if not e else e}")
    # 3. student expected_college must match rank + college table
    sys.path.insert(0, ROOT)
    from ml import colleges
    sample = df.sample(500, random_state=1)
    bad = [r.student_id for r in sample.itertuples() if colleges.expected_college(r.expected_rank) != r.expected_college]
    if bad: failures.append(f"college/rank inconsistency: {bad[:3]}")
    print(f"[students] college/rank consistency on 500 samples -> {'OK' if not bad else 'FAIL'}")
    # 4. questions
    data = json.load(open(os.path.join(D, "jee_main_question_bank.json"), encoding="utf-8")); bank = data["questions"]
    e = gq.check_bank(bank); failures += [f"questions: {x}" for x in e]
    print(f"[questions] {len(bank)} questions -> {'OK' if not e else e[:5]}")
    csvq = pd.read_csv(os.path.join(D, "jee_main_question_bank.csv"))
    if len(csvq) != len(bank): failures.append("CSV/JSON length mismatch")
    # mock feasibility: enough questions of each difficulty
    for s in ("Physics", "Chemistry", "Mathematics"):
        sub = [q for q in bank if q["subject"] == s]; hard = sum(q["difficulty_level"] == "hard" for q in sub)
        if len(sub) < 20 or hard < 4: failures.append(f"{s}: cannot build a balanced 20-question section")
    print("\nALL DATASETS VALID" if not failures else "\nFAILURES:\n - " + "\n - ".join(failures))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
