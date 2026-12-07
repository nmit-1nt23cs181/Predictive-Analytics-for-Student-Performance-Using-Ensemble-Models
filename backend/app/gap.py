"""Dream College gap analysis (uses ILLUSTRATIVE cutoffs)."""
import math
from ml import colleges
from ml.score_mapping import (marks_to_percentile, normalise_category, crl_to_category_rank, CATEGORY_NOTE, percentile_to_marks, percentile_to_rank, rank_to_marks, rank_to_percentile,
                              DISCLAIMER, ILLUSTRATIVE_COLLEGE_NOTE, NORMALISATION_NOTE)

SUBJECTS = ["Physics", "Chemistry", "Mathematics"]


def _allocate(gap, cur, weak_counts):
    cap = {s: max(0.0, 100.0 - cur[s]) for s in SUBJECTS}
    w = {s: (cap[s] + 10.0) * (1 + 0.25 * weak_counts.get(s, 0)) for s in SUBJECTS}
    alloc = {s: 0.0 for s in SUBJECTS}; active = {s for s in SUBJECTS if cap[s] > 0}
    for _ in range(10):
        remaining = gap - sum(alloc.values())
        if remaining < 1e-6 or not active:
            break
        ws = sum(w[s] for s in active)
        for s in list(active):
            alloc[s] += min(remaining * w[s] / ws, cap[s] - alloc[s])
        active = {s for s in active if cap[s] - alloc[s] > 1e-9}
    return alloc, gap - sum(alloc.values()) > 0.5


def analyse(college, branch, current_marks=None, current_percentile=None, current_rank=None, subject_marks=None, weak_topics=None, category="General"):
    category = normalise_category(category)
    target = colleges.find_target(college, branch, category)
    if not target:
        raise ValueError("College/branch combination not found in the illustrative cutoff table")
    weak_topics = weak_topics or {}
    derived = []
    if current_marks is None:
        if current_percentile is not None:
            current_marks = percentile_to_marks(current_percentile); derived.append("marks (from percentile)")
        elif current_rank is not None:
            current_marks = rank_to_marks(current_rank); derived.append("marks (from rank)")
        else:
            raise ValueError("Provide at least one of current marks, percentile or rank")
    if current_percentile is None:
        current_percentile = marks_to_percentile(current_marks) if current_rank is None else rank_to_percentile(current_rank)
        derived.append("percentile")
    if current_rank is None:
        current_rank = percentile_to_rank(current_percentile); derived.append("rank")
    t_rank = int(target["closing_rank"]); t_pct = rank_to_percentile(t_rank); t_marks = rank_to_marks(t_rank)
    gap = max(0.0, t_marks - current_marks)

    assumed = False
    if subject_marks and all(subject_marks.get(s) is not None for s in SUBJECTS):
        cur = {s: float(subject_marks[s]) for s in SUBJECTS}
    else:
        cur = {s: current_marks / 3.0 for s in SUBJECTS}; assumed = True
    alloc, unreachable = _allocate(gap, cur, {s: len(weak_topics.get(s, [])) for s in SUBJECTS})
    per_subject = []
    for s in SUBJECTS:
        add = alloc[s]; wt = weak_topics.get(s, [])
        if gap <= 0:
            tip = "Already at or above the target level here; keep practising to stay consistent."
        else:
            tip = f"Add about {add:.0f} marks. " + (f"Prioritise weak areas: {', '.join(wt[:4])}. " if wt else "Take a topic-wise mock to find weak areas first. ")
            tip += ("Aim for accuracy first: solve 15-20 graded problems per weak chapter." if add >= 8 else "Small gain needed: fix silly mistakes and keep accuracy high.")
        per_subject.append({"subject": s, "current": round(cur[s], 1), "target": round(cur[s] + add, 1), "improvement": round(add, 1), "weak_topics": wt, "recommendation": tip})
    weeks = int(min(52, max(2, math.ceil(gap / 4.0)))) if gap > 0 else 0
    plan = []
    if gap > 0:
        p1, p2 = max(1, round(weeks * 0.4)), max(1, round(weeks * 0.35)); p3 = max(1, weeks - p1 - p2)
        plan = [{"phase": f"Weeks 1-{p1}: Fix fundamentals", "actions": ["Revise theory of the weak chapters listed above", "Solve 15-20 graded problems per weak chapter", "Maintain an error log of every wrong answer"]},
                {"phase": f"Weeks {p1+1}-{p1+p2}: Mixed practice", "actions": ["One 20-question subject test every 3 days", "Practise skipping hard questions on the first pass", "Revisit the error log weekly"]},
                {"phase": f"Weeks {p1+p2+1}-{p1+p2+p3}: Full mocks", "actions": ["Take a full 60-question mock every week", "Review time-management analysis after each mock", "Track the gap to the target in the dashboard"]}]
    status = "Your current estimate is already at or above the illustrative closing rank for this target." if current_rank <= t_rank else f"You need roughly {gap:.0f} more marks (out of 300) to reach the illustrative closing rank."
    return {"college": target["college_name"], "branch": target["branch"], "location": target["location"], "data_source": target["data_source"], "category": category,
            "category_closing_rank": target["category_closing_rank"], "your_category_rank": crl_to_category_rank(current_rank, category),
            "current": {"marks": round(current_marks, 1), "percentage": round(current_marks / 3.0, 2), "percentile": round(current_percentile, 3), "rank": int(current_rank)},
            "target": {"marks": round(t_marks, 1), "percentage": round(t_marks / 3.0, 2), "percentile": round(t_pct, 3), "rank": t_rank},
            "gap": {"marks": round(gap, 1), "percentile": round(max(0.0, t_pct - current_percentile), 3), "rank": max(0, int(current_rank) - t_rank)},
            "meets_target": current_rank <= t_rank, "status": status, "per_subject": per_subject, "estimated_weeks": weeks, "plan": plan,
            "derived_fields": derived, "subject_split_assumed": assumed, "unreachable_within_100_per_subject": unreachable,
            "notes": [ILLUSTRATIVE_COLLEGE_NOTE, CATEGORY_NOTE, NORMALISATION_NOTE, DISCLAIMER,
                      "Target marks and percentile are derived from the illustrative closing rank (converted to an All India rank equivalent for the chosen category) through an illustrative rank-percentile-marks mapping."]}
