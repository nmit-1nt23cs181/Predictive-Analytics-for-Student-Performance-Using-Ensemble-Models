"""One-command setup: generate datasets -> validate -> train ensemble models -> print comparison.

    python setup_project.py
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STEPS = [("Generating ILLUSTRATIVE college cutoffs", "data_generation/generate_college_dataset.py"),
         ("Generating SYNTHETIC student dataset", "data_generation/generate_student_dataset.py"),
         ("Generating original question bank", "data_generation/generate_question_bank.py"),
         ("Validating all datasets", "data_generation/validate_datasets.py"),
         ("Training ensemble models", "ml/train_models.py"),
         ("Evaluating / comparing models", "ml/evaluate_models.py")]

for title, script in STEPS:
    print(f"\n=== {title} ===", flush=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, script)], cwd=ROOT)
    if r.returncode:
        sys.exit(f"Step failed: {script}")
print("\nSetup complete. Start the app with:  python run.py   (then open http://127.0.0.1:8000)")
