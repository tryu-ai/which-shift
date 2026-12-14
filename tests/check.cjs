const assert = require("node:assert/strict"),
  S = require("../src/model.js"),
  fs = require("node:fs");
const study = JSON.parse(
  fs.readFileSync(__dirname + "/../study/results.json", "utf8"),
);
for (const size of [4, 8])
  for (let i = 0; i <= 16; i++) {
    let r = S.audit(S.demo(i), size);
    assert.equal(r.fixed_release, r.flexible_release);
    assert.equal(
      r.flexible_release,
      Math.floor(i / (size * 2)) + Math.floor((16 - i) / (size * 2)),
    );
    assert.equal(r.demand_hours_removed, 8);
  }
const sample = {
  days: 22,
  rate: 1600,
  wage: 3000,
  months: 12,
  minimum: 80,
  units: 16,
  deposit: 800000,
  setup: 1105000,
  extra: 0,
  paid: 176,
};
let positive = S.terms(sample);
assert.equal(positive.net / 200, 2464);
assert.equal(positive.project / 200, 18518);
assert.equal(positive.beforeReturn / 200, 10518);
assert.equal(positive.reserve / 200, 19050);
assert.equal(positive.recover, 5);
assert.equal(positive.minimumPaid, 94);
let negative = S.terms({ ...sample, paid: 0 });
assert.equal(negative.net / 200, -2816);
assert.equal(negative.project / 200, -44842);
assert.equal(negative.recover, null);
assert.equal(S.terms({ ...sample, days: 7, paid: 56 }).net / 200, 400);
assert.equal(
  S.terms({ ...sample, days: 1, minimum: 0, rate: 1, units: 1, paid: 0 })
    .monthly,
  1,
);
assert.equal(S.terms({ ...sample, setup: 0, paid: 0, wage: 0 }).recover, null);
assert.throws(() => S.terms({ ...sample, paid: -1 }));
for (const s of [
  "a,b\n1,2",
  "before,after\n1,1,1",
  "before,after\n01,2",
  "before,after\n2,\r",
  "before,after\n+1,0",
  "before,after\n\uFEFF2,1",
  "before,after\n1,2\n\n",
  "before,after\n=1,2",
  "before,after\n0,0\n".repeat(3000),
  "before,after\n" + "0,0\n".repeat(1489),
  "before,after\n\ufeff",
])
  assert.throws(() => S.parse(s));
assert.deepEqual(S.parse("\ufeffbefore,after\r\n0,1\r\n"), [[0], [1]]);
let max = S.parse("before,after,starts\n" + "9999,9999,9999\n".repeat(1488));
let h = S.audit(max, 4);
assert.equal(h.before.count, 9999 * 186);
assert.equal(S.certificate(h, ...max).split("\n").length, 1490);
let count = 0;
for (const [date, hist] of Object.entries(study.bins)) {
  for (let start = 0; start <= 32; start++) {
    const d = S.day(hist, start),
      r = S.audit([d.need, d.after], 8),
      snapshot = study.daily[date];
    assert.deepEqual(
      [d.done, r.flexible_release],
      snapshot ? snapshot[1][start] : [0, 0],
    );
    count++;
  }
}
assert.equal(count, 3960);
let eligible = 0;
for (const h of [4, 8])
  study.weeks.forEach((series, j) => {
    let seen = {};
    for (let start = 0; start <= 320; start++) {
      if (series.slice(start, start + 16).includes(0)) continue;
      const n = S.audit(S.week(series, start), h).flexible_release;
      seen[n] = (seen[n] || 0) + 1;
      eligible++;
    }
    assert.deepEqual(seen, study.weekly[h][j].counts);
  });
assert.equal(eligible, 3038);
console.log(
  "34 demo states, quotes, edges, " +
    count +
    " date/start pairs and " +
    eligible +
    " weekly placements OK.",
);
