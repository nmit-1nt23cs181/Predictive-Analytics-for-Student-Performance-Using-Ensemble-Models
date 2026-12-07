"""Illustrative marks -> percentile -> rank mapping.

IMPORTANT: every number here is an ILLUSTRATIVE assumption used to build the synthetic
dataset. Replace the anchor table (or the whole dataset) with verified historical data
(e.g. NTA percentile tables) when it becomes available.
"""
import math
import numpy as np

DISCLAIMER = ("These predictions are generated using synthetic training data and are for "
              "academic demonstration purposes only.")
NORMALISATION_NOTE = ("Actual JEE Main percentile depends on session-wise normalisation across all "
                      "shifts, so real results can differ substantially from these estimates.")
ILLUSTRATIVE_COLLEGE_NOTE = ("College cutoffs shown here are illustrative values, not official JoSAA/CSAB data.")

CATEGORIES = ["General", "EWS", "OBC-NCL", "SC", "ST"]
# ILLUSTRATIVE share of candidates per category, used to turn an All India (CRL) rank into a category rank.
CATEGORY_SHARE = {"General": 1.0, "EWS": 0.10, "OBC-NCL": 0.33, "SC": 0.15, "ST": 0.075}
CATEGORY_NOTE = ("Category ranks and category cut-offs are illustrative approximations (category share of candidates). "
                 "Real category ranks, home-state / other-state quotas, gender-neutral/female seats and PwD seats are not modelled.")

MAX_TOTAL = 300
CANDIDATES = 1_200_000  # illustrative size of the candidate pool

_MARKS = [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 250, 280, 300]
_PCT = [1.0, 25.0, 50.0, 70.0, 82.0, 90.0, 94.5, 97.0, 98.5, 99.3, 99.7, 99.9, 99.98, 99.998, 100.0]


def marks_to_percentile(total_marks):
    return float(np.interp(total_marks, _MARKS, _PCT))


def percentile_to_marks(percentile):
    return float(np.interp(percentile, _PCT, _MARKS))


def percentile_to_rank(percentile):
    return max(1, int(math.ceil((100.0 - float(percentile)) / 100.0 * CANDIDATES)))


def rank_to_percentile(rank):
    return float(max(0.0, min(100.0, 100.0 * (1.0 - float(rank) / CANDIDATES))))


def rank_to_marks(rank):
    return percentile_to_marks(rank_to_percentile(rank))


def normalise_category(category):
    c = (category or "General").strip()
    for k in CATEGORIES:
        if k.lower() == c.lower() or (k == "OBC-NCL" and c.lower() in ("obc", "obc ncl", "obc_ncl")) or (k == "General" and c.lower() in ("gen", "open", "general (open)")):
            return k
    raise ValueError("Category must be one of: " + ", ".join(CATEGORIES))


def crl_to_category_rank(rank, category="General"):
    return max(1, int(round(float(rank) * CATEGORY_SHARE[normalise_category(category)])))


def category_rank_to_crl(cat_rank, category="General"):
    return float(cat_rank) / CATEGORY_SHARE[normalise_category(category)]


def marks_to_percentage(total_marks):
    """Percentage of the maximum marks scored (total / 300 x 100)."""
    return round(100.0 * float(total_marks) / MAX_TOTAL, 2)
