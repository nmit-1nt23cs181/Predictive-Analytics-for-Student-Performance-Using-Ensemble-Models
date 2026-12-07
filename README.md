# Predictive Analytics for Student Performance Using Ensemble Models
JEE Main-style mock tests, performance analysis, rank/college estimates and dream-college gap analysis.

> **These predictions are generated using synthetic training data and are for academic demonstration purposes only.**
> Percentile/rank/college values are *estimates* from a model trained on synthetic data and an illustrative mapping.
> Actual JEE Main percentile depends on session-wise normalisation. College cutoffs are **illustrative**, not official JoSAA/CSAB data.
> Questions are **"Original JEE Main-style practice questions"**, not previous-year papers. The 60-question paper is our custom format,
> not an exact reproduction of the official JEE Main paper.

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python setup_project.py        # generates datasets, validates them, trains + compares models (~30 s)
python run.py                  # open http://127.0.0.1:8000
python -m pytest tests -v      # optional: 21 automated tests
```
(Datasets and trained models are already included in this ZIP; `setup_project.py` regenerates them reproducibly. If saved models
are incompatible with your scikit-learn/XGBoost version they are retrained automatically on first use.)
Docker: `docker build -t jee-lab . && docker run -p 8000:8000 -v jeedata:/app/data jee-lab`

## New: category-wise prediction, more IIITs, percentage
* **Category**: choose General, EWS, OBC-NCL, SC or ST on the Predict page, the Dream College page, or once in your Profile (used as the default and for mock-test predictions).
  The predicted All India Rank is converted to an estimated *category rank* and compared with category-specific closing ranks (`closing_rank_ews / _obc_ncl / _sc / _st`
  in `datasets/college_cutoffs.csv`; `closing_rank` = General/Open). The category share of candidates and the relaxation factors are **illustrative** assumptions
  (see `data_generation/generate_college_dataset.py` and `ml/score_mapping.py`). Home-state/other-state quota, gender-neutral/female seats and PwD seats are not modelled.
* **More IIITs**: 28 IIITs/IIITDMs now (IIIT Hyderabad, Bangalore, Delhi, Allahabad, Sri City, Kota, Lucknow, Pune, Vadodara, Nagpur, Surat, Bhopal, Dharwad, Kalyani, Ranchi, Una, Sonepat,
  Tiruchirappalli, Bhubaneswar, Kottayam, Bhagalpur, Naya Raipur, Raichur, Manipur, Agartala, Senapati, IIITDM Kancheepuram/Jabalpur/Kurnool, Guwahati, Gwalior).
  Every prediction shows an **Expected IIIT** list next to the overall expected colleges. IIIT cutoffs are illustrative (several IIITs run their own admission channels in reality).
* **Percentage**: predictions, the dashboard history, the PDF report and Dream College analysis now show percentage (marks / 300 x 100) next to percentile.
* Existing SQLite databases are upgraded automatically (new columns are added on start-up).

## Student journey (all implemented)
Register/login (PBKDF2-hashed passwords, JWT) -> enter P/C/M marks **or** take a 60-question timed mock -> predicted marks, percentile, rank,
expected college -> topic-wise strong/average/weak analysis, time-management analysis, suggestions, PDF report -> Dream College gap analysis with
subject-wise plan -> dashboard with history and progress.

## Layout
```
data_generation/  generate_student_dataset.py  generate_question_bank.py (+ qb_*.py templates)  generate_college_dataset.py  validate_datasets.py
datasets/         student_performance_dataset.csv (10,000 SYNTHETIC rows)  jee_main_question_bank.json/.csv (300 questions)  college_cutoffs.csv (ILLUSTRATIVE)
ml/               train_models.py  evaluate_models.py  predict_performance.py  score_mapping.py  colleges.py  saved_models/
backend/app/      FastAPI: main.py auth.py db.py questions.py (paper generation) analysis.py gap.py report.py config.py
frontend/         index.html  style.css  app.js   (no build step; served by FastAPI)
tests/            test_all.py (API/ML/data tests)  ui_smoke.py (Playwright browser test)
reports/          model_comparison.csv  test_results.txt  ui_smoke_results.txt
```

## How the pieces work
* **Student dataset**: marks drawn from a latent-ability model, total = sum; percentile from an illustrative monotone marks->percentile table (+ tiny
  "normalisation" noise); rank from percentile over an illustrative 12 lakh candidate pool; college from rank + `college_cutoffs.csv`. Every row is labelled SYNTHETIC.
* **Models**: Random Forest, XGBoost, Gradient Boosting, Voting and Stacking regressors on P/C/M marks. Targets: total marks, percentile and
  **log(rank)** (rank spans 1 to 1.2 million). College is *not* a model target; it is derived from predicted rank. MAE/RMSE/R2 are in `reports/model_comparison.csv`.
  These scores measure how well models recover the synthetic generator and **say nothing about real JEE accuracy** (e.g. total marks is just a sum).
* **Question bank**: 300 questions (100 per subject, all listed chapters), generated from parametric templates whose answers are computed in
  Python (so keys match the text); ~80% MCQ, ~20% numerical with tolerance. Each has explanation, difficulty, marks, `source="Original Practice Question"`, `year=null`.
  Variety is limited to what the templates allow; have a subject expert review the bank before using it for high-stakes preparation.
* **Paper generation**: 20 questions per subject, 6 easy / 10 medium / 4 hard, chapter-balanced, no repeats, random per attempt; answer key stays in the backend.
* **Timer**: server-authoritative. Refreshing never loses progress; expiry auto-submits (also enforced server-side).
* **Scoring**: configurable (env `JEE_MARKS_CORRECT`, `JEE_MARKS_WRONG`, `JEE_MOCK_MINUTES`); defaults +4 / -1 / 180 min. Max score is 240 for 60 questions.
  For prediction, each subject score is scaled to 0-100 (negative scores count as 0).
* **Replacing synthetic data later**: drop a real CSV with the same columns into `datasets/student_performance_dataset.csv`, real cutoffs into
  `college_cutoffs.csv` (same columns), then `python ml/train_models.py`. Update the anchors in `ml/score_mapping.py` or replace them with real percentile tables.

## Configuration / deployment notes
`JEE_SECRET` (JWT key; auto-generated into `data/secret.key` otherwise), `JEE_DB`, `JEE_DATA_DIR`, `JEE_TOKEN_HOURS`. SQLite is used for simplicity;
for multi-user production swap in PostgreSQL, run behind HTTPS, set `JEE_SECRET`, and add rate limiting / email verification (not included).
