#!/usr/bin/env python3
"""幸运鑫文档审稿：一键替换表 CSV + 原稿 docx -> 带 Word 修订痕迹的 docx。

用法:
    pip install python-docx
    python make_revisions.py 原稿.docx 一键替换表.csv 修订版.docx [--author 审稿人]

替换表 CSV 格式（带表头）:
    原文,改文,说明
    加盟费12.8万元,加盟费9.8万元,数字定版（用户已拍板）
    稳赚不赔,,改文留空 = 删除该原文

新增内容: 把锚点原文写进「原文」列、「锚点+新增文字」写进「改文」列，
新增部分会被标为插入修订。

原理: 直接写入 Word 的 w:ins / w:del 修订标记，打开后可在 Word 里逐条
接受或拒绝。只处理正文段落与表格单元格段落，不处理页眉页脚、文本框、
批注。同一段落的全部替换一次重建，不会互相冲掉。被改段落统一套用
该段第一个文字片段的格式；段落里已有修订痕迹、超链接等复杂结构时
整段跳过并报告（请先在 Word 里接受/拒绝旧修订再跑）。替换条目互相
重叠时，先出现的条目生效、重叠的报告跳过。未找到的「原文」逐条
报告，绝不静默跳过。排版复杂的文档请先备份原稿，生成后逐条核对。

by AI幸运鑫（专注AI工具实测和品牌AI商业应用）。MIT License。
"""
import argparse
import csv
import datetime
import sys
from copy import deepcopy

try:
    from docx import Document
    from docx.oxml.ns import qn
    from lxml import etree
except ImportError:
    sys.exit("缺少依赖：请先运行 pip install python-docx")

# 段落里出现这些子元素以外的结构（已有修订、超链接、域等）时整段跳过，避免丢内容
SAFE_CHILDREN = {qn("w:pPr"), qn("w:r"), qn("w:proofErr"),
                 qn("w:bookmarkStart"), qn("w:bookmarkEnd")}


