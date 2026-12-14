# Which Shift?

**A robot does eight hours of work. Can you cancel an eight-hour shift?**

[Move the robot](https://tryu-ai.github.io/which-shift/) · [Try two start times](https://tryu-ai.github.io/which-shift/#day-2017-02-01-16) · [Audit your own CSV](https://tryu-ai.github.io/which-shift/#check) · [中文](README.zh.md)

**From speed to staffing.** [Which of 34 sorting sites met both goals?](https://tryu-ai.github.io/which-shift/sites/) Pick five sites, compare the same five next period and [check three anonymous columns](https://tryu-ai.github.io/which-shift/sites/#check). [Original source and replication](sites/README.md).

[![An eight-hour robot run in the middle leaves four paid shifts. Move it to the start of the day and only three are needed.](preview.png)](https://tryu-ai.github.io/which-shift/)

A packing line needs two positions filled continuously from 06:00 to 22:00. A robot takes one for eight hours.

- [10:00 start](https://tryu-ai.github.io/which-shift/#try-8-8). You still need two people at 06:00 and two at 18:00. No eight-hour shift covers both. Four shifts remain necessary.
- [06:00 start](https://tryu-ai.github.io/which-shift/#try-0-8). Now one early shift plus two late shifts suffice.
- [Allow four-hour shifts](https://tryu-ai.github.io/which-shift/#try-8-4). The middle window can now remove two shifts.

This fictional example distinguishes hours of work, complete shifts and cash. Positive coverage results only have cash value when the purchase of labor can actually change. Reassignment, service quality and capacity benefits need separate evidence.

## Half an hour made the difference

We took **18,782 manufacturing arrivals**, kept their timestamps for binning and added a hypothetical five-minute intake check to each. Each position can handle six checks per half hour. A helper can cover six in each half hour of one eight-hour block and stops at 48.

Try [08:00](https://tryu-ai.github.io/which-shift/#day-2017-02-01-16) and [08:30](https://tryu-ai.github.io/which-shift/#day-2017-02-01-17) on 1 February. Both transfer 48 checks. The earlier start relieves a 53-item half hour. The checker requirement there drops from nine to eight. At 16:30 two are still needed. These slots prove the minima of 10 and 11 full shifts after the two transfers.

| What we tested | Result under the assumptions |
|---|---|
| Same amount of help, changing only its placement | Of 77 dates with two or more qualifying placements, **68** had different outcomes. Nine never released a shift. |
| [Choose ahead of time](https://tryu-ai.github.io/which-shift/#may) | February–April favored 05:30 by shift count. In May, 05:30 and the highest-volume choice of 06:00 each released **11**. Choosing each day with hindsight released 20. |
| [Seven contact-centre profiles](https://tryu-ai.github.io/which-shift/#weeks) | A one-position reduction lasting eight hours released no eight-hour shift in 159 of 1,519 eligible, overlapping placements. Four-hour shifts changed that result. |

No robot was deployed in this study. Arrival times and staffing inputs are public. Service duration, response, coverage and monetary examples are assumptions or calculations. See [analysis choices](study/plan.md), [the audit trail](METHOD.md) and [results](study/results.json).

## Try a real proposal

Save [index.html](https://raw.githubusercontent.com/tryu-ai/which-shift/main/index.html) to disk and open locally. Use one row per consecutive half hour, including zero demand. Supply the minimum concurrent positions before and after the change. If the start times on the existing roster are fixed, add its shift **start counts** in the third column. Do not provide personal or confidential information.

```csv
before,after,starts
2,1,2
1,1,0
```

- [Early](examples/early.csv) · [Middle](examples/middle.csv) · [Locked starts](examples/locked.csv). The last file saves one shift if you can retime, zero if you cannot. Without the third column, the fixed comparison uses one constructed minimum for the baseline. It may differ from your roster.
- With fixed starts the tool first trims pre-existing slack. If any required slot is uncovered, it shows the first shortfall and withholds that comparison. The two scenarios independently use the same pool of offered starts.
- The [quote](https://tryu-ai.github.io/which-shift/#quote) is linked to the fictional robot day only. The CSV check gives a separate coverage receipt. Print it or export the start counts and marked slots. Inspect headers, footers and counts before sharing.

**Offline CLI** · Python 3.11+ with the standard library. Slot indices are zero-based. A positive release means fewer full shifts.

```sh
python3 cover.py examples/locked.csv --hours 8
python3 cover.py examples/middle.csv --hours 4
```

One uninterrupted horizon per file. UTF-8, exact header `before,after` or `before,after,starts`, 1–1,488 rows and at most 64,000 bytes. Use unsigned integers from 0 to 9,999 without whitespace, extra zeros, quotes or blank lines. Choose 4, 6, 8, 10 or 12 hours. The site makes no upload or analytics calls. Browsers and extensions may retain local entries. Clear before handing over a device.

## Scope and reuse

The [proof](METHOD.md) applies to equal, uninterrupted paid blocks covering interchangeable positions. The tool does not schedule identified people or account for individual availability, breaks, training, skills or service-level requirements. Check these separately. [Related experiment on simultaneous requests for robot assistance](https://tryu-ai.github.io/robot-queue-replay/#en).

O. Olaitan, [Simulation Input Data v2](https://doi.org/10.17632/mfw36tn9xy.2), and T R Lalita & G S R Murthy, [Staff Requirement Data for Staff Scheduling v1](https://doi.org/10.17632/bk33vpzvkd.1). Counts grouped or reformatted and hypothetical schedules added. Data and adaptations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code under [Apache 2.0](LICENSE). [Source notices](NOTICE) · [Reproduce and test](METHOD.md#reproduction) · [Contribute](CONTRIBUTING.md).
