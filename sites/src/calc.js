// Exact gate tests. The ratio is formatted after comparison.
const FACILITIES = (() => {
  const columns = ["machine", "labor"];
  const cut = [4500, 385];
  function score(rows, goals = cut) {
    const counts = [0, 0, 0, 0];
    const labeled = rows.map((r) => {
      const status =
        (r.machine >= goals[0] ? 1 : 0) + (r.labor >= goals[1] ? 2 : 0);
      counts[status]++;
      return { ...r, status };
    });
    return { labeled, counts };
  }
  function choose(n, k) {
    if (k > n) return 0;
    let f = 1;
    for (let i = 1; i <= Math.min(k, n - k); i++) f = (f * (n - i + 1)) / i;
    return f;
  }
  function zeroChance(n, m, l) {
    return choose(n - m, l) / choose(n, l);
  }
  function rank(rows, key) {
    // Ties are alphabetical by the harmonized site key.
    return [...rows].sort(
      (a, b) =>
        b[key] - a[key] || (a.site < b.site ? -1 : a.site > b.site ? 1 : 0),
    );
  }
  function group(rows, key) {
    const ordered = rank(rows, key),
      n = rows.length;
    const j = Math.floor(n / 2);
    return {
      mean: rows.reduce((sum, r) => sum + r[key], 0) / n,
      pass: rows.filter((r) => r[key] >= cut[columns.indexOf(key)]).length,
      median: (ordered[j][key] + ordered[Math.floor((n - 1) / 2)][key]) / 2,
    };
  }
  function visit(first, later, k, skip = "") {
    const common = first.filter((r) => r.site !== skip);
    const next = new Map(later.map((r) => [r.site, r]));
    if (!Number.isInteger(k) || k < 1 || k > common.length)
      throw new Error("k");
    function plan(field) {
      const initial = rank(common, field).slice(0, k);
      const rows = initial.map((r) => next.get(r.site));
      return {
        initial,
        rows,
        machine: group(rows, "machine"),
        labor: group(rows, "labor"),
      };
    }
    const m = plan("machine"),
      l = plan("labor");
    return {
      machine: m,
      labor: l,
      overlap: m.rows.filter((r) => l.rows.includes(r)).length,
      base: common.map((r) => next.get(r.site)),
    };
  }
  const header = "pieces,machine_min,labor_min";
  const sample = header + "\n4800,60,780\n4300,60,620\n";
  const trimBom = (s) => s.replace(/^\ufeff/, "");
  function read(s) {
    if (s.length > 256000 || new TextEncoder().encode(s).length > 256000)
      throw new RangeError("size");
    const lines = trimBom(s)
      .replace(/\r\n/g, "\n")
      .replace(/\n$/, "")
      .split("\n");
    if (lines.shift() !== header) throw new RangeError("header");
    if (lines.length < 1 || lines.length > 5000) throw new RangeError("length");
    return lines.map((line, i) => {
      const cells = line.split(",");
      if (
        cells.length !== 3 ||
        !cells.every((s) => /^(?:0|[1-9]\d{0,6})$/.test(s)) ||
        cells[1] === "0" ||
        cells[2] === "0"
      )
        throw new RangeError(String(i + 2));
      return cells.map(Number);
    });
  }
  function audit(s, gm, gl) {
    if (![gm, gl].every((x) => /^[1-9]\d{0,4}$/.test(x)))
      throw new RangeError("targets");
    const goals = [Number(gm), Number(gl)];
    // 5,000 x 9,999,999 x 99,999 is below 2**53.
    // Compare integer products, never the rounded display. For the boundary,
    // compute exact integer floor using BigInt division.
    function detail([pieces, mc, lc], id) {
      const numerator = 60 * pieces;
      const status =
        Number(numerator >= goals[0] * mc) +
        2 * Number(numerator >= goals[1] * lc);
      const room = (g) => Number(BigInt(numerator) / BigInt(g));
      const need = Math.max(goals[0] * mc, goals[1] * lc);
      return {
        id,
        pieces,
        mc,
        lc,
        machine: numerator / mc,
        labor: numerator / lc,
        machineLeft: room(goals[0]) - mc,
        laborLeft: room(goals[1]) - lc,
        need: Math.max(0, Math.ceil(need / 60) - pieces),
        status,
      };
    }
    const raw = read(s);
    const rows = raw.map((pair, i) => detail(pair, i + 1)),
      counts = [0, 0, 0, 0];
    rows.forEach((r) => counts[r.status]++);
    const sums = raw.reduce((a, r) => a.map((v, i) => v + r[i]), [0, 0, 0]);
    const total = detail(sums, 0);
    return { rows, total, counts, goals };
  }
  function csv(a) {
    const value = (r) =>
      [
        r.id,
        r.pieces,
        r.mc,
        r.lc,
        ...a.goals,
        r.machineLeft,
        r.laborLeft,
        r.need,
        r.status % 2,
        +Boolean(r.status & 2),
        +Boolean(r.status === 3),
      ].join(",");
    return (
      "row_0_is_pool,pieces,machine_min,labor_min,machine_target,labor_target,machine_whole_min_margin,labor_whole_min_margin,extra_pieces_for_both,pass_machine,pass_labor,pass_both\n" +
      [a.total, ...a.rows].map(value).join("\n") +
      "\n"
    );
  }
  return {
    score,
    cut,
    zeroChance,
    visit,
    group,
    rank,
    header,
    sample,
    audit,
    csv,
  };
})();
if (typeof module !== "undefined" && module.exports)
  module.exports = FACILITIES;
