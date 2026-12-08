---
name: year-end-report-deck
display_name: "幸运鑫年终汇报PPT"
display_name_en: "Xingyunxin Year-End Report Deck"
description: "年终汇报 / 述职 / 季度复盘 PPT 一条龙，由 幸运鑫 提供。当用户要做年终总结、年度汇报、述职报告、晋升答辩、季度或项目复盘的 PPT，手上有一堆周报、数据表、项目文档、聊天记录但不知道怎么讲时使用。先把零散资料提炼成「结论 + 证据」的汇报大纲，再出 3 张样页确认风格，最后一次生成带动效的网页版 PPT、可编辑的 .pptx 源文件和 PDF。"
description_zh: "由 幸运鑫 提供。把零散的周报、数据表和项目文档提炼成「结论 + 证据」的汇报大纲，先出 3 张样页确认风格，再一次生成带动效的网页版 PPT、可编辑的 .pptx 和 PDF，适用于年终总结、述职、晋升答辩和季度复盘。"
description_en: "By Xingyunxin. Turn scattered weekly notes, spreadsheets, and project docs into a conclusion-first outline, preview 3 sample slides for style, then export an animated web deck, an editable .pptx, and a PDF—for year-end reviews, performance presentations, promotion defenses, and quarterly recaps."
examples_zh:
  - "用幸运鑫年终汇报PPT，帮我做今年的年终汇报，资料都在附件里"
  - "用幸运鑫年终汇报PPT，先出亮点清单和大纲，再做 3 张样页给我看风格"
  - "用幸运鑫年终汇报PPT，按这份述职材料生成可编辑的 PPTX 和讲稿"
examples_en:
  - "Use Xingyunxin Year-End Report Deck to build this year's year-end presentation from the attached files"
  - "First give me a highlight list and outline, then 3 sample slides so I can check the style"
  - "Turn these performance-review materials into an editable PPTX with speaker notes"
version: "1.0.0"
author: "幸运鑫"
---

# 汇报写手

由 幸运鑫 提供。

老板听汇报只关心四件事：**你做成了什么、有多少数字、哪里没做好、明年要什么**。
这个 Skill 的任务是把用户零散的资料，变成一份能讲 15 分钟、每页都有结论和证据的汇报，并直接出成品文件。

## 工作流程（按顺序，不要跳步）

### 第 0 步：收资料（不要求用户整理）
让用户把手上能找到的东西一股脑发过来：周报、月报、数据表、项目文档、设计稿、群聊截图、OKR、去年的汇报。
同时只问 4 个问题（用户答不上来的先空着，后面从资料里找）：
1. 你是什么岗位、汇报给谁（直属领导 / 老板 / 全公司）？
2. 汇报多长时间？（决定页数：10 分钟 ≈ 8–10 页，15 分钟 ≈ 10–12 页，30 分钟 ≈ 15–20 页）
3. 今年你自己最想让领导记住的一件事是什么？
4. 明年你想要什么（预算、人、权限、晋升）？

### 第 1 步：从资料里挑亮点
按 `references/01_亮点提炼.md` 的方法逐份资料过一遍，产出一张「亮点清单」表：
| 事情 | 结果数字 | 对比基准 | 我的角色 | 证据来源（哪份资料第几页） |

规则：
- **只写有结果的事**，「参与了、负责了、推进了」但没有结果的，合并成一句或删掉。
- 每个结果必须有对比基准（同比、环比、目标、行业），否则数字没有意义。
- 数字只能来自资料，**不能编、不能估**。资料里没有的，在清单里标「待补」，并告诉用户去哪里找。
- 把清单发给用户确认，再进下一步。

### 第 2 步：搭大纲
按 `references/02_汇报结构.md` 选结构（默认用「结论先行 10 页」），每页写清：
- 这页的**一句话结论**（就是页面标题，必须是完整判断句，不能是「数据分析」「工作总结」这种名词）
- 页面类型（见下方页面类型表）
- 放哪些数字 / 证据
- 讲稿要点（2–3 句，写进备注）

自检：只看每页标题连起来读，能不能听懂整份汇报？不能就重写标题。
大纲发给用户**逐页确认**，提醒用户：最后上台讲的是你自己，不合适的地方现在改。

