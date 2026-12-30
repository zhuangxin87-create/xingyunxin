# 复购管家

> **客户买完就消失，第二单怎么来？**

![演示](assets/demo.png)

- **给谁用**：有老客户的商家
- **30秒上手**：装好后直接说「对AI说：帮我排未来30天复购触达」
- **用之前**：想起来才联系，客户早去别家了
- **用之后**：按品类复购节奏表+30天触达日历+二购方案

免费开源 · by AI幸运鑫 · 专注AI工具实测和品牌AI商业应用

---

> 算清复购周期，排好未来 30 天该联系谁、什么时候、说什么。

在客户快用完的时候刚好出现，并给他一个回来的理由。

- 7 个触达节点 × 10 个品类的复购节奏表和话术
- `tools/cadence.py`：订单表 → 未来 30 天每天该联系谁（只用 Python 标准库）
- 第二单攻略、12 种复购机制（含成本和合规风险）、复购诊断表

## 用法
```bash
python tools/cadence.py examples/演示订单.csv 日历.csv --today 2026-12-01 --cycles 红茶=40,绿茶=35
```
在 WorkBuddy 对话里说：「用幸运鑫复购管家，帮我给这款产品做一份复购节奏表」。也可在 Claude、Codex 等兼容工具中同样调用。

## 作者
幸运鑫。https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/siyu-repurchase

演示数据为虚构。MIT License。
