"""Check all six unhovered Streamlit tabs in a clean browser, including narrow screens."""

import re
import sys

from playwright.sync_api import sync_playwright


def luminance(rgb):
    channels = [int(n) / 255 for n in re.findall(r"\d+", rgb)[:3]]
    return sum(
        w * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
        for c, w in zip(channels, [0.2126, 0.7152, 0.0722])
    )


def measure(tab):
    return tab.evaluate("""tab=>{
    const t=tab.querySelector('p')||tab;
    const r=t.getBoundingClientRect();
    let b=t;
    while(b && getComputedStyle(b).backgroundColor==='rgba(0, 0, 0, 0)') b=b.parentElement;
    return [t.textContent,getComputedStyle(t).color,b?getComputedStyle(b).backgroundColor:'rgb(255, 255, 255)',r.left,r.right,r.width,r.height];
    }""")


def check(page, app, width):
    page.set_viewport_size({"width": width, "height": 950})
    page.mouse.move(1, 1)
    page.wait_for_timeout(400)
    tabs = app.get_by_role("tab")
    assert tabs.count() == 6
    for t in tabs.all():
        name, fg, bg, left, right, w, h = measure(t)
        a, b = sorted(map(luminance, [fg, bg]))
        ratio = (b + 0.05) / (a + 0.05)
        print(width, name, fg, bg, round(ratio, 2), int(left), int(right), flush=True)
        assert ratio >= 4.5 and left >= 0 and right <= width and w > 0 and h > 0, name


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    for theme in ["dark", "light"]:
        page = browser.new_page(
            color_scheme=theme, viewport={"width": 1440, "height": 1040}
        )
        page.goto(sys.argv[1], wait_until="domcontentloaded", timeout=60000)
        app = (
            page.frame_locator('iframe[title="streamlitApp"]')
            if ".streamlit.app" in sys.argv[1]
            else page
        )
        app.get_by_text("29,343", exact=True).first.wait_for(timeout=90000)
        page.wait_for_timeout(750)
        page.screenshot(path=f"/tmp/owl-{theme}-desktop.png", full_page=True)
        check(page, app, 1440)
        for width in [390, 320, 768]:
            check(page, app, width)
            if width == 390:
                app.get_by_role("tablist").first.screenshot(
                    path=f"/tmp/owl-{theme}-tabs.png"
                )
        for name, expected in [
            ("Margin build-up", "From basket to contribution"),
            ("Experiment", "Did customers come back?"),
            ("Store simulator", "Four-store reference by city"),
            ("Forecast", "Four-week demand forecast"),
            ("Ask the data", "Ask"),
            ("Explore orders", "Break down by"),
        ]:
            app.get_by_role("tab", name=name).click()
            app.get_by_text(expected, exact=True).first.wait_for()
            check(page, app, 768)
        page.close()
    browser.close()
