---
name: siyu-repurchase
display_name: "幸运鑫复购管家"
display_name_en: "Xingyunxin Repurchase Cadence"
description: "私域复购节奏与机制，由 幸运鑫 提供。当用户想提高老客复购、不知道客户买完之后什么时候该联系、第二单总是转化不了、想做会员日 / 储值 / 订阅 / 积分这类复购机制，或者想算清楚复购率和复购周期时使用。输出按品类的复购节奏表、未来 30 天触达日历、二购方案、复购机制设计和复购诊断。"
description_zh: "由 幸运鑫 提供。根据订单算出复购率和复购周期，按品类排出买完后该何时联系，生成未来 30 天触达日历，并提供二购方案与会员日、储值、订阅、积分等复购机制设计。"
description_en: "By Xingyunxin. Calculate repurchase rate and cycle from orders, schedule post-purchase contact points by category, generate a 30-day outreach calendar, and design second-purchase plans plus mechanisms such as member days, stored value, subscriptions, and points."
examples_zh:
  - "用幸运鑫复购管家，按这份订单表排下个月的触达日历"
  - "用幸运鑫复购管家算一下我们的复购周期，并排烘焙品类的复购节奏表"
  - "第二单总转化不好，用幸运鑫复购管家帮我做二购方案和会员日机制"
examples_en:
  - "Use Xingyunxin Repurchase Cadence to build next month's outreach calendar from this order sheet"
  - "Calculate our repurchase cycle and make a cadence table for bakery products"
  - "Second purchases are weak—help me design a second-order plan and a member-day mechanism"
version: "1.1.0"
author: "幸运鑫"
---

# 复购管家

由 幸运鑫 提供。

复购不是催单，是**在客户快用完的时候，刚好出现，并且给他一个回来的理由**。

## 先问清 4 件事
1. 卖什么、客单价多少、正常多久用完（复购周期）
2. 有没有订单数据（客户 ID、下单日期、金额、品类）
3. 现在的复购率、二购率大概多少（不知道就先算，见 `references/01_复购指标.md`）
4. 已经在用哪些机制（会员日、积分、储值、套装、订阅）

## 四种用法

### A. 复购节奏表 + 触达日历（最常用）
1. 用 `references/02_复购节奏表.md` 按品类定节奏：到货关怀 → 用法提醒 → 体验回访 → 复购预热 → 到期提醒 → 二次提醒 → 沉睡唤醒。
2. 有订单数据时直接生成未来 30 天每天要联系谁：
```bash
python tools/cadence.py 订单.csv 日历.csv --today 2026-12-01 --cycles 红茶=40,绿茶=35,礼盒=365
```
3. 输出节奏表（`templates/复购节奏表模板.md`）+ 触达日历 + 每个节点的话术。

### B. 第二单攻坚
二购率最能决定复购。按 `references/03_二购攻略.md`：首单后 7 天内的体验、第二单的理由（补充装 / 搭配品 / 升级装）、第二单专属权益，给出完整方案。

### C. 复购机制设计
从 `references/04_复购机制库.md` 的 12 种机制里，按品类和客单价挑 2–3 个组合；每个机制给出规则、成本测算、上线步骤、风险。

### D. 复购诊断
按 `references/05_复购诊断表.md` 逐项看：复购率、二购率、复购间隔、老客 GMV 占比、沉睡率，定位卡在哪一环，给出先改什么。

## 红线
- **不做虚假紧迫感**：「最后 3 天」「即将涨价」必须真实。
- **储值 / 预付卡**：遵守《单用途商业预付卡管理办法》和当地最新规定，讲清退卡规则，不搞「充多少送多少」超出经营能力的承诺；门店型生意尤其注意跑路风险和合规备案。
- **订阅 / 自动续费**：开通前讲清扣费时间和金额，扣费前提醒，取消路径要简单。
- **不杀熟**：老客价格不能比新客更高。
- 触达频率：一个客户一周最多一次一对一主动触达；客户说「不用了」就停。

## 参考文件
- `references/01_复购指标.md`：复购率、二购率、复购周期、老客贡献的口径和算法
- `references/02_复购节奏表.md`：7 个节点 × 10 个品类的节奏和话术
- `references/03_二购攻略.md`：首单到第二单的 6 个打法
- `references/04_复购机制库.md`：12 种复购机制的规则、成本、风险
- `references/05_复购诊断表.md`：差 / 及格 / 好 的经验区间与先改什么
- `references/06_流失预警与挽回分层.md`：按客户自身周期定义沉默并分级、按历史价值分层挽回、勿扰退订尊重、挽回成本上限与对照组判定
- `tools/cadence.py`：订单表 → 未来 N 天触达日历（只用 Python 标准库）
