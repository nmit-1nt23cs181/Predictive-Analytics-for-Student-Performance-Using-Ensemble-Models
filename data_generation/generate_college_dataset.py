"""Generate the ILLUSTRATIVE college cutoff table (datasets/college_cutoffs.csv).

All closing ranks are made-up illustrative numbers. Replace with verified JoSAA/CSAB
data when available (keep the same columns).
"""
import os
import sys
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "datasets", "college_cutoffs.csv")

# name, location, state, type, illustrative General (Open) CSE closing rank
COLLEGES = [
    ("IIIT Hyderabad", "Hyderabad", "Telangana", "IIIT", 900),
    ("IIIT Bangalore", "Bengaluru", "Karnataka", "IIIT", 1600),
    ("IIIT Delhi", "New Delhi", "Delhi", "IIIT", 2600),
    ("NIT Tiruchirappalli", "Tiruchirappalli", "Tamil Nadu", "NIT", 2800),
    ("NIT Karnataka Surathkal", "Surathkal", "Karnataka", "NIT", 3300),
    ("NIT Warangal", "Warangal", "Telangana", "NIT", 3600),
    ("NIT Calicut", "Kozhikode", "Kerala", "NIT", 5200),
    ("IIIT Allahabad", "Prayagraj", "Uttar Pradesh", "IIIT", 5500),
    ("Delhi Technological University", "New Delhi", "Delhi", "State", 6000),
    ("MNNIT Allahabad", "Prayagraj", "Uttar Pradesh", "NIT", 6500),
    ("NSUT Delhi", "New Delhi", "Delhi", "State", 6800),
    ("MNIT Jaipur", "Jaipur", "Rajasthan", "NIT", 6900),
    ("NIT Rourkela", "Rourkela", "Odisha", "NIT", 7800),
    ("VNIT Nagpur", "Nagpur", "Maharashtra", "NIT", 8200),
    ("IIIT Gwalior", "Gwalior", "Madhya Pradesh", "IIIT", 9500),
    ("NIT Kurukshetra", "Kurukshetra", "Haryana", "NIT", 10500),
    ("Punjab Engineering College", "Chandigarh", "Chandigarh", "State", 11000),
    ("IIITDM Kancheepuram", "Chennai", "Tamil Nadu", "IIIT", 11500),
    ("IIIT Sri City", "Sri City", "Andhra Pradesh", "IIIT", 12000),
    ("IIIT Lucknow", "Lucknow", "Uttar Pradesh", "IIIT", 12500),
    ("IIIT Pune", "Pune", "Maharashtra", "IIIT", 13000),
    ("IIEST Shibpur", "Howrah", "West Bengal", "GFTI", 13000),
    ("IIIT Vadodara", "Vadodara", "Gujarat", "IIIT", 13500),
    ("IIITDM Jabalpur", "Jabalpur", "Madhya Pradesh", "IIIT", 14000),
    ("IIIT Guwahati", "Guwahati", "Assam", "IIIT", 14500),
    ("IIIT Kota", "Kota", "Rajasthan", "IIIT", 15000),
    ("NIT Durgapur", "Durgapur", "West Bengal", "NIT", 16000),
    ("IIIT Nagpur", "Nagpur", "Maharashtra", "IIIT", 16500),
    ("IIIT Surat", "Surat", "Gujarat", "IIIT", 17000),
    ("IIIT Bhopal", "Bhopal", "Madhya Pradesh", "IIIT", 17500),
    ("IIIT Dharwad", "Dharwad", "Karnataka", "IIIT", 18000),
    ("NIT Hamirpur", "Hamirpur", "Himachal Pradesh", "NIT", 18500),
    ("IIIT Kalyani", "Kalyani", "West Bengal", "IIIT", 19000),
    ("IIIT Ranchi", "Ranchi", "Jharkhand", "IIIT", 20000),
    ("NIT Silchar", "Silchar", "Assam", "NIT", 20500),
    ("IIIT Una", "Una", "Himachal Pradesh", "IIIT", 21000),
    ("BIT Mesra", "Ranchi", "Jharkhand", "GFTI", 22000),
    ("IIIT Sonepat", "Sonepat", "Haryana", "IIIT", 22000),
    ("IIIT Tiruchirappalli", "Tiruchirappalli", "Tamil Nadu", "IIIT", 22500),
    ("IIIT Bhubaneswar", "Bhubaneswar", "Odisha", "IIIT", 23000),
    ("IIIT Kottayam", "Kottayam", "Kerala", "IIIT", 24000),
    ("IIIT Bhagalpur", "Bhagalpur", "Bihar", "IIIT", 26000),
    ("IIIT Naya Raipur", "Naya Raipur", "Chhattisgarh", "IIIT", 27000),
    ("IIITDM Kurnool", "Kurnool", "Andhra Pradesh", "IIIT", 28000),
    ("NIT Srinagar", "Srinagar", "Jammu & Kashmir", "NIT", 30000),
    ("IIIT Raichur", "Raichur", "Karnataka", "IIIT", 34000),
    ("IIIT Manipur", "Imphal", "Manipur", "IIIT", 35000),
    ("NIT Agartala", "Agartala", "Tripura", "NIT", 38000),
    ("IIIT Agartala", "Agartala", "Tripura", "IIIT", 40000),
    ("IIIT Senapati", "Senapati", "Manipur", "IIIT", 45000),
]
BRANCH_FACTOR = {
    "Computer Science and Engineering": 1.0,
    "Information Technology": 1.15,
    "Electronics and Communication Engineering": 1.7,
    "Electrical Engineering": 2.4,
    "Mechanical Engineering": 3.3,
    "Civil Engineering": 4.6,
}
# IIITs offer a narrower branch list; IIITDMs (design & manufacturing) also offer Mechanical.
IIIT_BRANCHES = ["Computer Science and Engineering", "Information Technology", "Electronics and Communication Engineering"]
IIITDM_EXTRA = ["Mechanical Engineering"]
OTHER_BRANCHES = ["Computer Science and Engineering", "Electronics and Communication Engineering", "Electrical Engineering",
                  "Mechanical Engineering", "Civil Engineering"]
