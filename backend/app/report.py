"""PDF report for a submitted mock test (reportlab)."""
import io
import time
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from ml.score_mapping import DISCLAIMER, NORMALISATION_NOTE, ILLUSTRATIVE_COLLEGE_NOTE
from .config import FORMAT_NOTE


def _s(x):
    return str(x).encode("cp1252", "replace").decode("cp1252")


def _table(data, widths=None, head=True):
    t = Table([[Paragraph(_s(c), ParagraphStyle("c", fontSize=8.5, leading=11)) if isinstance(c, str) else c for c in row] for row in data], colWidths=widths, repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c0cc")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if head: st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6ebf3")))
    t.setStyle(TableStyle(st)); return t


def build_pdf(user, attempt, res, pred):
    buf = io.BytesIO(); ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=18, spaceAfter=4); h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9, leading=12); small = ParagraphStyle("s", parent=body, fontSize=7.5, textColor=colors.HexColor("#555555"))
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm, bottomMargin=14 * mm, title="Mock Test Report")
    E = []; P = lambda t, st=body: Paragraph(_s(t), st)
    E += [P("Mock Test Performance Report", h1), P(f"Student: {user['name']} ({user['email']}) | Test #{attempt['id']} | {time.strftime('%d %b %Y %H:%M', time.localtime(attempt['submitted_at'] or time.time()))}", body)]
    E += [P(FORMAT_NOTE, small), Spacer(1, 4)]
    E += [P("Score summary", h2), _table([["Total score", "Correct", "Incorrect", "Unattempted", "Accuracy"],
                                            [f"{res['score']:g} / {res['max_score']:g}", str(res["correct"]), str(res["incorrect"]), str(res["unattempted"]), f"{res['accuracy']}%"]])]
    rows = [["Subject", "Score", "Correct", "Incorrect", "Unattempted", "Accuracy", "Time (min)"]]
    for n, s in res["subjects"].items():
        rows.append([n, f"{s['score']:g} / {s['max_score']:g}", str(s["correct"]), str(s["incorrect"]), str(s["unattempted"]), f"{s['accuracy']}%", f"{s['time_spent']/60:.1f}"])
    E += [P("Subject-wise performance", h2), _table(rows)]
    rows = [["Subject", "Topic group", "Correct / Total", "Score %", "Level"]] + [[c["subject"], c["name"], f"{c['correct']}/{c['total']}", f"{c['score_pct']}%", c["level"].capitalize()] for c in res["categories"]]
    E += [P("Topic-wise analysis (strong >= 70%, weak < 40%)", h2), _table(rows)]
    t = res["timing"]
    E += [P("Time management", h2), P(f"Average time per question: {t['avg_time_per_question']} s (expected about {t['expected_per_question']} s). Time used: {t['time_used_pct']}% of the duration. "
                                    f"Slow questions: {len(t['slow_questions'])}, answered very quickly: {len(t['quick_questions'])}, unattempted: {len(t['unattempted_questions'])}."), P(t["verdict"])]
    E += [_table([["Time per question", "Attempted", "Correct", "Accuracy"]] + [[a["bucket"], str(a["attempted"]), str(a["correct"]), f"{a['accuracy']}%"] for a in t["accuracy_vs_time"]])]
    E += [P("Personalised suggestions", h2)] + [P("- " + x) for x in res["suggestions"]]
    if pred:
        E += [P("Estimated JEE Main performance (synthetic-model estimate)", h2),
              _table([["Predicted total (/300)", "Percentage", "Percentile", "All India Rank", "Category", "Category rank"],
                      [str(pred["predicted_total_marks"]), f"{pred['predicted_percentage']}%", str(pred["predicted_percentile"]), f"{pred['predicted_rank']:,}", pred["category"], f"{pred['category_rank']:,}"]]),
              _table([["Expected college", "Expected IIIT"], [pred["expected_college"], pred.get("iiit_expected", "-")]]),
              P(DISCLAIMER, small), P(NORMALISATION_NOTE, small), P(ILLUSTRATIVE_COLLEGE_NOTE, small)]
    doc.build(E); return buf.getvalue()
