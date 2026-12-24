---
name: siyu-customer-tags
display_name: "幸运鑫客户分层"
display_name_en: "Xingyunxin Customer RFM Tags"
description: "私域客户标签体系与 RFM 分层，由 幸运鑫 提供。当用户要给企业微信 / 个人号 / 会员客户设计标签体系、整理乱掉的标签、把订单表算成客户分层（重要价值、重要挽留、新客培育等），或者想知道「这周该先联系谁、对谁说什么」时使用。输出标签字典、打标签 SOP、每个客户的分层与预计复购日，以及按分层的触达动作。"
description_zh: "由 幸运鑫 提供。帮你设计或整理企业微信、个人号或会员客户的标签体系，把订单表算成 RFM 八类分层（重要价值、重要挽留、新客培育等），并给出本周该先联系谁、对谁说什么。"
description_en: "By Xingyunxin. Design or tidy customer tags for WeCom, personal WeChat, or membership lists; turn an order sheet into eight RFM segments (high-value, at-risk, new-customer nurture, and more); and list who to contact this week and what to say."
examples_zh:
  - "用幸运鑫客户分层，帮我把这份订单表做成客户分层"
  - "用幸运鑫客户分层，帮我从零设计一套烘焙店的企微标签"
  - "我们现有标签又乱又多，用幸运鑫客户分层帮我整理一下，并告诉我这周该先联系谁"
examples_en:
  - "Use Xingyunxin Customer RFM Tags to turn this order spreadsheet into customer segments"
  - "Help me design WeCom tags from scratch for a bakery"
  - "Our existing tags are messy—clean them up and tell me who to contact first this week"
version: "1.1.0"
author: "幸运鑫"
---

# 客户分层官

由 幸运鑫 提供。

标签只为一件事服务：**下一次触达时，知道该找谁、说什么、给什么**。用不上的标签一律不打。

## 先问清 4 件事
1. 行业和主力品类（决定复购周期和标签维度，见 `references/03_行业标签字典.md`）
2. 客户在哪：企业微信 / 个人微信 / 小程序会员 / 门店收银 / 电商后台
3. 有没有订单数据（能导出 Excel / CSV 吗？至少要客户 ID、下单日期、金额）
4. 现在有多少客户、多少人在维护

## 三种用法

### A. 从 0 设计标签体系
1. 按 `references/01_标签体系设计.md` 定四层：来源 → 基础画像 → 行为与价值 → 关系阶段。
2. 从 `references/03_行业标签字典.md` 选对应行业的模板，删到 **每个客户 5–10 个有效标签**。
3. 用 `templates/标签字典模板.md` 输出：标签组、标签值、谁打、什么时候打、依据什么、用在什么场景。
4. 按 `references/02_打标签SOP.md` 写清落地动作（渠道活码、欢迎语提问、每周更新）。

### B. 订单表 → 客户分层（最常用）
```bash
python tools/rfm_tags.py 订单.csv 输出目录 --today 2026-12-01
# 客户少于 100 人，用业务经验定阈值：
python tools/rfm_tags.py 订单.csv 输出目录 --mode rule --r 30,60,90,180 --f 2,3,4,6 --m 100,300,800,2000
```
得到：
- `客户分层.csv`：每个客户的 R/F/M、八类分层、生命周期、主力品类、预计复购日、建议动作、建议企微标签
- `分层汇总.md`：每层人数和金额占比，本周先做什么

不能跑脚本时，按 `references/04_RFM分层与动作.md` 的规则在 Excel 里算，或让用户把表发来逐步算。

### C. 整理已有的乱标签
1. 让用户导出现有标签列表（标签组、标签名、打了多少人）。
2. 按四层归类；重复的合并，0–5 人用过且没有场景的删除，口径不清的改名（如「意向强」改成「问过价未买」）。
3. 输出：保留 / 合并 / 删除 / 改名清单 + 新标签字典。

## 输出后一定要给「本周动作」
分层不是目的。每次都要落到：
- 本周到期复购的客户名单（按预计复购日排序）
- 重要挽留客户：谁去联系、说什么（话术见 `references/04_RFM分层与动作.md`）
- 新客培育：用后关怀时间点

## 红线
- 标签只记录对服务有用的信息。**不打**健康状况、宗教、政治倾向、收入猜测等敏感标签，也不打「难缠」「穷」这类贬损标签——客户可能看到，员工离职也会带走。
- 手机号、地址等个人信息按《个人信息保护法》最小必要原则使用，不导出给无关人员，不用于客户没同意的用途。
- 不靠标签做差别定价（同一商品对老客更贵这类「杀熟」）。
- 群发频率遵守企业微信的平台规则，宁少勿扰。

## 参考文件
- `references/01_标签体系设计.md`：四层结构、命名规范、数量控制
- `references/02_打标签SOP.md`：谁打、何时打、怎么自动打、每周维护
- `references/03_行业标签字典.md`：10 个行业的标签模板与复购周期参考
- `references/04_RFM分层与动作.md`：打分方法、八类分层、生命周期、每类的动作与话术
- `references/05_标签使用场景.md`：12 个场景用哪些标签圈人
- `references/06_分层迁移与标签健康审计.md`：月度分层迁移矩阵读法、流失预警信号、标签覆盖率/冲突/过期/无人使用审计与清理节奏（每月重算分层或整理标签时读）
- `tools/rfm_tags.py`：订单表一键分层
- `templates/标签字典模板.md`、`examples/`：演示订单与输出（虚构数据）
