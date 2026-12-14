"""Exercise offline interactions, exports, defensive parsing and narrow screens."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("--channel", default=None)
opts = p.parse_args()


def layout(g):
    return g.evaluate("""()=>{
      let q=s=>[...document.querySelectorAll(s)], issues=[]
      if(document.documentElement.scrollWidth>window.innerWidth+1)issues.push('window')
      for(let el of q('button,select,table,nav,header,.hero,.verdict,.board,.card,.track,.facts>div,summary,.stat')){
         if(el.offsetWidth>0&&el.scrollWidth>el.clientWidth+2)issues.push(el.id||el.className||el.tagName)
      }
      for(let el of q('.track .piece')){
       let r=el.getBoundingClientRect(),p=el.parentElement.getBoundingClientRect()
       if(r.left<p.left-1||r.right>p.right+1)issues.push('crop')
      }
      return issues
    }""")


def download(g, key):
    with g.expect_download(timeout=3500) as x:
        g.click("#" + key)
    return x.value.path().read_bytes()


with sync_playwright() as api:
    b = api.chromium.launch(channel=opts.channel)
    for lang, uri in [("zh", "zh/index.html"), ("en", "index.html")]:
        errors = []
        reqs = []
        g = b.new_page(offline=True, accept_downloads=True)
        g.set_default_timeout(4500)
        link = (ROOT / uri).as_uri()
        g.on("pageerror", lambda e: errors.append(str(e)))
        g.on("request", lambda r: reqs.append(r.url))
        g.goto(link)
        assert "32 → 32" in g.inner_text("#paid") and "2,816" in g.inner_text(
            "#headlineCost"
        )
        assert g.locator("#lang").count() == 1
        for width in (1320, 828, 760, 716, 640, 510, 411, 390, 357, 320):
            g.set_viewport_size({"width": width, "height": 810})
            for h in [4, 8]:
                g.click(f'[data-hours="{h}"]')
                for v in [0, 1, 8, 13, 15, 16]:
                    g.locator("#start").evaluate(
                        '(el,n)=>{el.value=n;el.dispatchEvent(new Event("input"))}', v
                    )
                    assert layout(g) == [], (width, h, v, layout(g))
                    assert not errors, errors
        g.click('[data-start="0"]')
        assert "32 → 24" in g.inner_text("#paid")
        assert "2,464" in g.inner_text("#headlineCost")
        r = json.loads(download(g, "getQuote"))
        assert r["billed_hours"] == 176 and r["term_net_after_refund_x2"] == 3703600
        g.click('[data-cash="0"]')
        assert "2,816" in g.inner_text("#headlineCost")
        g.click('[data-cash="2"]')
        g.fill("#paidInput", "177")
        assert g.locator("#getQuote").is_disabled() and not g.inner_text("#dollars")
        g.fill("#paidInput", "176")
        g.fill("#days", "6")
        assert g.locator("#getQuote").is_disabled()
        g.fill("#paidInput", "48")
        assert "1,280" in g.inner_text("#dollars")
        g.fill("#wage", "0")
        assert "−$1,280" in g.inner_text("#dollars")
        g.fill("#wage", "Infinity")
        assert g.locator("#priceError").is_visible()
        g.click("#ratesReset")
        g.locator(".quote summary").click()
        for k in ["rate", "wage"]:
            g.fill("#" + k, "9999.99")
        g.fill("#daily", "23.5")
        g.fill("#months", "120")
        g.fill("#extra", "999999.99")
        assert layout(g) == [], layout(g)
        g.fill("#minimum", "-1")
        assert g.locator("#getQuote").is_disabled()
        g.click("#ratesReset")
        g.click('[data-adjacent="16"]')
        assert "11 → 10" in g.inner_text("#dayStatus")
        assert "08:00 × 8" in g.inner_text("#dayProof")
        g.click('[data-adjacent="17"]')
        assert "11 → 11" in g.inner_text("#dayStatus")
        assert "08:00 × 9" in g.inner_text("#dayProof")
        g.click("#low")
        assert g.input_value("#slot") == "4"
        g.click("#high")
        assert g.input_value("#slot") == "17"
        assert g.locator("#dayLink").get_attribute("href") == "#day-2017-02-01-17"
        g.click("#useDay")
        a = json.loads(download(g, "json"))
        assert a["after"]["count"] == 11 and a["slots"] == 48
        assert "08:00" in g.inner_text("#dayProof")
        g.locator("#date").select_option("2017-02-05")
        assert layout(g) == []
        g.click('[data-period="0"]')
        assert "39" in g.inner_text("#mayBody")
        g.click('[data-period="1"]')
        assert "06:30" in g.inner_text("#mayBody")
        for h in (4, 8):
            g.click(f'[data-weekly="{h}"]')
            for j in range(7):
                g.select_option("#week", str(j))
                assert layout(g) == [], layout(g)
        g.click("#useWeek")
        a = json.loads(download(g, "json"))
        assert (
            a["demand_hours_removed"] == 8
            and a["slots"] == 336
            and a["flexible_release"] == 0
        )
        rows = download(g, "csv").splitlines()
        assert len(rows) == 337 and rows[0].startswith(b"slot0,")
        g.click("#useFixed")
        fixed = (ROOT / "examples/locked.csv").read_bytes()
        assert download(g, "sample") == fixed
        a = json.loads(download(g, "json"))
        assert a["fixed_release"] == 0 and a["flexible_release"] == 1
        assert "2 → 1" in g.inner_text("#result") and "2 → 2" in g.inner_text("#result")
        for bad in [
            b"bad,header\n0,1",
            b"\xff",
            b"before,after\n0001,1",
            b"before,after\n+1,1",
            b"before,after\n<svg>,0",
            b"a" * 64001,
        ]:
            g.set_input_files(
                "#file", {"name": "counts.csv", "mimeType": "text/csv", "buffer": bad}
            )
            expect(g.locator("#bad")).to_be_visible()
            assert not g.text_content("#paper") and not g.text_content("#result")
            assert g.locator("#csv").is_disabled() and g.locator("#print").is_disabled()
            g.click("#useFixed")
        good = b"\xef\xbb\xbfbefore,after,starts\r\n" + b"9999,9998,9999\r\n" * 1488
        g.set_input_files(
            "#file", {"name": "counts.csv", "mimeType": "text/csv", "buffer": good}
        )
        expect(g.locator("#result")).to_contain_text("1488")
        assert layout(g) == [], layout(g)
        assert len(download(g, "csv").splitlines()) == 1489
        g.click('[data-start="8"]')
        assert len(g.input_value("#raw").splitlines()) == 1489
        g.fill("#raw", "before,after,starts\n0,1,0")
        assert "—" in g.inner_text("#result")
        g.fill("#raw", "before,after\n0,0\n")
        assert g.locator("#csv").is_enabled()
        g.click("#clear")
        assert not g.input_value("#raw") and not g.text_content("#paper")
        assert not errors and reqs == [link], (errors, reqs)
        g.goto(link + "#day-2017-02-01-17")
        expect(g.locator("#dayStatus")).to_contain_text("11 → 11")
        g.goto(link + "#try-0-8")
        expect(g.locator("#paid")).to_contain_text("32 → 24")
        g.click("#lang")
        other = "index.html" if lang == "zh" else "zh/index.html"
        g.wait_for_url((ROOT / other).as_uri() + "#try-0-8", wait_until="load")
        expect(g.locator("#paid")).to_contain_text("32 → 24")
        assert reqs == [link, (ROOT / other).as_uri()] and not errors, (errors, reqs)
        print(
            lang,
            "offline · 10 widths · downloads, checks and language change OK",
            flush=True,
        )
        g.close()
    b.close()
