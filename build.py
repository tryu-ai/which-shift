"""Generate two independent offline pages and examples. Python 3.11 or later."""

from pathlib import Path
from hashlib import sha256
from base64 import b64encode
import argparse
import json

ROOT = Path(__file__).resolve().parent
SITE = "https://tryu-ai.github.io/which-shift/"
REPO = "https://github.com/tryu-ai/which-shift"
MFG = "https://data.mendeley.com/datasets/mfw36tn9xy/2"
CCD = "https://data.mendeley.com/datasets/bk33vpzvkd/1"
PRICE = "https://tutorintelligence.com/pricing"


def read(p):
    return (ROOT / p).read_text(encoding="utf-8").strip()


def view(zh, study):
    def t(en, zhcn):
        return zhcn if zh else en

    title = t("Save eight hours. Can you drop a shift?", "省了八小时，能少排一班吗？")
    desc = t(
        "Move one robot shift. See which paid blocks can go, test 18,782 manufacturing arrivals and check your own coverage offline.",
        "移动一次机器人的工作时段，看看整班能省多少。回放 18,782 条制造业到件记录，在本机检查自己的需求表。",
    )
    page = SITE + t("", "zh/")
    js = (
        "'use strict';\nconst Z="
        + json.dumps(zh)
        + ";\nconst STUDY="
        + json.dumps(study, sort_keys=True, separators=(",", ":"))
        + ";\n"
        + read("src/model.js")
        + "\n"
        + read("src/ui.js")
    )
    assert "</script" not in js
    digest = b64encode(sha256(js.encode()).digest()).decode()

    def num(k, label, val):
        return f'''<label>{label}<input id="{k}" inputmode="decimal" maxlength="13" value="{val}" autocomplete="off"></label>'''

    def actions(group, choices, sel):
        return (
            '<div class="row">'
            + "".join(
                f'''<button type="button" data-{group}="{v}" aria-pressed="{str(v == sel).lower()}">{name}</button>'''
                for v, name in choices
            )
            + "</div>"
        )

    compare = study["summary"]
    main = compare["main"]
    fixed = study["split"][0]["best_fixed"]
    may = study["split"][1]
    assert (
        fixed == 11
        and may["by_start"][11]["releases"] == may["by_start"][12]["releases"] == 11
    )
    assert main["varies"] == 68 and main["comparable"] == 77
    sensitivity = "".join(
        f"<tr><td>{label}</td><td>{compare[k]['comparable']}</td><td>{compare[k]['varies']}</td><td>{compare[k]['never']}</td></tr>"
        for k, label in [
            ("fast", t("2.5 min", "2.5 分钟")),
            ("main", t("5 min", "5 分钟")),
            ("slow", t("10 min", "10 分钟")),
            ("short", t("5 min · 4 h shifts", "5 分钟 · 4 小时班")),
        ]
    )
    return f'''<!doctype html>
<html lang="{t("en", "zh-CN")}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; img-src data:; object-src 'none'; base-uri 'none'; connect-src 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{title} · Which Shift?</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{page}">
<link rel="alternate" hreflang="en" href="{SITE}"><link rel="alternate" hreflang="zh" href="{SITE}zh/">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}preview{t("", "-zh")}.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{page}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='13' fill='%232c2042'/%3E%3Cpath d='M11 19H53M11 32H35' stroke='%23fbd851' stroke-width='8'/%3E%3Cpath d='M26 45H53' stroke='%23a6f3bd' stroke-width='8'/%3E%3C/svg%3E">
<style>{read("src/style.css")}</style>
</head>
<body>
<a class="skip" href="#main">{t("Skip to demo", "跳到演示")}</a>
<header><a class="logo" href="#main"><i aria-hidden="true"></i>WHICH SHIFT?</a>
<nav aria-label="{t("Sections", "页面导航")}"><a href="#study">{t("Replay", "回放")}</a><a href="#quote">{t("Price", "报价")}</a><a href="#check">{t("Check CSV", "本机复算")}</a><a id="lang" lang="{t("zh", "en")}" href="{t("zh/index.html", "../index.html")}">{t("中文", "EN")}</a></nav></header>
<main id="main">
<div class="intro">
<p class="eyebrow"><b>01</b> {t("Packing line  ·  Example", "两个包装工位 · 虚构班次")}</p>
<h1>{t("Save eight hours.<br>Can you drop a shift?", "省了八小时，<br>能少排一班吗？")}</h1>
<p>{t("Two packers from 06:00 to 22:00. A robot covers one for eight hours. Move its start.", "早六点到晚十点，同时需要两个人。一台机器人能顶一个工位八小时。把它的开工时间挪一挪。")}</p>
</div>
<noscript><p>{t("With 8 h shifts, 06:00–14:00 saves one whole shift. 10:00–18:00 saves none. Enable JavaScript for the controls.", "排八小时班时，机器人早六点开工能少排一班，十点开工则一班都省不下。交互功能需启用 JavaScript。")}</p></noscript>
<section class="hero" aria-label="{t("Shift experiment", "班次实验")}">
<div class="controls"><div class="row"><label class="lead" for="start">{t("Robot works", "机器人上岗")}</label><strong id="window" class="clock">10:00 – 18:00</strong></div>
<div class="slide"><input id="start" type="range" min="0" max="16" value="8" step="1" aria-label="{t("Robot start in half hours from 06:00", "机器人从六点起每半小时可开工")}"></div>
{actions("start", [(0, t("06:00  Early", "06:00  早")), (8, t("10:00  Middle", "10:00  中")), (16, t("14:00  Late", "14:00  晚"))], 8)}</div>
<div class="controls block"><span class="lead">{t("Paid shift length", "整班计费长度")}</span>
{actions("hours", [(8, t("8 h", "8 小时")), (4, t("4 h", "4 小时"))], 8)}</div>
<div id="board" class="board"></div>
<div class="verdict" aria-live="polite" aria-atomic="true"><p id="paid"></p><h2 id="cut">{t("No shift saved", "一班也省不下")}</h2><p id="explain"></p></div>
</section>
<p class="aside">{t("Each paid block runs continuously. You may retime it on the half hour. A single block cannot cover two highlighted points one full shift apart.", "每班连续工作，可在任一半点或整点开始。一班无法同时覆盖两个相隔整班的标记时刻。")} <a id="perma" href="#try-8-8">{t("Link to this setting", "此设置的链接")}</a></p>
<div class="punch"><div><h2 id="headlineCost"></h2><p id="headlineWhy"></p></div><a class="go" href="#quote">{t("Open the quote", "拆开报价")} ↓</a></div>
<div class="duo">
<a href="#study"><strong>{t("Try 18,782 arrivals", "看 18,782 次到件")}</strong><span>{t("Which time works next month?", "下个月还选得准吗？")} ↘</span></a>
<a href="#check"><strong>{t("Use your own counts", "换成自己的班表")}</strong><span>{t("Two columns, no upload", "两列数字，留在本机")} ↘</span></a>
<a style="grid-column:1/-1" href="{t("sites/index.html","../sites/zh/index.html")}"><strong>{t("Which of 34 sorting sites met both goals?", "34 个分拣站，几个同时达标？")}</strong><span>{t("Check machine speed and labor productivity against a public audit", "用公开审计核对机速与工效")} →</span></a>
</div>

<section id="study" class="section">
<p class="eyebrow"><b>02</b> {t("Manufacturing · Public arrivals, invented checks", "制造业 · 公开到件时间，假设的检查工序")}</p>
<h2>{t("Same 48 checks. Different shifts.", "同样接手 48 项，结果会差一班。")}</h2>
<p>{t("We added an imaginary five-minute check to each of 18,782 items in a public factory file. One helper handles up to six checks per half hour for eight hours and stops at 48.", "在一份公开工厂记录的 18,782 次到件上，给每件假设增加五分钟检查。帮手可在八小时内每半小时接手至多六件，做满 48 件就停。")}</p>
<div class="stat"><strong>68 / 77</strong><p>{t("days with at least two full placements gave different coverage results depending on the start. The other nine never lost a shift.", "个可比较日，因为开工时间不同，整班数会变。余下九天怎么选都省不下一班。")}</p></div>
<p class="aside">{t("120 calendar days. 31 have no arrivals. 12 have work but cannot hand off 48 checks in any window. The other 77 have 2,059 qualifying windows in total. All dates are kept in the later May test.", "120 个自然日，31 天无到件，12 天虽有到件却没有时段能接手满 48 件。其余 77 天共有 2,059 个合格时段。后面的五月检验保留全部日期。")}</p>
<div class="card" id="half">
<h3>{t("What changes in half an hour?", "只挪半小时呢？")}</h3>
<p>{t("1 Feb 2017. Both starts move 48 checks. At 08:00, 53 arrivals take nine people at six each. Start the helper then and only 47 remain, which takes eight. Start later and you miss that peak.", "2017 年 2 月 1 日。两种排法都接走 48 件。八点这半小时到 53 件，一人六件，需要九个人。帮手此时接走六件，剩下 47 件，八人就够。晚一点开工就错过了这个峰。")}</p>
<div class="row"><button data-adjacent="16">02-01 · 08:00</button><button data-adjacent="17">02-01 · 08:30</button></div>
<div class="row split"><label class="lead">{t("Production date", "生产日期")} <select id="date"></select></label><span id="batch"></span></div>
<div class="row split"><label for="slot">{t("Helper window", "帮手时段")}</label><strong id="assist" class="clock"></strong></div><input id="slot" type="range" min="0" max="32" value="4">
<div class="row"><button id="low">{t("Fewest shifts", "整班最少")}</button><button id="high">{t("Most shifts", "整班最多")}</button><button id="first">{t("First contrast", "首个反例")}</button></div>
<div id="bars"></div>
<p id="dayStatus" class="conclusion" aria-live="polite"></p>
<p id="dayProof" class="aside"></p>
<p class="aside">{t("One independent day. The helper is hypothetical. The factory recorded arrivals only for this comparison.", "按独立工作日计算。帮手是假设的，这里只用了工厂记录的到件时间。")}</p>
<div class="row"><a href="#check" id="useDay" class="go">{t("Check this day", "复核这一天")} ↓</a><a id="dayLink" href="#study">{t("Share this view", "本时段链接")}</a></div>
</div>
<details><summary>{t("How we counted. What changes if a check takes longer?", "怎么计数？如果每件要更久呢？")}</summary>
<p>{t("Every half hour is a pool. Round remaining items divided by capacity up to a whole position. Work does not roll over. A helper takes items as early as possible in its window. The 33 starts range from 00:00 to 16:00. The two buttons choose the earliest extreme among complete transfers. Where none complete, use the slider.", "每半小时独立汇总。剩余件数除以每人容量，向上取整得到所需同时在岗数。工作不跨段。帮手按先到先做，在零点至十六点的 33 个开工选项中试算。两个极值按钮在满额转交中选最早的对应时段，没有满额转交时可拖动查看。")}</p>
<table><caption>{t("Four hours of work, 8 h shifts unless marked", "均接手四个工时，未标注时排八小时班")}</caption><thead><tr><th>{t("Per item", "每件")}</th><th>{t("Days", "可比日")}</th><th>{t("Varies", "有变")}</th><th>{t("Never", "一直不省")}</th></tr></thead><tbody>{sensitivity}</tbody></table>
<p>{t("With 4 h shifts, some days vary between one and two shifts saved. The columns need not sum to the number of days.", "用四小时班时，有些日期在省一班和两班间变化。最后两列之和未必等于可比日数。")}</p>
<p>{t("No real wage, human processing time, robot performance or scheduling outcome was observed. Arrival order within bins, queues, skills, breaks and contract constraints could change the result.", "没有观测真实工资、人工处理时长、机器人表现或排班效果。段内先后、排队、技能、休息和合同限制均可能改变结果。")}</p></details>

<div id="may" class="sub">
<h3>{t("Can you pick tomorrow’s start?", "提前选时，还能赢吗？")}</h3>
<p>{t("Freeze the best fixed start from February–April, then apply it to May. Include partial transfers and all dates. The start that saved the most shifts in training tied the busiest start in May.", "用二至四月挑出每天固定的开工时间，冻结后用于五月，计入部分转交和空白日期。训练期最省班的选择，五月和按接手数量最多选出的时刻打平。")}</p>
{actions("period", [(0, t("Feb–Apr", "2–4 月")), (1, t("May", "5 月检验"))], 1)}
<div class="card" id="mayBody" aria-live="polite"></div>
<p class="aside">{t("The best fixed start in May and daily choices both use hindsight. Repeating the calculation with shifts allowed to run across dates, both advance choices save 12 shifts in May. The absolute counts depend on the boundary.", "五月的最佳固定时刻和逐日选时都用了事后信息。让班次跨日连续覆盖，两个预先选定的时刻在五月都能少排 12 班。绝对数会受日期边界影响。")}</p></div>
<div id="weeks" class="sub">
<h3>{t("Seven weeks of call-centre requirements", "再看呼叫中心的七组需求")}</h3>
<p>{t("Reduce concurrent need by one for eight continuous hours, only where every slot has work. Across 1,519 possible placements within the seven weekly profiles, 159 release no eight-hour shift. These are overlapping options.", "在连续八小时都有需求的时段，让同时需要的人数减少一名。七组周需求共有 1,519 个可选时段，其中 159 个省不下八小时班。这些选项彼此重叠。")}</p>
<div class="card"><div class="row split">
<label class="lead">{t("Profile", "周曲线")} <select id="week">{"".join(f'<option value="{i}">{i + 1}</option>' for i in range(7))}</select></label>{actions("weekly", [(8, t("8 h", "8 小时")), (4, t("4 h", "4 小时"))], 8)}</div>
<p id="weekResult" aria-live="polite"></p><div id="matrix"></div>
<label for="weekPick" id="weekSlot" class="lead"></label><input id="weekPick" type="range" min="0" max="1" value="0">
<p id="weekOut" class="conclusion"></p>
<a href="#check" id="useWeek" class="go">{t("Check this placement", "复核这个时段")} ↓</a></div>
<p class="aside">{t("The inputs are required positions, not call counts. Each half-hour has a slot number starting at zero. No calendar or deflection rate is assumed.", "原数据是所需同时在岗人数。按半小时从零编号，未假定具体日期、来电数量或 AI 分流率。")}</p>
</div></section>

<section id="quote" class="section">
<p class="eyebrow"><b>03</b> {t("One line · Illustrative US prices", "一条线 · 美元示例")}</p>
<h2>{t("Which hours leave the bill?", "哪几小时能从账单上划掉？")}</h2>
<p>{t("This estimate follows the opening example, with one robot shift per day. The operator cost only disappears if paid hours can really be cancelled. Redeployment may create value but does not by itself reduce payroll.", "沿用开头的虚构场景，每天一台机器人上岗一次。只有确实可以少买的工时才计为现金节省。转岗也可能有价值，工资仍要照付。")}</p>
<div class="card quote">
<div class="row"><strong class="lead" id="when"></strong><button id="backStart">{t("Move the robot", "换个时段")}</button></div>
<div class="row">{"".join(f'<button data-quote="{i}" aria-pressed="false">{label}</button>' for i, label in [(0, t("06:00 start", "六点开工")), (8, t("10:00 start", "十点开工"))])}</div>
<p id="upper" class="aside"></p>
{actions("cash", [(1, t("All avoidable", "全能少付")), (0, t("Payroll unchanged", "照付工资")), (2, t("Enter hours", "手填工时"))], 1)}
<div class="fields">
{num("days", t("Days / month", "每月使用天数"), 22)}{num("wage", t("Avoidable $ / h", "可少付的每小时费用 $"), 30)}{num("rate", t("Robot $ / h", "机器人时价 $"), 16)}{num("months", t("Months", "月数"), 12)}
<label id="customCash" hidden>{t("Cancellable h / month", "月可少付工时")}<input id="paidInput" value="0" inputmode="numeric" autocomplete="off" maxlength="4"></label></div>
<details><summary>{t("Minimum, setup, deposit and support", "保底、一次性费用、押金和额外支出")}</summary>
<div class="fields">{num("minimum", t("Monthly min h", "每月最低小时数"), 80)}{num("daily", t("Billable h / day", "日计费小时数"), 8)}
{num("setup", t("Upfront costs $", "一次性成本 $"), 11050)}
{num("deposit", t("Refundable deposit $", "可退押金 $"), 8000)}
{num("extra", t("Other costs $ / month", "每月额外成本 $"), 0)}</div>
<p class="aside">{t("Example includes $10,000 setup, $1,000 freight and $50 line readiness. Add support and residual costs only when not already in the quote or the avoided hours.", "默认一次性成本含实施 10,000、运费 1,000、产线准备 50。未计入报价或已扣工时的额外支援等成本才需另填。")}</p></details>
<p id="priceError" class="error" role="alert" hidden></p>
<div id="dollars" aria-live="polite" aria-atomic="true"></div>
<div class="row"><button type="button" id="ratesReset">{t("Restore example", "恢复示例")}</button><button id="getQuote">{t("Save assumptions", "保存试算")}</button></div>
</div>
<p class="aside">{t("Price inputs checked 14 Dec 2026 against", "以下价格于 2026 年 12 月 14 日核对自")} <a href="{PRICE}">Tutor Intelligence</a>{t(" for a US palletizing illustration. $14–18 per robot-hour, 80 h monthly minimum, $10,000 implementation, $1,000–3,500 freight, $50–300 readiness per line and a refundable $8,000 deposit. The site distinguishes job time, idle timeout and line stoppage. Confirm metering and minimums in writing. Picking is priced differently.", " 的美国码垛价格。每机器人小时 14–18 美元，月最低 80 小时，实施费 10,000，运费 1,000–3,500，单线准备 50–300，可退押金 8,000。页面区分任务时间、空闲超时和停线。计量和保底要以实际合同为准，按件拣选另计。")}</p>
<p class="aside">{t("No vendor affiliation. $30/h, staffing, availability and timing are fictional. No taxes, discounting, productivity, exit costs or refund risk modeled. Not a quote or a payback guarantee.", "与厂商无合作。人工每小时 30 美元、岗位、可用性与时段均为假设。未计税费、折现、产能变化、退场费用或退款风险。仅供试算，不承诺回本。")}</p>
</section>

<section class="section" id="check">
<p class="eyebrow"><b>04</b> {t("Offline check · Half-hour intervals", "本机复核 · 每行半小时")}</p>
<h2>{t("Check a real proposal", "把方案换成自己的数。")}</h2>
<p>{t("Use two columns of required simultaneous positions before and after a change. Optional third column gives the number of full shifts that can start at each time, before cancellations. No identifiers, dates, names, business records or comments.", "前两列是改动前后每段必须同时在岗的数量。可选第三列表示该时刻计划开工的整班数，尚未去掉多余班次。仅填数字，不放姓名、日期、标识或业务明细。")}</p>
<div class="card">
<div class="row"><button id="useDemo">{t("Use the robot day", "载入开头场景")}</button><button id="useFixed">{t("Locked starts", "固定开工示例")}</button><button id="clear">{t("Clear", "清空")}</button></div>
<p class="aside" id="dataSource"></p><div class="pair">
<div>
<label class="lead" for="raw">{t("Paste CSV", "粘贴 CSV")}</label>
<textarea id="raw" rows="6" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" translate="no" placeholder="before,after,starts"></textarea>
<label class="file">{t("Load local CSV", "读取本机 CSV")}<input id="file" type="file" accept="text/csv,.csv"></label>
</div>
<div>
<label class="lead" for="length">{t("Paid shift length", "整班计费长度")}</label>
<select id="length">{"".join(f'<option value="{x}"' + (" selected" if x == 8 else "") + f">{x} {t("hours", "小时")}</option>" for x in [4, 6, 8, 10, 12])}</select>
<p class="aside">{t("No upload. This tab recomputes on edit. Your browser may restore fields. Clear before sharing.", "页面不上传数据，编辑即重算。浏览器可能恢复表单，转交前先清空。")}</p>
<button type="button" id="sample">{t("Download input", "下载输入表")}</button>
</div>
</div>
<details><summary>{t("Format and coverage rules", "格式和覆盖规则")}</summary>
<p>{t("UTF-8. First row exactly", "UTF-8。表头为")} <code>before,after</code> {t("or", "或")} <code>before,after,starts</code>{t(". Use 1–1,488 data rows, at most 64,000 bytes. Unsigned whole numbers 0–9,999 with no leading zeros, spaces, quotes or blank rows. Keep the zero intervals. No skipped half hours.", "。数据 1–1,488 行，至多 64,000 字节。各列为 0 至 9,999 的整数，无前导零、空格、引号或空行。保留需求为零的时段，半小时不能跳行。")}</p>
<p>{t("A row at index 0 is the first slot. A start counts in that slot. A shift ending at a slot boundary does not cover the next slot. One continuous horizon, including through midnight. A final shift can extend beyond the horizon at full cost. For separate days load them separately. Use one pool of interchangeable workers.", "第一个时段编号为 0。整班从开工所在段起覆盖，结束点不覆盖下一段。整表是连续时间，可跨午夜，尾班超出范围也付整班。独立工作日要分别算，每份输入仅包含一组可相互顶岗的岗位。")}</p>
<p>{t("With two columns, locked starts come from one constructed minimum before the change. With three, they come from your allowed starts. Each case independently trims any spare shifts, so existing excess does not count as savings from the change. Gaps suppress the locked comparison.", "两列时以改动前构造出的一种最少排法锁定开工时刻。三列时按照第三列锁定。前后分别先去掉多余整班，原本就多排的部分不算本次收益。覆盖有缺口时不比较固定开工方案。")}</p>
</details>
<p id="bad" class="error" role="alert" hidden></p>
<div id="result" aria-live="polite"></div>
<div id="save" class="row"><button class="go" id="print">{t("Print one page", "打印复核单")}</button><button id="csv">{t("Download proof CSV", "下载逐段证明 CSV")}</button><button id="json">{t("Save JSON", "保存 JSON")}</button></div>
<p class="aside">{t("Outputs include counts. Inspect browser print headers and footers. The 3rd column and saved proof are not headcounts.", "导出含数量。打印前检查首尾的浏览器附加信息。第三列和输出的班次都不代表独立员工人数。")}</p>
</div>
<h3>{t("How can you tell it is the minimum?", "怎么证明不能再少一班？")}</h3>
<p>{t("A feasible schedule gives one bound. Now mark slots separated by a full shift or more. No single shift covers two marks. Add the demand at the marks. If the sum matches the schedule, a shorter list of shifts is impossible. The downloaded file shows the starts and the marked slots for each flexible solution.", "先排出能覆盖所有需求的整班，再找一组相隔至少一个班的时刻。同一个班覆盖不了其中两个时刻。把标记处的需求数相加，如果正好等于排出的班数，就证明不能更少。下载表里有两份自由排班各自的开工数和标记。")}</p>
<p>{t("Locked starts require a separate calculation. At each shortage keep the latest available covering shift first, because it lasts at least as long into the future. One valid minimum can differ from another.", "固定开工要另算。出现缺口时，优先保留还能覆盖这一段且开始最晚的班，它向后能覆盖的时间不会更短。最少排法可能有多种。")}</p>
<p class="aside">{t("No named rosters, rest rules, travel, breaks, skills, surge reserve, leave, contracts or labor decisions. Check real constraints and service quality independently.", "不处理人员名单、休息规则、跨岗移动、休息时间、技能、备用人手、休假和合同。请另核实际限制和服务质量。仅做覆盖量估算。")}</p>
</section>
</main>
<footer>
<h2>{t("Reproduce the result", "复现和来源")}</h2>
<p><a href="{MFG}">O. Olaitan · Simulation Input Data v2</a> · <a href="{CCD}">T R Lalita &amp; G S R Murthy · Staff Requirement Data for Staff Scheduling v1</a>. {t("Adapted counts, binning and simulations.", "提取数量，分时汇总并模拟。")} <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</p>
<p><a href="{REPO}/blob/main/{t("README.md", "README.zh.md")}">{t("Method, CSV and limits", "算法、表格和局限")}</a> · <a href="{REPO}/blob/main/study/plan.md">{t("Analysis plan", "分析计划")}</a> · <a href="{REPO}">GitHub</a> · <a href="#main">{t("Start again", "返回开头")} ↑</a></p>
<p>{t("Also try", "还可试试")} <a href="https://tryu-ai.github.io/robot-queue-replay/#{t("en", "zh")}">{t("When do robots ask for help together?", "六台机器人会同时找人吗？")}</a> · <a href="https://tryu-ai.github.io/one-more-number/{t("en", "zh")}/calls/">{t("A puzzle on call resolution", "电话解决率小测")}</a></p>
</footer>
<article id="paper"></article>
<script>{js}</script>
</body></html>
'''


def example(start):
    return "before,after\n" + "".join(
        f"2,{2 - int(start <= i < start + 16)}\n" for i in range(32)
    )


def fixed():
    # Two separate 8h blocks. Shifted demand fits one flexible start but crosses the locked changeover.
    return "before,after,starts\n" + "".join(
        f"1,{int(8 <= i < 24)},{int(i in (0, 16))}\n" for i in range(32)
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    opt = p.parse_args()
    study = json.loads(read("study/results.json"))
    assets = {
        "index.html": view(False, study),
        "zh/index.html": view(True, study),
        "examples/early.csv": example(0),
        "examples/middle.csv": example(8),
        "examples/locked.csv": fixed(),
    }
    for n, s in assets.items():
        f = ROOT / n
        if opt.check:
            if s != f.read_text(encoding="utf-8"):
                raise RuntimeError(n)
        else:
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_text(s, encoding="utf-8")
        print(n, len(s.encode("utf-8")))


if __name__ == "__main__":
    main()
