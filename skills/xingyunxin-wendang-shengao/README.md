# 幸运鑫文档审稿（xingyunxin-wendang-shengao）

> 商家材料发出去之前，先过一遍审稿：数字对不对得上、极限词有没有、该有的缺没缺。

by AI幸运鑫（专注AI工具实测和品牌AI商业应用）。20 年品牌门店经验里最常见的翻车不是文采不好，而是加盟费前后两个数、回本周期算不平、「稳赚不赔」写进手册、退出机制没写——这个 Skill 专挑这类硬伤，并给能直接落地的改法。

- 5 类预设检查表：商家方案书、招商手册、投标文件、年终汇报、合同，外加通用检查表（数字不一致、极限词与合规、逻辑断裂与缺项、错别字病句、排版层级）
- 输出固定四部分：结论先行、问题清单表（位置/原文/问题/建议改法/严重程度：致命/重要/建议）、一键替换表、待用户拍板项
- 数字不一致只报告不定版，验算过程写明；资质、案例、数据不代编，缺的列待补清单
- `tools/make_revisions.py`：一键替换表 CSV＋原稿 docx → 带 Word 修订痕迹的 docx，逐条接受/拒绝（需 `pip install python-docx`）；无 Python 环境时用替换表在 Word 里查找替换，效果等同
- `examples/`：自造招商手册样本＋15 个埋点清单＋完整审稿报告＋替换表＋修订版 docx，检出率逐条可核对

## 用法

在 WorkBuddy、Claude Code、Codex 等支持 Agent Skills 的工具中安装后说：「用幸运鑫文档审稿，审一下这份招商手册，重点查数字对不对得上」。

生成修订版 Word：

```bash
pip install python-docx
python tools/make_revisions.py 原稿.docx 一键替换表.csv 修订版.docx
```

## 能力边界

不能保证检出全部问题；数字口径以用户提供的原始数据为准，没有原始数据只能查自相矛盾与验算错误；合规判断是风险提示，不替代律师意见与平台/主管部门审核。

灵感来源：同类「文档审稿＋Word 修订逐条接受/拒绝」开源概念；检查表、场景与文字均为原创重写，未搬用任何原文。

## 作者

AI幸运鑫。https://github.com/zhuangxin87-create/xingyunxin/tree/main/skills/xingyunxin-wendang-shengao

示例品牌与数据均为虚构。MIT License。
