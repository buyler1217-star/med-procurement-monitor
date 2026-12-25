# 川渝滇医疗信息化采购观察

[滚动七日清单](data/weekly.md) · [打开看板](https://buyler1217-star.github.io/med-procurement-monitor/) · [项目数据](data/projects.json) · [SQLite](data/monitor.sqlite) · [运行记录](https://github.com/buyler1217-star/med-procurement-monitor/actions)

从 2026 年 11 月起跟踪公开意向。收录内容仅用于发现项目。采购以法定发布媒体及采购文件为准，所有记录均为候选，未匹配不能视为尚未采购。

## 数据范围

- 四川通过 [cgtb.cn](https://cgtb.cn/) 公开索引检索，保留 [四川政府采购网](https://www.ccgp-sichuan.gov.cn/) 原始链接。预算或预计月份缺失时留空。按机构关键词查找并对名称、部分需求与品目筛选，批次中非首项、改名与拆包可能漏收。
- 重庆取[重庆市政府采购网](https://www.ccgp-chongqing.gov.cn/)公开意向分项，金额为万元。正式采购按公告列表查找。部分日期取门户创建时间的北京时间日期。
- 云南[省网历史查询](http://www.yngp.com/page/procurement/purchaseList.html)需交互验证。首版手工整理公开转载并保留出处，日期用转载页日期，可能与首发日不同。两项疑似早期意向重发单列。自动采集仅取云南省网省级和市县级首页最新条目，非全量，部分来源仅提供 HTTP，请交叉核实。复核增补可写入 data/review.json。
- GitHub Actions 计划北京时间每天 06:17 运行，可能排队。Actions 中运行 Monitor and publish 可手动更新。按上次成功时间回看五天，云南取首页。失败保留既有数据，页面展开来源查看各自状态，未覆盖不代表零条。只公开项目字段，不上传电话、联系人或本地判断。
- 项目以地区、采购人、规范化项目名合并，忽略标点、空格及名称开头的采购人。重复披露按最近一条展示，历史条目保留。不同标包可能同名，名称变更也可能重复。部分明显混合或疑似重复项不计金额，合计仅为意向表列值，含已出公告项目和部分多年服务，不宜推算市场规模。

## 历史周期

[逐条明细](data/benchmark.csv)含两个来源链接。四川公开索引搜索“医院”“卫生健康”，按名称关键词分类，取 2026-04-01 至 08-31 首见候选，跟踪到 12-24。匹配同单位、同名且意向日及以后的最早可见招标、磋商等公告，排除可识别的更正、重招、结果公告。间隔为两个日期的自然日差。服务类是按名称且按规则优先级划分，非官方分类。种子样本固定，日常刷新不会重算基准。

|样本|数量|中位天数|
|---|---:|---:|
|已匹配|287 / 444|64|
|其中两端预算相同且有值|269|63|
|其中运维与技术服务|47|53|

匹配组中 25 条少于 30 天，60 条为 30–45 天，49 条为 46–60 天，74 条为 61–90 天，79 条超过 90 天。未匹配的 157 条可能延期、取消、更名、拆包或缺失。间隔短可能有更早版本或例外，不能仅凭此判断违规。统计不能直接推及重庆、云南或全部采购。[财政部通知](https://www.mof.gov.cn/zcsjtsgb/gfxwj/202003/t20200302_3583764.htm) · [采购活动开始节点](https://www.jiangmen.gov.cn/gzhd/zhzw/content/post_3504203.html)

## 运行

Python 3.9+ 和 curl，无须 API 密钥。在仓库根目录执行 `python3 sync.py`、`python3 verify.py`，再用 `python3 -m http.server 8080 --bind 127.0.0.1` 预览。数据库视图 monitor 汇总当前项目，disclosures 保存分项，history 保存采集到的版本。若云端读取遇阻，命令 `python3 sync.py --failed` 仅补查北京时间当日未成功的来源。验证后执行 `python3 weekly.py` 生成七日清单。用于增量匹配的公开数据在 data/ledger.json、data/tenders.json。发布目录仅复制网页、项目 JSON、数据库、滚动清单与周期 CSV。

## 正式采购与重点项目

[正式公告](https://buyler1217-star.github.io/med-procurement-monitor/#formal) · [标段](https://buyler1217-star.github.io/med-procurement-monitor/#lots) · [分区重点看板](https://buyler1217-star.github.io/med-procurement-monitor/#focus)

2026-12-25 起独立展示正式公告。SQLite 的 notices 表按公告链接保留重招，lots 表按公告和包号保存已核信息。金额均以万元计。四档以 500、1000、2000 为分界，等于边界归入较高一档。项目列表按项目预算筛选，标段按包预算或最高限价筛选，未知单列。重点看板同时列出预算达到 1000 万元的意向和正式公告，可能重叠，不能相加。
公开索引常缺采购包明细。data/package_review.json 补录已核实的包号及部分云南公告，程序另识别标题中明确标注的单一包号。未取得包额的记录不分摊项目总额。更正按同单位及项目名或编号关联，重招、延期、终止和中标请核对原网。无更正标记不保证未变更。截止日未过按数据生成日比较，不能推断仍可报名。云南首页抽样以外的历史正式公告为人工补录。
