"""Run against a local or published build in a fresh, signed-out Chromium profile."""

import sys

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1040})
    page.on("pageerror", lambda e: print("Error", str(e)[:300], flush=True))
    page.on(
        "requestfailed", lambda r: print("Failed", r.url[:160], r.failure, flush=True)
    )
    page.on(
        "response",
        lambda r: print(r.status, r.url[:150], flush=True) if r.status >= 400 else None,
    )
    page.on(
        "console",
        lambda m: (
            print(m.type, m.text[:250], flush=True) if m.type == "error" else None
        ),
    )
    page.set_default_timeout(10000)
    page.goto(sys.argv[1], wait_until="domcontentloaded", timeout=60000)
    app = (
        page.frame_locator('iframe[title="streamlitApp"]')
        if ".streamlit.app" in sys.argv[1]
        else page
    )
    try:
        app.get_by_text("Night Owl", exact=True).first.wait_for(timeout=90000)
        page.wait_for_timeout(1500)
    finally:
        print(app.locator("body").inner_text()[:1600])
        page.screenshot(path="/tmp/owl-screen.png", full_page=True)
    assert "29,343" in app.locator("body").inner_text()
    app.get_by_text("₹1.73 lakh loss over 28 nights", exact=True).first.wait_for()
    app.get_by_text("8,411 extra paid orders", exact=True).first.wait_for()
    assert not app.locator('[data-testid="stException"]').count()
    for i, label in enumerate(["Mumbai", "Day · 04–24", "W2 · 05 Oct", "Control"]):
        app.get_by_role("combobox").nth(i).click()
        app.get_by_role("option", name=label, exact=True).first.click()
        page.wait_for_timeout(750)
    app.get_by_text("Hour (IST)", exact=True).first.click()
    app.get_by_text("Hour (IST) detail", exact=True).wait_for()
    app.get_by_role("tab", name="Margin build-up").click()
    app.get_by_text("From basket to contribution", exact=True).wait_for()
    app.get_by_role("tab", name="Experiment", exact=True).click()
    app.get_by_text("Did customers come back?", exact=True).wait_for()
    page.wait_for_timeout(600)
    page.screenshot(path="/tmp/owl-experiment.png")
    app.get_by_text(
        "How many extra paid orders would repay the waiver?", exact=True
    ).first.wait_for()
    app.get_by_text("4,226", exact=True).first.wait_for()
    app.get_by_text("-0.024", exact=True).first.wait_for()
    for value in ["-3.375", "-4.254 to -2.495", "-11.921"]:
        app.get_by_text(value, exact=True).first.wait_for()
    assert app.get_by_role("combobox").count() == 0
    app.get_by_role("tab", name="Store simulator").click()
    app.get_by_text(
        "Can a four-week pilot clear the service limits?", exact=True
    ).first.wait_for()
    app.get_by_text("88.7%", exact=True).first.wait_for()
    app.get_by_text("Break-even uncertain", exact=True).first.wait_for()
    page.wait_for_timeout(500)
    page.screenshot(path="/tmp/owl-simulator.png")
    app.get_by_role("combobox").last.click()
    app.get_by_role("option", name="3", exact=True).first.click()
    app.get_by_text("Even full retention", exact=False).first.wait_for()
    app.get_by_role("tab", name="Forecast", exact=True).click()
    app.get_by_text("Four-week demand forecast", exact=True).wait_for()
    app.get_by_text("13,766", exact=True).first.wait_for()
    app.get_by_text("Backtest against weeks 5–8", exact=True).wait_for()
    page.wait_for_timeout(600)
    page.screenshot(path="/tmp/owl-outlook.png")
    picker = app.get_by_role("combobox").first
    picker.evaluate("el=>el.scrollIntoView({block:'center'})")
    page.wait_for_timeout(500)
    picker.click()
    page.wait_for_timeout(500)
    page.screenshot(path="/tmp/owl-pick.png")
    print("Forecast options", app.get_by_role("option").all_inner_texts(), flush=True)
    app.get_by_role("option", name="Hyderabad", exact=True).first.click()
    app.get_by_text("Hyderabad peaked on Thursday", exact=False).first.wait_for()
    for error in ("8.79", "9.36", "9.02", "9.27"):
        app.get_by_text(f"{error} orders", exact=True).first.wait_for()
    app.get_by_role("tab", name="Ask the data").click()
    app.get_by_role("textbox").last.fill("Night AOV by city")
    app.get_by_role("button", name="Ask", exact=True).click()
    app.get_by_text("All cities · Night · W2 · Control", exact=False).first.wait_for()
    app.get_by_role("textbox").last.fill(
        "All cities night orders week 1 vs week 8 both groups"
    )
    app.get_by_role("button", name="Ask", exact=True).click()
    app.get_by_text("W8 minus W1 -408", exact=False).first.wait_for()
    app.locator('[data-testid="stChatMessage"] .js-plotly-plot').first.wait_for()
    page.screenshot(path="/tmp/owl-comparison.png")
    app.get_by_role("textbox").last.fill("Week 8 lift")
    app.get_by_role("button", name="Ask", exact=True).click()
    app.get_by_text("Mumbai · Night · W8 · Both arms", exact=False).first.wait_for()
    for question, expected in [
        (
            "Contribution margin per order for night and day orders since launch (net revenue after discounts, minus rider, packaging and night store cost, including store-nights with no orders).",
            "Q6 · Since launch",
        ),
        (
            "Which city had the highest loss per order at night since launch both groups?",
            "Hyderabad -₹52.14",
        ),
        (
            "How many night buyers placed one order all cities since launch both groups?",
            "exactly one order 1,281",
        ),
    ]:
        app.get_by_role("textbox").last.fill(question)
        app.get_by_role("button", name="Ask", exact=True).click()
        app.get_by_text(expected, exact=False).first.wait_for()
    app.get_by_role("textbox").last.fill("Q12")
    app.get_by_role("button", name="Ask", exact=True).click()
    app.get_by_text("14.8549978", exact=False).first.wait_for()
    assert not app.locator('[data-testid="stException"]').count()
    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(500)
    page.screenshot(path="/tmp/owl-mobile.png", full_page=True)
    print("PASS: filters, drill, bridge, chat, mobile view")
    browser.close()
