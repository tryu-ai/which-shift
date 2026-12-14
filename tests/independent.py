"""Independent traversal. Reverse coverage scan, direct counts, no imports from replay."""

from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import json
import csv
import io
import sys
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def cover(bins, L):
    # At the last uncovered slot, shift as far to the left as possible.
    starts = Counter()
    active = 0
    for t in reversed(range(len(bins))):
        active -= starts[t + L]
        if active < bins[t]:
            starts[t] = bins[t] - active
            active = bins[t]
    return sum(starts.values())


def inputs(archive):
    with ZipFile(archive) as z:
        f = next(n for n in z.namelist() if "/Base_Scenario " in n)
        text = z.read(f).decode("utf-8")
    rows = list(csv.reader(io.StringIO(text)))[1:]
    assert len(rows) == 18782
    start = datetime(2017, 2, 1)
    x = [0] * 5760
    for r in rows:
        t = datetime.strptime(r[2] + " " + r[3], "%Y-%m-%d %H:%M:%S")
        slot = int((t - start).total_seconds() / 1800)
        assert slot >= 0
        x[slot] += 1
    return {
        str((start + timedelta(minutes=30 * i)).date()): x[i : i + 48]
        for i in range(0, len(x), 48)
    }


def check(dates, expected):
    assert dates == expected["bins"]
    for k, L, tag in [
        (6, 16, "main"),
        (3, 16, "slow"),
        (12, 16, "fast"),
        (6, 8, "short"),
    ]:
        count = Counter()
        first = None
        for day, jobs in sorted(dates.items()):
            if not sum(jobs):
                continue
            base = [-(-v // k) for v in jobs]
            full = cover(base, L)
            count["total_shifts"] += full
            count["observed_days"] += 1
            good = set()
            active = 0
            daily = []
            for i in range(33):
                candidates = []
                for t in range(i, i + 16):
                    candidates.extend([t] * min(k, jobs[t]))
                indices = candidates[: 8 * k]
                tally = Counter(indices)
                released = full - cover(
                    [-(-(v - tally[j]) // k) for j, v in enumerate(jobs)], L
                )
                daily.append([len(indices), released])
                if len(indices) == 8 * k:
                    good.add(released)
                    active += 1
            if tag == "main":
                assert [full, daily] == expected["daily"][day]
            count["full_starts"] += active
            if active < 2:
                count[["zero_starts", "one_start"][active]] += 1
            else:
                count["comparable"] += 1
                if 0 not in good:
                    count["every"] += 1
                elif len(good) == 1:
                    count["never"] += 1
                else:
                    count["sometimes"] += 1
                if len(good) > 1:
                    count["varies"] += 1
                    first = first or day
                elif 0 not in good:
                    count["same_positive"] += 1
        count["empty_days"] = 120 - count["observed_days"]
        for key, v in expected["summary"][tag].items():
            assert (first if key == "first" else count[key]) == v, (tag, key, v, count)
        print("Manufacturing", tag, "checked")
    for h, section in zip(["04", "05"], expected["split"]):
        part = [
            v
            for k, v in sorted(dates.items())
            if (k[5:7] <= h if h == "04" else k[5:7] == h)
        ]
        assert (
            len(part) == section["days"]
            and sum(bool(sum(v)) for v in part) == section["active"]
        )
        assert sum(map(sum, part)) == section["items"]
        base = [(n + 5) // 6 for row in part for n in row]
        assert cover(base, 16) == section["pooled_baseline"]
        before = [cover(base[i : i + 48], 16) for i in range(0, len(base), 48)]
        assert sum(before) == section["before"]
        scores = {}
        best = [(0, 0)] * len(part)
        for s in range(33):
            data = []
            saved = 0
            moved = 0
            for j, row in enumerate(part):
                curve = row[:]
                used = 0
                for i in range(s, s + 16):
                    n = min(48 - used, row[i], 6)
                    curve[i] -= n
                    used += n
                new = [(q + 5) // 6 for q in curve]
                data.extend(new)
                less = before[j] - cover(new, 16)
                best[j] = max(best[j], (less, used))
                saved += less
                moved += used
            assert section["by_start"][s] == dict(
                start=s,
                releases=saved,
                checks=moved,
                pooled=cover(base, 16) - cover(data, 16),
            )
            scores[s] = saved, moved
        assert (
            sorted(scores, key=lambda s: (-scores[s][0], -scores[s][1], s))[0]
            == section["best_fixed"]
        )
        assert (
            sorted(scores, key=lambda s: (-scores[s][1], s))[0]
            == section["highest_volume"]
        )
        assert (
            dict(releases=sum(s for s, m in best), checks=sum(m for s, m in best))
            == section["daily_hindsight"]
        )
        print(
            section["days"], "days incl. empty verified. Both pooled and separate dates"
        )


def weekly(path, expected):
    with ZipFile(path) as z:
        b = z.read(z.namelist()[0])
    with ZipFile(io.BytesIO(b)) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    found = re.findall(r"<v>(\d+)</v>", sheet)
    assert len(found) == 7 * 337
    cols = [list(map(int, found[k + 7 :: 7])) for k in range(7)]
    assert cols == expected["weeks"]
    for j, column in enumerate(cols):
        for hours in (4, 8):
            base = cover(column, 2 * hours)
            vals = []
            for start in range(len(column) - 15):
                test = column[:]
                for t in range(start, start + 16):
                    test[t] -= 1
                if min(test) < 0:
                    continue
                vals.append(base - cover(test, 2 * hours))
            expect = expected["weekly"][str(hours)][j]
            assert expect == dict(
                before=base,
                counts=dict(Counter(map(str, vals))),
                min=min(vals),
                max=max(vals),
                eligible=len(vals),
            )
    print("All seven weekly profiles and both shift lengths checked")


if __name__ == "__main__":
    expected = json.loads((ROOT / "study/results.json").read_text())
    check(inputs(sys.argv[1]), expected)
    weekly(sys.argv[2], expected)
