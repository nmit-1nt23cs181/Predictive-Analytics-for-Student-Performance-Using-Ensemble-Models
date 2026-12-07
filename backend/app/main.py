import json
import re
from collections import defaultdict
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import analysis, auth, db, gap, questions as qb
from .config import FORMAT_NOTE, FRONTEND_DIR, MOCK
from .report import build_pdf
from ml import colleges
from ml.predict_performance import predict as ml_predict
from ml.score_mapping import CATEGORIES, CATEGORY_NOTE, DISCLAIMER, ILLUSTRATIVE_COLLEGE_NOTE, NORMALISATION_NOTE, normalise_category

app = FastAPI(title="Predictive Analytics for Student Performance Using Ensemble Models", version="1.0")
db.init()


# ------------------------------------------------------------------ schemas
class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: str
    password: str


def _cat(v):
    try:
        return normalise_category(v)
    except ValueError as e:
        raise HTTPException(422, str(e))


class ProfileIn(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    category: Optional[str] = None
    target_college: Optional[str] = None
    target_branch: Optional[str] = None


class MarksIn(BaseModel):
    physics: float = Field(ge=0, le=100)
    chemistry: float = Field(ge=0, le=100)
    mathematics: float = Field(ge=0, le=100)
    category: Optional[str] = None  # General / EWS / OBC-NCL / SC / ST; defaults to the profile category


class AnswerIn(BaseModel):
    question_id: str
    response: Optional[str] = None
    marked: bool = False
    time_spent_delta: int = Field(default=0, ge=0, le=3600)


class DreamIn(BaseModel):
    college: str
    branch: str
    current_marks: Optional[float] = Field(default=None, ge=0, le=300)
    current_percentile: Optional[float] = Field(default=None, ge=0, le=100)
    current_rank: Optional[int] = Field(default=None, ge=1)
    physics: Optional[float] = Field(default=None, ge=0, le=100)
    chemistry: Optional[float] = Field(default=None, ge=0, le=100)
    mathematics: Optional[float] = Field(default=None, ge=0, le=100)
    category: Optional[str] = None


def user_out(u):
    return {k: u[k] for k in ("id", "name", "email", "target_college", "target_branch")} | {"category": u.get("category") or "General"}


# ------------------------------------------------------------------ meta
@app.get("/api/meta")
def meta():
    df = colleges.load()
    tree = defaultdict(list)
    for r in df.itertuples():
        tree[r.college_name].append({"branch": r.branch, "closing_rank": int(r.closing_rank), "college_type": r.college_type})
    return {"disclaimer": DISCLAIMER, "normalisation_note": NORMALISATION_NOTE, "college_note": ILLUSTRATIVE_COLLEGE_NOTE, "category_note": CATEGORY_NOTE, "categories": CATEGORIES, "format_note": FORMAT_NOTE,
            "mock": MOCK, "colleges": tree, "question_bank": {"total": len(qb.bank()["list"]), "label": qb.bank()["meta"].get("label")}}


# ------------------------------------------------------------------ auth
@app.post("/api/auth/register", status_code=201)
def register(body: RegisterIn):
    with db.conn() as c:
        if c.execute("SELECT 1 FROM users WHERE email=?", (body.email.lower(),)).fetchone():
            raise HTTPException(409, "An account with this email already exists")
        cur = c.execute("INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)", (body.name.strip(), body.email.lower(), auth.hash_password(body.password), db.now()))
        uid = cur.lastrowid
        u = dict(c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone())
    return {"token": auth.make_token(uid), "user": user_out(u)}


@app.post("/api/auth/login")
def login(body: LoginIn):
    with db.conn() as c:
        row = c.execute("SELECT * FROM users WHERE email=?", (body.email.lower(),)).fetchone()
    if not row or not auth.verify_password(body.password, row["password_hash"]):
        raise HTTPException(401, "Incorrect email or password")
    return {"token": auth.make_token(row["id"]), "user": user_out(dict(row))}


@app.post("/api/auth/logout")
def logout(user=Depends(auth.current_user)):
    return {"ok": True, "detail": "Discard the token on the client; JWTs expire automatically."}


@app.get("/api/auth/me")
def me(user=Depends(auth.current_user)):
    return user_out(user)


@app.put("/api/auth/profile")
def update_profile(body: ProfileIn, user=Depends(auth.current_user)):
    vals = {k: v for k, v in body.model_dump().items() if v is not None}
    if "category" in vals:
        vals["category"] = _cat(vals["category"])
    if "target_college" in vals and vals["target_college"] and not colleges.find_target(vals["target_college"]):
        raise HTTPException(400, "Unknown college")
    if vals:
        with db.conn() as c:
            c.execute(f"UPDATE users SET {', '.join(k + '=?' for k in vals)} WHERE id=?", (*vals.values(), user["id"]))
            user = dict(c.execute("SELECT * FROM users WHERE id=?", (user["id"],)).fetchone())
    return user_out(user)


# ------------------------------------------------------------------ prediction
def save_prediction(c, uid, source, pred, mock_id=None):
    cur = c.execute("INSERT INTO predictions(user_id,source,mock_id,physics,chemistry,mathematics,pred_total,pred_percentile,pred_rank,expected_college,category,pred_percentage,category_rank,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (uid, source, mock_id, pred["physics"], pred["chemistry"], pred["mathematics"], pred["predicted_total_marks"], pred["predicted_percentile"], pred["predicted_rank"], pred["expected_college"],
                     pred["category"], pred["predicted_percentage"], pred["category_rank"], db.now()))
    return cur.lastrowid


