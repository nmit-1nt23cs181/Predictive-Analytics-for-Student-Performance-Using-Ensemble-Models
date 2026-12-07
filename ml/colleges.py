"""College lookup helpers built on datasets/college_cutoffs.csv (illustrative data), category-aware."""
import os
import sys
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from ml.score_mapping import CATEGORY_SHARE, normalise_category, crl_to_category_rank  # noqa: E402

PATH = os.path.join(ROOT, "datasets", "college_cutoffs.csv")
_df = None


def _col(category):
    category = normalise_category(category)
    return "closing_rank" if category == "General" else "closing_rank_" + category.lower().replace("-", "_")


def load():
    global _df
    if _df is None:
        _df = pd.read_csv(PATH).sort_values("closing_rank").reset_index(drop=True)
    return _df


def label(row):
    return f"{row['college_name']} - {row['branch']}"


def recommend(rank, top_n=5, category="General", college_type=None):
    """Most competitive option whose illustrative closing rank (in the chosen category) >= the student's
    category rank, plus alternatives. `rank` is the All India (CRL) rank. `college_type` can filter e.g. "IIIT"."""
    category = normalise_category(category)
    df = load(); col = _col(category)
    if college_type:
        df = df[df["college_type"].str.lower() == college_type.lower()]
    cat_rank = crl_to_category_rank(rank, category)
    ok = df[df[col] >= cat_rank].sort_values(col)
    if ok.empty:
        return {"expected_college": "No match in the illustrative cutoff list", "options": [], "category": category, "category_rank": cat_rank}
    opts = [{"college_name": r.college_name, "branch": r.branch, "closing_rank": int(getattr(r, col)), "general_closing_rank": int(r.closing_rank),
             "college_type": r.college_type, "location": r.location, "data_source": r.data_source}
            for r in ok.head(top_n).itertuples()]
    return {"expected_college": label(ok.iloc[0]), "options": opts, "category": category, "category_rank": cat_rank}


def expected_college(rank, category="General"):
    return recommend(rank, 1, category)["expected_college"]


def find_target(college_name, branch=None, category="General"):
    """Target row. `closing_rank` is returned as the CRL-equivalent cut-off for the category (so gap analysis stays in All India terms);
    `category_closing_rank` is the category-internal closing rank."""
    category = normalise_category(category)
    df = load()
    sub = df[df["college_name"].str.lower() == college_name.lower()]
    if branch:
        sub = sub[sub["branch"].str.lower() == branch.lower()]
    if sub.empty:
        return None
    row = sub.iloc[0].to_dict()
    cat_closing = int(row[_col(category)])
    row["category"] = category
    row["category_closing_rank"] = cat_closing
    row["general_closing_rank"] = int(row["closing_rank"])
    row["closing_rank"] = max(1, int(round(cat_closing / CATEGORY_SHARE[category])))
    return row
