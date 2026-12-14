"""Audit anonymous before/after half-hour counts. Python 3.11+, stdlib only."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import json


def key_points(load, length):
    """Maximum demand on points at least one full shift apart."""
    best = [0]
    for t, value in enumerate(load):
        best.append(max(best[-1], value + best[max(0, t + 1 - length)]))
    points = []
    n = len(load)
    while n > 0:
        if best[n] == best[n - 1]:
            n -= 1
        else:
            points.append(n - 1)
            n = max(0, n - length)
    return best[-1], points[::-1]


def free(load, length):
    """Start shifts exactly when needed. Pay the full length even at the edge."""
    if type(length) is not int or length < 1:
        raise ValueError("Shift length must be a positive number of slots")
    starts = [0] * len(load)
    active = 0
    for t, q in enumerate(load):
        if type(q) is not int or q < 0:
            raise ValueError("Counts must be nonnegative integers")
        if t >= length:
            active -= starts[t - length]
        if active < q:
            starts[t] = q - active
            active = q
    minimum, points = key_points(load, length)
    if sum(starts) != minimum:
        raise ArithmeticError("Bounds disagree")
    return dict(count=minimum, starts=starts, points=points)


def keep(load, length, offered):
    """Minimum subset of the offered shift starts. Input curves have equal length."""
    if len(offered) != len(load):
        raise ValueError("One offered count per half hour")
    remain = list(offered)
    starts = [0] * len(load)
    active = 0
    for t, q in enumerate(load):
        if t >= length:
            active -= starts[t - length]
        if active >= q:
            continue
        for i in range(t, max(-1, t - length), -1):
            add = min(q - active, remain[i])
            remain[i] -= add
            starts[i] += add
            active += add
            if active == q:
                break
        else:
            return dict(gap=t, missing=q - active)
    return dict(count=sum(starts), starts=starts)


def read_counts(source: bytes):
    if len(source) > 64000:
        raise ValueError("File exceeds 64,000 bytes")
    s = (
        source.decode("utf-8-sig", errors="strict")
        .replace("\r\n", "\n")
        .removesuffix("\n")
    )
    rows = s.split("\n")
    if not 2 <= len(rows) <= 1489:
        raise ValueError("Supply 1 to 1,488 rows")
    if rows[0] not in ("before,after", "before,after,starts"):
        raise ValueError("Use before,after or before,after,starts")
    n = len(rows[0].split(","))
    cols = [[] for _ in range(n)]
    for i, row in enumerate(rows[1:], 2):
        fields = row.split(",")
        if len(fields) != n or not all(
            re.fullmatch(r"0|[1-9][0-9]{0,3}", x) for x in fields
        ):
            raise ValueError(f"Invalid row {i}. Use {n} integers in [0, 9999]")
        for c, v in zip(cols, fields):
            c.append(int(v))
    return tuple(cols) if n == 3 else (*cols, None)


def audit(data: bytes, hours=8):
    if hours not in (4, 6, 8, 10, 12):
        raise ValueError("Invalid shift length")
    b, a, supplied = read_counts(data)
    length = hours * 2
    old, new = free(b, length), free(a, length)
    offered = supplied if supplied is not None else old["starts"]
    held = [keep(q, length, offered) for q in (b, a)]
    same = None
    if all("count" in row for row in held):
        same = held[0]["count"] - held[1]["count"]
    return dict(
        shift_hours=hours,
        slot_minutes=30,
        index_base=0,
        slots=len(b),
        demand_hours_removed=(sum(b) - sum(a)) / 2,
        before=old,
        after=new,
        flexible_release=old["count"] - new["count"],
        start_source="supplied" if supplied is not None else "constructed",
        available=sum(offered),
        keep_before=held[0],
        keep_after=held[1],
        fixed_release=same,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--hours", type=int, choices=(4, 6, 8, 10, 12), default=8)
    args = p.parse_args()
    try:
        with args.csv.open("rb") as f:
            print(json.dumps(audit(f.read(64001), args.hours), separators=(",", ":")))
    except (OSError, ValueError) as e:
        p.error(str(e))
