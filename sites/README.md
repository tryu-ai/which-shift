# Eight sites passed on speed. Who met both goals?

[Take the quiz](https://tryu-ai.github.io/which-shift/sites/) · [See the second period](https://tryu-ai.github.io/which-shift/sites/#site-1-13-100-100) · [Shortlist sites](https://tryu-ai.github.io/which-shift/sites/#visit) · [Audit a shift sheet](https://tryu-ai.github.io/which-shift/sites/#check) · [中文](README.zh.md)

[![Eight sorting sites and a second set of numbers to reveal](cover.png)](https://tryu-ai.github.io/which-shift/sites/)

A supplier shows you five sites where the sorter runs fast. If your goal is to learn about staffing, would you visit the same five sites?

## Two targets, two clocks

The US Postal Service Office of Inspector General reported targets of 4,500 packages per machine hour and 385 per employee workhour in [Small Package Sorting System Performance, 20-052-R20](https://www.uspsoig.gov/sites/default/files/reports/2023-01/20-052-R20.pdf#page=15), July 29, 2020. The source is the set of facility rows in Appendix B, tables 1 and 2, PDF pages 15–19. Compare the published whole numbers, including equality, against each target.

| Period | Facilities | Speed only | Labor only | Both | Neither |
|---|---:|---:|---:|---:|---:|
| FY 2019 | 34 | 8 | 3 | 0 | 23 |
| FY 2020 Q1–Q2 | 36 | 8 | 1 | 1 | 26 |

The report also discusses 41 and 44 machines. A single site can have several machines. See footnote 15. Here each facility has the same weight. You cannot recover national rates or underlying hours from these tables alone.

**Zero overlap is compatible with a weak positive association.** Assign three labor passes to distinct sites uniformly at random, holding the eight speed passes fixed. The share of assignments with no overlap is C(26,3) / C(34,3), or 43.45%. This is a counting illustration. Within-period Spearman correlations were +0.140 and +0.212. Relax both thresholds by 5% and three sites clear both in each period.

## A shortlist for the next period

Rank the first period, then look up the later rates for the selected sites. Each number in the next table describes the second period. The two new sites were excluded.

| Earlier selection | Later pieces per staff h, mean | Median | Pass | Later pieces per machine h, mean | Median | Pass |
|---|---:|---:|---:|---:|---:|---:|
| Five fastest | 329.8 | 356 | 0/5 | 4,610 | 4,651 | 4/5 |
| Five leaders on labor productivity | 377.6 | 363 | 1/5 | 4,291.4 | 4,335 | 2/5 |
| All 34 matched sites | 291.15 | 277.5 | 2/34 | 4,188.85 | 4,200 | 8/34 |

Both lists beat the overall averages. Only San Jose appeared on both. The labor list led on later labor productivity by 47.8 pieces per staff hour on average but only 7 on medians. [Remove Las Vegas and refill](https://tryu-ai.github.io/which-shift/sites/#visit-5-labor-1) and the mean difference shrinks to 24.8. Leaving out each site in turn gives a gap between 24.8 and 103.8. [Switch the outcome to machine speed](https://tryu-ai.github.io/which-shift/sites/#visit-5-machine-0) and the lead reverses at five picks. With only one or two picks, the labor list leads on that outcome too.

Among matched sites, both rates rose for 10 and fell for 7. At 10 sites machine speed rose while labor productivity fell, and the reverse happened at 7 sites. Akron went from 4,616 to 4,937 per machine hour and from 187 to 157 per staff hour. Las Vegas met both targets in the second period.

| Spearman on the 34 common sites | Later speed | Later labor productivity |
|---|---:|---:|
| Earlier speed | 0.796 | 0.081 |
| Earlier labor productivity | 0.252 | 0.749 |

Correlations use midranks for ties. Shortlists break ties by the normalized English name. [Five name aliases](extract.py) were matched. The two Los Angeles facilities stay distinct. The [local analysis plan](plan.md) describes prior knowledge of the data. The counting example and deletion check are additional explorations. The periods differ in duration. Parcel mix, configuration, processes and time records could all change. The [audit, PDF page 10](https://www.uspsoig.gov/sites/default/files/reports/2023-01/20-052-R20.pdf#page=10) describes observed clocking errors at two sites. No site adjustments were assumed. This comparison cannot establish causality, savings or current performance.

## A local shift check

Use anonymous totals in [the offline page](https://raw.githubusercontent.com/tryu-ai/which-shift/main/sites/index.html). The following rows are made up.

```csv
pieces,machine_min,labor_min
4800,60,780
4300,60,620
```

Pooled rates of 4,550 per machine hour and 390 per staff hour pass both targets. Each shift misses one. Add 19 minutes of previously missed support time and pooled labor productivity drops to 384.78. Agree up front whether the contract tests the pool or individual shifts.

Use a consistent count point. Sum minutes separately across all machines and all staff handling the same pieces in each non-overlapping interval. Two people working for an hour count as 120 staff minutes. Specify rework, exceptions, idle time, shared labor and induction rules before comparing sites. The audit's historical rates cannot serve as raw input to this three-column check.

- Compare `60 × pieces` with `goal × minutes` directly for each gate. The pool uses ratios of sums. At fixed volume the whole-minute margin is `floor(60 × pieces / goal) − recorded minutes`. Negative means over the limit.
- At fixed minutes additional pieces needed are `max(0, ceil(max(machine_min × machine goal, labor_min × labor goal) / 60) − pieces)`.
- UTF-8 with the header above. Use 1–5,000 rows, up to 256,000 bytes. Whole counts from 0 to 9,999,999 with positive minutes. No quotes, spaces, blank lines or leading zeros. Targets from 1 to 99,999. Row zero in the export is the pool. Printing includes the pool and the first ten detail rows.
- Save the page and open it offline. No uploads or input in shared links. Browsers or extensions may retain fields. Clear them before screen sharing. Check downloaded files and printouts before sharing.

## Reproduction

From this folder, Python 3.11+ standard library and Node 20+ suffice for the core checks. No API key.

```sh
python3 study.py --check
python3 build.py --check
node check.cjs
```

[CSV with PDF page numbers](data/facilities.csv) · [Results and all list sizes](data/results.json). Drop `--check` to rebuild outputs. Optionally compare with an unmodified copy of the linked report using Poppler and verify the local plan hash with shasum.

```sh
python3 extract.py 20-052-R20.pdf > candidate.csv
diff -u data/facilities.csv candidate.csv
shasum -a 256 -c plan.sha256
```

For optional browser tests use Playwright for Python with Chrome installed. Omit the channel argument to use the installed Playwright Chromium browser. Cover images may differ with installed fonts.

```sh
python3 browser.py --channel chrome
python3 covers.py --channel chrome
```

[License](../LICENSE) · [Credits](../NOTICE). Independently computed from published facts. No affiliation with, or endorsement by, the reporting agency.
