# 直播周报复盘

> **这周直播掉了，钱投得值不值？**

![演示](assets/demo.png)

- **给谁用**：直播商家和投手
- **30秒上手**：装好后直接说「把场次数据发给AI，说：做这周复盘」
- **用之前**：盯着后台数字，不知道先改哪里
- **用之后**：保本ROI、漏斗诊断、下周动作按卡点排序

免费开源 · by AI幸运鑫 · 专注AI工具实测和品牌AI商业应用

---

> 把场次数据变成能开会用的周报：卡在哪、钱值不值、下周先改什么。

把电商罗盘 / 巨量千川导出的场次数据，变成一份能直接开会用的周报：对比上周、流量漏斗、保本 ROI、场次明细、下周先改什么。

```bash
python tools/live_review.py examples/演示场次数据.csv 周报.md --week 2026-11-23 --margin 0.5 --other 0.12
```
在 WorkBuddy 对话里说：「用幸运鑫直播周报复盘，帮我复盘这周的直播」。也可在 Claude、Codex 等兼容工具中同样调用。

## 作者
幸运鑫。https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/live-weekly-review

参考区间为经验值，演示数据为虚构。MIT License。