@app.post("/api/predict")
def predict(body: MarksIn, user=Depends(auth.current_user)):
    pred = ml_predict(body.physics, body.chemistry, body.mathematics, _cat(body.category or user.get("category")))
    with db.conn() as c:
        pred["id"] = save_prediction(c, user["id"], "manual", pred)
    return pred


@app.get("/api/predictions")
def predictions(user=Depends(auth.current_user)):
    with db.conn() as c:
        rows = c.execute("SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC LIMIT 100", (user["id"],)).fetchall()
    return [dict(r) for r in rows]


# ------------------------------------------------------------------ mock tests
def _attempt(c, aid, uid):
    a = c.execute("SELECT * FROM mock_attempts WHERE id=? AND user_id=?", (aid, uid)).fetchone()
    if not a:
        raise HTTPException(404, "Mock test not found")
    return dict(a)


def _remaining(a):
    return max(0, int(a["started_at"] + a["duration_sec"] - db.now()))


def finalize(aid, auto=False):
    """Idempotent: evaluates the attempt from the backend answer key and stores the result."""
    with db.conn() as c:
        a = dict(c.execute("SELECT * FROM mock_attempts WHERE id=?", (aid,)).fetchone())
        if a["status"] == "submitted":
            return
        rows = [dict(r) for r in c.execute("SELECT * FROM attempt_questions WHERE attempt_id=? ORDER BY position", (aid,)).fetchall()]
        res = analysis.evaluate(rows, {"correct_marks": a["correct_marks"], "wrong_marks": a["wrong_marks"]}, a["duration_sec"])
        per = MOCK["questions_per_subject"] * a["correct_marks"]
        scaled = {s: max(0.0, min(100.0, 100.0 * res["subjects"][s]["score"] / per)) for s in analysis.qb.SUBJECT_ORDER}
        ucat = c.execute("SELECT category FROM users WHERE id=?", (a["user_id"],)).fetchone()
        pred = ml_predict(scaled["Physics"], scaled["Chemistry"], scaled["Mathematics"], (ucat["category"] if ucat else None) or "General")
        pred["note"] = "Subject scores were scaled to a 0-100 range per subject before prediction (negative scores are treated as 0)."
        res["prediction"] = pred
        upd = c.execute("UPDATE mock_attempts SET status='submitted', submitted_at=?, auto_submitted=?, score=?, max_score=?, physics_score=?, chemistry_score=?, mathematics_score=?, correct=?, incorrect=?, unattempted=?, result_json=? WHERE id=? AND status='in_progress'",
                        (db.now(), int(auto), res["score"], res["max_score"], res["subjects"]["Physics"]["score"], res["subjects"]["Chemistry"]["score"], res["subjects"]["Mathematics"]["score"],
                         res["correct"], res["incorrect"], res["unattempted"], json.dumps(res), aid))
        if upd.rowcount:
            save_prediction(c, a["user_id"], "mock", pred, aid)


