"""Train ensemble regressors on the SYNTHETIC student dataset.

Targets
  total_marks          (regression on raw value)
  expected_percentile  (regression on raw value)
  expected_rank        (regression on log(rank): rank spans 1..1.2M, so log-scale is the sensible target;
                        predictions are converted back with exp())
Features: physics, chemistry, mathematics marks only.
Models: RandomForest, XGBoost, GradientBoosting, Voting (average of the three), Stacking (ridge meta-learner).
College is NOT a numerical target: it is derived from predicted rank via ml/colleges.py.
"""
import json
import os
import sys
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import (GradientBoostingRegressor, RandomForestRegressor, StackingRegressor, VotingRegressor)
from sklearn.linear_model import RidgeCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "datasets", "student_performance_dataset.csv")
MODEL_DIR = os.path.join(ROOT, "ml", "saved_models")
FEATURES = ["physics_marks", "chemistry_marks", "mathematics_marks"]
TARGETS = {"total_marks": "total_marks", "expected_percentile": "expected_percentile", "expected_rank": "log_rank"}
SEED = 42


def base_models():
    return {
        "RandomForest": RandomForestRegressor(n_estimators=100, min_samples_leaf=8, n_jobs=-1, random_state=SEED),
        "XGBoost": XGBRegressor(n_estimators=250, max_depth=4, learning_rate=0.08, subsample=0.9, n_jobs=-1, random_state=SEED, verbosity=0),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=200, max_depth=3, learning_rate=0.08, random_state=SEED),
    }


def build_all():
    b = base_models()
    est = [(k, v) for k, v in b.items()]
    models = dict(b)
    models["Voting"] = VotingRegressor([(k, type(v)(**v.get_params())) for k, v in est], n_jobs=1)
    models["Stacking"] = StackingRegressor([(k, type(v)(**v.get_params())) for k, v in est], final_estimator=RidgeCV(), cv=3, n_jobs=1)
    return models


def load_xy():
    df = pd.read_csv(DATA)
    X = df[FEATURES].to_numpy(dtype=float)
    Y = {"total_marks": df["total_marks"].to_numpy(float), "expected_percentile": df["expected_percentile"].to_numpy(float),
         "expected_rank": np.log(df["expected_rank"].to_numpy(float))}
    return df, X, Y


def metrics(y_true, y_pred):
    return {"MAE": float(mean_absolute_error(y_true, y_pred)), "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))), "R2": float(r2_score(y_true, y_pred))}


def train(verbose=True):
    os.makedirs(MODEL_DIR, exist_ok=True)
    for f in os.listdir(MODEL_DIR):
        if f.endswith(".joblib"): os.remove(os.path.join(MODEL_DIR, f))
    df, X, Y = load_xy()
    idx = np.arange(len(df)); tr, te = train_test_split(idx, test_size=0.2, random_state=SEED)
    results, best = [], {}
    for target in TARGETS:
        y = Y[target]; scores = {}
        for name, model in build_all().items():
            t0 = time.time(); model.fit(X[tr], y[tr]); pred = model.predict(X[te])
            m = metrics(y[te], pred)
            if target == "expected_rank":  # also report on the original rank scale
                m_rank = metrics(np.exp(y[te]), np.exp(pred)); m["MAE_rank_scale"] = m_rank["MAE"]; m["RMSE_rank_scale"] = m_rank["RMSE"]
            m.update(target=target, model=name, train_seconds=round(time.time() - t0, 1)); results.append(m); scores[name] = (m["RMSE"], model)
            if verbose: print(f"  {target:20s} {name:17s} MAE={m['MAE']:.4f} RMSE={m['RMSE']:.4f} R2={m['R2']:.5f} ({m['train_seconds']}s)")
        best[target] = min(scores, key=lambda k: scores[k][0])
        joblib.dump(scores[best[target]][1], os.path.join(MODEL_DIR, f"{target}__{best[target]}.joblib"), compress=3)  # only the best model is persisted
    meta = {"features": FEATURES, "targets": TARGETS, "best_model": best, "n_train": int(len(tr)), "n_test": int(len(te)),
            "data_type": "SYNTHETIC", "results": results,
            "disclaimer": "Metrics are measured on synthetic data and do NOT represent real-world JEE Main prediction accuracy."}
    with open(os.path.join(MODEL_DIR, "metadata.json"), "w") as fh: json.dump(meta, fh, indent=2)
    if verbose: print("Best model per target:", best)
    return meta


if __name__ == "__main__":
    train()
