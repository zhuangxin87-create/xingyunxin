# 幸运鑫客户管理（siyu-customer-tags）

> 把订单表变成客户分层：这周先联系谁、对谁说什么，一眼清楚。

帮你设计企业微信 / 会员客户的标签体系，并把订单表一键算成客户分层：重要价值、重要挽留、新客培育……每个客户都有预计复购日和建议动作，告诉你这周先联系谁、说什么。

- 四层标签体系 + 10 个行业的标签字典
- `tools/rfm_tags.py`：订单 CSV → 八类分层、生命周期、预计复购日、建议企微标签（只用 Python 标准库）
- 每一层的触达动作和话术

## 用法
```bash
python tools/rfm_tags.py examples/演示订单.csv out --today 2026-12-01
```
在 WorkBuddy 对话里说：「用幸运鑫客户管理，帮我把这份订单表做成客户分层」。也可在 Claude、Codex 等兼容工具中同样调用。

## 作者
幸运鑫。https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/siyu-customer-tags

演示数据为虚构。MIT License。