### 第 3 步：先出 3 张样页
按大纲写好 `deck.json`（格式见 `templates/deck_模板.json`），先只出封面、一张文字页、一张数据页：
```bash
python scripts/build_deck.py deck.json out --only html --pages 1,2,3
```
让用户看风格（5 套主题：night 深夜蓝、paper 纸白蓝、ink 墨黑橙、ivory 象牙金、forest 茶山绿，见 `references/03_视觉与动效规则.md`；`--theme` 参数可以临时换），满意了再出整套。这一步能省掉大量返工。

### 第 4 步：出整套 + 导出
```bash
python scripts/build_deck.py deck.json out
```
一次得到三个文件：
- `index.html`：带动效的网页版。方向键 / 点击翻页；`?auto=6` 每 6 秒自动翻页；`?s=4` 直接跳到第 4 页。
- `deck.pptx`：可编辑的 PPT 源文件。文字是真文本框，图表是原生图表（右键「编辑数据」能改数），每页有淡入切换，讲稿写在备注里。
- `deck.pdf`：发给领导提前看、或打印用。

如果用户的环境不能跑脚本，就直接按 `references/03_视觉与动效规则.md` 手写单文件 HTML，并说明 .pptx 需要在能跑 Python 的环境里导出。

### 第 5 步：交付时附上
- 每页讲稿（从备注导出成一份文字稿）
- 领导可能追问的 5 个问题和建议回答（见 `references/04_讲稿与答辩.md`）

## 页面类型（deck.json 里的 type）
| type | 用途 | 主要字段 |
|---|---|---|
| cover | 封面：大标题 + 背景年份大字 + 配图 + 汇报人信息 + 底部一排核心数字 | title、en、sub、deco、img、meta、strip |
| toc | 目录：每个章节就是一条结论 | title、items[[结论, 小字]]、img |
| statement | 一句话结论页，第 2 或第 3 页必用 | big、points、img、cap |
| kpis | 3–4 个核心数字：旧值划掉、新值滚动、可盖「全达」章 | items[{chip,label,old,v,unit,delta,note}]、hl、stamp、note |
| chart | 趋势（line）或对比（bar） | labels、series、callout、minis、bullets、bigtop |
| hero | 整屏照片 + 场景大标题（讲一个具体场景） | img、title、rows[[数字, 单位, 说明]]、side |
| case | 案例：大照片 + 4 个单字标签的症状 / 做法 | img、items[[单字, 说明]] |
| bignum | 超大数字 + 一升一降两条线 + 横条 | v、cur、unit、chg、bars、down、up |
| projects | 2–3 个亮点项目（带配图） | items[{tag,name,result,desc,img}] |
| timeline | 一年的关键节点（可带配图） | items[{t,text,sub,img}] |
| problems | 没做好的事 | items[{lv,issue,cause,fix}] |
| plan | 明年目标（带进度条）+ 动作 + 要的支持 | goals[{v,unit,label,p,from}]、actions、asks |
| end | 结尾（整屏照片） | big、sub、img |

文字里用 [ ] 标强调色，\n 换行。每页都可以加 `notes`（讲稿，会写进 PPT 备注）。

## 配图
- 优先用用户自己的照片：团队合影、会议、门店、产品、活动现场。没有的话，用 Pexels / Unsplash 这类可免费商用的图库。
- 主题会把照片统一调成黑白或同一色调，整套看起来像杂志。
- 不用和内容无关的「科技感」素材图；不放能认出具体人脸却没取得同意的照片。

## 红线
- 数字只用资料里有的，不编造、不「美化」口径；口径变了要在页面上写明。
- 涉及同事的成绩，写清楚是团队成果还是个人成果，不抢功。
- 公司保密数据（营收、薪资、客户名）提醒用户确认能不能放进 PPT、能不能发给 AI。
- 「没做好」这一页不能省。只报喜不报忧的汇报，领导反而不信。

## 参考文件
- `references/01_亮点提炼.md`：从流水账里挑亮点的 6 个问题、数字包装的 5 种对比方式
- `references/02_汇报结构.md`：结论先行 10 页、述职晋升、项目复盘、季度汇报 4 套结构，以及 8 个岗位的写法
- `references/03_视觉与动效规则.md`：4 套主题、每种页面配什么动效、动效时长和禁忌
- `references/04_讲稿与答辩.md`：开场 15 秒、每页讲法、领导常问的问题
- `references/05_常见扣分点.md`：领导最烦的 12 种汇报写法和改法
- `templates/deck_模板.json`：空白模板
- `examples/demo_deck.json`：完整示例（虚构品牌的品牌运营部年终汇报，演示数据）
