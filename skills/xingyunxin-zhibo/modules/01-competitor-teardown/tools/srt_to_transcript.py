#!/usr/bin/env python3
"""把 SRT 字幕文件转换成「[hh:mm:ss] 文字」格式的直播文字稿。

用法：
    python srt_to_transcript.py 直播.srt > 文字稿.txt
    python srt_to_transcript.py 直播.srt --merge 5 > 文字稿.txt   # 把间隔 5 秒内的句子合并成一行
"""
import argparse
import re
import sys

TIME = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")


def to_sec(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def fmt(sec):
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def parse(text):
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").replace("﻿", "").strip())
    items = []
    for b in blocks:
        lines = [l.strip() for l in b.split("\n") if l.strip()]
        for i, l in enumerate(lines):
            m = TIME.search(l)
            if m:
                g = m.groups()
                start, end = to_sec(*g[:4]), to_sec(*g[4:])
                words = " ".join(lines[i + 1:])
                words = re.sub(r"<[^>]+>", "", words).strip()
                if words:
                    items.append((start, end, words))
                break
    return items


def merge(items, gap):
    out = []
    for s, e, t in items:
        if out and gap > 0 and s - out[-1][1] <= gap and len(out[-1][2]) < 80:
            ps, _, pt = out[-1]
            out[-1] = (ps, e, pt + "，" + t)
        else:
            out.append((s, e, t))
    return out


def main():
    ap = argparse.ArgumentParser(description="SRT 转直播文字稿")
    ap.add_argument("srt")
    ap.add_argument("--merge", type=float, default=0, help="合并间隔小于 N 秒的相邻句子")
    a = ap.parse_args()
    with open(a.srt, encoding="utf-8", errors="ignore") as f:
        items = parse(f.read())
    if not items:
        sys.exit("没有解析到字幕，请确认文件是 SRT 格式。")
    for s, _, t in merge(items, a.merge):
        print(f"[{fmt(s)}] {t}")


if __name__ == "__main__":
    main()
