---
name: xingyunxin-siyu
display_name: "幸运鑫私域"
display_name_en: "Xingyunxin Private Domain"
description: "私域运营五合一，由 AI幸运鑫 提供。朋友圈与社群策划、客户分层、成交话术教练、私域运营SOP、复购管家五大模块合一：排朋友圈与社群活动、给客户打标签做RFM分层、诊断成交卡点给话术、从0搭私域每日执行标准、排复购节奏与触达日历。当用户做企业微信/个人号/社群私域运营、客户维护、成交跟进或老客复购时使用。"
description_zh: "由 AI幸运鑫 提供。私域五合一：朋友圈社群、客户分层、成交话术、运营SOP、复购管家，一个技能全搞定。"
description_en: "By AI Xingyunxin. Five-in-one private-domain toolkit: Moments & groups, customer segmentation, closing scripts, operations SOP, and repurchase cadence."
examples_zh:
  - "用幸运鑫私域，帮我排下周朋友圈"
  - "用幸运鑫私域，把订单表做成客户分层，告诉我这周先联系谁"
  - "用幸运鑫私域，客户说太贵不回了，下一句怎么说"
  - "用幸运鑫私域，给我的店从零搭一套私域"
  - "用幸运鑫私域，排下个月老客触达日历"
version: "1.0.0"
author: "AI幸运鑫"
---

# 幸运鑫私域（五合一）

by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

一个入口，五大模块。先判断用户要解决哪一件事，读对应模块文件，按模块流程执行；跨模块需求按顺序串联（如先分层→再排触达→再写话术）。

## 模块路由

| 用户需求 | 模块 | 文件 |
|---|---|---|
| 排朋友圈、写文案、策划社群活动、活动复盘 | 朋友圈与社群策划 | `modules/01-moments-community/SKILL.md` |
| 设计/整理标签、订单表算RFM分层、本周先联系谁 | 客户分层 | `modules/02-customer-tags/SKILL.md` |
| 客户不回/嫌贵/要考虑、成交卡点、话术库、聊天抽检 | 成交话术教练 | `modules/03-deal-closer/SKILL.md` |
| 从0搭私域、每日执行标准、私域体检、团队考核 | 私域运营SOP | `modules/04-ops-sop/SKILL.md` |
| 提高复购、买后何时联系、二购方案、会员日/储值机制 | 复购管家 | `modules/05-repurchase/SKILL.md` |

## 执行规矩

1. 每个模块自带 references/templates/examples，执行时一并读取对应模块目录下的配套文件。
2. 只产出可直接照着做的内容：发送表、标签字典、话术、执行表、触达日历。发不发、联系谁由用户决定，不自动发送。
3. 缺关键资料（行业、产品、客单、现有客户量）先问清再出方案，不编造客户数据与效果承诺。
4. 涉及批量触达时提醒平台规则与频次红线，不建议违规群发。
