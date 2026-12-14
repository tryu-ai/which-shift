"""Generate both offline editions. From sites/, run python3 build.py --check."""

import argparse
import base64
import csv
import hashlib
import json
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
H = "https://tryu-ai.github.io/which-shift/"
REPO = "https://github.com/tryu-ai/which-shift"
BRANCH = REPO + "/tree/main/sites"
PDF = "https://www.uspsoig.gov/sites/default/files/reports/2023-01/20-052-R20.pdf"


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def data():
    result = [[], []]
    for term, name, x, y, p in list(
        csv.reader(read("data/facilities.csv").splitlines())
    )[1:]:
        result[["FY19", "FY20-H1"].index(term)].append(
            dict(site=name, machine=int(x), labor=int(y), page=int(p))
        )
    assert [len(a) for a in result] == [34, 36]
    return result


def render(zh):
    def t(en, cn):
        return cn if zh else en

    title = t(
        "Eight sites met the speed target. How many also hit the labor target?",
        "分拣速度达标的八个站，几个工效也达标？",
    )
    description = t(
        "Pick a real sorting facility. Check the next period, then audit the two rates on your own shift sheet, offline.",
        "选一座真实分拣站，打开下一期成绩。把自己的件数、机器分钟和人工分钟放进本机复核单。",
    )
    url = H + "sites/" + t("", "zh/")
    en = H + "sites/"
    cn = en + "zh/"
    js = (
        "'use strict';\nconst Z="
        + json.dumps(zh)
        + ", TABLES="
        + json.dumps(data(), ensure_ascii=False, separators=(",", ":")).replace(
            "<", r"\u003c"
        )
        + ";\n"
        + read("src/calc.js")
        + "\n"
        + read("src/view.js")
    )
    assert "</script" not in js
    code = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    buttons = "".join(
        f'<button type="button" data-guess="{i}" aria-pressed="false">{i}<small>{t(" site" if i == 1 else " sites", " 个")}</small></button>'
        for i in [0, 1, 3, 8]
    )

    def pills(group, choices, active):
        return (
            '<div class="pills">'
            + "".join(
                f'<button type="button" data-{group}="{k}" aria-pressed="{str(k == active).lower()}">{v}</button>'
                for k, v in choices
            )
            + "</div>"
        )

    sites = sorted(
        [r for r in data()[0] if r["machine"] >= 4500], key=lambda r: -r["machine"]
    )
    tiles = []
    for r in sites:
        name = r["site"].split(",")[0]
        tiles.append(
            f"""<div class="sticker"><b>{escape(name)}</b><span>{r["machine"]:,}</span><i aria-hidden="true"></i><em>?</em></div>"""
        )
    answer = "".join(tiles)
    return f'''<!doctype html><html lang="{t("en", "zh-Hans")}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{code}'; style-src 'unsafe-inline'; img-src data:; object-src 'none'; form-action 'none'; base-uri 'none'; connect-src 'none'">
<title>{title} · Which Shift?</title><meta name="description" content="{description}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="en" href="{en}"><link rel="alternate" hreflang="zh" href="{cn}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:image" content="{en}cover{t("", "-zh")}.png"><meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 54 54'%3E%3Crect width='54' height='54' rx='14' fill='%2326193f'/%3E%3Cpath d='M10 12H44L31 29V39L23 44V29Z' fill='%23ffda63'/%3E%3C/svg%3E">
<style>{read("src/screen.css")}</style></head><body>
<a class="skip" href="#quiz">{t("Skip to question", "跳到问题")}</a>
<header class="wrap"><a href="{t("../index.html", "../../zh/index.html")}" class="brand"><i></i>WHICH SHIFT?</a>
<nav><a href="#map">{t("Sites", "看场地")}</a><a href="#visit">{t("Shortlist", "选样板")}</a><a href="#check">{t("Check CSV", "查班表")}</a>
<a id="lang" href="{t("zh/index.html", "../index.html")}" lang="{t("zh-Hans", "en")}">{t("中文", "English")}</a></nav></header>
<main class="wrap">
<section id="quiz" aria-labelledby="question">
<div class="lede"><p class="mark">{t("Field notes 01　 /　34 US sorting sites", "现场笔记 01　 /　美国 34 个分拣场地")}</p>
<h1 id="question">{t("Eight passed on speed.<br><i>Who met both goals?</i>", "分拣速度达标的八个站，<br><i>几个工效也达标？</i>")}</h1>
<p class="intro">{t("Same parcels, two clocks. The targets were 4,500 per machine hour and 385 per staff hour. Of the eight sites that met the first target in fiscal 2019, how many met both?", "同一批包裹，两种计时。每机器小时要分拣 4,500 件，每人工小时要分拣 385 件。猜猜 2019 财年有几个站两项都达标。")}</p>
<div id="choices" role="group" aria-labelledby="question">{buttons}</div>
<div class="hint" id="result" role="status">{t("Choose to open the records. No sign-in.", "选一个数就能翻牌，无需登录。")}</div>
</div>
<div id="deck"><div class="ticket"><b>SPSS &nbsp; / &nbsp; FY 2019</b><span>{t("pieces per machine hour", "件数 / 机器小时")}</span></div>
<div class="tiles">{answer}</div>
<div class="ticket end"><span>{t("Labor target", "人工效率目标")} ≥ 385</span><b id="stamp">? / 8</b></div></div>
</section>
<div class="credit"><a href="{PDF}#page=15">{t("See the original audit", "打开审计原表")} ↗</a><a href="#check">{t("Check my shifts", "直接查自己的班表")} ↓</a><a href="#notes">{t("Scope & sources", "数据边界与来源")}</a></div>

<section class="band" id="map" aria-labelledby="mhead">
<p class="mark">02　 /　 {t("Which site cleared both?", "两条线之间")}</p>
<h2 id="mhead">{t("One dot per facility", "每个点对应一座分拣站")}</h2>
<p class="intro">{t("Pick a dot or a name. Right of the vertical line means fast enough. Above the horizontal line means enough pieces per staff hour. The corner counts include points on the lines.", "选一个点或站名。竖线右边代表机器速度够快，横线上方代表每人工小时处理量够高。刚好压线也算达标。")}</p>
<div class="row between">{pills("period", [(0, t("FY 2019", "2019 财年")), (1, t("FY 2020 · H1", "2020 财年前两季"))], 0)}
<button id="resetCut">{t("Original targets", "恢复报告目标")}</button></div>
<div class="mapGrid">
<div><div id="graph"></div><p id="summ" class="summary" aria-live="polite"></p>
<a id="shareSite" class="share" href="#map">{t("Link to this public site and thresholds", "这个场地和目标的链接")} ↗</a></div>
<div class="controls">
  <label for="facility">{t("Inspect a site", "选择场地")}</label>
  <select id="facility"></select><div id="focus" aria-live="polite"></div>
  <div class="selectors">
  <div><b id="mt"></b>{pills("machine", [(v, s) for v, s in [(95, "−5%"), (100, t("Base", "原值")), (105, "+5%")]], 100)}</div>
  <div><b id="lt"></b>{pills("labor", [(v, s) for v, s in [(95, "−5%"), (100, t("Base", "原值")), (105, "+5%")]], 100)}</div>
  </div>
  <p class="hint">{t("Only the targets change. The report lists rounded whole rates. Close calls need raw counts.", "只移动达标线。报告公布的是整数，贴线时应核对原始计数。")}</p>
</div></div>
<div class="caveat"><b>{t("Does speed hurt labor productivity?", "是不是设备越快，工效越低？")}</b>
<p>{t("The table cannot tell us that. With 8 speed passes and 3 labor passes in 34 sites, even placing the 3 labels uniformly at random would leave no overlap in 43.45% of placements. In FY 2019 the rank correlation was mildly positive (+0.14).", "无法这样推断。34 个站里已有 8 个机器速度达标，如果把 3 枚工效达标章均匀随机分给 3 个不同的站，仍有 43.45% 的分法完全错开。当期两项排名的相关系数略为正值（+0.14）。")}</p></div>
<details><summary id="allLabel">{t("Inspect both tables", "逐行复核")}</summary><div class="scroll" id="records" tabindex="0" role="region" aria-label="{t("Facility records", "场地记录")}"></div></details>
</section>
<section class="band" id="visit">
<p class="mark">03　 /　 {t("Shortlist before the next period", "先选样板，再看下期")}</p>
<h2>{t("Which facilities would you visit?", "只能考察五个站，你选哪五个？")}</h2>
<p class="intro">{t("Take the leaders on each 2019 list and look up the same sites in fiscal 2020 Q1–Q2. Change the goal. Which list would you bring to your team?", "按 2019 财年的两项排名各选一组，查同一批站在下个财年前两季的表现。换一下要考察的目标，看看该把哪份名单交给团队。")}</p>
<div class="rangeRow"><label for="size">{t("Visit", "名额")} <output id="kk" for="size">5</output></label>
<input id="size" type="range" min="1" max="34" value="5" step="1">
{pills("goal", [("labor", t("Labor", "看工效")), ("machine", t("Speed", "看机速"))], "labor")}</div>
<div class="row between"><label class="checkline"><input type="checkbox" id="omit">{t("Leave Las Vegas out and refill both lists", "排除工效最高的 Las Vegas，按顺序补位")}</label><button id="resetList">{t("Reset", "回到五站")}</button></div>
<div id="compare" role="status"></div><div class="compareGrid"><div id="fast"></div><div id="productive"></div></div>
<div class="row between"><div id="deltaLine"></div><a class="share" id="shareVisit" href="#visit">{t("Link to these lists", "当前两份名单的链接")} ↗</a></div>
<p class="hint">{t("Equal weight per site. Bar lengths show the next period and use the same scale on both sides. The dashed line is the original target. Ties are alphabetical. A facility can appear on both lists. New sites are excluded.", "场地等权，条长代表下期表现，两边共用一把尺，虚线是原报告目标。同分按英文名称排序。两份名单可能重叠，新加入的站不参与。")}</p>
<details><summary>{t("Test all list sizes", "检查所有名额选择")}</summary>
<p>{t("The two lists use all matching sites unless Las Vegas is excluded. Shortlists share sites and dates. Changing the length does not create new independent trials.", "除非勾选剔除，使用所有匹配站。不同名额下的名单相互重叠，更换名额不能算一次新的独立试验。")}</p><div id="curves" tabindex="0" role="region" aria-label="{t("All list sizes", "全部名单名额")}" class="scroll"></div></details>
<p class="caveat">{t("The same metric tends to carry over. Across the 34 matched sites, first-period speed ranked next-period speed reasonably well (Spearman 0.80), but hardly ranked next-period labor productivity (0.08). The earlier labor measure did better there (0.75). These are two historical periods, with no controls for parcel mix or clock errors.", "34 个匹配站里，上期机速与下期机速的排名相关系数为 0.80，换成下期工效就只剩 0.08。上期工效与下期工效的排名相关系数为 0.75。这里只观察了两个时期，没控制包裹构成或工时记录错误。")}</p>
</section>

<section id="check" class="band">
<p class="mark">04　 /　 {t("Your numbers · local only", "自己的表 · 仅在本机")}</p>
<h2>{t("The total passes. Did a single shift?", "合计合格，有没有一班真的合格？")}</h2>
<p class="intro">{t("Start with two invented shifts. The pooled figures meet both goals, but each shift misses one. Add 19 minutes of unrecorded labor and check again.", "先看两班虚构样例。合计两项都过，每班各差一项。假设补记 19 分钟人工，再看结果。")}</p>
<div class="row tools"><button id="load">{t("Two shifts", "虚构两班")}</button><button id="add">{t("Example + 19 min", "样例补 19 分钟")}</button><button id="wipe">{t("Clear", "清空")}</button><button id="blank">{t("Get template", "下载样例")}</button></div>
<div class="entry"><div>
<label for="csv">{t("Paste CSV or open a local file", "粘贴 CSV 或打开本机文件")}</label>
<textarea id="csv" rows="6" spellcheck="false" autocorrect="off" autocomplete="off" translate="no" placeholder="pieces,machine_min,labor_min"></textarea>
<input id="file" type="file" accept="text/csv,.csv" aria-label="{t("Read local CSV", "读取本机 CSV")}"></div>
<div><label for="gm">{t("Pieces per machine hour", "每机器小时件数目标")}</label><input id="gm" autocomplete="off" inputmode="numeric" value="4500">
<label for="gl">{t("Pieces per staff hour", "每人工小时件数目标")}</label><input id="gl" autocomplete="off" inputmode="numeric" value="385">
<p id="origin" class="hint"></p></div></div>
<p class="hint">{t("One non-overlapping window per row. Use its piece count once. Sum minutes across machines and separately across people. Include shared support once, on a documented basis. Use comparable time and counting rules.", "每行一个不重叠时段，填同一批货的件数、各设备合计分钟、所有人合计分钟。多人同时工作要累加。共享支援按事先约定分摊，只计一次。统一计件和计时口径。")}</p>
<details><summary>{t("Input and privacy", "输入要求与隐私")}</summary>
<p>{t("UTF-8 CSV with header", "UTF-8 CSV 文件，表头")} <code>pieces,machine_min,labor_min</code>{t(". Use 1–5,000 data rows, at most 256,000 bytes. Integers up to 9,999,999. Zero pieces allowed. Both times must be positive. Targets 1–99,999. No quotes, extra spaces, leading zeros or blank lines.", "。1 至 5,000 行数据，不超过 256,000 字节。每格为不超过 9,999,999 的整数。件数可以为零，分钟必须大于零。目标范围 1 至 99,999。无引号、前导零、空格或空行。")}</p>
<p>{t("No page uploads, analytics or local storage. For sensitive data, use a downloaded copy offline and enter anonymous totals only. Browsers and extensions may retain fields. Clear before sharing a screen. Exports contain your figures.", "网页不上传、不做统计、不写本机存储。敏感场景请离线打开下载副本，只填匿名合计。浏览器和插件仍可能保留表单。共享屏幕前清空，导出表含自填数字。")}</p></details>
<div id="verified" role="status"></div>
<div class="row tools"><button id="download" disabled>{t("Download all rows", "导出全部复核结果")}</button><button id="print" disabled>{t("Print one-page check", "打印单页复核单")}</button></div>
<div id="breakdown" tabindex="0" role="region" aria-label="{t("Reviewed shifts", "逐班复核")}" class="scroll"></div>
<p class="hint">{t("Rates are rounded for display only. Minute margins hold pieces fixed. A negative value means the recorded time already exceeds the limit. The extra piece count keeps both times fixed. Check which standard the contract requires. Never shorten the time record to meet a goal.", "展示值经过舍入，是否达标按原数判断。分钟余量保持件数不变，负值表示已超出允许的分钟数。所缺件数保持两种分钟数不变。逐班或合计达标要看原约定，不能为过线删改工时。")}</p>
</section>
<footer id="notes"><h2>{t("What the audit does and does not show", "原始记录能回答什么")}</h2>
<p>{t("The US Postal Service Office of Inspector General published the Small Package Sorting System report on July 29, 2020. Appendix B gives facility rates. The national text counts machines. One facility can run several machines. The figures here describe facilities in those historical windows only.", "美国邮政监察长办公室于 2020 年 7 月 29 日发布小件分拣系统审计。附录 B 按场地列出指标，报告中的全国台数按机器统计，同一场地可有多台。本页比较当时的场地。")}</p>
<p>{t("The audit observed employees using other operation codes at two locations. Missing labor time can raise a reported rate. The appendix cannot tell us the true adjustment by site, payroll, net cash savings, quality or the effect of buying a different machine.", "审计在两个场地观察到有人把工时记到其他作业。遗漏人工时间可能抬高工效，附录不能给出各站应修正多少，也无法推出工资、现金节省、质量或更换设备的效果。")}</p>
<div class="row foot"><a href="{PDF}#page=15">{t("Tables 1–2", "原表 1 和 2")} ↗</a><a href="{PDF}#page=10">{t("Clocking errors", "记工问题")} ↗</a><a href="{BRANCH}">{t("Reproduce on GitHub", "GitHub 复算")}</a><a href="https://raw.githubusercontent.com/tryu-ai/which-shift/main/sites/data/facilities.csv">{t("70 rows", "70 行数据")}</a>
<a href="{t("../index.html", "../../zh/index.html")}">{t("Can you drop a shift?", "能少排一班吗？")}</a><a href="#quiz">{t("Back to top", "回到开头")} ↑</a></div>
<p class="hint">{t("Independent reanalysis by tryu-ai. No endorsement by the agency. Original code under Apache 2.0. The two-shift example is fictional.", "tryu-ai 独立复算，与原机构无隶属或背书关系。原创代码采用 Apache 2.0 许可。两班样例完全虚构。")}</p></footer>
</main>
<article id="paper"></article>
<script>{js}</script></body></html>
'''


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    check = cli.parse_args().check
    for flag, name in [(False, "index.html"), (True, "zh/index.html")]:
        page = render(flag)
        if check:
            if page != read(name):
                raise SystemExit("Rebuild " + name)
        else:
            (ROOT / name).write_text(page, encoding="utf-8")
        print(name, len(page.encode()))
