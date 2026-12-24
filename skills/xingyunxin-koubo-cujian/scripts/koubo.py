#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
幸运鑫口播粗剪 · 一条命令入口
by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

用法:
    # 第一步：转写 + 出删点清单（先给人看）
    python koubo.py suggest 口播原片.mp4 --out-dir koubo-work
    # 第二步：确认删点后剪辑（cuts.json 改 approved=true，或 --approve-all 全同意）
    python koubo.py cut 口播原片.mp4 --work-dir koubo-work --out 成片.mp4 --approve-all
    # 一条命令全流程（删点全部同意时用；不放心就分两步走人工确认闸门）
    python koubo.py all 口播原片.mp4 --out 成片.mp4 --approve-all
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(script, argv):
    cmd = [sys.executable, os.path.join(HERE, script)] + argv
    print("+", " ".join(cmd))
    return subprocess.run(cmd).returncode


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("suggest", "cut", "all"):
        print(__doc__)
        return 2
    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == "suggest":
        return run("transcribe_suggest.py", rest)
    if mode == "cut":
        return run("cut_render.py", rest)
    # all: suggest 后直接 cut；--out-dir/--work-dir 统一为 koubo-work（可被用户参数覆盖时以用户为准）
    src = rest[0] if rest else None
    if not src:
        print("用法: python koubo.py all 口播原片.mp4 --out 成片.mp4 --approve-all")
        return 2
    suggest_args = [src]
    cut_args = [src]
    work_dir = "koubo-work"
    i = 1
    while i < len(rest):
        a = rest[i]
        if a in ("--model", "--language", "--backend", "--pause-threshold", "--keep-pause"):
            suggest_args += [a, rest[i + 1]]
            i += 2
        elif a == "--work-dir":
            work_dir = rest[i + 1]
            i += 2
        elif a in ("--out", "--font", "--font-size", "--subtitle-margin-v",
                   "--max-chars", "--width", "--height", "--crf"):
            cut_args += [a, rest[i + 1]]
            i += 2
        elif a in ("--approve-all", "--no-burn"):
            cut_args.append(a)
            i += 1
        else:
            print(f"不认识的参数：{a}")
            return 2
    rc = run("transcribe_suggest.py", suggest_args + ["--out-dir", work_dir])
    if rc != 0:
        return rc
    print("\n删点清单已生成（见 cuts.md）。--approve-all 表示你已确认全部删点，继续剪辑……\n")
    return run("cut_render.py", cut_args + ["--work-dir", work_dir])


if __name__ == "__main__":
    sys.exit(main())