def _state(a, rows):
    qs = []
    for r in rows:
        q = qb.public_view(qb.get(r["question_id"]))
        q.update(position=r["position"], response=r["response"], status=r["status"], time_spent=r["time_spent"])
        qs.append(q)
    return {"id": a["id"], "status": a["status"], "remaining_seconds": _remaining(a) if a["status"] == "in_progress" else 0, "duration_seconds": a["duration_sec"],
            "total_questions": len(qs), "marking": {"correct": a["correct_marks"], "wrong": a["wrong_marks"]}, "auto_submitted": bool(a["auto_submitted"]), "questions": qs}


@app.get("/api/mock/instructions")
def instructions(user=Depends(auth.current_user)):
    return {"format_note": FORMAT_NOTE, "duration_minutes": MOCK["duration_minutes"], "marking": {"correct": MOCK["correct_marks"], "wrong": MOCK["wrong_marks"]},
            "structure": {s: MOCK["questions_per_subject"] for s in qb.SUBJECT_ORDER}, "total_questions": 3 * MOCK["questions_per_subject"],
            "rules": ["The countdown runs on the server; refreshing or closing the page does not pause it.", "Your responses are saved as you navigate, so refreshing will not erase progress.",
                      "Correct answers and explanations are revealed only after submission.", "The test is submitted automatically when the timer reaches zero.",
                      "Numerical-answer questions accept a value within 1% tolerance."]}


@app.post("/api/mock/start")
def start(user=Depends(auth.current_user)):
    with db.conn() as c:
        cur = c.execute("SELECT * FROM mock_attempts WHERE user_id=? AND status='in_progress' ORDER BY id DESC LIMIT 1", (user["id"],)).fetchone()
    if cur:
        if _remaining(dict(cur)) > 0:
            return {"id": cur["id"], "resumed": True}
        finalize(cur["id"], auto=True)
    paper = qb.generate_paper()
    with db.conn() as c:
        aid = c.execute("INSERT INTO mock_attempts(user_id,started_at,duration_sec,correct_marks,wrong_marks) VALUES(?,?,?,?,?)",
                        (user["id"], db.now(), MOCK["duration_minutes"] * 60, MOCK["correct_marks"], MOCK["wrong_marks"])).lastrowid
        for i, q in enumerate(paper, 1):
            c.execute("INSERT INTO attempt_questions(attempt_id,position,question_id,subject,status,updated_at) VALUES(?,?,?,?,?,?)", (aid, i, q["question_id"], q["subject"], "not_visited", db.now()))
    return {"id": aid, "resumed": False}


@app.get("/api/mock/history")
def history(user=Depends(auth.current_user)):
    with db.conn() as c:
        rows = c.execute("SELECT id,started_at,submitted_at,status,auto_submitted,score,max_score,physics_score,chemistry_score,mathematics_score,correct,incorrect,unattempted,duration_sec FROM mock_attempts WHERE user_id=? ORDER BY id DESC", (user["id"],)).fetchall()
    return [dict(r) for r in rows]


@app.get("/api/mock/{aid}")
def get_attempt(aid: int, user=Depends(auth.current_user)):
    with db.conn() as c:
        a = _attempt(c, aid, user["id"])
    if a["status"] == "in_progress" and _remaining(a) <= 0:
        finalize(aid, auto=True)
    with db.conn() as c:
        a = _attempt(c, aid, user["id"])
        rows = [dict(r) for r in c.execute("SELECT * FROM attempt_questions WHERE attempt_id=? ORDER BY position", (aid,)).fetchall()]
    return _state(a, rows)


@app.post("/api/mock/{aid}/answer")
def save_answer(aid: int, body: AnswerIn, user=Depends(auth.current_user)):
    with db.conn() as c:
        a = _attempt(c, aid, user["id"])
    if a["status"] != "in_progress" or _remaining(a) <= 0:
        if a["status"] == "in_progress":
            finalize(aid, auto=True)
        raise HTTPException(409, "The test has ended and was submitted")
    resp = (body.response or "").strip()
    with db.conn() as c:
        row = c.execute("SELECT * FROM attempt_questions WHERE attempt_id=? AND question_id=?", (aid, body.question_id)).fetchone()
        if not row:
            raise HTTPException(404, "Question is not part of this test")
        q = qb.get(body.question_id)
        if resp:
            if q["question_type"] == "MCQ" and resp.upper() not in list("ABCD"):
                raise HTTPException(422, "Response must be A, B, C or D")
            if q["question_type"] == "NUMERICAL":
                try:
                    float(resp)
                except ValueError:
                    raise HTTPException(422, "Response must be a number")
            resp = resp.upper() if q["question_type"] == "MCQ" else resp
        status = "answered_marked" if resp and body.marked else "answered" if resp else "marked" if body.marked else "not_answered"
        c.execute("UPDATE attempt_questions SET response=?, status=?, time_spent=time_spent+?, updated_at=? WHERE id=?", (resp or None, status, body.time_spent_delta, db.now(), row["id"]))
    return {"ok": True, "status": status, "remaining_seconds": _remaining(a)}


