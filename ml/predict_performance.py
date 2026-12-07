"""Inference helpers: marks -> predicted total, percentile, rank, expected college."""
import json
import os
import sys
import threading
import joblib
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from ml import colleges  # noqa: E402
from ml.score_mapping import (DISCLAIMER, NORMALISATION_NOTE, ILLUSTRATIVE_COLLEGE_NOTE, CATEGORY_NOTE,  # noqa: E402
                              normalise_category, marks_to_percentage)

MODEL_DIR = os.path.join(ROOT, "ml", "saved_models")
_lock = threading.Lock(); _cache = {}


def _load():
    if _cache: return _cache
    with _lock:
        if _cache: return _cache
        try:
            meta = json.load(open(os.path.join(MODEL_DIR, "metadata.json")))
            models = {t: joblib.load(os.path.join(MODEL_DIR, f"{t}__{meta['best_model'][t]}.joblib")) for t in meta["targets"]}
        except Exception:  # missing or incompatible saved models -> retrain from the synthetic CSV
            from ml.train_models import train
            meta = train(verbose=False)
            models = {t: joblib.load(os.path.join(MODEL_DIR, f"{t}__{meta['best_model'][t]}.joblib")) for t in meta["targets"]}
        _cache.update(meta=meta, models=models)
    return _cache


def predict(physics, chemistry, mathematics, category="General"):
    """Marks are each out of 100. Returns estimates plus mandatory disclaimers."""
    category = normalise_category(category)
    vals = [float(physics), float(chemistry), float(mathematics)]
    if any(v < 0 or v > 100 for v in vals):
        raise ValueError("Each subject mark must be between 0 and 100")
    c = _load(); X = np.array([vals])
    total = float(np.clip(c["models"]["total_marks"].predict(X)[0], 0, 300))
    pct = float(np.clip(c["models"]["expected_percentile"].predict(X)[0], 0, 100))
    rank = int(max(1, round(float(np.exp(c["models"]["expected_rank"].predict(X)[0])))))
    rec = colleges.recommend(rank, 5, category)
    iiit = colleges.recommend(rank, 5, category, college_type="IIIT")
    return {"physics": vals[0], "chemistry": vals[1], "mathematics": vals[2],
            "predicted_total_marks": round(total, 1), "predicted_percentage": marks_to_percentage(total), "predicted_percentile": round(pct, 3),
            "predicted_rank": rank, "category": category, "category_rank": rec["category_rank"],
            "expected_college": rec["expected_college"], "college_options": rec["options"],
            "iiit_expected": iiit["expected_college"], "iiit_options": iiit["options"],
            "models_used": c["meta"]["best_model"], "data_type": "SYNTHETIC",
            "disclaimer": DISCLAIMER, "normalisation_note": NORMALISATION_NOTE, "college_note": ILLUSTRATIVE_COLLEGE_NOTE, "category_note": CATEGORY_NOTE}


if __name__ == "__main__":
    import pprint
    a = [float(x) for x in sys.argv[1:4]] or [60, 70, 55]
    pprint.pprint(predict(*a, category=sys.argv[4] if len(sys.argv) > 4 else "General"))
