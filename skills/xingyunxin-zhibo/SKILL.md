---
name: xingyunxin-zhibo
display_name: "幸运鑫直播"
display_name_en: "Xingyunxin Livestream"
description: "直播四合一，由 AI幸运鑫 提供。竞品直播间拆解、直播策划脚本、直播周报复盘、直播话术合规审核四大模块合一：拆对标直播间打法、从起号定位到整场脚本、数据周报复盘保本ROI、逐句合规审核给替换说法。当用户做抖音直播带货、拆竞品、写脚本、看数据复盘或查话术违规时使用。"
description_zh: "由 AI幸运鑫 提供。直播四合一：竞品拆解、策划脚本、周报复盘、合规审核，一个技能全搞定。"
description_en: "By AI Xingyunxin. Four-in-one livestream toolkit: competitor teardown, planning & scripts, weekly review, and compliance check."
examples_zh:
  - "用幸运鑫直播，拆一下这个对标直播间的逐字稿"
  - "用幸运鑫直播，帮我排今晚整场直播脚本"
  - "用幸运鑫直播，看这周数据为什么掉了"
examples_en:
  - "Use Xingyunxin Livestream to tear down this competitor livestream transcript"
  - "Use Xingyunxin Livestream to plan tonight's full livestream script"
  - "Use Xingyunxin Livestream to find why this week's numbers dropped"
version: "1.2.0"
author: "AI幸运鑫"
---

# 幸运鑫直播（四合一）

by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

一个入口，四大模块。先判断用户要解决哪一件事，读对应模块文件，按模块流程执行；跨模块需求按顺序串联（如先拆竞品→再写脚本→开播前合规审核→播后复盘）。

## 模块路由

| 用户需求 | 模块 | 文件 |
|---|---|---|
| 拆对标直播间、学开场留人憋单逼单打法、话术改写 | 竞品直播间拆解 | `modules/01-competitor-teardown/SKILL.md` |
| 起号定位、排品定价、整场流程与单品话术、主播培训 | 直播策划脚本 | `modules/02-planner-script/SKILL.md` |
| 周报复盘、保本ROI、流量漏斗、下周先改哪里 | 直播周报复盘 | `modules/03-weekly-review/SKILL.md` |
| 查话术违规、极限词功效词、限流封号风险、替换说法 | 话术合规审核 | `modules/04-compliance-check/SKILL.md` |

## 执行规矩

1. 每个模块自带 references/templates/examples，执行时一并读取对应模块目录下的配套文件。
2. 只产出可直接照着做的内容：拆解表、场次脚本、复盘动作、合规替换表。播不播、投不投由用户决定。
3. 缺关键资料（品类、客单、账号阶段、数据截图）先问清再出方案，不编造数据与效果承诺。
4. 合规红线：不建议照学违规打法，拆解与脚本产出默认过合规审核模块口径。