@app.post("/api/mock/{aid}/submit")
def submit(aid: int, user=Depends(auth.current_user)):
    with db.conn() as c:
        a = _attempt(c, aid, user["id"])
    finalize(aid, auto=a["status"] == "in_progress" and _remaining(a) <= 0)
    return {"ok": True, "id": aid}


@app.get("/api/mock/{aid}/result")
def result(aid: int, user=Depends(auth.current_user)):
    with db.conn() as c:
        a = _attempt(c, aid, user["id"])
    if a["status"] == "in_progress" and _remaining(a) <= 0:
        finalize(aid, auto=True)
        with db.conn() as c:
            a = _attempt(c, aid, user["id"])
    if a["status"] != "submitted":
        raise HTTPException(403, "Results are available only after the test is submitted")
    res = json.loads(a["result_json"])
    res.update(id=aid, submitted_at=a["submitted_at"], started_at=a["started_at"], auto_submitted=bool(a["auto_submitted"]), disclaimer=DISCLAIMER, format_note=FORMAT_NOTE,
               normalisation_note=NORMALISATION_NOTE, college_note=ILLUSTRATIVE_COLLEGE_NOTE, category_note=CATEGORY_NOTE)
    return res


@app.get("/api/mock/{aid}/report.pdf")
def report(aid: int, user=Depends(auth.current_user)):
    res = result(aid, user)
    with db.conn() as c:
        a = _attempt(c, aid, user["id"])
    pdf = build_pdf(user, a, res, res.get("prediction"))
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="mock_test_{aid}_report.pdf"'})


# ------------------------------------------------------------------ dream college
def aggregate_topics(uid):
    """Aggregate topic-group performance and chapter-level weak areas over all submitted mocks."""
    cats, chaps = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    with db.conn() as c:
        rows = c.execute("SELECT result_json FROM mock_attempts WHERE user_id=? AND status='submitted' ORDER BY id", (uid,)).fetchall()
    for r in rows:
        res = json.loads(r["result_json"])
        for x in res["categories"]:
            cats[(x["subject"], x["name"])][0] += x["correct"]; cats[(x["subject"], x["name"])][1] += x["total"]
        for x in res["chapters"]:
            chaps[(x["subject"], x["name"])][0] += x["correct"]; chaps[(x["subject"], x["name"])][1] += x["total"]
    cat_out = [{"subject": s, "name": n, "correct": a, "total": t, "score_pct": round(100 * a / t, 1), "level": analysis.classify(100 * a / t)} for (s, n), (a, t) in cats.items() if t]
    weak_ch = defaultdict(list)
    for (s, n), (a, t) in chaps.items():
        if t and 100 * a / t < analysis.WEAK:
            weak_ch[s].append(n)
    return cat_out, dict(weak_ch), len(rows)


def _latest_subject_marks(uid):
    with db.conn() as c:
        p = c.execute("SELECT physics,chemistry,mathematics FROM predictions WHERE user_id=? ORDER BY created_at DESC, id DESC LIMIT 1", (uid,)).fetchone()
    return {"Physics": p["physics"], "Chemistry": p["chemistry"], "Mathematics": p["mathematics"]} if p else None


