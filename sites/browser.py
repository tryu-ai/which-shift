"""Verify both local single pages with Playwright. No web requests."""

import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent
cli = argparse.ArgumentParser()
cli.add_argument("--channel")
arg = cli.parse_args()
with sync_playwright() as p:
    browser = p.chromium.launch(**({"channel": arg.channel} if arg.channel else {}))
    for zh in [False, True]:
        page = browser.new_page(offline=True)
        page.set_default_timeout(5000)
        fail = []
        req = []
        page.on("pageerror", lambda e: fail.append(str(e)))
        page.on("request", lambda r: req.append(r.url))
        url = (ROOT / ("zh/index.html" if zh else "index.html")).as_uri()
        page.goto(url)
        for w in [320, 360, 390, 520, 680, 700, 760, 836, 1020, 1180, 1320]:
            page.set_viewport_size({"width": w, "height": 820})
            assert page.evaluate("document.documentElement.scrollWidth-innerWidth<=1")
        assert page.locator("#graph svg [data-site]").count() == 34
        assert page.locator("#records tbody tr").count() == 34
        assert page.locator("#stamp").inner_text() == "? / 8"
        page.click('[data-guess="1"]')
        assert page.locator("#stamp").inner_text() == "0 / 8"
        assert page.locator(".sticker em").all_text_contents() == [
            "264",
            "338",
            "377",
            "350",
            "320",
            "187",
            "280",
            "294",
        ]
        page.click('[data-period="1"]')
        assert page.locator("#graph svg [data-site]").count() == 36
        assert page.locator("#records tbody tr").count() == 36
        expect(page.locator("#focus .resultTag")).to_have_class("resultTag z3")
        page.click('[data-machine="105"]')
        expect(page.locator("#focus .resultTag")).to_have_class("resultTag z2")
        page.click("#resetCut")
        page.click('circle[data-site="North Texas P&DC"]')
        expect(page.locator("#facility")).to_have_value("North Texas P&DC")
        assert page.locator("#shareSite").get_attribute("href") == "#site-1-21-100-100"
        page.goto(url + "#site-0-0-95-105")
        expect(page.locator("#facility")).to_have_value("Akron, OH P&DC")
        assert "4,275" in page.locator("#mt").inner_text()
        assert "404.25" in page.locator("#lt").inner_text()
        expect(page.locator("#deltaLine")).to_contain_text("47.8")
        page.click('[data-goal="machine"]')
        expect(page.locator("#deltaLine")).to_contain_text("318.6")
        page.click('[data-goal="labor"]')
        page.check("#omit")
        expect(page.locator("#deltaLine")).to_contain_text("24.8")
        expect(page.locator("#shareVisit")).to_have_attribute(
            "href", "#visit-5-labor-1"
        )
        page.goto(url + "#visit-34-machine-0")
        expect(page.locator("#size")).to_have_value("34")
        assert page.locator("#fast li").count() == 34
        assert page.locator("#productive li").count() == 34
        page.check("#omit")
        expect(page.locator("#size")).to_have_value("33")
        page.click("#resetList")
        assert page.locator("#curves tbody tr").count() == 34
        page.click("#add")
        assert "384.78" in page.locator("#verified").inner_text()
        with page.expect_download() as save:
            page.click("#download")
        rows = Path(save.value.path()).read_text().splitlines()
        assert rows[1] == "0,9100,120,1419,4500,385,1,-1,6,1,0,0"
        page.click("#wipe")
        expect(page.locator("#csv")).to_have_value("")
        assert not page.locator("#paper").inner_text()
        page.fill("#csv", "pieces,machine_min,labor_min\n2,0,1")
        assert page.is_disabled("#print")
        page.set_input_files(
            "#file",
            dict(
                name="sample.csv",
                mimeType="text/csv",
                buffer=b"pieces,machine_min,labor_min\n4500,60,600\n",
            ),
        )
        expect(page.locator("#print")).to_be_enabled()
        expect(page.locator("#verified")).to_contain_text("450")
        page.set_input_files(
            "#file", dict(name="sample.csv", mimeType="text/csv", buffer=b"\xc0")
        )
        expect(page.locator("#print")).to_be_disabled()
        page.fill("#csv", "pieces,machine_min,labor_min\n59283,100,111")
        page.fill("#gm", "12345")
        assert page.is_enabled("#print")
        assert not any(
            "59283" in a or "12345" in a
            for a in page.locator("a").evaluate_all("els=>els.map(a=>a.href)")
        )
        assert not fail and req == [url], (fail, req)
        page.goto(url + "#visit-7-machine-1")
        page.click("#lang")
        expect(page.locator("#size")).to_have_value("7")
        assert page.is_checked("#omit") and "59283" not in page.input_value("#csv")
        page.close()
        print(
            "ZH" if zh else "EN",
            "11 widths · drill-downs · keyboard ranges · CSV privacy and export passed",
        )
    browser.close()
