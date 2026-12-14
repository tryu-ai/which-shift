// Node 20+. Independent parity checks using the CSV, Python output and exact arithmetic.
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const A = require("./src/calc.js");
const read = (n) => fs.readFileSync(path.join(__dirname, "data", n), "utf8");
const P = JSON.parse(read("results.json"));
const [early, late] = ["FY19", "FY20-H1"].map((period) =>
  read("facilities.csv")
    .trim()
    .split("\n")
    .slice(1)
    .map((l) => {
      const cells = l.split(","),
        page = +cells.pop(),
        labor = +cells.pop(),
        machine = +cells.pop(),
        t = cells.shift();
      const site = cells.join(",").replace(/^"|"$/g, "");
      return { site, period: t, machine, labor, page };
    })
    .filter((r) => r.period === period),
);
assert.equal(early.length, 34);
assert.equal(late.length, 36);
for (const a of [early, late]) {
  const ref = P.tables[a[0].period];
  for (const x of [95, 100, 105])
    for (const y of [95, 100, 105]) {
      const q = A.score(a, [45 * x, (385 * y) / 100]),
        u = ref.sensitivity[x + "_" + y];
      assert.deepEqual(q.counts, [
        u.neither,
        u.only_machine,
        u.only_labor,
        u.both,
      ]);
      const [z, m, l, d] = q.counts;
      assert(
        Math.abs(
          A.zeroChance(z + m + l + d, m + d, l + d) - u.zero_overlap_reference,
        ) < 6e-9,
      );
    }
}
for (let k = 1; k <= 34; k++) {
  const v = A.visit(early, late, k),
    c = P.curve[k - 1];
  assert.equal(v.overlap, c.intersection);
  for (const i of ["machine", "labor"])
    for (const j of ["machine", "labor"]) {
      const r = v[i][j],
        p = c.by[i][j];
      assert.ok(Math.abs(p.mean - r.mean) < 6e-6);
      assert.equal(r.median, p.median);
      assert.equal(r.pass, p.pass_count);
    }
}
for (const site of early.map((r) => r.site)) {
  const q = A.visit(early, late, 5, site);
  assert.ok(
    Math.abs(
      q.labor.labor.mean -
        q.machine.labor.mean -
        P.first_five.labor_mean_gap_after_leaving_out_each_facility[site],
    ) < 1e-8,
  );
}
const cases = [
  A.sample,
  "\ufeff" + A.sample,
  A.sample.replaceAll("\n", "\r\n"),
  A.sample.trim(),
];
for (const s of cases) {
  const a = A.audit(s, "4500", "385");
  assert.deepEqual(a.counts, [0, 1, 1, 0]);
  assert.equal(a.total.status, 3);
  assert.equal(a.total.laborLeft, 18);
  assert.equal(a.total.need, 0);
  assert.equal(
    A.csv(a).split("\n")[1],
    "0,9100,120,1400,4500,385,1,18,0,1,1,1",
  );
}
const add = A.audit(A.sample.replace("620", "639"), "4500", "385");
assert.equal(add.total.status, 1);
assert.equal(add.total.need, 6);
const head = A.header + "\n";
for (const s of [
  "",
  A.header,
  head,
  head + "0,0,1",
  head + "2,1,0",
  head + "01,3,4",
  head + "1,2",
  head + "1,2,3,4",
  head + "1,-2,3",
  head + "1,1,=3",
  head + "1e1,5,2",
  head + "1.5,2,3",
  head + "<img>,2,1",
  A.sample + "\n",
  head + "10000000,1,1",
  head + "1,1,1\n".repeat(5001),
  "h".repeat(256001),
]) {
  assert.throws(() => A.audit(s, "4500", "385"));
}
for (const s of [
  "-1",
  "0",
  "00",
  "2.3",
  "100000",
  "NaN",
  " ",
  "",
  "1e3",
  "1.0",
]) {
  assert.throws(() => A.audit(A.sample, s, "385"));
  assert.throws(() => A.audit(A.sample, "4500", s));
}
const max = A.audit(
  head + "9999999,9999999,9999999\n".repeat(5000),
  99999,
  99999,
);
assert.equal(max.total.pieces, 49999995000);
assert.equal(
  max.total.need,
  Math.ceil((49999995000 * 99999) / 60) - 49999995000,
);
const knife = A.audit(head + "8999999,120000,9999999", 4500, 385);
assert.equal(knife.total.machine.toFixed(2), "4500.00");
assert.equal(knife.total.status & 1, 0);
let seed = 175681;
function rnd(n) {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
  return seed % n;
}
function verify(r, p, m, l, a, b) {
  const qty = p * 60n;
  assert.equal(r.status, Number(qty >= m * a) + 2 * Number(qty >= l * b));
  assert.equal(BigInt(r.machineLeft), qty / a - m);
  assert.equal(BigInt(r.laborLeft), qty / b - l);
  const required = ((m * a > l * b ? m * a : l * b) + 59n) / 60n;
  assert.equal(BigInt(r.need), required > p ? required - p : 0n);
}
let count = 0;
for (let i = 0; i < 2000; i++) {
  const a = BigInt(1 + rnd(99999)),
    b = BigInt(1 + rnd(99999));
  const table = Array.from({ length: 1 + rnd(12) }, () =>
    [rnd(10000000), 1 + rnd(1e4), 1 + rnd(1e4)].map(BigInt),
  );
  const d = A.audit(
    head + table.map((r) => r.join(",")).join("\n"),
    String(a),
    String(b),
  );
  let p = 0n,
    m = 0n,
    l = 0n;
  table.forEach((r, k) => {
    p += r[0];
    m += r[1];
    l += r[2];
    verify(d.rows[k], ...r, a, b);
    count++;
  });
  verify(d.total, p, m, l, a, b);
}
console.log(
  "70 facility-periods · all 18 gates · 34 shortlists · 34 omissions ·",
  count,
  "rows + 2000 pools · limits and invalid inputs passed",
);
