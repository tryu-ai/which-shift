"""Offline verification of the two facility tables. Requires Python 3.10+."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics as stats
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
TERMS = ("FY19", "FY20-H1")
GOALS = (4500, 385)
M, L = "machine", "labor"
TARGET = (M, L)


def read():
    periods = {term: {} for term in TERMS}
    with (HERE / "data/facilities.csv").open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows) != [
            "period",
            "site",
            "per_machine_hour",
            "per_labor_hour",
            "pdf_page",
        ]:
            raise ValueError("Column names")
        for term, site, x, y, page in rows:
            table = periods[term]
            if site in table or not site or int(x) <= 0 or int(y) <= 0:
                raise ValueError((term, site))
            if int(page) not in ([15, 16] if term == "FY19" else [17, 18, 19]):
                raise ValueError(page)
            table[site] = (int(x), int(y))
    first, second = periods.values()
    if (len(first), len(second)) != (34, 36) or set(second) - set(first) != {
        "Buffalo, NY P&DC",
        "Mid Florida P&DC",
    }:
        raise ValueError("Unexpected facility counts")
    return periods


def stats_for(rows, axis):
    column = [pair[axis] for pair in rows]
    return dict(
        mean=round(stats.mean(column), 5),
        median=stats.median(column),
        pass_count=sum(v >= GOALS[axis] for v in column),
        n=len(column),
    )


def gates(table, m=100, labor_pct=100):
    passes = [
        (100 * x >= m * GOALS[0], 100 * y >= labor_pct * GOALS[1])
        for x, y in table.values()
    ]
    both = passes.count((True, True))
    u = passes.count((True, False))
    v = passes.count((False, True))
    z = passes.count((False, False))
    n = len(passes)
    # Combinatorial reference only. Freeze both margins. Label all b-sized
    # subsets equally likely. No parametric model of facility rates.
    a, b = both + u, both + v
    share = math.comb(n - a, b) / math.comb(n, b) if b <= n - a else 0.0
    return dict(
        both=both,
        only_machine=u,
        only_labor=v,
        neither=z,
        zero_overlap_reference=round(share, 8),
    )


def midranks(v):
    a = sorted(v)
    ix = {x: a.index(x) + (1 + a.count(x)) / 2 for x in set(a)}
    return [ix[x] for x in v]


def rho(x, y):
    return round(stats.correlation(midranks(x), midranks(y)), 7)


def matrix(a, b):
    return {
        f"{TARGET[i]}_to_{TARGET[j]}": rho([a[k][i] for k in a], [b[k][j] for k in a])
        for i, j in product(range(2), repeat=2)
    }


def shortlist(a, b, n):
    names = [sorted(a, key=lambda s: (-a[s][i], s))[:n] for i in range(2)]
    lists = {
        TARGET[i]: {TARGET[j]: stats_for([b[s] for s in names[i]], j) for j in range(2)}
        for i in range(2)
    }
    return dict(k=n, intersection=len(set(names[0]) & set(names[1])), by=lists), names


def summary():
    periods = read()
    a, b = periods.values()
    common = {k: b[k] for k in a}
    five, names = shortlist(a, b, 5)
    # Stability under deletion: remove one facility from the pool, refill and
    # re-evaluate the lists. This is descriptive, not a confidence interval.
    gaps = {}
    for name in a:
        d = {k: v for k, v in a.items() if k != name}
        v, _ = shortlist(d, b, 5)
        gaps[name] = round(v["by"][L][L]["mean"] - v["by"][M][L]["mean"], 2)
    return dict(
        scale="packages per machine hour or employee workhour, each site carries one vote",
        targets=dict(zip(TARGET, GOALS)),
        tables={
            k: dict(
                base=gates(t),
                sensitivity={
                    f"{m}_{labor_pct}": gates(t, m, labor_pct)
                    for m, labor_pct in product([95, 100, 105], repeat=2)
                },
                above_target={
                    s: [x - GOALS[0], y - GOALS[1]] for s, (x, y) in t.items()
                },
                within_period_spearman=matrix(t, t)["machine_to_labor"],
            )
            for k, t in periods.items()
        },
        next_same_sites={TARGET[j]: stats_for(common.values(), j) for j in range(2)},
        delta={
            "both_up": [s for s in a if all(b[s][i] > a[s][i] for i in range(2))],
            "both_down": [s for s in a if all(b[s][i] < a[s][i] for i in range(2))],
            "speed_up_labor_down": [
                s for s in a if b[s][0] > a[s][0] and b[s][1] < a[s][1]
            ],
            "speed_down_labor_up": [
                s for s in a if b[s][0] < a[s][0] and b[s][1] > a[s][1]
            ],
        },
        across_period_spearman=matrix(a, b),
        first_five=dict(
            names=dict(zip(TARGET, names)),
            results=five,
            labor_mean_gap_after_leaving_out_each_facility=gaps,
        ),
        curve=[shortlist(a, b, k)[0] for k in range(1, len(a) + 1)],
    )


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    s = summary()
    path = HERE / "data/results.json"
    if cli.parse_args().check:
        if s != json.loads(path.read_text(encoding="utf-8")):
            raise SystemExit("different from data/results.json")
        print("Matched 70 facility-period rows, 18 threshold pairs, 34 shortlist sizes")
    else:
        path.write_text(
            json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        for k, t in s["tables"].items():
            print(k, t["base"], t["within_period_spearman"])
            print(k, {n: v["both"] for n, v in t["sensitivity"].items()})
        print(s["next_same_sites"], s["across_period_spearman"])
        print({k: len(v) for k, v in s["delta"].items()})
        print(s["first_five"]["results"])
        g = s["first_five"]["labor_mean_gap_after_leaving_out_each_facility"]
        print(sorted(g.items(), key=lambda p: p[1])[:3], max(g.values()))
        for j in TARGET:
            dif = [
                round(ln["by"][L][j]["mean"] - ln["by"][M][j]["mean"], 5)
                for ln in s["curve"]
            ]
            print(j, dif)


if __name__ == "__main__":
    main()
