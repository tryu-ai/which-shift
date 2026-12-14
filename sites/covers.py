"""Optional generation of share previews from the offline web pages."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse

ROOT = Path(__file__).resolve().parent
args = argparse.ArgumentParser()
args.add_argument("--channel")
opts = args.parse_args()
with sync_playwright() as api:
    b = api.chromium.launch(**({"channel": opts.channel} if opts.channel else {}))
    for zh in [False, True]:
        g = b.new_page(offline=True, viewport={"width": 1200, "height": 630})
        g.goto((ROOT / ("zh/index.html" if zh else "index.html")).as_uri())
        g.add_style_tag(
            content="""
        body{padding:0 52px}
        header{padding:22px 0 13px}
        nav,.credit,main>section:not(#quiz),footer,#result{display:none}
        header::after{content:'TRYU-AI    /    SPSS';font-size:19px;letter-spacing:.09em;font-weight:700;color:#55426b}
        #quiz{padding:0;margin:0;height:535px;gap:35px;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)}
        #question,:lang(en) #question{font-size:50px}
        :lang(zh) #question{font-size:48px}
        .mark{font-size:17px}
        .lede .intro{font-size:20px;line-height:1.5}
        #choices{margin-top:5px}
        .ticket.end{padding-top:11px}
        #deck{box-shadow:0 8px 0 #e2d9f4}
        """
        )
        assert g.evaluate(
            """()=>['.lede','#deck'].every(x=>{const b=document.querySelector(x).getBoundingClientRect();return b.top>73&&b.bottom<609})"""
        )
        g.screenshot(path=ROOT / ("cover-zh.png" if zh else "cover.png"))
        g.close()
    b.close()
