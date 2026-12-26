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
    for i, label in enumerate(["Mumbai", "Day · 04–24", "W2 · 05 Oct", "Control"]):
        app.get_by_role("combobox").nth(i).click()
        app.get_by_role("option", name=label, exact=True).first.click()
        page.wait_for_timeout(750)
    app.get_by_text("Hour (IST)", exact=True).first.click()
    app.get_by_text("Hour (IST) detail", exact=True).wait_for()
    app.get_by_role("tab", name="Margin build-up").click()
    app.get_by_text("From basket to contribution", exact=True).wait_for()
    app.get_by_role("tab", name="Experiment & forecast").click()
    app.get_by_text("Four-week demand forecast", exact=True).wait_for()
    app.get_by_role("tab", name="Ask the data").click()
    app.get_by_role("textbox").last.fill("Night AOV by city")
    app.get_by_role("button", name="Ask", exact=True).click()
    app.get_by_text("All cities · Night · W2 · Control", exact=False).first.wait_for()
    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(500)
    page.screenshot(path="/tmp/owl-mobile.png", full_page=True)
    print("PASS: filters, drill, bridge, chat, mobile view")
    browser.close()
