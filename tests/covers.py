"""Render original Open Graph cards with Playwright and Chrome."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import argparse

ROOT = Path(__file__).resolve().parents[1]


def render(zh):
    def t(a, b):
        return b if zh else a

    def row(label, start, answer, good):
        segs = "".join(
            f'<i class="job" style="left:{j * 25}%;top:{k * 36 + 48}px"></i>'
            for j, k in [(0, 0), (0, 1), (2, 0), (2, 1)]
            if not (good and j == 0 and k == 1)
        )
        return f'''<div class="card"><div>{label}</div><div class="timeline"><div class="bot" style="left:{start}%">{t("Robot", "机器人")}</div>{segs}</div><aside class="{"mint" if good else "sun"}">{answer}</aside></div>'''

    return f"""<!doctype html><html lang="{t("en", "zh")}"><meta charset="utf-8"><style>
 *{{box-sizing:border-box}}body{{margin:0;padding:40px 64px;background:#fffdf7;font:700 26px Arial,"PingFang SC",sans-serif;color:#271c3e}}
 header,.card,.axis,footer{{display:flex;align-items:center;justify-content:space-between}}.mark{{background:#ffda63;padding:6px 12px;border-radius:6px;font-size:22px}}
 h1{{margin:25px 0 14px;letter-spacing:-.035em;font-size:{t("55", "66")}px;line-height:1.18}}
 .axis{{margin:0 265px 8px 218px;font-size:21px}}.card{{background:#271c3e;border-radius:22px;color:#fff;padding:20px 30px;margin-bottom:12px}}
 .card>div:first-child{{width:188px;font-size:24px}}.timeline{{position:relative;height:116px;width:589px}}
 .bot,.job{{position:absolute;border-radius:7px;width:calc(50% - 3px);top:0;height:40px;background:repeating-linear-gradient(115deg,#ffda63,#ffda63 12px,#ffcf41 12px,#ffcf41 18px);color:#271c3e;font-size:23px;line-height:40px;text-align:center}}
 .job{{background:#acf0ce;height:31px}}aside{{width:235px;text-align:right;font-size:{t("29", "35")}px;line-height:1.25}}
 .sun{{color:#ffda63}}.mint{{color:#acf0ce}}footer{{font-size:22px;padding-top:11px;color:#574a6a}}
 </style>
 <header><span>WHICH SHIFT?</span><span class="mark">{t("TWO STATIONS   /   ONE ROBOT", "两个工位   /   一台机器人")}</span></header>
 <h1>{t("Save eight hours. Can you drop a shift?", "省了八小时，能少排一班吗？")}</h1>
 <div class="axis"><span>06:00</span><span>14:00</span><span>22:00</span></div>
 {row("10:00 – 18:00", 25, t("4 shifts stay", "仍付四班"), False)}
 {row("06:00 – 14:00", 0, t("3 shifts left", "只付三班"), True)}
 <footer><span>{t("Each mint bar is one paid eight-hour shift.", "每条绿色长条代表一个八小时付费班次。")}</span><span>{t("Fictional day", "虚构班表")}</span></footer></html>"""


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--channel", default="chrome")
    with sync_playwright() as api:
        b = api.chromium.launch(channel=p.parse_args().channel)
        for zh in (False, True):
            g = b.new_page(offline=True, viewport={"width": 1200, "height": 630})
            g.set_content(render(zh))
            g.evaluate("async()=>await document.fonts.ready")
            assert g.evaluate(
                "()=>document.body.scrollWidth<=1200&&document.querySelector('footer').getBoundingClientRect().bottom<=620"
            )
            g.screenshot(path=ROOT / ("preview-zh.png" if zh else "preview.png"))
            g.close()
        b.close()
