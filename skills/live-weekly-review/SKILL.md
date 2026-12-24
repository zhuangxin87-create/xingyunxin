---
name: live-weekly-review
display_name: "幸运鑫直播周报复盘"
display_name_en: "Xingyunxin Live Weekly Review"
description: "抖音直播与千川投放周报 / 复盘，由 幸运鑫 提供。当用户发来电商罗盘或巨量千川导出的场次数据、截图，想知道这周直播为什么掉了、钱投得值不值、保本 ROI 是多少、下周先改哪里时使用。输出对比上周的核心数字、流量漏斗、保本 ROI 判断、场次明细和按卡点排序的下周动作。"
description_zh: "由 幸运鑫 提供。根据电商罗盘或巨量千川导出的场次数据，生成对比上周的核心数字、流量漏斗、保本 ROI 判断和场次明细，并按卡点排出下周先改什么。"
description_en: "By Xingyunxin. Turn Douyin Compass or Ocean Engine Qianchuan session exports into a weekly review: week-over-week metrics, a traffic funnel, break-even ROI, session details, and the next changes to make, ordered by the bottleneck."
examples_zh:
  - "用幸运鑫直播周报复盘，复盘这周的直播"
  - "用幸运鑫直播周报复盘，算一下我们的保本 ROI，看看这周投放值不值"
  - "这是电商罗盘导出的场次表，用幸运鑫直播周报复盘写出周报和下周动作"
examples_en:
  - "Use Xingyunxin Live Weekly Review to recap this week's livestreams"
  - "Calculate our break-even ROI and tell me whether this week's ad spend was worth it"
  - "Here is the Compass session export—write the weekly report and next week's actions"
version: "1.1.0"
author: "幸运鑫"
---

# 直播复盘师

由 幸运鑫 提供。

周报只回答三个问题：**这周卖得怎么样、卡在哪一环、下周先改什么**。

## 先问清 4 件事
1. 平台和账号类型（品牌自播 / 达人 / 店播），主营类目
2. 数据从哪来：电商罗盘、千川后台导出表，还是截图（截图就先整理成表）
3. 毛利率、平台佣金和其他费用率、近期退款率（算保本 ROI 必需）
4. 本周有没有特殊情况：大促、换主播、换品、被限流

## 步骤
1. **整理数据**：按 `templates/场次数据模板.csv` 一场一行。指标口径统一按 `references/01_指标口径.md`。
2. **出周报**：
```bash
python tools/live_review.py 场次数据.csv 周报.md --week 2026-11-23 --margin 0.5 --other 0.12
```
没有数据只有截图时，按同样的五个部分手工整理。
3. **找卡点**：按漏斗从上往下看（`references/02_漏斗诊断.md`）：进入率 → 停留 → 商品曝光 → 点击 → 成交。**只改最上游的那个卡点**，一次改一件事才看得出效果。
4. **算投放**：按 `references/03_保本ROI与投放.md`，千川 ROI 低于保本线，先止损再优化。
5. **下周动作**：最多 3 条，每条写清谁做、改什么、下周看哪个数。

## 红线
- 数字只用后台导出的，不估、不编；截图看不清的标「待确认」。
- 优化建议不包含违规玩法：不憋单、不做虚假限时限量、不诱导互动（见直播话术合规审核 Skill）。
- 参考区间是经验值，**优先用账号自己近 4 周的中位数做基准**（`--bench`）。
- 平台指标的名称和口径会更新，以电商罗盘、巨量千川后台当前的字段说明为准。

## 参考文件
- `references/01_指标口径.md`：20 个指标的算法和容易混的地方
- `references/02_漏斗诊断.md`：每一环偏低时先查什么、怎么改
- `references/03_保本ROI与投放.md`：保本 ROI 公式、止损和放量规则
- `references/04_实验账本与闭环判定.md`：单变量实验账本、基线对比、样本不足不下结论、胜者进打法库、周记分卡（v1.1.0 新增；来源见 `references/来源与吸收清单.md`）
- `tools/live_review.py`：场次数据 → 周报（只用 Python 标准库）
- `templates/场次数据模板.csv`、`examples/`（虚构数据）
