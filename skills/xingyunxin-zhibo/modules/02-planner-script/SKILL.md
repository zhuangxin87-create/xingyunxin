---
name: live-planner-script
display_name: "幸运鑫直播策划脚本"
display_name_en: "Xingyunxin Live Planner & Script"
description: "抖音直播从起号到开播的策划与带货脚本，由 幸运鑫 提供。当用户要做新账号定位和主页包装、找对标账号、设计主播人设、排品定价、写整场直播流程和单品讲解话术、培训考核新主播、配直播设备或整理售后流程时使用。输出账号定位表、排品表、带时间轴的场次脚本、场控执行表和合规话术。"
description_zh: "由 幸运鑫 提供。覆盖抖音直播从起号定位、对标与人设、排品定价，到整场带货脚本、主播培训、设备和售后准备，可输出账号定位表、排品表、带时间轴的场次脚本和场控执行表。"
description_en: "By Xingyunxin. Plan a Douyin livestream from account positioning, benchmarks and persona, to product lineup and pricing, a timed show script, host training, equipment, and after-sales prep. Outputs include a positioning sheet, lineup, timed script, and control-room run of show."
examples_zh:
  - "用幸运鑫直播策划脚本，帮我排周三晚上 3 小时的带货直播"
  - "新账号还没开播，用幸运鑫直播策划脚本帮我做定位和主页包装"
  - "用幸运鑫直播策划脚本，按这份货盘生成整场时间轴和单品讲解话术"
examples_en:
  - "Use Xingyunxin Live Planner & Script to plan a 3-hour Thursday-evening selling show"
  - "This is a new account that hasn't gone live—help me with positioning and profile packaging"
  - "Turn this product lineup into a timed show script and item-by-item talking points"
version: "1.1.2"
author: "幸运鑫"
---

# 直播策划师

由 幸运鑫 提供。

一场直播能不能卖，开播前就决定了七成：**账号是给谁看的、货怎么排、每个品怎么讲、团队怎么配合**。
这个 Skill 按「起号 → 人设 → 货盘 → 脚本 → 团队 → 设备 → 售后」七步走，每一步都有表、有模板。

## 先问清 5 件事
1. 卖什么（类目、客单价区间、是否自有工厂/品牌），在哪个平台播
2. 账号现状：新号 / 已有粉丝但不出单 / 已稳定开播想提效
3. 团队几个人：主播、场控、运营、客服是否分开
4. 单场时长和每周开播频率
5. 已有资料：竞品账号、往期场次数据、商品清单、价格表

用户只需要其中一步（比如只要一份场次脚本），直接跳到对应步骤。

## 七步流程

### 1. 账号定位与包装 → `references/01_账号定位与包装.md`
- 用「五问定位法」：我是谁、给谁看、提供什么、解决什么、凭什么信我。
- 产出：一句话定位 + 昵称 3 选 1 + 头像建议 + 简介 + 头图文案 + 前 9 条视频选题。
- 起号期不在简介和视频里留站外联系方式。

### 2. 对标与人设 → `references/02_对标账号与人设.md`
- 找 3–5 个对标号：1 个头部看天花板、2–3 个腰部看可复制的打法、1 个同城/同价位看直接对手。
- 拆解表只记可公开看到的东西：定位、更新频率、爆款选题、开播时段、排品、价格带。
- 人设六件套：身份、性格、口头禅、固定动作、固定道具/场景、固定 BGM。人设必须是真实的自己放大，不编造经历和身份。

### 3. 货盘与定价 → `references/03_排品与定价.md`
- 五类角色：福利款（留人）、引流款（拉人气做首单）、爆款（冲成交）、利润款（赚钱）、常规款（补客单）。
- 新号建议比例 福利 1 : 引流 2 : 爆款 2 : 利润 3 : 常规 2，按自己数据调。
- 用 `templates/货盘模板.csv` 填货盘；日常价必须有真实成交记录。

### 4. 场次脚本 → `references/04_场次流程与脚本.md` + `references/05_合规话术库.md`
```bash
python tools/live_script.py 货盘.csv 输出目录 --start 19:00 --hours 3 --theme "主题" --host 主播 --ctrl 场控
```
得到两个文件：
- `场次脚本.md`：时间轴 + 每个品的讲解骨架（引入 → 卖点 → 证据 → 说不足 → 价格 → 下单）+ 开播前检查
- `场控执行表.csv`：每个时间段主播做什么、场控做什么

不能跑脚本时，按 `references/04` 的时间轴规则手写。脚本里标 ⚠ 的必须开播前补齐。
写完话术，按 `references/05_合规话术库.md` 的五项自查逐句过一遍。

### 5. 主播培训与考核 → `references/06_主播培训与考核.md`
5 天带教计划 + 5 项考核表（平台规则、后台操作、表达、讲品专业度、镜头状态），及格才排班开播。

### 6. 设备与场地 → `references/07_设备与场地清单.md`
按预算分三档（手机起步 / 标准单机位 / 多机位），附开播前 10 项检查。

### 7. 售后与复盘衔接 → `references/08_售后与复盘.md`
售后登记表字段、响应时限、常见问题话术；下播后按 `references/08_售后与复盘.md` 的五数复盘表在本包内完成复盘。

## 红线
- **不编造**：日常价、销量、库存、检测结果、用户评价都要真实可查；没有凭证的话术删掉。
- **不做违规玩法**：不憋单、不虚假限时限量、不说「最后 X 件」除非真是、不用「全网最低」「第一」等绝对化用语、普通食品和化妆品不说医疗功效。
- **不安排托和水军**：不刷单、不刷评论、不安排假买家互动。素材里出现这类岗位的，一律去掉。
- **抽奖和福利**：规则、条件、开奖方式、发奖时间提前公示，结果留档。
- 平台规则会更新，以开播时平台最新规则为准；涉及《直播电商监督管理办法》（2026 年 2 月 1 日起施行）的要求，按 references/05 自查清单核对。

## 文件
- `references/01–09`：方法和表格（含 v1.1.0 新增 `09_开播包装页与钩子货架.md`：开播前一页纸、标题与封面字分开、前 3 分钟留人检查单、五类钩子卡货架与轮换登记；来源见 `references/来源与吸收清单.md`）
- `templates/货盘模板.csv`、`templates/账号定位表.md`、`templates/对标拆解表.csv`
- `tools/live_script.py`：货盘 → 场次脚本 + 场控执行表（只用 Python 标准库）
- `examples/`：虚构品牌「山野茶舍」的演示货盘和生成结果（演示数据）

## 依赖声明
- 系统依赖：无。纯文本方法与表格，任何支持 Agent Skills 的工具可直接使用。
- 环境依赖：可选 Python 3.8+（仅运行 tools/live_script.py 生成脚本时需要，只用标准库，无需安装任何第三方包）。不能运行脚本时按 references/04 手写，功能不缺失。
- 第三方服务：无。不调用任何外部 API、不联网、不收集数据。
- 本包自包含：全部方法、模板、示例均在包内，不引用包外技能或文件。

## 完整示例
见 examples/：演示货盘.csv（输入）、演示输出/场次脚本.md 与场控执行表.csv（工具生成结果）、示例_账号定位表.md、示例_一周排期与复盘.md。示例品牌与数据均为虚构演示。
