"""Rebuild the schedule experiment from the two published archives."""

from __future__ import annotations

import hashlib
import argparse
import sys
import json
import io
from pathlib import Path
from collections import Counter
from datetime import date, time, timedelta
from itertools import chain
from csv import DictReader
from zipfile import ZipFile
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from cover import free  # noqa: E402

BASE = "Simulation_Data/Base_Scenario _Arrivals_PTs .csv"
SHA_BASE = "604982bdd6ef86c3fdd83cfb66ba07db543fdf97108bc7cdb094b081c5c6a62d"
STAFF = "MendeleyData_StaffScheduling.xlsx"
SHA_STAFF = "8f713a844609bc5a4dba26121cbd1b418129ed5aa10f2f99d32e90bf4bf45fce"
SHIFTS = tuple(range(33))


def verified(archive, member, digest):
    with ZipFile(archive) as z:
        if z.getinfo(member).file_size > 2_000_000:
            raise ValueError("Unexpected size")
        data = z.read(member)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Source hash differs")
    return data


def read_factory(archive):
    data = verified(archive, BASE, SHA_BASE)
    dates = {str(date(2017, 2, 1) + timedelta(days=i)): [0] * 48 for i in range(120)}
    count = 0
    for row in DictReader(io.StringIO(data.decode("utf-8-sig"))):
        at = time.fromisoformat(row["Arrival_Time"])
        dates[row["Arrival_Date"]][at.hour * 2 + at.minute // 30] += 1
        count += 1
    assert count == 18782 and len(dates) == 120
    return dates


def read_contact(archive):
    data = verified(archive, STAFF, SHA_STAFF)
    with ZipFile(io.BytesIO(data)) as z:
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")
    raw = []
    for i, row in enumerate(rows, 2):
        assert [c.get("r") for c in row] == [f"{k}{i}" for k in "BCDEFGH"]
        raw.append([int(c.findtext("{*}v")) for c in row])
    assert len(raw) == 337 and raw[0] == list(range(1, 8))
    return list(zip(*raw[1:]))


def staff(items, k):
    return [(v + k - 1) // k for v in items]


def help_at(jobs, k, start):
    moved = [0] * 48
    left = k * 8
    for t in range(start, start + 16):
        moved[t] = min(left, k, jobs[t])
        left -= moved[t]
    remaining = staff([j - m for j, m in zip(jobs, moved)], k)
    return remaining, moved


def block(original, k, length):
    profile = staff(original, k)
    before = free(profile, length)["count"]
    return before, [
        [sum(moved), before - free(after, length)["count"]]
        for start in SHIFTS
        for after, moved in [help_at(original, k, start)]
    ]


def distribution(before, removed):
    assert all(0 <= x <= before for x in removed)
    return {
        "eligible": len(removed),
        "min": min(removed, default=None),
        "max": max(removed, default=None),
        "counts": dict(sorted(Counter(removed).items())),
    }


def factory(dates, k, length):
    rows = {}
    retained = []
    first = None
    for day, jobs in dates.items():
        n, outcomes = block(jobs, k, length)
        if not sum(jobs):
            continue
        rows[day] = [n, outcomes]
        good = [i for i, (m, r) in enumerate(outcomes) if m == 8 * k]
        w = distribution(n, [outcomes[i][1] for i in good])
        retained.append(w)
        if len(good) >= 2 and w["min"] != w["max"] and first is None:
            first = day
    vs = [s for s in retained if s["eligible"] >= 2]
    v = dict(
        observed_days=len(rows),
        empty_days=len(dates) - len(rows),
        total_shifts=sum(v[0] for v in rows.values()),
        full_starts=sum(v["eligible"] for v in retained),
        zero_starts=sum(v["eligible"] == 0 for v in retained),
        one_start=sum(v["eligible"] == 1 for v in retained),
        comparable=len(vs),
        varies=sum(v["min"] != v["max"] for v in vs),
        never=sum(v["max"] == 0 for v in vs),
        every=sum(v["min"] >= 1 for v in vs),
        same_positive=sum(v["min"] == v["max"] and v["min"] >= 1 for v in vs),
        sometimes=sum(v["min"] == 0 and v["max"] > 0 for v in vs),
        first=first,
    )
    assert v["same_positive"] + v["never"] + v["varies"] == len(vs)
    assert v["every"] + v["never"] + v["sometimes"] == len(vs)
    return v, rows


def choose(dates, k=6, length=16):
    splits = []
    for subset in [list(dates.values())[:-31], list(dates.values())[-31:]]:
        stats = [block(jobs, k, length) for jobs in subset]

        def pooled(start=None):
            work = chain.from_iterable(
                [
                    staff(v, k) if start is None else help_at(v, k, start)[0]
                    for v in subset
                ]
            )
            return free(list(work), length)["count"]

        poolbase = pooled()
        results = []
        for i in SHIFTS:
            moved = sum(row[1][i][0] for row in stats)
            released = sum(row[1][i][1] for row in stats)
            results.append(
                dict(
                    start=i,
                    checks=moved,
                    releases=released,
                    pooled=poolbase - pooled(i),
                )
            )
        fixed = max(results, key=lambda r: (r["releases"], r["checks"], -r["start"]))
        volume = max(results, key=lambda r: (r["checks"], -r["start"]))
        best = [max(row[1], key=lambda p: (p[1], p[0])) for row in stats]
        splits.append(
            dict(
                days=len(subset),
                active=sum(bool(sum(v)) for v in subset),
                items=sum(map(sum, subset)),
                before=sum(n for n, _ in stats),
                pooled_baseline=poolbase,
                by_start=results,
                highest_volume=volume["start"],
                best_fixed=fixed["start"],
                daily_hindsight={
                    "checks": sum(i for i, _ in best),
                    "releases": sum(j for _, j in best),
                },
            )
        )
    return splits


def weekly(columns, length):
    out = []
    for load in columns:
        baseline = free(load, length)["count"]
        release = []
        for first in range(321):
            use = load[first : first + 16]
            if not min(use):
                continue
            after = list(load)
            after[first : first + 16] = [v - 1 for v in use]
            release.append(baseline - free(after, length)["count"])
        out.append(dict(before=baseline, **distribution(baseline, release)))
    return out


def run(manufacturing, contact):
    dates = read_factory(manufacturing)
    columns = read_contact(contact)
    summary = {}
    rows = None
    for label, k, h in (
        ("main", 6, 8),
        ("fast", 12, 8),
        ("slow", 3, 8),
        ("short", 6, 4),
    ):
        summary[label], detail = factory(dates, k, h * 2)
        if label == "main":
            rows = detail
    return dict(
        bins=dates,
        daily=rows,
        summary=summary,
        split=choose(dates),
        weeks=columns,
        weekly={str(h): weekly(columns, h * 2) for h in (8, 4)},
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manufacturing", type=Path)
    p.add_argument("contact", type=Path)
    p.add_argument("--write", action="store_true")
    options = p.parse_args()
    expected = (HERE / "plan.sha256").read_text().split()[0]
    assert hashlib.sha256((HERE / "plan.md").read_bytes()).hexdigest() == expected
    data = run(options.manufacturing, options.contact)
    path = HERE / "results.json"
    serial = json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"
    if options.write:
        path.write_text(serial)
    elif serial != path.read_text():
        raise ValueError("Recomputed results differ")
    for name, d in data["summary"].items():
        print(name, d)
    for sec in data["split"]:
        print({k: v for k, v in sec.items() if k != "by_start"})
        for s in sorted(
            {
                12,
                *[
                    i[k]
                    for i in data["split"]
                    for k in ("best_fixed", "highest_volume")
                ],
            }
        ):
            print(sec["by_start"][s])
    for hours, seq in data["weekly"].items():
        print(hours, [s["counts"] for s in seq])


if __name__ == "__main__":
    main()
