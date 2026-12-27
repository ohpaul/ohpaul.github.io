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
        assert page.get_by_role("heading", name="Paul Oh · 오길한", exact=True).count() == 1
        assert page.locator("header h1").inner_text().strip() == "Paul Oh · 오길한"
        assert page.locator("header blockquote p").inner_text() == "“The heavens declare the glory of God; the skies proclaim the work of his hands.”"
        assert page.locator("header blockquote cite").inner_text() == "Psalms 19:1 · NIV"
        assert page.locator("footer").count() == 0
        assert page.locator("header blockquote").bounding_box()["y"] > page.locator("header > p").bounding_box()["y"]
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
        bio = page.locator("header > p").inner_text()
        assert bio.index("University of Waterloo") < bio.index("TOPS")
        for company in ("Various Companies", "Big Whale Labs", "Amazon Web Services (AWS)", "Stanford University Graduate School of Business", "Internships"):
            assert page.locator("summary").filter(has_text=company).count() == 1
        for company in ("Kite Gift", "Various healthcare companies", "First Employee"):
            assert company not in page.locator("main").inner_text()
        rows = page.locator("#past + div details")
        assert rows.count() == 5
        assert rows.filter(has_text="Various Companies").locator("li").count() == 5
        assert "S3 Index Cloud Database Engineering" in rows.filter(has_text="Amazon Web Services (AWS)").text_content()
        for forbidden in ("2023", "2022", "2021", "2020", "2019", "2017", "Vancouver", "California", "Greater Boston", "Toronto, Canada"):
            assert forbidden not in page.locator("#past + div").text_content()
        internships = rows.filter(has=page.locator("summary", has_text="Internships"))
        for company in ("Wayfair", "Mavennet", "Resolver, a Kroll Business", "Sunnybrook Health Sciences Centre"):
            assert internships.get_by_role("heading", name=company, exact=True, include_hidden=True).count() == 1
        bwl = rows.filter(has=page.locator("summary", has_text="Big Whale Labs"))
        assert not any(language in bwl.inner_text() for language in ("Solidity", "Circom", "TypeScript"))
        for row in rows.all():
            assert row.get_attribute("open") is None
            assert not row.locator(".description").is_visible()
            row.locator("summary").click()
            assert row.locator(".description").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            row.locator("summary").press("Enter")
            assert row.get_attribute("open") is None
        first = rows.first
        first.locator("summary").focus()
        page.keyboard.press("Space")
        assert first.locator(".description").is_visible()
        page.screenshot(path=str(Path(report).with_name(f"homepage-expanded-{width}.png")), full_page=True)
        page.keyboard.press("Space")
        assert first.get_attribute("open") is None
        assert page.locator("body").evaluate("e => parseFloat(getComputedStyle(e).fontSize)") == 16
        assert page.locator("h1").evaluate("e => parseFloat(getComputedStyle(e).fontSize)") <= 28
        assert page.locator("main").bounding_box()["x"] >= 24
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.get_by_role("link", name="Inference Health", exact=True).focus()
        assert page.locator(":focus").evaluate("e => e.tagName === 'A'")
        page.screenshot(path=str(Path(report).with_name(f"homepage-{width}.png")), full_page=True)
        observations.append({"width": width, "height": height, "title": page.title(), "visible_links": page.get_by_role("link").count(), "text_hash": sha256(page.locator("main").inner_text().encode()).hexdigest()})
        page.close()
    browser.close()
Path(report).write_text(json.dumps({"tested": "local page" if url.startswith("file:") else url, "viewports": observations}, indent=2) + "\n")