@app.post("/api/dream")
def dream(body: DreamIn, user=Depends(auth.current_user)):
    cats, weak_ch, _ = aggregate_topics(user["id"])
    weak = defaultdict(list)
    for c_ in cats:
        if c_["level"] == "weak":
            weak[c_["subject"]].append(c_["name"])
    for s, chs in weak_ch.items():
        weak[s] += [x for x in chs if x not in weak[s]]
    given = {"Physics": body.physics, "Chemistry": body.chemistry, "Mathematics": body.mathematics}
    subj = given if all(v is not None for v in given.values()) else None
    marks = body.current_marks
    nothing_given = marks is None and body.current_percentile is None and body.current_rank is None
    if subj and marks is None and nothing_given:
        marks = sum(subj.values())
    latest = _latest_subject_marks(user["id"])
    if nothing_given and not subj:
        if not latest:
            raise HTTPException(400, "Enter your marks, percentile or rank, or make a prediction / mock test first")
        subj = latest; marks = sum(latest.values())
    elif not subj and latest and marks is not None and sum(latest.values()) > 0:
        k = marks / sum(latest.values())  # reuse the student's latest subject proportions
        subj = {s: min(100.0, v * k) for s, v in latest.items()}
    try:
        res = gap.analyse(body.college, body.branch, marks, body.current_percentile, body.current_rank, subj, dict(weak), _cat(body.category or user.get("category")))
    except ValueError as e:
        raise HTTPException(400, str(e))
    with db.conn() as c:
        res["id"] = c.execute("INSERT INTO dream_goals(user_id,college,branch,current_marks,target_marks,current_rank,target_rank,result_json,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                              (user["id"], res["college"], res["branch"], res["current"]["marks"], res["target"]["marks"], res["current"]["rank"], res["target"]["rank"], json.dumps(res), db.now())).lastrowid
        c.execute("UPDATE users SET target_college=?, target_branch=? WHERE id=?", (res["college"], res["branch"], user["id"]))
    return res


@app.get("/api/dream/latest")
def dream_latest(user=Depends(auth.current_user)):
    with db.conn() as c:
        r = c.execute("SELECT * FROM dream_goals WHERE user_id=? ORDER BY id DESC LIMIT 1", (user["id"],)).fetchone()
    return json.loads(r["result_json"]) if r else None


# ------------------------------------------------------------------ dashboard
@app.get("/api/dashboard")
def dashboard(user=Depends(auth.current_user)):
    uid = user["id"]
    with db.conn() as c:
        preds = [dict(r) for r in c.execute("SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC, id DESC", (uid,)).fetchall()]
        mocks = [dict(r) for r in c.execute("SELECT id,submitted_at,score,max_score,physics_score,chemistry_score,mathematics_score FROM mock_attempts WHERE user_id=? AND status='submitted' ORDER BY id", (uid,)).fetchall()]
        goal = c.execute("SELECT result_json FROM dream_goals WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,)).fetchone()
    cats, _, n = aggregate_topics(uid)
    latest = preds[0] if preds else None
    dream_prog = None
    if goal:
        g = json.loads(goal["result_json"]); cur = latest["pred_total"] if latest else g["current"]["marks"]; tgt = g["target"]["marks"]
        dream_prog = {"college": g["college"], "branch": g["branch"], "target_marks": tgt, "target_rank": g["target"]["rank"], "latest_marks": round(cur, 1),
                      "remaining_marks": round(max(0.0, tgt - cur), 1), "progress_pct": round(min(100.0, 100 * cur / tgt), 1) if tgt else 0.0,
                      "latest_rank": latest["pred_rank"] if latest else g["current"]["rank"]}
    scores = [m["score"] for m in mocks]
    return {"user": user_out(user), "latest_prediction": latest,
            "latest_marks": {"physics": latest["physics"], "chemistry": latest["chemistry"], "mathematics": latest["mathematics"], "total": round(latest["physics"] + latest["chemistry"] + latest["mathematics"], 1)} if latest else None,
            "mock_count": len(mocks), "average_score": round(sum(scores) / len(scores), 1) if scores else None, "best_score": max(scores) if scores else None,
            "strong_topics": sorted([c for c in cats if c["level"] == "strong"], key=lambda x: -x["score_pct"]), "weak_topics": sorted([c for c in cats if c["level"] == "weak"], key=lambda x: x["score_pct"]),
            "dream": dream_prog, "mock_history": mocks, "prediction_history": list(reversed(preds[:20])), "disclaimer": DISCLAIMER}


# ------------------------------------------------------------------ frontend
@app.get("/", include_in_schema=False)
def index():
    return FileResponse(f"{FRONTEND_DIR}/index.html")


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
