/* Pure half-hour coverage calculations. No person-level assignments. */
const Shifts = (() => {
  "use strict";
  const zeros = (n) => Array(n).fill(0);
  const sum = (xs) => xs.reduce((a, b) => a + b, 0);
  const HOURS = [4, 6, 8, 10, 12];
  function free(a, L) {
    const n = a.length,
      starts = zeros(n),
      best = zeros(n + 1);
    let active = 0;
    for (let t = 0; t < n; t++) {
      if (t >= L) active -= starts[t - L];
      starts[t] = Math.max(0, a[t] - active);
      active += starts[t];
      best[t + 1] = Math.max(best[t], a[t] + best[Math.max(t + 1 - L, 0)]);
    }
    let i = n,
      points = [];
    while (i > 0) {
      if (best[i] === best[i - 1]) i--;
      else {
        points.push(i - 1);
        i -= L;
      }
    }
    if (sum(starts) !== best[n]) throw Error("bounds");
    return { count: best[n], starts, points: points.reverse() };
  }
  function keep(load, L, posted) {
    const starts = zeros(load.length);
    let active = 0;
    for (let t = 0; t < load.length; t++) {
      if (t >= L) active -= starts[t - L];
      for (let j = t; j > t - L && j >= 0 && active < load[t]; j--) {
        let k = Math.min(posted[j] - starts[j], load[t] - active);
        active += k;
        starts[j] += k;
      }
      if (active < load[t]) return { gap: t, missing: load[t] - active };
    }
    return { count: sum(starts), starts };
  }
  function parse(text) {
    if (new TextEncoder().encode(text).length > 64000) throw Error("size");
    const rows = text
      .replace(/^\uFEFF/, "")
      .replace(/\r\n/g, "\n")
      .replace(/\n$/, "")
      .split("\n");
    if (rows.length < 2 || rows.length > 1489) throw Error("lines");
    if (!["before,after", "before,after,starts"].includes(rows[0]))
      throw Error("header");
    const cols = rows[0].split(",").map(() => []);
    for (let i = 1; i < rows.length; i++) {
      const row = rows[i].split(",");
      if (
        row.length !== cols.length ||
        !row.every((s) => /^(0|[1-9][0-9]{0,3})$/.test(s))
      )
        throw Error("row-" + (i + 1));
      row.forEach((s, k) => cols[k].push(Number(s)));
    }
    return cols;
  }
  function audit(cols, h) {
    const [b, a, p] = cols;
    if (
      !HOURS.includes(h) ||
      cols.length < 2 ||
      cols.length > 3 ||
      !b.length ||
      b.length > 1488 ||
      cols.some(
        (c) =>
          c.length !== b.length ||
          c.some((n) => !Number.isSafeInteger(n) || n < 0 || n > 9999),
      )
    )
      throw Error("counts");
    const L = h * 2,
      before = free(b, L),
      after = free(a, L);
    const offered = p || before.starts;
    const keep_before = keep(b, L, offered),
      keep_after = keep(a, L, offered);
    const fixed_release =
      keep_before.gap != null || keep_after.gap != null
        ? null
        : keep_before.count - keep_after.count;
    return {
      shift_hours: h,
      slot_minutes: 30,
      index_base: 0,
      slots: b.length,
      demand_hours_removed: (sum(b) - sum(a)) / 2,
      before,
      after,
      flexible_release: before.count - after.count,
      start_source: p ? "supplied" : "constructed",
      available: sum(offered),
      keep_before,
      keep_after,
      fixed_release,
    };
  }
  function demo(start) {
    const b = zeros(32).fill(2),
      a = b.map((n, j) => n - Number(j >= start && j < start + 16));
    return [b, a];
  }
  function day(bins, start, k = 6) {
    let left = 8 * k;
    const checks = bins.map((v, i) => {
      let take = i < start || i >= start + 16 ? 0 : Math.min(left, v, k);
      left -= take;
      return take;
    });
    const need = bins.map((v) => Math.ceil(v / k));
    const after = bins.map((v, j) => Math.ceil((v - checks[j]) / k));
    return { need, after, checks, done: sum(checks) };
  }
  function week(series, start) {
    const after = series.map(
      (v, j) => v - Number(j >= start && j < start + 16),
    );
    if (Math.min(...after) < 0) throw Error("empty");
    return [series, after];
  }
  function profile(cols) {
    const header = cols.length === 3 ? "before,after,starts" : "before,after";
    return (
      [
        header,
        ...cols[0].map((_, t) => cols.map((col) => col[t]).join(",")),
      ].join("\n") + "\n"
    );
  }
  function certificate(r, b, a, p) {
    const n = r.slots,
      out = [
        "slot0,before,after,flex_before_starts,flex_after_starts,before_point,after_point,offered_starts,keep_before_starts,keep_after_starts",
      ];
    const bpt = new Set(r.before.points),
      apt = new Set(r.after.points);
    for (let i = 0; i < n; i++)
      out.push(
        [
          i,
          b[i],
          a[i],
          r.before.starts[i],
          r.after.starts[i],
          +bpt.has(i),
          +apt.has(i),
          (p || r.before.starts)[i],
          r.keep_before.starts?.[i] ?? "",
          r.keep_after.starts?.[i] ?? "",
        ].join(","),
      );
    return out.join("\n") + "\n";
  }
  function terms(inputs) {
    // Cost in cents, time in half-hours. Twice a cent remains an integer.
    const {
      days,
      rate,
      wage,
      months,
      minimum,
      units,
      deposit,
      setup,
      extra,
      paid,
    } = inputs;
    let vals = [
      days,
      rate,
      wage,
      months,
      minimum,
      units,
      deposit,
      setup,
      extra,
      paid,
    ];
    if (
      !vals.every(Number.isSafeInteger) ||
      Math.min(...vals) < 0 ||
      Math.max(...vals) > 1e8 ||
      days < 1 ||
      days > 31 ||
      months < 1 ||
      months > 120 ||
      units > 1488 ||
      minimum > 744 ||
      units * days > 1488 ||
      paid > 744 ||
      rate > 1000000 ||
      wage > 1000000 ||
      extra > 100000000
    )
      throw Error("rates");
    const bill = Math.max(minimum * 2, units * days);
    const monthly = bill * rate + 2 * extra,
      value = paid * wage * 2;
    const net = value - monthly,
      project = months * net - 2 * setup;
    return {
      bill,
      monthly,
      value,
      net,
      project,
      reserve: 2 * (setup + deposit),
      beforeReturn: project - 2 * deposit,
      minimumPaid: wage ? Math.ceil(monthly / (2 * wage)) : null,
      recover:
        setup === 0 && net >= 0
          ? 0
          : net > 0
            ? Math.ceil((2 * setup) / net)
            : null,
    };
  }
  return {
    sum,
    free,
    keep,
    parse,
    audit,
    demo,
    day,
    week,
    profile,
    certificate,
    terms,
  };
})();
if (typeof module !== "undefined") module.exports = Shifts;
