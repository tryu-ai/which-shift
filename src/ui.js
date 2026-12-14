/* Only validated numbers and fixed labels enter the charts and output. */
(() => {
  "use strict";
  const $ = (s) => document.getElementById(s),
    all = (s) => Array.from(document.querySelectorAll(s));
  const t = (en, zh) => (Z ? zh : en),
    S = Shifts,
    sum = S.sum;
  const put = (id, text) => {
    $(id).textContent = text;
  };
  const html = (id, s) => {
    $(id).innerHTML = s;
  };
  const mark = (key, value) =>
    all("[data-" + key + "]").forEach((b) =>
      b.setAttribute("aria-pressed", String(Number(b.dataset[key]) === value)),
    );
  const buttons = (key, fn) =>
    all("[data-" + key + "]").forEach(
      (b) => (b.onclick = () => fn(Number(b.dataset[key]))),
    );
  const small = (x) => x.toLocaleString("en-US");
  const stamp = (s) =>
    Math.floor(s / 2)
      .toString()
      .padStart(2, "0") + (s % 2 ? ":30" : ":00");
  const windowText = (s) => stamp(s) + " – " + stamp(s + 16);
  const shiftCount = (n) =>
    Z ? n + " 班" : n + (n === 1 ? " shift" : " shifts");
  const hours = (n) => (Z ? n + " 小时" : n + " h");
  const flex = (r) => r.flexible_release;
  const result = (v) =>
    v > 0
      ? t(shiftCount(v) + " saved", "少排 " + v + " 班")
      : v < 0
        ? t(shiftCount(-v) + " more", "多排 " + -v + " 班")
        : t("No shift saved", "一班也省不下");
  const stat = (label, value) =>
    "<div><span>" + label + "</span><strong>" + value + "</strong></div>";
  const pair = (a, b) => a + " → " + b;
  function file(name, type, text) {
    const a = document.createElement("a"),
      u = URL.createObjectURL(
        new Blob([text], { type: type + ";charset=utf-8" }),
      );
    a.href = u;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(u), 3000);
  }
  const saveJson = (name, data) =>
    file(
      name + ".json",
      "application/json",
      JSON.stringify(data, null, 2) + "\n",
    );
  const pageLink = (hash) => {
    $("lang").href = (Z ? "../index.html" : "zh/index.html") + hash;
  };
  const state = {
    length: 8,
    start: 8,
    cash: 1,
    day: null,
    week: null,
    weekHours: 8,
    audit: null,
    quote: null,
  };
  const axes = (offset, span) =>
    '<div class="axis">' +
    [0, 1, 2, 3, 4]
      .map((j) => "<span>" + stamp(offset + (span * j) / 4) + "</span>")
      .join("") +
    "</div>";
  function piece(start, size, label, css) {
    return (
      '<div class="piece ' +
      css +
      '" style="left:' +
      (100 * start) / 32 +
      "%;width:" +
      (100 * size) / 32 +
      '%">' +
      label +
      "</div>"
    );
  }
  function showSchedule() {
    let [b, a] = S.demo(state.start);
    let r = S.audit([b, a], state.length),
      w = state.length * 2;
    let labels = r.after.points,
      selected = windowText(12 + state.start),
      blocks = [[], []],
      next = [0, 0];
    if (r.fixed_release !== flex(r)) throw Error("demo grid assumption");
    r.keep_after.starts.forEach((n, t0) => {
      for (let j = 0; j < n; j++) {
        let p = next.findIndex((n) => n <= t0);
        if (p < 0) throw Error("demo exceeds two lanes");
        next[p] = t0 + w;
        blocks[p].push(piece(t0, w, t("Paid", "整班"), "cover"));
      }
    });
    put("window", selected);
    $("start").setAttribute("aria-valuetext", selected);
    mark("start", state.start);
    mark("quote", state.start);
    mark("hours", state.length);
    let word = t("Robot", "机器人");
    const points = labels
      .map(
        (i) =>
          '<span class="pin" style="left:' +
          (i / 32) * 100 +
          '%">' +
          a[i] +
          "</span>",
      )
      .join("");
    let chart =
      axes(12, 32) +
      '<div class="track">' +
      piece(state.start, 16, word, "bot") +
      "</div>";
    chart +=
      '<div class="label">' + t("People needed", "同时所需人手") + "</div>";
    chart +=
      '<div class="terrace">' +
      a.map((n) => '<i style="height:' + n * 50 + '%"></i>').join("") +
      points +
      "</div>";
    chart +=
      '<div class="label">' +
      t("Minimum paid shifts", "最少的付费班次") +
      "</div>";
    chart += blocks
      .map((row) => '<div class="track">' + row.join("") + "</div>")
      .join("");
    $("board").setAttribute("aria-hidden", "true");
    html("board", chart);
    const need = labels.map((i) => stamp(12 + i) + " × " + a[i]).join(" + ");
    put(
      "paid",
      t("Paid hours ", "付费工时 ") +
        pair(32, r.after.count * state.length) +
        t("   /   Required 32 → 24", "   /   需求 32 → 24"),
    );
    put("cut", result(flex(r)));
    put(
      "explain",
      t("Check ", "看 ") +
        need +
        t(". At least ", "，至少要 ") +
        shiftCount(r.after.count) +
        t(".", "。"),
    );
    $("perma").href = "#try-" + state.start + "-" + state.length;
    pageLink($("perma").getAttribute("href"));
    state.demo = r;
    price();
    if (state.followDemo) load([b, a], state.length, "demo");
  }
  function move(n, h = state.length) {
    state.start = n;
    state.length = h;
    $("start").value = n;
    showSchedule();
  }
  $("start").oninput = () => move(Number($("start").value));
  buttons("start", (n) => move(n));
  buttons("hours", (n) => move(state.start, n));
  buttons("quote", (n) => move(n));
  $("backStart").onclick = () => {
    location.hash = "#main";
    $("start").focus({ preventScroll: true });
  };
  function cash2(n) {
    const places = n % 2 === 0 ? 0 : 3;
    return (
      (n < 0 ? "−" : "") +
      "$" +
      (Math.abs(n) / 200).toLocaleString("en-US", {
        minimumFractionDigits: places,
        maximumFractionDigits: 3,
      })
    );
  }
  const rateFields = [
    "days",
    "months",
    "rate",
    "wage",
    "extra",
    "minimum",
    "daily",
    "deposit",
    "setup",
    "paidInput",
  ];
  const labels = {
    days: t("Days", "天数"),
    months: t("Months", "月数"),
    rate: t("Robot rate", "机器人时价"),
    wage: t("Avoidable cost", "可少付的时价"),
    extra: t("Other costs", "额外成本"),
    minimum: t("Monthly minimum", "每月保底"),
    daily: t("Hours per day", "日计费小时数"),
    deposit: t("Deposit", "押金"),
    setup: t("Upfront costs", "一次性成本"),
    paidInput: t("Cancellable hours", "可少付工时"),
  };
  function price() {
    if (!state.demo) return;
    const freed = flex(state.demo) * state.length;
    const pick = (id, min, max, scale = 1) => {
      const v = $(id).value;
      let fail = () => {
        throw Error(
          labels[id] +
            t(" must be between ", "应介于 ") +
            min +
            t(" and ", " 至 ") +
            max +
            (scale === 1
              ? t(" (whole numbers).", "，整数。")
              : scale === 2
                ? t(" (half hours).", "，以半小时为单位。")
                : t(" (up to two decimal places).", "，最多两位小数。")),
        );
      };
      if (
        !(
          scale === 1
            ? /^\d+$/
            : scale === 2
              ? /^\d+(\.[05])?$/
              : /^\d+(\.\d{1,2})?$/
        ).test(v)
      )
        fail();
      if (Number(v) < min || Number(v) > max) fail();
      return Math.round(Number(v) * scale);
    };
    $("customCash").hidden = state.cash !== 2;
    mark("cash", state.cash);
    put(
      "when",
      windowText(state.start + 12) +
        " · " +
        hours(state.length) +
        t(" shifts", "班"),
    );
    put(
      "upper",
      t("Potentially cancellable per day ", "一天最多少付 ") + hours(freed),
    );
    $("priceError").hidden = true;
    state.quote = null;
    $("getQuote").disabled = true;
    try {
      const days = pick("days", 1, 31),
        cap = freed * days;
      put(
        "upper",
        t("Up to ", "最多每天 ") +
          hours(freed) +
          t(" per day. Monthly ceiling ", "，每月上限 ") +
          hours(cap) +
          t(
            ". The transfer still takes eight hours.",
            "。机器人的工作时段仍为八小时。",
          ),
      );
      const x = {
        days,
        rate: pick("rate", 0, 10000, 100),
        wage: pick("wage", 0, 10000, 100),
        months: pick("months", 1, 120),
        minimum: pick("minimum", 0, 744),
        units: pick("daily", 0, 24, 2),
        setup: pick("setup", 0, 1e6, 100),
        deposit: pick("deposit", 0, 1e6, 100),
        extra: pick("extra", 0, 1e6, 100),
        paid:
          state.cash === 1
            ? cap
            : state.cash === 0
              ? 0
              : pick("paidInput", 0, cap),
      };
      const r = S.terms(x),
        rec =
          r.recover === null
            ? t("No recovery", "不回收")
            : r.recover === 0
              ? t("No net outlay", "无净投入")
              : t("Month ", "第 ") + r.recover + t("", " 个月");
      let warning =
        x.units !== 16
          ? t(
              "Metered hours override the eight-hour demonstration. Confirm this assumption.",
              "计费小时数覆盖了示例的八小时，请确认实际计量依据。",
            )
          : "";
      if (x.minimum * 2 > x.units * x.days)
        warning += " " + t("Minimum applies.", "触发月保底。");
      const word =
        r.net < 0
          ? t("Monthly shortfall ", "每月多付 ")
          : r.net === 0
            ? t("Monthly break-even ", "当月持平 ")
            : t("Monthly saving ", "每月少付 ");
      put("headlineCost", word + cash2(Math.abs(r.net)));
      put(
        "headlineWhy",
        t("Before setup. Month assumes ", "未扣一次性成本。假设每月能少付 ") +
          hours(x.paid) +
          t(" really come off payroll.", "，按下方参数。"),
      );
      const needed =
        r.minimumPaid == null
          ? r.monthly === 0
            ? "0"
            : t("Unavailable", "无法回收")
          : hours(r.minimumPaid);
      const hurdle =
        (r.minimumPaid == null && r.monthly > 0) || r.minimumPaid > cap;
      html(
        "dollars",
        '<div class="facts">' +
          stat(t("Billable / month", "月计费时数"), hours(r.bill / 2)) +
          stat(
            t("Robot + extras / month", "机器人及额外月费"),
            cash2(r.monthly),
          ) +
          stat(t("Labor avoided / month", "每月人工少付"), cash2(r.value)) +
          stat(t("Monthly net", "每月净差额"), cash2(r.net)) +
          stat(
            t("Initial fees + deposit", "首付费用及押金"),
            cash2(r.reserve),
          ) +
          stat(t("Setup recovered¹", "收回一次性成本¹"), rec) +
          stat(
            t("End · deposit held", "期末 · 押金未退"),
            cash2(r.beforeReturn),
          ) +
          stat(
            t("End · deposit returned", "期末 · 押金全退"),
            cash2(r.project),
          ) +
          "</div>" +
          '<p class="conclusion">' +
          t(
            "Whole hours needed to cover monthly running costs ",
            "当月覆盖经常性支出至少要少付 ",
          ) +
          needed +
          (hurdle
            ? t(". Beyond the schedule ceiling.", "，超过排班上限。")
            : t(".", "。")) +
          "</p>" +
          '<p class="aside">' +
          warning +
          " " +
          t(
            "¹ Before deposit. The recovery month assumes continued use on identical terms. End balances subtract setup. Positive amounts are savings.",
            "¹ 不含押金。回收月份假设条件不变、持续使用。期末金额已扣一次性成本，正数为节省。",
          ) +
          "</p>",
      );
      state.quote = {
        description:
          "Hypothetical robot day, USD. Amounts ending in _x2 are twice cents. No observed costs.",
        robot_start: stamp(12 + state.start),
        shift_hours: state.length,
        flexible_shifts_removed_per_day: flex(state.demo),
        days,
        months: x.months,
        cancellable_hours: x.paid,
        robot_hours_per_day: x.units / 2,
        monthly_minimum_hours: x.minimum,
        robot_rate_cents: x.rate,
        labor_rate_cents: x.wage,
        other_monthly_cents: x.extra,
        deposit_cents: x.deposit,
        setup_cents: x.setup,
        billed_hours: r.bill / 2,
        monthly_cost_x2: r.monthly,
        monthly_net_x2: r.net,
        term_net_after_refund_x2: r.project,
        term_net_deposit_held_x2: r.beforeReturn,
        setup_recovered_month: r.recover,
      };
      $("getQuote").disabled = false;
    } catch (e) {
      $("priceError").hidden = false;
      put("priceError", e.message);
      put("dollars", "");
      put("headlineCost", t("Check the assumptions", "请检查计价参数"));
      put(
        "headlineWhy",
        t("The quote has an invalid field.", "有一项输入无法参与计算。"),
      );
    }
  }
  buttons("cash", (v) => {
    state.cash = v;
    price();
  });
  rateFields.forEach((k) => ($(k).oninput = price));
  $("ratesReset").onclick = () => {
    rateFields.forEach((k) => ($(k).value = $(k).defaultValue));
    state.cash = 1;
    price();
  };
  $("getQuote").onclick = () => {
    if (state.quote) saveJson("which-shift-scenario", state.quote);
  };

  function figure(b, a, points) {
    const scale = Math.max(...b, ...a, 1),
      marks = new Set(points);
    const blocks = b
      .map(
        (v, i) =>
          '<i style="--h:' +
          (v / scale) * 100 +
          "%;--a:" +
          (v ? (a[i] / v) * 100 : 0) +
          '%" class="' +
          (marks.has(i) ? "is-point" : "") +
          '"></i>',
      )
      .join("");
    return (
      '<div class="legend"><span>' +
      t("Before", "改动前") +
      "</span><span>" +
      t("After", "改动后") +
      "</span><span>" +
      t("Marked", "标记时刻") +
      '</span></div><div class="bins" aria-hidden="true">' +
      blocks +
      "</div>" +
      axes(0, 48)
    );
  }
  const dates = Object.keys(STUDY.bins).sort();
  dates.forEach((s) => $("date").add(new Option(s, s)));
  const ready = () =>
    STUDY.daily[$("date").value]?.[1] ||
    Array.from({ length: 33 }, () => [0, 0]);
  function choose(best = true) {
    const options = ready(),
      good = options.filter(([n]) => n === 48).map((x) => x[1]);
    if (good.length) {
      const goal = (best ? Math.max : Math.min)(...good);
      $("slot").value = options.findIndex(([n, r]) => n === 48 && r === goal);
    } else $("slot").value = 12;
    replay();
  }
  function replay() {
    const s = Number($("slot").value),
      d = $("date").value,
      bins = STUDY.bins[d],
      a = S.day(bins, s);
    const valid = ready().filter((r) => r[0] === 48).length;
    $("low").disabled = $("high").disabled = valid === 0;
    const cols = [a.need, a.after],
      r = S.audit(cols, 8);
    if (a.done !== ready()[s][0] || flex(r) !== ready()[s][1])
      throw Error("replay mismatch");
    state.day = cols;
    mark("adjacent", d === "2017-02-01" ? s : -1);
    put("assist", windowText(s));
    $("slot").setAttribute("aria-valuetext", windowText(s));
    put(
      "batch",
      small(sum(bins)) +
        t(" items · ", " 件，") +
        valid +
        t(" full windows", " 个满额时段"),
    );
    html("bars", figure(a.need, a.after, r.after.points));
    put(
      "dayStatus",
      t("Transferred ", "接手 ") +
        a.done +
        " / 48" +
        t(" checks. Shifts ", " 项。整班 ") +
        pair(r.before.count, r.after.count) +
        " · " +
        result(flex(r)),
    );
    const witness = r.after.points
      .map((i) => stamp(i) + " × " + a.after[i])
      .join(" + ");
    put(
      "dayProof",
      witness
        ? t("After, the marked slots require ", "改动后，标记处需求 ") +
            witness +
            " = " +
            shiftCount(r.after.count)
        : t("No modeled need remains.", "剩余需求为零。"),
    );
    $("dayLink").href = "#day-" + d + "-" + s;
  }
  buttons("adjacent", (v) => {
    $("date").value = "2017-02-01";
    $("slot").value = v;
    replay();
  });
  $("low").onclick = () => choose();
  $("high").onclick = () => choose(false);
  $("first").onclick = () => {
    $("date").value = STUDY.summary.main.first;
    choose();
  };
  $("date").onchange = () => choose();
  $("slot").oninput = replay;

  function period(i) {
    mark("period", i);
    const d = STUDY.split[i],
      seed = STUDY.split[0],
      s = d.by_start;
    const rows = [
      [t("Fewest shifts in training", "训练期整班最少"), s[seed.best_fixed]],
      [t("Most checks in training", "训练期接手最多"), s[seed.highest_volume]],
      [t("Best fixed in hindsight", "事后固定最佳"), s[d.best_fixed]],
      [t("Choose daily in hindsight", "事后逐日选时"), d.daily_hindsight],
    ];
    html(
      "mayBody",
      "<p>" +
        d.days +
        t(" days, ", " 天，") +
        d.active +
        t(" active. ", " 天有到件。") +
        small(d.items) +
        t(" arrivals. Baseline ", " 件，原需 ") +
        shiftCount(d.before) +
        t(".", "。") +
        "</p>" +
        "<table><caption>" +
        [
          t("Training · Feb to Apr", "训练期 · 二至四月"),
          t("Held out · May", "保留检验 · 五月"),
        ][i] +
        "</caption><thead><tr><th>" +
        t("Selection", "选择") +
        "</th><th>" +
        t("Start", "开工") +
        "</th><th>" +
        t("Checks", "接手") +
        "</th><th>" +
        t("Saved", "少排") +
        "</th></tr></thead><tbody>" +
        rows
          .map(
            ([label, row]) =>
              "<tr><td>" +
              label +
              "</td><td>" +
              (row.start != null ? stamp(row.start) : t("varies", "变动")) +
              "</td><td>" +
              small(row.checks) +
              "</td><td>" +
              row.releases +
              "</td></tr>",
          )
          .join("") +
        "</tbody></table>" +
        '<p class="conclusion">' +
        (i
          ? t(
              "Both advance choices save 11 shifts. Picking the best time on each day needs information from the future.",
              "两个预先选定的时刻都少排 11 班。逐日挑最优要预知未来。",
            )
          : t(
              "05:30 won on shifts. 06:00 handled two more items.",
              "05:30 少排的整班更多。06:00 则多接手两件。",
            )) +
        "</p>",
    );
  }
  buttons("period", period);
  function series() {
    const j = Number($("week").value),
      w = STUDY.weeks[j],
      L = state.weekHours;
    mark("weekly", L);
    const target = STUDY.weekly[L][j],
      placements = [];
    for (let i = 0; i <= w.length - 16; i++)
      if (Math.min(...w.slice(i, i + 16)) > 0) {
        let r = S.audit(S.week(w, i), L);
        placements.push([i, flex(r)]);
      }
    const n = placements.length;
    if (n !== target.eligible) throw Error("weekly count");
    state.placements = placements;
    put(
      "weekResult",
      n +
        t(" eligible starts. ", " 个可选起点。") +
        Object.entries(target.counts)
          .map(([v, k]) =>
            t(k + " save " + shiftCount(+v), k + " 个少排 " + v + " 班"),
          )
          .join(t(", ", "，")) +
        t(".", "。"),
    );
    $("weekPick").max = n - 1;
    $("weekPick").value = placements.findIndex((p) => p[1] === target.min);
    showWeek();
  }
  function showWeek() {
    const j = Number($("week").value),
      begin = Number($("weekPick").value),
      w = STUDY.weeks[j];
    const [s, n] = state.placements[begin];
    state.week = S.week(w, s);
    const r = S.audit(state.week, state.weekHours);
    const scale = Math.max(...w);
    html(
      "matrix",
      '<div class="weekline" aria-hidden="true">' +
        w
          .map(
            (q, i) =>
              '<i class="' +
              (i >= s && i < s + 16 ? "lit" : "") +
              '" style="height:' +
              Math.max(0, (q / scale) * 100) +
              '%"></i>',
          )
          .join("") +
        "</div>",
    );
    const label = t("Relief slots ", "接手区间编号 ") + s + "–" + (s + 15);
    put("weekSlot", label);
    $("weekPick").setAttribute("aria-valuetext", label);
    put("weekOut", pair(r.before.count, r.after.count) + " · " + result(n));
  }
  $("weekPick").oninput = showWeek;
  $("week").onchange = series;
  buttons("weekly", (v) => {
    state.weekHours = v;
    series();
  });

  const shortError = (e) => {
    const map = {
      size: t("Use at most 64,000 bytes.", "最多 64,000 字节。"),
      lines: t("Supply 1 to 1,488 data rows.", "填写 1 至 1,488 行数据。"),
      header: t(
        "First line must be before,after or before,after,starts.",
        "表头须为 before,after 或 before,after,starts。",
      ),
      decode: t(
        "Could not read this file as UTF-8.",
        "无法按 UTF-8 读取文件。",
      ),
    };
    return (
      map[e.message] ||
      (/^row-\d+$/.test(e.message)
        ? t("Check line ", "请检查第 ") +
          e.message.slice(4) +
          t(
            ". Match the header and enter whole numbers from 0 to 9999.",
            " 行。列数对应表头，用 0 到 9999 的整数。",
          )
        : t("Review the input columns.", "请检查输入列。"))
    );
  };
  function invalidate() {
    state.audit = null;
    for (const i of ["sample", "print", "csv", "json"]) $(i).disabled = true;
    $("bad").hidden = true;
    ["bad", "result", "paper"].forEach((k) => put(k, ""));
  }
  function problem(e) {
    invalidate();
    $("bad").hidden = false;
    put("bad", shortError(e));
  }
  function witness(label, load, x) {
    const count = x.points.length;
    const pars = x.points
      .slice(0, 6)
      .map((i) => "#" + i + " × " + load[i])
      .join(" + ");
    return (
      label +
      " " +
      (pars || "0") +
      (count > 6
        ? t(" … (" + count + " points)", " …（共 " + count + " 处）")
        : "") +
      " → " +
      shiftCount(x.count)
    );
  }
  function gap(label, row) {
    return (
      label +
      t(" at slot ", "在编号 ") +
      row.gap +
      t(" lacks ", " 处缺 ") +
      row.missing +
      t(" positions.", " 个岗位。")
    );
  }
  function present(cols, r) {
    let [b, a] = cols,
      n = r.flexible_release,
      m = r.fixed_release;
    let details = "",
      msg = "",
      alert = "",
      given = r.start_source === "supplied";
    const scheduled = given
      ? t("Using your starts", "使用输入的开工数")
      : t(
          "Starts constructed from one minimum before the change",
          "开工来自改动前的一种最少排法",
        );
    const freePairs = pair(r.before.count, r.after.count);
    let fixedPairs = "—";
    if (m !== null) {
      const spare = r.available - r.keep_before.count;
      fixedPairs = pair(r.keep_before.count, r.keep_after.count);
      details =
        scheduled +
        t(". Existing spare shifts: ", "。原有多排 ") +
        spare +
        t(". Excluded from savings.", " 班，已扣除。");
      if (m !== n)
        alert = t(
          "Retiming changes the answer. Use the column that matches your actual constraints.",
          "能否挪动开工时刻会改变结论。按真实限制选一列。",
        );
      msg = result(m);
    } else {
      if (r.keep_before.gap != null)
        details += gap(t("Before", "改动前"), r.keep_before) + " ";
      if (r.keep_after.gap != null)
        details += gap(t("After", "改动后"), r.keep_after);
      msg = t("Cannot cover", "覆盖不足");
      alert =
        scheduled +
        t(". Locked comparison unavailable.", "。固定开工无法比较。");
    }
    const lines = [
      witness(t("Before", "改动前"), b, r.before),
      witness(t("After", "改动后"), a, r.after),
    ];
    const need = pair(small(sum(b) / 2), small(sum(a) / 2)) + " h";
    const k = t(
      "Evidence. Slot indices start at 0.",
      "覆盖证据，时段从 0 开始编号。",
    );
    const summary =
      "<p>" +
      r.slots +
      t(" half hours · ", " 个半小时 · ") +
      hours(r.shift_hours) +
      t(" shifts · ", "班 · ") +
      t("Required ", "需求 ") +
      need +
      "</p>";
    const panels =
      '<div class="facts">' +
      stat(t("Flexible starts", "允许重排") + " · " + freePairs, result(n)) +
      stat(t("Locked starts", "固定开工") + " · " + fixedPairs, msg) +
      "</div>";
    const extra =
      "<p>" +
      details +
      "</p>" +
      (alert ? '<p class="conclusion">' + alert + "</p>" : "");
    html(
      "result",
      summary +
        panels +
        extra +
        "<details><summary>" +
        k +
        "</summary><p>" +
        lines.join("<br>") +
        "</p></details>",
    );
    const note = t(
      "Both columns independently remove existing surplus before comparing the two scenarios. One common skill pool, continuous shifts, full payment at the end. No contract, break, staffing or payroll rules. Verify service quality and any cash change separately.",
      "两列各自先去掉多余整班，再比较改动前后。岗位可相互顶替，班内连续覆盖，尾班付全款。未处理合同、休息、人员和工资规则。请另核服务质量和实际能少付的现金。",
    );
    const pin = t("Confirm against actual terms", "按原始约定核对");
    const prompts = [
      t(
        "Which paid blocks can actually be declined?",
        "哪些整班可以实际少买？",
      ),
      t(
        "Who covers exceptions, breaks and handoffs?",
        "异常、休息和交接时谁来补位？",
      ),
      t(
        "Which service and quality measures are unchanged?",
        "哪些时限和质量标准仍需保持？",
      ),
    ];
    html(
      "paper",
      "<p>WHICH SHIFT?   /   tryu-ai.github.io/which-shift/</p><h1>" +
        t("Coverage review", "整班复核单") +
        "</h1>" +
        summary +
        panels +
        extra +
        "<h2>" +
        k +
        "</h2><p>" +
        lines.join("<br>") +
        "</p><p>" +
        t(
          "The CSV includes every start and marked point. No shift can cover two marks.",
          "逐段 CSV 可查所有开工和标记点。一个整班无法覆盖两个标记点。",
        ) +
        "</p><h2>" +
        pin +
        "</h2>" +
        prompts.map((v) => '<p class="ruled">' + v + "</p>").join("") +
        "<p>" +
        note +
        "</p>",
    );
  }
  let revision = 0;
  function calculate() {
    revision++;
    invalidate();
    const s = $("raw").value;
    if (!s) return;
    try {
      const cols = S.parse(s),
        r = S.audit(cols, Number($("length").value));
      state.audit = { r, cols };
      present(cols, r);
      for (const id of ["sample", "print", "csv", "json"])
        $(id).disabled = false;
    } catch (e) {
      problem(e);
    }
  }
  function load(cols, h, origin = "demo") {
    state.followDemo = origin === "demo";
    put(
      "dataSource",
      {
        demo: t("Linked to the opening example.", "已联动开头场景。"),
        day: t(
          "Snapshot of the selected production day.",
          "已载入所选生产日的快照。",
        ),
        week: t(
          "Snapshot of the chosen weekly relief.",
          "已载入所选周时段的快照。",
        ),
        fixed: t(
          "One position for 16 h. Only the middle 8 h remain.",
          "原需一人连续在岗 16 小时。改动后只需中间 8 小时。",
        ),
      }[origin],
    );
    $("length").value = h;
    $("raw").value = S.profile(cols);
    $("file").value = "";
    calculate();
  }
  function detach() {
    state.followDemo = false;
    put(
      "dataSource",
      t(
        "Local entries. Independent of the examples.",
        "本机输入，与示例分开。",
      ),
    );
  }
  $("raw").oninput = () => {
    detach();
    $("file").value = "";
    calculate();
  };
  $("length").onchange = () => {
    detach();
    calculate();
  };
  $("file").onchange = async () => {
    const f = $("file").files[0];
    if (!f) return;
    detach();
    $("raw").value = "";
    invalidate();
    const now = ++revision;
    try {
      if (f.size > 64000) throw Error("size");
      const raw = await f.arrayBuffer();
      if (now !== revision) return;
      const text = new TextDecoder("utf-8", {
        fatal: true,
        ignoreBOM: true,
      }).decode(raw);
      S.parse(text);
      $("raw").value = text;
      calculate();
    } catch (e) {
      if (now === revision)
        problem(e instanceof TypeError ? Error("decode") : e);
    }
  };
  $("clear").onclick = () => {
    state.followDemo = false;
    put("dataSource", "");
    $("file").value = "";
    $("raw").value = "";
    calculate();
    $("raw").focus();
  };
  $("useDay").onclick = () => load(state.day, 8, "day");
  $("useWeek").onclick = () => load(state.week, state.weekHours, "week");
  $("useDemo").onclick = () => load(S.demo(state.start), state.length);
  $("useFixed").onclick = () =>
    load(
      [
        Array(32).fill(1),
        Array.from({ length: 32 }, (_, t) => +(t >= 8 && t < 24)),
        Array.from({ length: 32 }, (_, t) => +(t === 0 || t === 16)),
      ],
      8,
      "fixed",
    );
  $("print").onclick = () => {
    if (state.audit) window.print();
  };
  $("sample").onclick = () => {
    if (state.audit)
      file("requirements.csv", "text/csv", S.profile(state.audit.cols));
  };
  $("csv").onclick = () => {
    if (state.audit)
      file(
        "coverage-" + state.audit.r.shift_hours + "h.csv",
        "text/csv",
        S.certificate(state.audit.r, ...state.audit.cols),
      );
  };
  $("json").onclick = () => {
    if (state.audit) saveJson("coverage", state.audit.r);
  };
  function route() {
    const hash = location.hash;
    const dm = /^#try-(\d{1,2})-(4|8)$/.exec(hash);
    const dd = /^#day-(2017-\d\d-\d\d)-(\d{1,2})$/.exec(hash);
    if (dm && +dm[1] <= 16) {
      move(+dm[1], +dm[2]);
      $("main").scrollIntoView();
    } else if (dd && dates.includes(dd[1]) && +dd[2] <= 32) {
      $("date").value = dd[1];
      $("slot").value = dd[2];
      replay();
      $("half").scrollIntoView();
      pageLink(hash);
    } else if (
      ["#study", "#may", "#quote", "#weeks", "#check", "#main"].includes(hash)
    )
      pageLink(hash);
  }
  move(8);
  $("slot").value = "16";
  replay();
  period(1);
  series();
  route();
  if (!$("raw").value) load(S.demo(state.start), state.length);
  else {
    detach();
    calculate();
  }
  window.addEventListener("hashchange", route);
})();
