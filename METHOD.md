# What does one paid shift prove?

[English demo](https://tryu-ai.github.io/which-shift/) · [中文演示](https://tryu-ai.github.io/which-shift/zh/) · [Plan](study/plan.md) · [Numbers](study/results.json) · [Data credits](NOTICE)

## One interval cover

Each index `t` is a consecutive half hour. Required positions `q[t]` are nonnegative integers. A paid shift starts at integer `i`, covers `i ≤ t < i + L` and is paid for all `L` slots. No rest, skills, handoff, fixed employees or simultaneous-start limits enter the flexible model. A final block may run past the horizon without carrying credit to the next independent period.

**Flexible starts.** At the first deficit, start just enough shifts at that slot. They are required by that point in some form. Moving a candidate shift that covers the deficit to start at the deficit cannot hurt earlier slots, already covered by retained shifts. It can only extend its reach to the right. Induction gives a minimum schedule.

**Check the minimum.** Choose slots separated by at least `L`, so no single shift covers two chosen slots. Any feasible schedule has at least the sum of demands there. The maximum sum for the first `i` slots obeys

```text
B[0] = 0
B[i] = max(B[i-1], q[i-1] + B[max(0, i-L)])
```

Trace backward to produce a witness. Equality to the number scheduled is checked on every flexible run. To see why this works, let `A[i]` count shifts started in the first `i` slots. The shifts still active immediately before new starts at slot `i-1` number `A[i-1] − A[max(0, i-L)]`. Adding only the deficit yields exactly the same recurrence. The two computations use separate code paths. The independent study check scans in reverse.

The figure for the opening example uses a board aligned to 06:00, with the same minimum verified across all 34 settings. Other optima exist. For a tightest flexible schedule, the proof CSV has `flex_before_starts` and `flex_after_starts`, with `before_point` and `after_point` as zero/one marks. Count starts within the last `L` slots including the current one, then compare demand. Sum demand only where the corresponding mark equals 1.

**Locked starts.** These are offered shift counts at each start. If omitted, use the flexible baseline schedule as one example. Walk from left to right. At a deficit retain the latest offered start still covering the slot. Exchange it for an earlier uncommitted covering shift in any feasible extension of the retained set. Earlier slots are already covered, and no later coverage is lost. The resulting subset is minimum. If impossible, report the first gap, without a comparison. Solve before and after independently over the same offered pool. Slack in the posted schedule is removed before attributing any change. A constrained difference is not necessarily the flexible difference. It does not tell you which individual to assign.

## Manufacturing replay

[Olaitan, 2018, Mendeley Data v2](https://data.mendeley.com/datasets/mfw36tn9xy/2). Only the base arrival times contribute. No original labor or process measurements are used to infer robot speed. Use calendar bins [00:00, 00:30), etc., including inactivity. For capacity `k` items per person per half hour, each interval requires `ceil(count / k)` simultaneous positions, after deducting any hypothetical transfer. The eight-hour helper handles at most `k` items per interval until it has handled `8k` items. Work need not be continuous within that window. The helper can replace at most one position in any slot. Its entire window can be covered by one eight-hour shift, so this change can release at most one such shift. It may release more shorter shifts.

| Minutes per item | Paid length | Full windows | Dates with ≥2 | Different outcomes | Never release | Always release at least one |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 8 h | 2,059 | 77 | 68 | 9 | 0 |
| 2.5 | 8 h | 1,461 | 75 | 63 | 11 | 1 |
| 10 | 8 h | 2,216 | 80 | 74 | 4 | 2 |
| 5 | 4 h | 2,059 | 77 | 76 | 0 | 17 |

The last two columns and the variation column can overlap for shorter shifts. Of the 17 days where at least one four-hour shift always goes, 16 vary between one and two. Full windows overlap and are alternatives, not independent trials. Rounding people per interval differs from simply adding minutes. The manufacturing file spans 120 calendar dates with 89 active dates.

**Out-of-sample illustration.** Compare the 33 possible starts on all days, giving partial transfers credit too. Training had 14,369 arrivals. Select the fixed start maximizing shifts released, breaking ties by checks and then earlier time. The volume-only alternative maximizes checks, then breaks ties by earlier time. The 06:00 reference equals the volume choice. Evaluate May on 4,413 arrivals, 21 active days, 31 days in all.

| Fixed start | Training checks | Training releases | May checks | May releases | May releases, continuous boundary |
|---|---:|---:|---:|---:|---:|
| 05:30 | 2,962 | 39 | 899 | 11 | 12 |
| 06:00 | 2,964 | 35 | 901 | 11 | 12 |
| 06:30 | 2,963 | 22 | 899 | 12 | 13 |

06:30 was selected **after** seeing May. Daily hindsight was even more permissive and saved 20 shifts while transferring 875 checks. With independent dates the May baseline was 112 shifts. With a continuous May horizon it fell to 108. No confidence intervals or extrapolation to new facilities. The plan was hashed locally before schedule replay, after inspecting source ranges. It was not publicly registered.

## Second setting

[Lalita & Murthy, 2021](https://data.mendeley.com/datasets/bk33vpzvkd/1). Use B3:H338 of Sheet1, each column independently. No time conversion. Each intervention removes one required position for exactly 16 consecutive positive half-hour slots. Each weekly profile has 321 potential starting points. Exclude windows with a zero in any covered position. Reuse all 1,519 eligible placements for both lengths.

| Paid block | None saved | One saved | Two saved |
|---|---:|---:|---:|
| Eight hours | 159 | 1,360 | 0 |
| Four hours | 0 | 299 | 1,220 |

This is a shift coverage calculation. No call arrival distribution, assistant performance, queue or productivity measure enters it.

## Dollars in the example

[Tutor Intelligence posted terms](https://tutorintelligence.com/pricing) checked on 14 Dec 2026. Assumptions apply to a single hypothetical packing line using hourly palletizing terms, not to the study or a customer. The $16 rate falls within the displayed $14–18 band. The number of billable hours depends on actual job metering. Idle timeouts, line stoppages, exemptions, deposits and commercial terms require separate confirmation.

```text
month cost = max(monthly minimum, days × billable hours) × robot rate + extra
net per month = actually cancellable hours × avoidable rate − month cost
end after deposit refund = months × net per month − upfront costs
end before deposit refund = previous amount − deposit
```

The default setup is $10,000 plus $1,000 freight and $50 readiness. The $8,000 deposit affects cash until refunded. With 22 days and $30 per avoidable hour, the early shift can save up to $2,464 per month before setup. If no labor payments can be cancelled, monthly cash flow is −$2,816 at either start. No financing, tax, labor compliance, severance or reliability assumptions. All arithmetic uses integer half-cents.

## Reproduction

The browser needs no server. The command-line and study require Python 3.11+ standard library. For a clean local test use Node 18+ and, for UI checks, Playwright for Python with Chrome. The public archives are input files only. Never execute embedded spreadsheet content.

```sh
curl -fL https://data.mendeley.com/public-api/zip/mfw36tn9xy/download/2 -o factory.zip
curl -fL https://data.mendeley.com/public-api/zip/bk33vpzvkd/download/1 -o staff.zip
python3 study/replay.py factory.zip staff.zip
python3 tests/independent.py factory.zip staff.zip
python3 build.py --check
python3 tests/test_rules.py
node tests/check.cjs
python3 tests/browser.py --channel chrome
```

The archive files can also be obtained from the source links above using Download All. The two member hashes are pinned in [replay.py](study/replay.py). The Excel file is parsed as data, without evaluating formulas. Pass `--write` to the study only to replace the published output, then run `python3 build.py`. The preview graphics can be regenerated with `python3 tests/covers.py` on a host with Chrome and suitable fonts.

The reverse coverage check independently recomputes all display values and the date split. An enumeration tests every length-five demand and offered-start vector with entries 0–2 and shift lengths 1–6, including infeasible cases. Randomized comparisons send the same 2,500 jobs through Python and JavaScript. These test the implementation. They cannot validate the assumptions of a proposed deployment.
