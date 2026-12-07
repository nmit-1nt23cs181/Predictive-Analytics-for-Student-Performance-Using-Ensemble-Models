"""Print the model-comparison table (MAE, RMSE, R2) saved by train_models.py."""
import json
import os
import sys
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META = os.path.join(ROOT, "ml", "saved_models", "metadata.json")
DISCLAIMER = "These predictions are generated using synthetic training data and are for academic demonstration purposes only."


def load_results():
    if not os.path.exists(META):
        sys.path.insert(0, ROOT)
        from ml.train_models import train
        train(verbose=False)
    return json.load(open(META))


def main():
    meta = load_results(); df = pd.DataFrame(meta["results"])
    for target, g in df.groupby("target", sort=False):
        print(f"\n=== {target} (best by RMSE: {meta['best_model'][target]}) ===")
        cols = ["model", "MAE", "RMSE", "R2"] + (["MAE_rank_scale"] if "MAE_rank_scale" in g else [])
        print(g[cols].round(4).to_string(index=False))
    out = os.path.join(ROOT, "reports", "model_comparison.csv"); os.makedirs(os.path.dirname(out), exist_ok=True); df.to_csv(out, index=False)
    print(f"\nSaved {out}\n{DISCLAIMER}\n(Metrics are on synthetic data; they do not reflect real-world JEE accuracy.)")


if __name__ == "__main__":
    main()
