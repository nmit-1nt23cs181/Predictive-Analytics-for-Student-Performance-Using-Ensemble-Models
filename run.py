"""Start the web app:  python run.py [--port 8000] [--host 127.0.0.1]"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--host", default="127.0.0.1"); ap.add_argument("--port", type=int, default=8000); a = ap.parse_args()
    need = [os.path.join(ROOT, "datasets", f) for f in ("jee_main_question_bank.json", "college_cutoffs.csv", "student_performance_dataset.csv")]
    if not all(os.path.exists(p) for p in need):
        sys.exit("Datasets missing. Run:  python setup_project.py")
    import uvicorn
    uvicorn.run("backend.app.main:app", host=a.host, port=a.port)
