"""Browser smoke test (needs: pip install playwright && playwright install chromium).
Run with the server already started:  python tests/ui_smoke.py http://127.0.0.1:8000"""
import sys, time, json
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
SHOTS = sys.argv[2] if len(sys.argv) > 2 else "/tmp/shots"
import os; os.makedirs(SHOTS, exist_ok=True)
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 800})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None); pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(BASE); pg.wait_for_selector("#f")
    pg.click("text=Create an account"); pg.fill("#n", "Asha Rao"); pg.fill("#e", f"asha{int(time.time())}@example.com"); pg.fill("#p", "password123"); pg.click("button.btn")
    pg.wait_for_selector("text=Hello, Asha Rao"); pg.screenshot(path=f"{SHOTS}/1_dashboard.png"); print("registered + dashboard OK")
    pg.click("nav >> text=Predict"); pg.fill("#p1", "55"); pg.fill("#p2", "70"); pg.fill("#p3", "48"); pg.click("button:has-text('Predict')")
    pg.wait_for_selector("text=Predicted All India Rank"); assert "synthetic training data" in pg.inner_text("#out"); pg.screenshot(path=f"{SHOTS}/2_predict.png"); print("prediction OK")
    pg.click("nav >> text=Mock test"); pg.wait_for_selector("#go"); pg.screenshot(path=f"{SHOTS}/3_instructions.png"); pg.click("#go")
    pg.wait_for_selector(".exam"); assert pg.inner_text("#tm").startswith("3:00:") or pg.inner_text("#tm").startswith("2:59:"); pg.screenshot(path=f"{SHOTS}/4_exam.png"); print("exam started, timer", pg.inner_text("#tm"))
    # answer Q1, mark Q2, leave Q3, refresh and check persistence
    pg.locator("input[name=o]").first.check() if pg.locator("input[name=o]").count() else pg.fill("#num", "5")
    pg.click("#sn"); pg.wait_for_function("document.querySelector('.qmeta').innerText.includes('Question 2')")
    pg.click("#mr"); pg.wait_for_function("document.querySelector('.qmeta').innerText.includes('Question 3')")
    pg.wait_for_timeout(600); pg.reload(); pg.wait_for_selector(".exam")
    cls = pg.eval_on_selector_all(".pq", "els => els.slice(0,3).map(e => e.className)"); print("palette after refresh:", cls)
    assert "answered" in cls[0] and "marked" in cls[1], cls
    pg.click("[data-s=Chemistry]"); pg.wait_for_selector(".pq"); pg.click("[data-s=Mathematics]")
    pg.screenshot(path=f"{SHOTS}/5_exam_maths.png")
    pg.click("#sub"); pg.wait_for_selector("#ok"); pg.screenshot(path=f"{SHOTS}/6_confirm.png"); pg.click("#ok")
    pg.wait_for_selector("text=performance analysis"); pg.screenshot(path=f"{SHOTS}/7_result.png", full_page=True); print("submitted + result OK")
    with pg.expect_download() as d: pg.click("#pdf")
    path = d.value.path(); assert open(path, "rb").read(4) == b"%PDF"; print("PDF download OK")
    pg.click("nav >> text=Dream college"); pg.wait_for_selector("#c"); pg.select_option("#c", "NIT Warangal"); pg.fill("#m", "120"); pg.click("button:has-text('Analyse gap')")
    pg.wait_for_selector("text=Personalised improvement plan"); pg.screenshot(path=f"{SHOTS}/8_dream.png", full_page=True); print("dream analysis OK")
    pg.click("nav >> text=Dashboard"); pg.wait_for_selector("text=Dream college progress"); pg.screenshot(path=f"{SHOTS}/9_dashboard_after.png", full_page=True)
    pg.click("nav >> text=History"); pg.wait_for_selector("text=View analysis"); pg.click("#lo"); pg.wait_for_selector("text=Welcome back"); print("history + logout OK")
    b.close()
print("console errors:", errors or "none")
sys.exit(1 if errors else 0)
