"""Small complete searches and paired JS/Python checks. Python 3.11+, Node 18+."""

import itertools as it
import json
import random
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cover import free, keep, audit  # noqa: E402


def coverage(starts, L):
    return tuple(sum(starts[max(0, i - L + 1) : i + 1]) for i in range(len(starts)))


def supports(g, d):
    return all(x >= y for x, y in zip(g, d))


def check_independent(test, req, L, res):
    test.assertEqual(res["count"], sum(res["starts"]))
    test.assertTrue(supports(coverage(res["starts"], L), req))
    if "points" in res:
        marks = res["points"]
        test.assertTrue(all(j - i >= L for i, j in zip(marks, marks[1:])))
        test.assertEqual(sum(req[i] for i in marks), res["count"])


class Check(unittest.TestCase):
    def test_exhaust(self):
        # All length-five demands with entries 0, 1, 2. All possible start caps at that scale.
        options = list(it.product(range(3), repeat=5))
        count = 0
        for L in (1, 2, 3, 4, 5, 6):
            coverage_by = {v: coverage(v, L) for v in options}
            choices = {
                v: sorted(it.product(*(range(a + 1) for a in v)), key=sum)
                for v in options
            }
            for q in options:
                x = free(q, L)
                check_independent(self, q, L, x)
                for posted in options:
                    ans = keep(q, L, posted)
                    count += 1
                    if not supports(coverage_by[posted], q):
                        g = ans["gap"]
                        self.assertEqual(q[g] - coverage_by[posted][g], ans["missing"])
                        self.assertTrue(supports(coverage_by[posted][:g], q[:g]))
                        continue
                    target = next(
                        r for r in choices[posted] if supports(coverage_by[r], q)
                    )
                    self.assertEqual(sum(target), ans["count"])
                    self.assertTrue(supports(posted, ans["starts"]))
                    check_independent(self, q, L, ans)
                    if posted == (2,) * 5:
                        self.assertEqual(ans["count"], x["count"])
        self.assertEqual(count, 354294)

    def test_csv(self):
        for name, x, y in [("early", 1, 1), ("middle", 0, 0), ("locked", 1, 0)]:
            got = audit((ROOT / f"examples/{name}.csv").read_bytes())
            self.assertEqual((got["flexible_release"], got["fixed_release"]), (x, y))
        case = b"\xef\xbb\xbfbefore,after,starts\r\n2,1,7\r\n1,1,0\r\n"
        r = audit(case)
        self.assertEqual(r["available"], 7)
        self.assertEqual(r["fixed_release"], 1)
        self.assertEqual(r["demand_hours_removed"], 0.5)
        self.assertEqual(
            len(audit(b"before,after\n" + b"0,1\n" * 1488)["before"]["starts"]), 1488
        )
        self.assertEqual(audit(b"before,after\n0,1\n")["fixed_release"], None)
        for row in [
            b"-1,1",
            b"2,2,2",
            b"00,1",
            b"1,1.5",
            b"0,1\r",
            b"3,4\n\n",
            b"+5,2",
            b"10000,1",
            b"=1,1",
            b"",
            b"2,\xff",
            b"1,2\n" * 1489,
            b"3" * 64001,
        ]:
            with self.assertRaises(ValueError):
                audit(b"before,after\n" + row)
        for h in (1, 0, -1, 15):
            with self.assertRaises(ValueError):
                audit(case, h)

    def test_node(self):
        rnd = random.Random(19042)
        cases = []
        for i in range(2500):
            n = rnd.choice((1, 16, 48, 72, 128, 144))
            h = rnd.choice((4, 6, 8, 10, 12))
            bound = rnd.choice((2, 4, 10, 25, 10000))
            rows = ["before,after" + (",starts" if i % 3 else "")]
            for j in range(n):
                b = rnd.randrange(bound)
                a = rnd.randrange(b + 1) if i % 2 else rnd.randrange(bound)
                rows.append(f"{b},{a}" + (f",{rnd.randrange(bound)}" if i % 3 else ""))
            cases.append(["\n".join(rows), h])
        path = ROOT / "src/model.js"
        blob = subprocess.check_output(
            [
                "node",
                "-e",
                """const S=require(process.argv[1]),
       list=JSON.parse(require('fs').readFileSync(0,'utf8'));
       process.stdout.write(JSON.stringify(list.map(([x,h])=>S.audit(S.parse(x),h))))""",
                str(path),
            ],
            input=json.dumps(cases).encode(),
        )
        got = json.loads(blob)
        self.assertEqual(len(got), len(cases))
        for (s, h), result in zip(cases, got):
            self.assertEqual(audit(s.encode(), h), result)


if __name__ == "__main__":
    unittest.main()