# ILLUSTRATIVE category handling. closing_rank (General/Open) is a rank among all candidates (CRL).
# Category closing ranks are ranks INSIDE the category: CRL-equivalent cut-off multiplier x category share of candidates.
CATEGORY_RELAX = {"EWS": 1.15, "OBC-NCL": 1.8, "SC": 4.0, "ST": 7.0}
CATEGORY_SHARE = {"EWS": 0.10, "OBC-NCL": 0.33, "SC": 0.15, "ST": 0.075}
SOURCE = "Illustrative - not official (replace with verified JoSAA/CSAB data)"


def branches_for(name):
    if name.startswith("IIITDM"):
        return IIIT_BRANCHES[:1] + IIIT_BRANCHES[2:] + IIITDM_EXTRA
    if name.startswith("IIIT"):
        return IIIT_BRANCHES
    return OTHER_BRANCHES


def build():
    rows = []
    for name, loc, state, ctype, base in COLLEGES:
        for branch in branches_for(name):
            f = BRANCH_FACTOR[branch]
            crl = base * f
            row = {"college_name": name, "branch": branch, "closing_rank": max(1, int(round(crl, -1)) if crl >= 100 else int(round(crl)))}
            for cat, relax in CATEGORY_RELAX.items():
                key = "closing_rank_" + cat.lower().replace("-", "_")
                row[key] = max(1, int(round(crl * relax * CATEGORY_SHARE[cat])))
            row.update({"location": f"{loc}, {state}", "college_type": ctype, "data_source": SOURCE})
            rows.append(row)
    return pd.DataFrame(rows).sort_values("closing_rank").reset_index(drop=True)


def main():
    df = build()
    assert df["closing_rank"].gt(0).all() and not df.duplicated(["college_name", "branch"]).any()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} ILLUSTRATIVE college/branch rows -> {OUT}")
    print(df.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
