"""End-to-end test-suite. Run:  python -m pytest tests -v"""
import json
import os
import sqlite3
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "data_generation"))
_tmp = tempfile.mkdtemp()
os.environ["JEE_DATA_DIR"] = _tmp; os.environ["JEE_DB"] = os.path.join(_tmp, "test.db")

import pytest  # noqa: E402
import pandas as pd  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app import analysis, questions as qb, db  # noqa: E402
from backend.app.config import MOCK  # noqa: E402
import generate_student_dataset as gs  # noqa: E402
import generate_question_bank as gq  # noqa: E402
import generate_college_dataset as gc  # noqa: E402
from ml import colleges  # noqa: E402
from ml.predict_performance import predict  # noqa: E402
from ml.score_mapping import DISCLAIMER  # noqa: E402

client = TestClient(app)


def signup(email="a@test.com", pw="password123"):
    r = client.post("/api/auth/register", json={"name": "Test Student", "email": email, "password": pw})
    assert r.status_code == 201, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


@pytest.fixture(scope="module")
def H():
    return signup()


# ---------------------------------------------------------------- datasets
def test_student_dataset_generation_and_validation():
    df = gs.generate(2000)  # small run; the full 10,000 file is validated in test_validate_saved_files
    subj = ["physics_marks", "chemistry_marks", "mathematics_marks"]
    assert (df[subj].sum(axis=1) == df["total_marks"]).all()
    assert df[subj].min().min() >= 0 and df[subj].max().max() <= 100
    assert df["expected_percentile"].between(0, 100).all() and (df["expected_rank"] >= 1).all()
    assert not df.isnull().any().any() and not df["student_id"].duplicated().any()
    assert df["data_source"].str.contains("SYNTHETIC").all()
    d = df.sort_values("total_marks")
    assert d["expected_percentile"].corr(d["total_marks"], method="spearman") > 0.99
    assert d["expected_rank"].corr(d["total_marks"], method="spearman") < -0.99
    assert gs.generate(500, seed=7).equals(gs.generate(500, seed=7))  # reproducible


def test_question_bank_generation_validation():
    bank = gq.generate()
    assert len(bank) == 300 and not gq.check_bank(bank)
    for s in ("Physics", "Chemistry", "Mathematics"):
        assert sum(q["subject"] == s for q in bank) == 100
    assert all(q["source"] == "Original Practice Question" and q["year"] is None for q in bank)
    assert {q["question_type"] for q in bank} == {"MCQ", "NUMERICAL"}
    assert len({q["question_text"] for q in bank}) == 300
    for q in bank:
        if q["question_type"] == "MCQ":
            assert len({q[f"option_{L}"] for L in "ABCD"}) == 4


