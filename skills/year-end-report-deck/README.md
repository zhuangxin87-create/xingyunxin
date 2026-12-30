# 汇报写手

> **一堆周报数据，不知道年终汇报怎么讲？**

![演示动画](assets/demo.gif)

- **给谁用**：要述职/晋升/年终汇报的职场人
- **30秒上手**：装好后直接说「把周报发给AI，说：帮我做年终汇报PPT」
- **用之前**：对着空白PPT发呆，流水账没结论
- **用之后**：结论+证据大纲→3张样页定风格→网页PPT+可编辑源文件+PDF

免费开源 · by AI幸运鑫 · 专注AI工具实测和品牌AI商业应用

---

> 一堆周报和数据，变成能讲 15 分钟的年终汇报 PPT。

把一堆零散的周报、数据表、项目文档，变成一份「结论先行」的年终汇报，并一次导出：
- 带动效的网页版 PPT（数字滚动、折线一笔画出、柱子长出、时间轴推进）
- 可编辑的 .pptx 源文件（真文本框 + 原生图表，讲稿写在备注里）
- PDF

适用：年终总结、年度汇报、述职、晋升答辩、季度复盘、项目复盘。

## 安装
优先在 WorkBuddy 开放平台或技能市场安装本技能，安装后即可在对话中调用。也可把整个 `year-end-report-deck` 文件夹放进 skills 目录，或在 Claude、Claude Code、Codex 等支持 Agent Skills 的工具中上传本压缩包。文件夹地址：https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/year-end-report-deck。

导出需要：`pip install python-pptx playwright pillow && playwright install chromium`

## 用法
1. 在 WorkBuddy 对话里说：「用幸运鑫年终汇报PPT，帮我做今年的年终汇报」，把资料发给它。也可在 Claude、Codex 等兼容工具中同样调用。
2. 它会先给你一张亮点清单和逐页大纲，你确认。
3. 先出 3 张样页看风格，满意再出整套。
4. 拿到 index.html / deck.pptx / deck.pdf。

也可以直接跑脚本：
```bash
python scripts/build_deck.py examples/demo_deck.json out
```

示例里的品牌、人物、数据都是虚构的，仅作演示。

## License
MIT © 幸运鑫

## 作者
幸运鑫。https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/year-end-report-deck
