(() => {
  const A = FACILITIES;
  const $ = (id) => document.getElementById(id),
    t = (en, cn) => (Z ? cn : en);
  const f = (n, p = 2) =>
    n.toLocaleString("en-US", { maximumFractionDigits: p });
  const s = (n) => (n > 0 ? "+" : "") + f(n);
  const set = (k, v) => ($(k).textContent = v);
  const el = (tag, v, css) => {
    const a = document.createElement(tag);
    if (v !== undefined) a.textContent = v;
    if (css) a.className = css;
    return a;
  };
  const html = (k, ...nodes) => $(k).replaceChildren(...nodes);
  const source =
    "https://www.uspsoig.gov/sites/default/files/reports/2023-01/20-052-R20.pdf";
  const tag = [
    t("Neither", "均未过"),
    t("Speed only", "仅机速"),
    t("Labor only", "仅工效"),
    t("Both", "两项过"),
  ];
  const m = t("Machine", "机速"),
    l = t("Labor", "工效");
  const state = {
    period: 0,
    machine: 100,
    labor: 100,
    site: "Las Vegas, NV Annex",
    goal: "labor",
  };
  const sv = (tag, attrs = {}, value) => {
    const a = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const k in attrs) a.setAttribute(k, String(attrs[k]));
    if (value !== undefined) a.textContent = value;
    return a;
  };
  function drawTable(id, headers, lines, label) {
    const table = el("table"),
      head = table.createTHead().insertRow(),
      body = table.createTBody();
    table.setAttribute("aria-label", label);
    headers.forEach((h) => {
      let th = el("th", h);
      th.scope = "col";
      head.append(th);
    });
    for (const values of lines) {
      const row = body.insertRow();
      values.forEach((v, i) => {
        let cell = el(i ? "td" : "th");
        if (!i) cell.scope = "row";
        if (v instanceof Node) cell.append(v);
        else cell.textContent = v;
        row.append(cell);
      });
    }
    html(id, table);
  }
  function bind(group, apply) {
    const nodes = [...document.querySelectorAll("[data-" + group + "]")];
    for (const x of nodes)
      x.onclick = () => {
        const value = x.dataset[group];
        state[group] = group === "goal" ? value : Number(value);
        apply();
      };
  }
  function sync(group) {
    for (const x of document.querySelectorAll("[data-" + group + "]"))
      x.setAttribute(
        "aria-pressed",
        String(x.dataset[group] === String(state[group])),
      );
  }
  const initial = A.rank(
    TABLES[0].filter((r) => r.machine >= 4500),
    "machine",
  );

  document.querySelectorAll("[data-guess]").forEach((btn) => {
    btn.onclick = () => {
      const picked = Number(btn.dataset.guess);
      const both = A.score(TABLES[0]).counts[3];
      const good = picked === both;
      for (const b of document.querySelectorAll("[data-guess]"))
        b.setAttribute("aria-pressed", String(btn === b));
      $("deck").classList.add("revealed");
      for (const [i, a] of Array.from(
        document.querySelectorAll(".sticker"),
      ).entries()) {
        a.querySelector("em").textContent = initial[i].labor;
      }
      set("stamp", both + " / " + initial.length);
      $("deck").querySelector(".end span").textContent = t(
        "Green tags show pieces per staff hour. Target 385",
        "绿色数字为每人工小时件数，目标 385",
      );
      const jump = el("a", t("See all 34 sites ↓", "看全体 34 站 ↓"));
      jump.href = "#map";
      html(
        "result",
        el(
          "strong",
          (good
            ? t("You got it. ", "猜对了。")
            : t("Look again. ", "再看一眼。")) +
            t(
              "None. The 3 labor passes were elsewhere. ",
              "零个。工效过线的三个站都在别处。",
            ),
        ),
        jump,
      );
    };
  });
  function proof(page) {
    const a = el("a", "PDF " + page + " ↗");
    a.href = source + "#page=" + page;
    a.rel = "noopener noreferrer";
    a.target = "_blank";
    return a;
  }
  function tapSite(r) {
    state.site = r.site;
    const idx = TABLES[state.period].findIndex((z) => z.site === r.site);
    $("shareSite").href =
      "#site-" + [state.period, idx, state.machine, state.labor].join("-");
    $("facility").value = r.site;
    const stamp = el("b", tag[r.status], "resultTag z" + r.status);
    const box = el("div", undefined, "row between");
    box.append(stamp, proof(r.page));
    const data = el("div", undefined, "rates");
    for (const [name, num, cut] of [
      [m, r.machine, state.machine * 45],
      [l, r.labor, (state.labor * 385) / 100],
    ]) {
      const a = el("div");
      a.append(
        el("span", name),
        el("strong", f(num)),
        el("small", t("vs goal ", "比目标 ") + s(num - cut)),
      );
      data.append(a);
    }
    const other = TABLES[1 - state.period].find((a) => a.site === r.site);
    const rev = el(
      "p",
      other
        ? (state.period ? t("FY19", "上期") : t("FY20 H1", "下期")) +
            "　" +
            m +
            " " +
            f(other.machine) +
            " · " +
            l +
            " " +
            f(other.labor)
        : t("New site in this table.", "本期新增场地。"),
      "hint",
    );
    html("focus", box, data, rev);
    const dot = [...$("graph").querySelectorAll("[data-site]")].find(
      (o) => o.dataset.site === r.site,
    );
    if (dot) {
      $("marker")?.remove();
      const ring = sv("circle", {
        cx: dot.getAttribute("cx"),
        cy: dot.getAttribute("cy"),
        r: 11,
        id: "marker",
        fill: "none",
        stroke: "#25173c",
        "stroke-width": 2.5,
        "pointer-events": "none",
      });
      dot.parentElement.append(ring);
    }
  }
  function plot() {
    ["period", "machine", "labor"].forEach(sync);
    const data = TABLES[state.period],
      goals = [state.machine * 45, (state.labor * 385) / 100];
    set("mt", t("Speed ≥ ", "机速 ≥ ") + f(goals[0]));
    set("lt", t("Labor ≥ ", "工效 ≥ ") + f(goals[1]));
    const { labeled, counts: c } = A.score(data, goals);
    const n = data.length;
    const val = state.period
      ? t("FY20 H1", "2020 财年前两季")
      : t("FY19", "2019 财年");
    set(
      "summ",
      val +
        t(
          " · " +
            n +
            " sites. " +
            (c[1] + c[3]) +
            " hit speed, " +
            (c[2] + c[3]) +
            " hit labor. " +
            c[3] +
            " hit both.",
          " · 共 " +
            n +
            " 站。机速过线 " +
            (c[1] + c[3]) +
            " 站，工效过线 " +
            (c[2] + c[3]) +
            " 站，同时达标 " +
            c[3] +
            " 站。",
        ),
    );
    const tight = window.matchMedia("(max-width:680px)").matches;
    const width = tight ? 378 : 644,
      height = tight ? 330 : 444;
    const left = tight ? 51 : 57,
      right = width - 16,
      top = 36,
      bottom = height - 54;
    const x = (v) => left + ((right - left) * (v - 2900)) / 2800;
    const y = (v) => bottom - ((bottom - top) * (v - 80)) / 640;
    const xx = x(goals[0]),
      yy = y(goals[1]);
    const svg = sv("svg", {
      viewBox: `0 0 ${width} ${height}`,
      role: "img",
      "aria-label":
        $("summ").textContent +
        " " +
        t(
          "The select box and table give exact values.",
          "站名选择框和完整表列出具体数值。",
        ),
    });
    const text = (a, b, v, anchor = "middle", attrs = {}) =>
      svg.append(
        sv("text", { x: a, y: b, "text-anchor": anchor, ...attrs }, v),
      );
    const line = (a, b, c, d, attrs = {}) =>
      svg.append(
        sv("line", { x1: a, y1: b, x2: c, y2: d, stroke: "#c8c0d0", ...attrs }),
      );
    const fills = ["#efecf3", "#fff0ba", "#e1d8ff", "#acedd7"];
    const inks = ["#665a77", "#844900", "#6643b4", "#00584b"];
    for (const [i, a, b, w, h] of [
      [0, left, yy, xx - left, bottom - yy],
      [1, xx, yy, right - xx, bottom - yy],
      [2, left, top, xx - left, yy - top],
      [3, xx, top, right - xx, yy - top],
    ]) {
      svg.append(
        sv("rect", { x: a, y: b, width: w, height: h, fill: fills[i] }),
      );
    }
    for (const v of [200, 300, 400, 500, 600]) {
      line(left, y(v), right, y(v), { "stroke-dasharray": "2 5" });
      if (Math.abs(v - goals[1]) > 50) text(left - 7, y(v) + 4, v, "end");
    }
    for (const v of [3000, 3500, 4000, 4500, 5000, 5500]) {
      line(x(v), top, x(v), bottom, { "stroke-dasharray": "2 5" });
      if (Math.abs(v - goals[0]) > (tight ? 450 : 290))
        text(x(v), bottom + 19, f(v));
    }
    line(xx, top, xx, bottom, { stroke: "#4c3965", "stroke-width": 1.4 });
    line(left, yy, right, yy, { stroke: "#4c3965", "stroke-width": 1.4 });
    text(xx, bottom + 19, f(goals[0]), "middle", { "font-weight": 850 });
    text(left - 3, yy + 4, f(goals[1]), "end", { "font-weight": 850 });
    text(left, 18, t("↑ Pieces per staff hour", "↑ 每人工小时件数"), "start");
    text(
      right,
      height - 7,
      t("Pieces per machine hour →", "每机器小时件数 →"),
      "end",
    );
    for (const [i, a, b, anchor] of [
      [0, left + 7, bottom - 7, "start"],
      [1, right - 7, bottom - 7, "end"],
      [2, left + 7, top + 18, "start"],
      [3, right - 7, top + 18, "end"],
    ]) {
      text(a, b, tag[i] + " · " + c[i], anchor, {
        fill: inks[i],
        "font-weight": "bold",
      });
    }
    for (const r of labeled) {
      const dot = sv("circle", {
        cx: x(r.machine),
        cy: y(r.labor),
        r: tight ? 4.5 : 6,
        fill: inks[r.status],
        stroke: "#fffdf7",
        "stroke-width": 1.2,
        "data-site": r.site,
      });
      const hint = r.site + " · " + f(r.machine) + " / " + f(r.labor);
      dot.append(sv("title", {}, hint));
      svg.append(dot);
    }
    svg.onclick = (e) => {
      const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(
        svg.getScreenCTM().inverse(),
      );
      const d = (r) => Math.hypot(x(r.machine) - p.x, y(r.labor) - p.y);
      const r = labeled.slice().sort((a, b) => d(a) - d(b))[0];
      if (d(r) < 24) tapSite(r);
    };
    html("graph", svg);
    html("facility", ...labeled.map((r) => new Option(r.site, r.site)));
    $("facility").onchange = (e) =>
      tapSite(labeled.find((r) => r.site === e.target.value));
    tapSite(labeled.find((r) => r.site === state.site) || labeled[0]);
    set(
      "allLabel",
      t("All " + n + " sites · " + val, val + " · 查看 " + n + " 站明细"),
    );
    drawTable(
      "records",
      [t("Site", "场地"), m, l, t("Pass", "达标项"), t("Source", "原表")],
      labeled.map((r) => [
        r.site,
        f(r.machine),
        f(r.labor),
        tag[r.status],
        proof(r.page),
      ]),
      val,
    );
  }
  for (const key of ["period", "machine", "labor"]) bind(key, plot);
  $("resetCut").onclick = () => {
    state.machine = 100;
    state.labor = 100;
    plot();
  };
  window.matchMedia("(max-width:680px)").addEventListener("change", plot);
  plot();

  function compare() {
    const skip = $("omit").checked ? "Las Vegas, NV Annex" : "";
    const goal = state.goal;
    const control = $("size");
    control.max = String(TABLES[0].length - Number(Boolean(skip)));
    const k = Number(control.value);
    set("kk", k);
    sync("goal");
    const v = A.visit(...TABLES, k, skip);
    $("shareVisit").href = "#visit-" + [k, goal, skip ? 1 : 0].join("-");
    const staff = goal === "labor";
    const scale = staff ? 650 : 5700,
      min = A.cut[Number(staff)];
    const unit = staff
      ? t("pieces / staff h", "件 / 人工小时")
      : t("pieces / machine h", "件 / 机器小时");
    const b = A.group(v.base, goal);
    set(
      "compare",
      t(
        `Next-period average · ${unit}. Matched sites ${f(b.mean, 1)}. ${v.overlap} in both lists.`,
        `下期均值 · ${unit}。可选 ${b.n || v.base.length} 站平均 ${f(b.mean, 1)}，两份名单重叠 ${v.overlap} 站。`,
      ),
    );
    for (const [id, key, title] of [
      ["fast", "machine", t("Picked for speed", "按上期机速选")],
      [
        "productive",
        "labor",
        t("Picked for labor productivity", "按上期工效选"),
      ],
    ]) {
      const vals = v[key],
        stats = vals[goal],
        score = el("div", undefined, "bigScore");
      score.append(
        el("b", title),
        el("strong", f(stats.mean, 1)),
        el(
          "span",
          t(
            `median ${f(stats.median)} · ${stats.pass}/${k} hit ${f(min)}`,
            `中位数 ${f(stats.median)} · ${stats.pass}/${k} 达 ${f(min)}`,
          ),
        ),
      );
      const list = el("ol");
      for (let i = 0; i < k; i++) {
        const a = vals.rows[i],
          part = el("li");
        const head = el("div", undefined, "pairName");
        head.append(el("span", a.site), el("strong", f(a[goal])));
        const bar = el("div", undefined, "bar");
        bar.append(el("i"), el("div"));
        bar.children[0].style.left = (100 * min) / scale + "%";
        bar.children[1].style.width = (100 * a[goal]) / scale + "%";
        part.append(head, bar);
        list.append(part);
      }
      html(id, score, list);
    }
    const gap = v.labor[goal].mean - v.machine[goal].mean;
    const pick =
      gap > 0 ? t("The labor list", "工效榜") : t("The speed list", "机速榜");
    set(
      "deltaLine",
      Math.abs(gap) < 1e-8
        ? t("The two averages are equal.", "两份名单的下期均值相同。")
        : t(
            `${pick} averaged ${f(Math.abs(gap))} more ${unit}.`,
            `${pick}的下期均值高出 ${f(Math.abs(gap))} ${unit}。`,
          ),
    );
    const lines = v.base.map((_, i) => {
      const q = A.visit(...TABLES, i + 1, skip);
      return [i + 1, f(q.machine[goal].mean), f(q.labor[goal].mean), q.overlap];
    });
    drawTable(
      "curves",
      [
        t("Size", "名额"),
        t("By speed", "机速榜"),
        t("By labor", "工效榜"),
        t("Shared", "重叠站数"),
      ],
      lines,
      t("Next period · ", "下期均值 · ") + unit,
    );
  }
  $("size").oninput = compare;
  $("omit").onchange = compare;
  $("resetList").onclick = () => {
    $("size").value = "5";
    $("omit").checked = false;
    state.goal = "labor";
    compare();
  };
  bind("goal", compare);
  compare();
  function download(name, content) {
    const link = el("a");
    link.href = URL.createObjectURL(
      new Blob([content], { type: "text/csv;charset=utf-8" }),
    );
    link.download = name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 12000);
  }
  let saved = null,
    ticket = 0,
    kind = "";
  function problem(id) {
    if (id === "size")
      return t("File exceeds 256,000 bytes.", "文件超过 256,000 字节。");
    if (id === "length")
      return t("Use 1 to 5,000 rows.", "需要 1 到 5,000 行数字。");
    if (id === "header")
      return t("First row must be ", "第一行必须是 ") + A.header;
    if (id === "targets")
      return t(
        "Targets must be integers from 1 to 99,999.",
        "目标须为 1 至 99,999 的整数。",
      );
    if (/^\d+$/.test(id))
      return t(
        "Check line " +
          id +
          ". Use three integers. Both times must be positive.",
        "请检查第 " + id + " 行。共三个整数，两列分钟都要大于零。",
      );
    return t("Could not read a UTF-8 CSV.", "未能读取 UTF-8 CSV。");
  }
  function fail(reason) {
    saved = null;
    ["download", "print"].forEach((id) => ($(id).disabled = true));
    html("verified", el("p", reason, "warning"));
    html("breakdown");
    html("paper");
  }
  function summary(r) {
    return t(
      `Pooled · ${tag[r.status]}. Speed ${f(r.machine)}, labor productivity ${f(r.labor)}.`,
      `合计 · ${tag[r.status]}。机速 ${f(r.machine)}，工效 ${f(r.labor)}。`,
    );
  }
  function margin(r) {
    return r.laborLeft >= 0
      ? t(
          `At this volume the labor target fails with ${f(r.laborLeft + 1)} more whole minutes.`,
          `件数不变，再补记 ${f(r.laborLeft + 1)} 个整分钟，工效就不过线。`,
        )
      : t(
          `Labor time exceeds its limit by ${f(-r.laborLeft)} min, rounded up.`,
          `人工分钟已超出上限，向上取整为 ${f(-r.laborLeft)} 分钟。`,
        );
  }
  function status(d) {
    return t(
      `${d.counts[3]} of ${d.rows.length} rows meet both. Speed only ${d.counts[1]}, labor only ${d.counts[2]}, neither ${d.counts[0]}.`,
      `逐行看，${d.rows.length} 行中两项都过 ${d.counts[3]} 行，仅机速过 ${d.counts[1]} 行，仅工效过 ${d.counts[2]} 行，均未过 ${d.counts[0]} 行。`,
    );
  }
  function columns(d, id, n, wide) {
    const hd = [
      t("Row", "行"),
      m,
      l,
      t("Pass", "结果"),
      t("Machine min left", "机器分钟余量"),
      t("Staff min left", "人工分钟余量"),
      t("Pieces short", "缺件"),
    ];
    const rows = [d.total, ...d.rows.slice(0, n)].map((r) => [
      r.id || t("All", "合计"),
      f(r.machine),
      f(r.labor),
      tag[r.status],
      s(r.machineLeft),
      s(r.laborLeft),
      f(r.need),
    ]);
    if (!wide) {
      hd.splice(4, 1);
      for (const a of rows) a.splice(4, 1);
    }
    drawTable(id, hd, rows, t("Shift check", "按班复核"));
  }
  function paper(d) {
    const r = d.total,
      [x, y] = d.goals;
    const subtitle = t("Review only · ", "复核用途 · ") + kind;
    const body = el("div");
    body.id = "shortlist";
    const defn = t(
      `Targets ${f(x)} per machine h and ${f(y)} per staff h. ${f(r.pieces)} pieces · ${f(r.mc)} machine-min · ${f(r.lc)} staff-min.`,
      `目标为每机器小时 ${f(x)} 件，每人工小时 ${f(y)} 件。共 ${f(r.pieces)} 件，机器 ${f(r.mc)} 分钟，人工 ${f(r.lc)} 分钟。`,
    );
    html(
      "paper",
      el("p", "WHICH SHIFT?　/　" + subtitle),
      el("h1", t("Two clocks, one shift sheet", "机速与工效复核单")),
      el("p", defn),
      el("h2", summary(r)),
      el("p", status(d)),
      el("p", margin(r)),
      el(
        "small",
        t("Pooled and first ", "合计与前 ") +
          Math.min(10, d.rows.length) +
          t(
            " rows. Rates shown to at most two decimals. Gates use exact counts.",
            " 行。展示最多两位小数，判定用原数。",
          ),
      ),
      body,
      el(
        "p",
        t(
          "Rate = pieces × 60 / minutes. Labor margin = floor(pieces × 60 / labor goal) − staff minutes. Extra pieces assume fixed times.",
          "小时指标为件数乘 60 再除对应分钟。人工分钟余量为件数乘 60 除以工效目标向下取整，再减去实际人工分钟。缺件按时间固定计算。",
        ),
      ),
      el(
        "p",
        t(
          "Confirm the acceptance unit, counting point, shared staffing, rework, and clock codes. No cash savings or payroll can be inferred.",
          "请复核按班还是合计、计件点、共用人力、返工和工时归属。无法直接推算节薪。",
        ),
      ),
      el("small", "tryu-ai.github.io/which-shift/sites/" + t("", "zh/")),
    );
    columns(d, "shortlist", 10, false);
  }
  function refresh() {
    ++ticket;
    const raw = $("csv").value;
    set("origin", kind);
    if (!raw) {
      fail(t("Paste totals or try the example.", "请先填数字，或载入样例。"));
      return;
    }
    let d;
    try {
      d = A.audit(raw, $("gm").value, $("gl").value);
    } catch (e) {
      fail(problem(e.message));
      return;
    }
    saved = d;
    ["download", "print"].forEach((id) => ($(id).disabled = false));
    html(
      "verified",
      el("strong", summary(d.total)),
      el("p", status(d)),
      el("p", margin(d.total)),
      el(
        "p",
        t("Table shows the first ", "下表最多显示前 ") +
          Math.min(30, d.rows.length) +
          t(" rows and the pool.", " 行和合计。"),
        "hint",
      ),
    );
    columns(d, "breakdown", 30, true);
    paper(d);
  }
  function sample(extra) {
    $("gm").value = "4500";
    $("gl").value = "385";
    $("csv").value = extra ? A.sample.replace("60,620", "60,639") : A.sample;
    kind = extra
      ? t("Illustration + 19", "样例补记 19 分钟")
      : t("Illustration", "虚构样例");
    refresh();
  }
  $("load").onclick = () => sample(false);
  $("add").onclick = () => sample(true);
  $("wipe").onclick = () => {
    $("csv").value = "";
    $("file").value = "";
    kind = "";
    $("gm").value = "4500";
    $("gl").value = "385";
    refresh();
  };
  $("blank").onclick = () => download("two-shifts.csv", A.sample);
  for (const k of ["csv", "gm", "gl"])
    $(k).oninput = () => {
      kind = t("Edited input", "编辑后的输入");
      refresh();
    };
  $("file").onchange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const current = ++ticket;
    $("file").value = "";
    $("csv").value = "";
    set("origin", "");
    fail(t("Reading a local file", "读取本地文件中"));
    try {
      if (file.size > 256000) throw new RangeError("size");
      const raw = new TextDecoder("utf-8", { fatal: true }).decode(
        await file.arrayBuffer(),
      );
      if (current !== ticket) return;
      if (/\r(?!\n)/.test(raw) || raw.charCodeAt(0) === 0xfeff)
        throw new Error();
      $("csv").value = raw;
      kind = t("Local CSV", "本机 CSV");
      refresh();
    } catch (e) {
      if (current === ticket) fail(problem(e.message));
    }
  };
  $("print").onclick = () => {
    if (saved) window.print();
  };
  $("download").onclick = () => {
    if (saved) download("two-rates.csv", A.csv(saved));
  };
  sample(false);
  for (const a of document.links)
    if (
      a.protocol === "https:" &&
      a.href.startsWith("https://www.uspsoig.gov/")
    ) {
      a.rel = "noopener noreferrer";
      a.target = "_blank";
    }
  function route() {
    let hash = location.hash.slice(1);
    const visit = /^visit-([1-9][0-9]?)-(labor|machine)-([01])$/.exec(hash);
    const site = /^site-([01])-([0-9]{1,2})-(95|100|105)-(95|100|105)$/.exec(
      hash,
    );
    if (visit && Number(visit[1]) <= 34 - Number(visit[3])) {
      state.goal = visit[2];
      $("omit").checked = visit[3] === "1";
      $("size").max = String(34 - Number(visit[3]));
      $("size").value = visit[1];
      compare();
      hash = "visit";
    } else if (site && TABLES[Number(site[1])][Number(site[2])]) {
      state.period = Number(site[1]);
      state.site = TABLES[state.period][Number(site[2])].site;
      state.machine = Number(site[3]);
      state.labor = Number(site[4]);
      plot();
      hash = "map";
    }
    if (!["quiz", "map", "visit", "check", "notes"].includes(hash)) return;
    $("lang").setAttribute(
      "href",
      $("lang").getAttribute("href").split("#")[0] + location.hash,
    );
    $(hash).scrollIntoView();
  }
  window.addEventListener("hashchange", route);
  route();
})();