def load_replacements(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or "原文" not in reader.fieldnames:
            sys.exit("替换表格式不对：需要带表头的 CSV，至少含「原文」「改文」两列")
        for i, row in enumerate(reader, start=2):
            old = (row.get("原文") or "").strip()
            new = (row.get("改文") or "").strip()
            if not old:
                print(f"警告：第 {i} 行「原文」为空，已跳过", file=sys.stderr)
                continue
            if old == new:
                print(f"警告：第 {i} 行原文与改文相同，已跳过", file=sys.stderr)
                continue
            rows.append((old, new))
    if not rows:
        sys.exit("替换表里没有可用的替换条目")
    return rows


def iter_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


class RevisionWriter:
    def __init__(self, author):
        self.author = author
        self.date = datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        self.next_id = 1
        self.skipped_paragraphs = 0
        self.overlap_skipped = []

    def _make_run(self, text, rpr_template, deleted=False):
        r = etree.Element(qn("w:r"))
        if rpr_template is not None:
            r.append(deepcopy(rpr_template))
        t = etree.SubElement(r, qn("w:delText" if deleted else "w:t"))
        t.set(qn("xml:space"), "preserve")
        t.text = text
        return r

    def _wrap(self, tag, run):
        el = etree.Element(qn(tag))
        el.set(qn("w:id"), str(self.next_id))
        self.next_id += 1
        el.set(qn("w:author"), self.author)
        el.set(qn("w:date"), self.date)
        el.append(run)
        return el

    def apply_all(self, paragraph, replacements):
        """把全部替换条目一次性应用到段落。返回 {条目下标: 命中次数}。"""
        full = "".join(run.text for run in paragraph.runs)
        if not full:
            return {}
        # 收集全部命中 (起始, 结束, 条目下标)
        matches = []
        for idx, (old, _new) in enumerate(replacements):
            start = 0
            while True:
                pos = full.find(old, start)
                if pos < 0:
                    break
                matches.append((pos, pos + len(old), idx))
                start = pos + len(old)
        if not matches:
            return {}
        # 段落结构复杂（已有修订/超链接等）则整段跳过，避免重建时丢内容
        if any(child.tag not in SAFE_CHILDREN for child in paragraph._p):
            self.skipped_paragraphs += 1
            return {}
        # 按位置排序，解决重叠：先到先得，同位置长者优先
        matches.sort(key=lambda m: (m[0], -(m[1] - m[0])))
        chosen, cursor = [], 0
        for start, end, idx in matches:
            if start < cursor:
                self.overlap_skipped.append(replacements[idx][0])
                continue
            chosen.append((start, end, idx))
            cursor = end
        # 首个有文字 run 的格式，被改段落统一套用
        rpr = None
        for run in paragraph.runs:
            if run.text:
                rpr_el = run._r.find(qn("w:rPr"))
                if rpr_el is not None:
                    rpr = deepcopy(rpr_el)
                break
        p_el = paragraph._p
        for child in list(p_el):
            if child.tag != qn("w:pPr"):
                p_el.remove(child)
        hits = {}
        cursor = 0
        for start, end, idx in chosen:
            old, new = replacements[idx]
            if start > cursor:
                p_el.append(self._make_run(full[cursor:start], rpr))
            p_el.append(self._wrap("w:del", self._make_run(old, rpr, deleted=True)))
            if new:
                p_el.append(self._wrap("w:ins", self._make_run(new, rpr)))
            hits[idx] = hits.get(idx, 0) + 1
            cursor = end
        if cursor < len(full):
            p_el.append(self._make_run(full[cursor:], rpr))
        return hits


def enable_track_revisions(doc):
    settings = doc.settings.element
    if settings.find(qn("w:trackRevisions")) is None:
        settings.insert(0, etree.Element(qn("w:trackRevisions")))


def main():
    ap = argparse.ArgumentParser(description="生成带 Word 修订痕迹的 docx")
    ap.add_argument("source", help="原稿 docx")
    ap.add_argument("replacements", help="一键替换表 CSV（原文,改文[,说明]）")
    ap.add_argument("output", help="输出修订版 docx")
    ap.add_argument("--author", default="AI幸运鑫文档审稿", help="修订作者名")
    args = ap.parse_args()

    replacements = load_replacements(args.replacements)
    doc = Document(args.source)
    writer = RevisionWriter(args.author)

    per_entry = [0] * len(replacements)
    for paragraph in iter_paragraphs(doc):
        for idx, n in writer.apply_all(paragraph, replacements).items():
            per_entry[idx] += n

    enable_track_revisions(doc)
    doc.save(args.output)

    total = sum(per_entry)
    for (old, new), n in zip(replacements, per_entry):
        if n:
            print(f"已修订 {n} 处：{old[:40]} -> {new[:40] or '（删除）'}")
    print(f"\n完成：共 {total} 处修订，已写入 {args.output}")
    print("在 Word 里打开后，用「审阅」逐条接受或拒绝；全部接受前不要直接外发。")

    problems = False
    missed = [old for (old, _), n in zip(replacements, per_entry) if n == 0]
    if missed:
        problems = True
        print(f"\n警告：{len(missed)} 条「原文」未生效：")
        for old in missed:
            print(f"  - {old[:80]}")
        print("常见原因：原文引用与文档不完全一致（含标点/空格）；文字在页眉页脚/文本框里（本脚本不处理）；"
              "或所在段落结构复杂被跳过。")
    if writer.skipped_paragraphs:
        problems = True
        print(f"\n警告：{writer.skipped_paragraphs} 个段落因已有修订痕迹/超链接等复杂结构被整段跳过，"
              "请先在 Word 里接受/拒绝旧修订后重跑，或手动改这几段。")
    if writer.overlap_skipped:
        print(f"\n提示：{len(writer.overlap_skipped)} 处命中与先出现的条目重叠，已跳过重叠部分：")
        for old in writer.overlap_skipped:
            print(f"  - {old[:80]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
