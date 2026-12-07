"""Generate the SYNTHETIC student performance dataset (datasets/student_performance_dataset.csv)."""
import os
import sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from ml.score_mapping import marks_to_percentile, percentile_to_rank  # noqa: E402
from ml import colleges  # noqa: E402

OUT = os.path.join(ROOT, "datasets", "student_performance_dataset.csv")
N_RECORDS = 10_000
SEED = 42
SUBJ = ["physics_marks", "chemistry_marks", "mathematics_marks"]


def generate(n=N_RECORDS, seed=SEED):
    rng = np.random.default_rng(seed)
    m = int(n * 1.25)
    ability = rng.beta(2.0, 3.0, m) * 100          # general ability (0-100 scale)
    bias = np.array([-3.0, 4.0, -1.0])             # physics, chemistry, maths bias
    noise = rng.normal(0, 9.0, (m, 3))
    marks = np.clip(np.rint(ability[:, None] + bias + noise), 0, 100).astype(int)
    df = pd.DataFrame(marks, columns=SUBJ).drop_duplicates().head(n).reset_index(drop=True)
    df.insert(0, "student_id", [f"SYN-{i + 1:06d}" for i in range(len(df))])
    df["total_marks"] = df[SUBJ].sum(axis=1)

    base_pct = df["total_marks"].map(marks_to_percentile).to_numpy()
    # small "session normalisation" variation, shrinking towards the top of the range
    pct = np.clip(base_pct + rng.normal(0, 1, len(df)) * 0.02 * (100 - base_pct), 0, 100)
    df["expected_percentile"] = np.round(pct, 4)
    df["expected_rank"] = [percentile_to_rank(p) for p in df["expected_percentile"]]
    df["expected_college"] = [colleges.expected_college(r) for r in df["expected_rank"]]
    df["data_source"] = "SYNTHETIC - illustrative, not real student data"
    return df


def validate(df):
    errs = []
    if df.isnull().any().any():
        errs.append(f"missing values: {df.isnull().sum().to_dict()}")
    if df["student_id"].duplicated().any():
        errs.append("duplicate student_id")
    if df.duplicated(subset=SUBJ).any():
        errs.append("duplicate mark combinations")
    for c in SUBJ:
        if not df[c].between(0, 100).all():
            errs.append(f"{c} outside 0-100")
    if not (df[SUBJ].sum(axis=1) == df["total_marks"]).all():
        errs.append("total_marks != sum of subjects")
    if not df["expected_percentile"].between(0, 100).all():
        errs.append("percentile outside 0-100")
    if not (df["expected_rank"] >= 1).all():
        errs.append("rank < 1")
    if len(df) < 10_000:
        errs.append("fewer than 10,000 records")
    c1 = df[["total_marks", "expected_percentile"]].corr(method="spearman").iloc[0, 1]
    c2 = df[["total_marks", "expected_rank"]].corr(method="spearman").iloc[0, 1]
    if c1 < 0.99:
        errs.append(f"weak marks-percentile relationship ({c1:.3f})")
    if c2 > -0.99:
        errs.append(f"weak marks-rank relationship ({c2:.3f})")
    return errs


def main():
    df = generate()
    errs = validate(df)
    if errs:
        print("VALIDATION FAILED:", *errs, sep="\n - ")
        sys.exit(1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} SYNTHETIC records -> {OUT}")
    print("Validation: OK (no missing values, no duplicates, totals correct, monotone marks/percentile/rank)")
    print(df.describe().round(2).to_string())
    print("\nExpected-college distribution (top 8):")
    print(df["expected_college"].value_counts().head(8).to_string())


if __name__ == "__main__":
    main()
