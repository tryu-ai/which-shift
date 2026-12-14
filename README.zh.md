# 省了八小时，能少排一班吗？

[拖动机器人上岗时间](https://tryu-ai.github.io/which-shift/zh/) · [只差半小时的案例](https://tryu-ai.github.io/which-shift/zh/#day-2017-02-01-16) · [用自己的两列数字算](https://tryu-ai.github.io/which-shift/zh/#check) · [English](README.md)

**时间省在哪里？** [34 个真实分拣站，几个同时达标？](https://tryu-ai.github.io/which-shift/sites/zh/) 选出五个站看下一期，再用[三列匿名计数](https://tryu-ai.github.io/which-shift/sites/zh/#check)查自己的班表。[复算与原始资料](sites/README.zh.md)。

[![十点开工还要四个付费班次，换成六点就只需三个。](preview-zh.png)](https://tryu-ai.github.io/which-shift/zh/)

一条虚构包装线从早六点到晚十点需要两人同时在岗。机器人顶一个工位八小时。

- [十点开工](https://tryu-ai.github.io/which-shift/zh/#try-8-8)，早六点和晚六点都还要两个人。一个八小时班不可能同时覆盖这两处，至少要四班。
- [六点开工](https://tryu-ai.github.io/which-shift/zh/#try-0-8)，一早两晚，三班就够。
- [改成四小时班](https://tryu-ai.github.io/which-shift/zh/#try-8-4)，十点开工也能少排两班。

需求少了多少、整班能撤几班、现金能少付多少，三个数要分开。只有能取消的实际支出才算现金节省。转岗、扩产和质量变化可以有价值，需要另外举证。

## 同样接手 48 件，早半小时会怎样

取公开制造业资料中 **18,782 条到件时间**。给每件假设增加五分钟入口检查，每人半小时最多处理六件。给一个帮手八小时窗口，每半小时至多接走六件，接满 48 件即停。

2017 年 2 月 1 日，[八点](https://tryu-ai.github.io/which-shift/zh/#day-2017-02-01-16)和[八点半](https://tryu-ai.github.io/which-shift/zh/#day-2017-02-01-17)开工都接走四小时工作。八点起这半小时有 53 件，帮手在场时剩 47 件，需求从九人降至八人。16:30 仍需两人。因此早开工的方案最少排十班，晚半小时就要十一班。

| 换一种问法 | 试算结果 |
|---|---|
| 只比接满 48 件的时段 | 120 天中 31 天没有到件，12 天没有满额窗口。剩下 77 天均有至少两个满额时段。其中 **68 天** 更换开工时间会改变最少整班数，9 天始终省不下整班。 |
| [提前选一个时刻，下月固定使用](https://tryu-ai.github.io/which-shift/zh/#may) | 二至四月按最省班选中 05:30，按接手最多选中 06:00。五月两者各少排 **11 班**，未分高下。事后逐日选时可少排 20 班，需要事先知道未来。 |
| [七组呼叫中心的周需求](https://tryu-ai.github.io/which-shift/zh/#weeks) | 连续八小时让所需人手少一个。1,519 个可选时段里有 159 个省不下一个八小时班。选项互相重叠。改成四小时班，结论也会变。 |

没有在工厂部署机器人。公开资料提供到件时间和另一项实验中的在岗需求。检查时长、自动化、排班和金额是情景假设或计算。[分析计划](study/plan.md) · [复算数据](study/results.json) · [检验步骤](METHOD.md)

## 用自己的方案复核

把[中文单页](https://raw.githubusercontent.com/tryu-ai/which-shift/main/zh/index.html)保存到本地后打开。每行是连续半小时，空闲也要填零。前两列为改动前后必须同时在岗的数量。可选第三列为该时刻原计划**开工的整班数量**，不能填这一刻的在岗数。不需要姓名、日期、工资或业务明细。

```csv
before,after,starts
2,1,2
1,1,0
```

- [早开工](examples/early.csv) · [中间开工](examples/middle.csv) · [固定开工](examples/locked.csv)。最后一份例子里，允许重排可省一班。两个开工时间都不能挪的话，一班也省不下。
- 缺第三列时，以改动前的一种最少排法作为固定选项。实际班表可能不同。固定开工时，两边分别从同一池子去掉原来就不需要的班，避免把原有冗余计入收益。覆盖不全时指出首个缺口，不算该组差额。
- [报价试算](https://tryu-ai.github.io/which-shift/zh/#quote)只与开头的虚构包装线联动。自己的 CSV 单独输出复核单，能打印或导出逐段证明。对外分享前检查数据以及打印附加的页眉页脚。

**怎么证明排班最少。** 从前往后核对，遇到人手不够，就在这一刻补足整班。再标出一组相隔至少一整班的时刻，一个班不可能覆盖其中两处。标记需求之和恰好等于已排班数，就同时证明足够且最少。固定开工时，缺人就优先保留能覆盖这一刻、开始最晚的可选班次。[算法和检验](METHOD.md)

**命令行。** Python 3.11 以上，只用标准库。输出下标从 0 开始。正数表示所需整班减少。

```sh
python3 cover.py examples/locked.csv --hours 8
python3 cover.py examples/middle.csv --hours 4
```

每份文件覆盖一段连续时间，允许跨午夜，尾班超出仍按整班。UTF-8，表头固定 `before,after` 或 `before,after,starts`，1 至 1,488 行数据，最多 64,000 字节。每格为 0 至 9,999 的整数，无前导零、空格、引号或空行。可选 4、6、8、10、12 小时整班。网页无上传和统计请求。浏览器和扩展仍可能保留输入，移交设备前清空。

## 范围和复用

只算等长、不间断、能相互顶替的岗位覆盖。未处理个人可用时间、技能、休息、支援和服务水平。实际安排须另核这些条件。也可以试试[同时有几台机器人需要人帮忙](https://tryu-ai.github.io/robot-queue-replay/#zh)。

O. Olaitan 的 [Simulation Input Data v2](https://doi.org/10.17632/mfw36tn9xy.2)，T R Lalita 与 G S R Murthy 的 [Staff Requirement Data for Staff Scheduling v1](https://doi.org/10.17632/bk33vpzvkd.1)。数量经分组或转置并加入模拟。数据及其改编按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享。原创代码按 [Apache 2.0](LICENSE)。[来源声明](NOTICE) · [复现步骤](METHOD.md#reproduction) · [参与](CONTRIBUTING.md)。
