"""Run with uv run --with playwright python check-home.py HOME_URL REPORT_PATH."""
from hashlib import sha256
from pathlib import Path
import json
import sys

from playwright.sync_api import sync_playwright

url, report = sys.argv[1:3]
binaries = Path.home().glob("Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell")
binary = max(binaries, key=lambda p: int(p.parents[1].name.split("-")[-1]))
observations = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=str(binary))
    for width, height in ((1280, 850), (390, 844), (320, 660)):
        page = browser.new_page(viewport={"width": width, "height": height}, java_script_enabled=False)
        response = page.goto(url, wait_until="load")
        if response: assert response.ok, response.status
        assert "Paul Oh" in page.title()
        assert page.get_by_role("heading", name="Paul Oh", exact=True).count() == 1
        assert page.locator("header h1").inner_text().strip() == "Paul Oh"
        assert page.locator('meta[name="description"]').get_attribute("content") == "Paul Oh is the co-founder and CTO of Inference Health."
        assert "Inference Health" in page.locator("main").inner_text()
        assert page.get_by_role("link", name="LinkedIn").count() == 1
        assert "pauloh1221" in page.get_by_role("link",name="LinkedIn").get_attribute("href")
        assert page.get_by_role("link", name="Reading library").count() == 1
        assert page.locator("img, picture").count() == 0
        assert page.get_by_role("heading", name="Now", exact=True).count() == 1
        assert page.get_by_role("heading", name="Past", exact=True).count() == 1
        assert "Born in Seoul, raised in Toronto." in page.locator("header").inner_text()
        assert "Computer Science at the University of Waterloo." in page.locator("header").inner_text()
        assert "based in" not in page.locator("main").inner_text()
        for company in ("Various healthcare companies", "Big Whale Labs", "Amazon Web Services", "Stanford Graduate School of Business"):
            assert page.get_by_role("heading", name=company, exact=True).count() == 1
        for company in ("Kite Gift", "Wayfair", "Mavennet", "Resolver", "Sunnybrook Research Institute"):
            assert company not in page.locator("main").inner_text()
        assert page.locator("#past + div article").count() == 4
        assert page.locator("body").evaluate("e => parseFloat(getComputedStyle(e).fontSize)") == 16
        assert page.locator("h1").evaluate("e => parseFloat(getComputedStyle(e).fontSize)") <= 28
        assert page.locator("main").bounding_box()["x"] >= 24
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.keyboard.press("Tab")
        assert page.locator(":focus").evaluate("e => e.tagName === 'A'")
        page.screenshot(path=str(Path(report).with_name(f"homepage-{width}.png")), full_page=True)
        observations.append({"width": width, "height": height, "title": page.title(), "visible_links": page.get_by_role("link").count(), "text_hash": sha256(page.locator("main").inner_text().encode()).hexdigest()})
        page.close()
    browser.close()
Path(report).write_text(json.dumps({"tested": "local page" if url.startswith("file:") else url, "viewports": observations}, indent=2) + "\n")