def test_validate_saved_files():
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(ROOT, "data_generation", "validate_datasets.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert len(pd.read_csv(os.path.join(ROOT, "datasets", "student_performance_dataset.csv"))) >= 10000


def test_college_table_illustrative():
    df = gc.build()
    assert df["data_source"].str.contains("Illustrative").all() and df["closing_rank"].gt(0).all()
    assert colleges.expected_college(1).startswith("IIIT Hyderabad")
    assert "No match" in colleges.expected_college(10_000_000)


# ---------------------------------------------------------------- ML
def test_ml_metadata_and_models():
    meta = json.load(open(os.path.join(ROOT, "ml", "saved_models", "metadata.json")))
    models = {r["model"] for r in meta["results"]}
    assert {"RandomForest", "XGBoost", "GradientBoosting", "Voting", "Stacking"} <= models
    for r in meta["results"]:
        assert {"MAE", "RMSE", "R2"} <= set(r)
    assert set(meta["targets"]) == {"total_marks", "expected_percentile", "expected_rank"}


def test_predictions_monotone_and_disclaimer():
    lo, hi = predict(30, 30, 30), predict(80, 85, 90)
    assert hi["predicted_total_marks"] > lo["predicted_total_marks"]
    assert hi["predicted_percentile"] > lo["predicted_percentile"]
    assert hi["predicted_rank"] < lo["predicted_rank"]
    assert abs(predict(60, 70, 50)["predicted_total_marks"] - 180) < 10
    assert hi["disclaimer"] == DISCLAIMER and hi["data_type"] == "SYNTHETIC"
    assert hi["expected_college"] == colleges.expected_college(hi["predicted_rank"])
    with pytest.raises(ValueError):
        predict(101, 0, 0)


# ---------------------------------------------------------------- auth
def test_auth_flow():
    assert client.get("/api/auth/me").status_code == 401
    h = signup("auth@test.com")
    assert client.post("/api/auth/register", json={"name": "X Y", "email": "auth@test.com", "password": "password123"}).status_code == 409
    assert client.post("/api/auth/register", json={"name": "X Y", "email": "bad", "password": "password123"}).status_code == 422
    assert client.post("/api/auth/register", json={"name": "X Y", "email": "s@test.com", "password": "short"}).status_code == 422
    assert client.post("/api/auth/login", json={"email": "auth@test.com", "password": "wrong-pass"}).status_code == 401
    r = client.post("/api/auth/login", json={"email": "auth@test.com", "password": "password123"})
    assert r.status_code == 200 and "token" in r.json()
    assert client.get("/api/auth/me", headers=h).json()["email"] == "auth@test.com"
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401
    with sqlite3.connect(os.environ["JEE_DB"]) as c:  # password must be hashed
        stored = c.execute("SELECT password_hash FROM users WHERE email='auth@test.com'").fetchone()[0]
    assert stored.startswith("pbkdf2_sha256$") and "password123" not in stored
    assert client.put("/api/auth/profile", headers=h, json={"name": "New Name"}).json()["name"] == "New Name"


def test_manual_prediction_endpoint(H):
    r = client.post("/api/predict", headers=H, json={"physics": 55, "chemistry": 65, "mathematics": 40})
    assert r.status_code == 200
    j = r.json(); assert j["predicted_rank"] > 0 and 0 <= j["predicted_percentile"] <= 100 and j["college_note"]
    assert client.post("/api/predict", headers=H, json={"physics": 155, "chemistry": 65, "mathematics": 40}).status_code == 422
    assert len(client.get("/api/predictions", headers=H).json()) >= 1


# ---------------------------------------------------------------- mock paper generation
def test_paper_structure_and_diversity():
    papers = [qb.generate_paper() for _ in range(5)]
    for p in papers:
        assert len(p) == 60 and len({q["question_id"] for q in p}) == 60
        for s in ("Physics", "Chemistry", "Mathematics"):
            sub = [q for q in p if q["subject"] == s]
            assert len(sub) == 20
            diffs = [q["difficulty_level"] for q in sub]
            assert diffs.count("hard") == 4 and diffs.count("easy") == 6 and diffs.count("medium") == 10
            assert len({q["chapter"] for q in sub}) >= 12  # chapter spread
    assert len({tuple(q["question_id"] for q in p) for p in papers}) == 5  # different students -> different papers


def test_no_answer_leak_before_submit():
    h = signup("leak@test.com")
    aid = client.post("/api/mock/start", headers=h).json()["id"]
    state = client.get(f"/api/mock/{aid}", headers=h)
    txt = state.text
    assert "correct_answer" not in txt and "detailed_explanation" not in txt and "tolerance" not in txt
    assert client.get(f"/api/mock/{aid}/result", headers=h).status_code == 403
    assert client.get(f"/api/mock/{aid}/report.pdf", headers=h).status_code == 403
    assert state.json()["total_questions"] == 60 and state.json()["duration_seconds"] == MOCK["duration_minutes"] * 60


def test_resume_and_persistence_after_refresh():
    h = signup("resume@test.com")
    r = client.post("/api/mock/start", headers=h).json(); aid = r["id"]
    qs = client.get(f"/api/mock/{aid}", headers=h).json()["questions"]
    mcq = next(q for q in qs if q["question_type"] == "MCQ")
    assert client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": mcq["question_id"], "response": "c", "marked": True, "time_spent_delta": 42}).json()["status"] == "answered_marked"
    r2 = client.post("/api/mock/start", headers=h).json()  # "refresh": same attempt comes back
    assert r2["id"] == aid and r2["resumed"]
    again = {q["question_id"]: q for q in client.get(f"/api/mock/{aid}", headers=h).json()["questions"]}
    assert again[mcq["question_id"]]["response"] == "C" and again[mcq["question_id"]]["time_spent"] == 42
    assert client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": mcq["question_id"], "response": "Z"}).status_code == 422
    assert client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": "NOPE-1", "response": "A"}).status_code == 404
    other = signup("other@test.com")
    assert client.get(f"/api/mock/{aid}", headers=other).status_code == 404  # isolation between students


# ---------------------------------------------------------------- scoring and analysis
def _answer_wrong(q):
    full = qb.get(q["question_id"])
    if full["question_type"] == "MCQ":
        return "A" if full["correct_answer"] != "A" else "B"
    return str(float(full["correct_answer"]) + 1000)


def test_scoring_negative_marking_and_analysis():
    h = signup("score@test.com")
    aid = client.post("/api/mock/start", headers=h).json()["id"]
    qs = client.get(f"/api/mock/{aid}", headers=h).json()["questions"]
    phys = [q for q in qs if q["subject"] == "Physics"]; chem = [q for q in qs if q["subject"] == "Chemistry"]
    exp_correct = exp_wrong = 0
    for q in phys[:10]:   # 10 correct physics, 400 s each (slow)
        client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": q["question_id"], "response": str(qb.get(q["question_id"])["correct_answer"]), "time_spent_delta": 400}); exp_correct += 1
    for q in chem[:6]:    # 6 wrong chemistry, 10 s each (rushed)
        client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": q["question_id"], "response": _answer_wrong(q), "time_spent_delta": 10}); exp_wrong += 1
    assert client.post(f"/api/mock/{aid}/submit", headers=h).status_code == 200
    res = client.get(f"/api/mock/{aid}/result", headers=h).json()
    assert res["correct"] == exp_correct and res["incorrect"] == exp_wrong and res["unattempted"] == 60 - exp_correct - exp_wrong
    assert res["score"] == exp_correct * 4 - exp_wrong * 1 and res["max_score"] == 240
    assert res["subjects"]["Physics"]["score"] == 40 and res["subjects"]["Chemistry"]["score"] == -6 and res["subjects"]["Mathematics"]["score"] == 0
    assert res["accuracy"] == round(100 * 10 / 16, 1)
    assert res["subjects"]["Chemistry"]["accuracy"] == 0.0
    # topic analysis
    assert res["categories"] and all(c["level"] in ("strong", "average", "weak") for c in res["categories"])
    assert any(c["level"] == "weak" for c in res["categories"]) and res["suggestions"]
    # time analysis
    t = res["timing"]
    assert t["time_spent_sec"] == 4000 + 60 and len(t["slow_questions"]) == 10 and len(t["quick_questions"]) == 6 and len(t["unattempted_questions"]) == 44
    assert any(b["bucket"] == "over 5 min" and b["accuracy"] == 100.0 for b in t["accuracy_vs_time"]) and t["verdict"] and not t["effective"]
    # answers/explanations are revealed only now
    rv = res["review"][0]; assert rv["correct_answer"] is not None and len(rv["detailed_explanation"]) > 10
    # prediction from the mock was stored and carries the disclaimer
    assert res["prediction"]["disclaimer"] == DISCLAIMER and res["prediction"]["predicted_rank"] > 0
    # submission is final
    assert client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": qs[0]["question_id"], "response": "A"}).status_code == 409
    # PDF report
    pdf = client.get(f"/api/mock/{aid}/report.pdf", headers=h)
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF" and len(pdf.content) > 2500


def test_numerical_tolerance_scoring():
    q = next(x for x in qb.bank()["list"] if x["question_type"] == "NUMERICAL" and x["tolerance"] > 0)
    ans = float(q["correct_answer"])
    assert analysis.is_correct(q, str(ans * 1.005)) is True
    assert analysis.is_correct(q, str(ans * 1.05)) is False
    assert analysis.is_correct(q, "abc") is False and analysis.is_correct(q, "") is None


def test_automatic_submission_when_timer_expires():
    h = signup("timer@test.com")
    aid = client.post("/api/mock/start", headers=h).json()["id"]
    qs = client.get(f"/api/mock/{aid}", headers=h).json()["questions"]
    client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": qs[0]["question_id"], "response": str(qb.get(qs[0]["question_id"])["correct_answer"])})
    with sqlite3.connect(os.environ["JEE_DB"]) as c:  # pretend the test started long ago
        c.execute("UPDATE mock_attempts SET started_at=started_at-? WHERE id=?", (MOCK["duration_minutes"] * 60 + 5, aid))
    st = client.get(f"/api/mock/{aid}", headers=h).json()
    assert st["status"] == "submitted" and st["auto_submitted"] and st["remaining_seconds"] == 0
    res = client.get(f"/api/mock/{aid}/result", headers=h).json()
    assert res["auto_submitted"] and res["correct"] == 1
    assert client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": qs[1]["question_id"], "response": "A"}).status_code == 409
    assert client.post("/api/mock/start", headers=h).json()["resumed"] is False  # a fresh test can start


def test_remaining_time_counts_down():
    h = signup("clock@test.com")
    aid = client.post("/api/mock/start", headers=h).json()["id"]
    r1 = client.get(f"/api/mock/{aid}", headers=h).json()["remaining_seconds"]; time.sleep(1.1)
    r2 = client.get(f"/api/mock/{aid}", headers=h).json()["remaining_seconds"]
    assert r1 - r2 >= 1 and r1 <= MOCK["duration_minutes"] * 60


# ---------------------------------------------------------------- dream college + dashboard
def test_dream_college_gap_analysis(H):
    r = client.post("/api/dream", headers=H, json={"college": "NIT Warangal", "branch": "Computer Science and Engineering", "current_marks": 120})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["target"]["rank"] == 3600 and j["target"]["marks"] > 120 and j["gap"]["marks"] > 0 and not j["meets_target"]
    assert abs(sum(s["improvement"] for s in j["per_subject"]) - j["gap"]["marks"]) < 1.0
    assert j["plan"] and j["current"]["percentile"] < j["target"]["percentile"] and j["current"]["rank"] > j["target"]["rank"]
    assert any("Illustrative" in n or "illustrative" in n for n in j["notes"])
    ok = client.post("/api/dream", headers=H, json={"college": "NIT Agartala", "branch": "Civil Engineering", "current_marks": 280}).json()
    assert ok["meets_target"] and ok["gap"]["marks"] == 0
    assert client.post("/api/dream", headers=H, json={"college": "Nowhere", "branch": "X", "current_marks": 100}).status_code == 400
    by_rank = client.post("/api/dream", headers=H, json={"college": "NIT Warangal", "branch": "Computer Science and Engineering", "current_rank": 90000}).json()
    assert by_rank["current"]["marks"] < j["target"]["marks"] and "marks (from rank)" in by_rank["derived_fields"]
    assert client.get("/api/dream/latest", headers=H).json()["college"] == "NIT Warangal"


def test_dashboard_and_history():
    h = signup("dash@test.com")
    assert client.get("/api/dashboard", headers=h).json()["mock_count"] == 0
    client.post("/api/predict", headers=h, json={"physics": 50, "chemistry": 60, "mathematics": 45})
    for _ in range(2):
        aid = client.post("/api/mock/start", headers=h).json()["id"]
        qs = client.get(f"/api/mock/{aid}", headers=h).json()["questions"]
        for q in qs[:30]:
            client.post(f"/api/mock/{aid}/answer", headers=h, json={"question_id": q["question_id"], "response": str(qb.get(q["question_id"])["correct_answer"]), "time_spent_delta": 90})
        client.post(f"/api/mock/{aid}/submit", headers=h)
    client.post("/api/dream", headers=h, json={"college": "NIT Calicut", "branch": "Mechanical Engineering"})
    d = client.get("/api/dashboard", headers=h).json()
    assert d["mock_count"] == 2 and d["average_score"] > 0 and d["latest_marks"] and d["latest_prediction"]["source"] == "mock"
    assert d["dream"] and 0 <= d["dream"]["progress_pct"] <= 100 and d["strong_topics"] is not None
    hist = client.get("/api/mock/history", headers=h).json()
    assert len(hist) == 2 and all(x["status"] == "submitted" for x in hist)
    assert len(client.get("/api/predictions", headers=h).json()) == 3  # 1 manual + 2 mock
    meta = client.get("/api/meta").json()
    assert meta["disclaimer"] == DISCLAIMER and "custom mock-test format" in meta["format_note"] and "NIT Warangal" in meta["colleges"]


def test_frontend_served():
    assert client.get("/").status_code == 200
    assert client.get("/static/app.js").status_code == 200


# ---------------------------------------------------------------- category + IIIT + percentage
def test_category_columns_and_many_iiits():
    df = gc.build()
    for c in ("closing_rank_ews", "closing_rank_obc_ncl", "closing_rank_sc", "closing_rank_st"):
        assert df[c].gt(0).all()
    assert df["college_name"][df["college_type"] == "IIIT"].nunique() >= 25
    for n in ("IIIT Hyderabad", "IIIT Bangalore", "IIIT Delhi", "IIIT Sri City", "IIIT Kota", "IIIT Pune"):
        assert n in set(df["college_name"])


def test_category_changes_college_and_percentage():
    gen, sc = predict(60, 60, 60, "General"), predict(60, 60, 60, "SC")
    assert gen["predicted_rank"] == sc["predicted_rank"] and gen["predicted_percentage"] == round(gen["predicted_total_marks"] / 3, 2)
    assert sc["category"] == "SC" and sc["category_rank"] < gen["category_rank"]
    # with relaxed category cut-offs a reserved candidate reaches an equal-or-better college than a General candidate of the same rank
    r = 20000
    g, o = colleges.recommend(r, 1, "General"), colleges.recommend(r, 1, "OBC-NCL")
    assert colleges.load().set_index(["college_name", "branch"]).loc[tuple(o["expected_college"].split(" - ", 1))]["closing_rank"] <= \
        colleges.load().set_index(["college_name", "branch"]).loc[tuple(g["expected_college"].split(" - ", 1))]["closing_rank"]
    assert all(x["college_type"] == "IIIT" for x in predict(80, 80, 80, "EWS")["iiit_options"])
    with pytest.raises(ValueError):
        predict(60, 60, 60, "Martian")


def test_category_api_and_profile(H):
    assert "EWS" in client.get("/api/meta").json()["categories"]
    assert client.put("/api/auth/profile", headers=H, json={"category": "ST"}).json()["category"] == "ST"
    j = client.post("/api/predict", headers=H, json={"physics": 55, "chemistry": 65, "mathematics": 40}).json()
    assert j["category"] == "ST" and "predicted_percentage" in j and j["iiit_options"] is not None
    j2 = client.post("/api/predict", headers=H, json={"physics": 55, "chemistry": 65, "mathematics": 40, "category": "General"}).json()
    assert j2["category"] == "General"
    assert client.post("/api/predict", headers=H, json={"physics": 55, "chemistry": 65, "mathematics": 40, "category": "xyz"}).status_code == 422
    d = client.post("/api/dream", headers=H, json={"college": "IIIT Hyderabad", "branch": "Computer Science and Engineering", "current_marks": 150, "category": "SC"}).json()
    g = client.post("/api/dream", headers=H, json={"college": "IIIT Hyderabad", "branch": "Computer Science and Engineering", "current_marks": 150, "category": "General"}).json()
    assert d["category"] == "SC" and d["target"]["rank"] > g["target"]["rank"] and d["current"]["percentage"] == 50.0
