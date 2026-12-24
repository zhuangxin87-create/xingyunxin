#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
幸运鑫口播粗剪 · 第二步：按确认后的删点剪辑 + 字幕烧录
by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

用法:
    # 先在 cuts.json 里把要删的条目 approved 改成 true，再跑：
    python cut_render.py 口播原片.mp4 --work-dir koubo-work --out 成片.mp4
    # 删点清单全部同意（跳过逐条改）：
    python cut_render.py 口播原片.mp4 --work-dir koubo-work --out 成片.mp4 --approve-all

人工确认闸门：cuts.json 里没有任何 approved=true、又没加 --approve-all 时，
本脚本拒绝剪辑——删点必须先给人看过。--approve-all 是显式的人工确认动作。

产物: 成片 mp4（竖版 720x1280，中文主字幕烧录在 y≈970–1000 起始的安全区）
      同名 .srt 字幕文件、删点报告 report.md / report.json（写进 --work-dir）
"""

import argparse
import json
import os
import platform
import subprocess
import sys

PUNCT_END = set("，。！？、；：,.!?;:")


def probe_duration(src: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", src], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def has_video(src: str) -> bool:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v",
         "-show_entries", "stream=codec_type", "-of", "csv=p=0", src],
        capture_output=True, text=True)
    return "video" in out.stdout


# ---------------------------------------------------------------- 时间轴换算

def keep_intervals(duration, cuts, guard=0.04, min_keep=0.12):
    """删点取补集 = 保留区间。guard: 删点两头各缩回一点，避免切掉字头字尾。"""
    spans = sorted((max(c["start"] + guard, 0.0), min(c["end"] - guard, duration))
                   for c in cuts)
    keeps, cursor = [], 0.0
    for s, e in spans:
        if e <= s:
            continue
        if s - cursor >= min_keep:
            keeps.append((cursor, s))
        cursor = max(cursor, e)
    if duration - cursor >= min_keep:
        keeps.append((cursor, duration))
    elif keeps:
        keeps[-1] = (keeps[-1][0], duration)
    return keeps


def make_remap(keeps):
    """原时间 -> 成片时间 的映射函数（落在删点内返回 None）。"""
    offsets, acc = [], 0.0
    for s, e in keeps:
        offsets.append((s, e, acc - s))
        acc += e - s

    def remap(t):
        for s, e, off in offsets:
            if s - 0.001 <= t <= e + 0.001:
                return max(t + off, 0.0)
        return None
    return remap, acc


# ---------------------------------------------------------------- 字幕生成

def build_subtitles(segments, cuts, keeps, max_chars=14):
    """保留下来的词按新时间轴分组：每行<=max_chars 字，遇标点/停顿断行。"""
    remap, total = make_remap(keeps)
    words = []
    for seg in segments:
        for w in seg["words"]:
            center = (w["start"] + w["end"]) / 2
            if any(c["start"] - 0.02 <= center <= c["end"] + 0.02 for c in cuts):
                continue   # 词中心落在删点内就不进字幕（边缘词不漏）
            ns, ne = remap(w["start"]), remap(w["end"])
            if ns is None:
                continue
            words.append({"text": w["text"], "start": ns,
                          "end": ne if ne is not None else ns + 0.2})
    lines, cur = [], []
    for idx, w in enumerate(words):
        cur.append(w)
        cur_len = sum(len(x["text"].strip("，。！？、；：")) for x in cur)
        nxt = words[idx + 1] if idx + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 99
        if cur_len >= max_chars or w["text"][-1:] in PUNCT_END or gap > 0.7 or nxt is None:
            text = "".join(x["text"] for x in cur).strip("，。、；： ")
            if text:
                lines.append({"start": cur[0]["start"],
                              "end": max(cur[-1]["end"], cur[0]["start"] + 0.4),
                              "text": text})
            cur = []
    # 相邻字幕不重叠、间隔太小就贴齐
    for a, b in zip(lines, lines[1:]):
        if a["end"] > b["start"] - 0.05:
            a["end"] = max(b["start"] - 0.05, a["start"] + 0.3)
    return lines, total


def srt_ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def ass_ts(sec):
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_srt(lines, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, ln in enumerate(lines, 1):
            f.write(f"{i}\n{srt_ts(ln['start'])} --> {srt_ts(ln['end'])}\n{ln['text']}\n\n")


def write_ass(lines, path, width, height, font, font_size, margin_v):
    """ASS 字幕：白字粗体 + 深描边 + 半透明底衬，底部居中。
    margin_v 控制字幕底边距画面底的距离：720x1280、字号46、margin_v=265 时
    字幕字顶约 y≈980，落在平台安全区（主字幕 y≈970–1000 起、避开底部UI）。"""
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{font},{font_size},&H00FFFFFF,&H00FFFFFF,&H002B1A0E,&H99000000,-1,0,0,0,100,100,1,0,1,3,1,2,36,36,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(header)
        for ln in lines:
            text = ln["text"].replace("{", "｛").replace("}", "｝").replace("\n", " ")
            f.write(f"Dialogue: 0,{ass_ts(ln['start'])},{ass_ts(ln['end'])},Main,,0,0,0,,{text}\n")


# ---------------------------------------------------------------- ffmpeg 剪辑

def render(src, out, keeps, width, height, ass_path, crf=18):
    parts, labels = [], []
    for i, (s, e) in enumerate(keeps):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{i}]")
        parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    n = len(keeps)
    chain = (f"{''.join(labels)}concat=n={n}:v=1:a=1[cv][ca];"
             f"[cv]scale={width}:{height}:force_original_aspect_ratio=increase,"
             f"crop={width}:{height},fps=30,format=yuv420p[sv]")
    if ass_path:
        # ass 路径里的冒号/反斜杠要转义（Windows 路径兼容）
        esc = ass_path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        chain += f";[sv]ass='{esc}'[outv]"
        vmap = "[outv]"
    else:
        vmap = "[sv]"
    filt = ";".join(parts + [chain])
    cmd = ["ffmpeg", "-y", "-v", "error", "-stats", "-i", src,
           "-filter_complex", filt, "-map", vmap, "-map", "[ca]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    print("ffmpeg 剪辑+烧字幕中……")
    subprocess.run(cmd, check=True)


def render_audio_only(src, out, keeps):
    parts, labels = [], []
    for i, (s, e) in enumerate(keeps):
        parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{i}]")
        labels.append(f"[a{i}]")
    filt = ";".join(parts + [f"{''.join(labels)}concat=n={len(keeps)}:v=0:a=1[outa]"])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex", filt,
                    "-map", "[outa]", "-c:a", "aac", "-b:a", "160k", out], check=True)


# ---------------------------------------------------------------- 主流程

def main():
    ap = argparse.ArgumentParser(description="幸运鑫口播粗剪·第二步：按确认删点剪辑+字幕烧录")
    ap.add_argument("input", help="口播原片（与第一步同一文件）")
    ap.add_argument("--work-dir", default="koubo-work", help="第一步产物目录（默认 koubo-work）")
    ap.add_argument("--out", default="口播粗剪成片.mp4", help="成片路径（默认 口播粗剪成片.mp4）")
    ap.add_argument("--approve-all", action="store_true",
                    help="显式确认：删点清单全部同意（等同逐条 approved=true）")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--font", default=None,
                    help="字幕字体（默认 Windows=Microsoft YaHei，其他=Noto Sans CJK SC）")
    ap.add_argument("--font-size", type=int, default=46, help="字幕字号（720x1280 下默认 46）")
    ap.add_argument("--subtitle-margin-v", type=int, default=265,
                    help="字幕底边距画面底像素（默认 265，主字幕字顶约 y≈980 安全区）")
    ap.add_argument("--max-chars", type=int, default=14, help="每行字幕最多字数（默认 14）")
    ap.add_argument("--no-burn", action="store_true", help="不烧录字幕，只出成片+SRT")
    ap.add_argument("--crf", type=int, default=18, help="画质 CRF（默认 18，越小越清晰文件越大）")
    args = ap.parse_args()

    cuts_path = os.path.join(args.work_dir, "cuts.json")
    tran_path = os.path.join(args.work_dir, "transcript.json")
    for p in (args.input, cuts_path, tran_path):
        if not os.path.isfile(p):
            raise SystemExit(f"找不到文件：{p}（请先跑 transcribe_suggest.py 生成删点清单）")

    with open(cuts_path, encoding="utf-8") as f:
        cuts_doc = json.load(f)
    with open(tran_path, encoding="utf-8") as f:
        transcript = json.load(f)
    all_cuts = cuts_doc["cuts"]
    approved = [c for c in all_cuts if c.get("approved") is True]
    if args.approve_all:
        approved = list(all_cuts)
        print(f"[人工确认] --approve-all：全部 {len(approved)} 处删点已确认。")
    if not approved:
        raise SystemExit(
            "人工确认闸门：cuts.json 里没有任何 approved=true 的删点，未剪辑。\n"
            f"请先看 {os.path.join(args.work_dir, 'cuts.md')}，把要删的条目 approved 改 true，"
            "或确认全部同意后加 --approve-all 重跑。")

    duration = probe_duration(args.input)
    keeps = keep_intervals(duration, approved)
    if not keeps:
        raise SystemExit("删点覆盖了全部时长，没有可保留片段。请检查 cuts.json。")
    lines, est_total = build_subtitles(transcript["segments"], approved, keeps, args.max_chars)

    font = args.font or ("Microsoft YaHei" if platform.system() == "Windows"
                         else "Noto Sans CJK SC")
    srt_path = os.path.splitext(args.out)[0] + ".srt"
    write_srt(lines, srt_path)
    ass_path = None
    if not args.no_burn and has_video(args.input):
        ass_path = os.path.join(args.work_dir, "subtitles.ass")
        write_ass(lines, ass_path, args.width, args.height, font,
                  args.font_size, args.subtitle_margin_v)

    if has_video(args.input):
        render(args.input, args.out, keeps, args.width, args.height, ass_path, args.crf)
    else:
        print("[提示] 输入无视频轨，只剪音频并生成 SRT（不烧字幕）。")
        render_audio_only(args.input, args.out, keeps)

    final_dur = probe_duration(args.out)
    saved = duration - final_dur
    by_type = {}
    for c in approved:
        by_type[c["type"]] = by_type.get(c["type"], 0) + 1
    report = {
        "source": os.path.basename(args.input), "output": os.path.basename(args.out),
        "original_seconds": round(duration, 2), "final_seconds": round(final_dur, 2),
        "saved_seconds": round(saved, 2), "cuts_applied": len(approved),
        "cuts_by_type": by_type, "subtitle_lines": len(lines),
        "resolution": f"{args.width}x{args.height}",
        "subtitle_burned": bool(ass_path),
        "cuts": approved,
    }
    with open(os.path.join(args.work_dir, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    md = [f"# 删点报告 · {report['source']}", "",
          f"- 原片时长：{duration:.1f} 秒",
          f"- 成片时长：{final_dur:.1f} 秒（{args.width}x{args.height}，字幕{'已烧录' if ass_path else '未烧录'}）",
          f"- 删除：{len(approved)} 处，省 {saved:.1f} 秒",
          "- 按类型：" + "、".join(f"{k} {v} 处" for k, v in by_type.items()),
          f"- 字幕：{len(lines)} 行（SRT 同名文件，识别生成，发布前请校对一遍）", "",
          "| # | 原片时间 | 类型 | 内容 | 省时 |", "|---|---|---|---|---|"]
    for c in approved:
        md.append(f"| {c['id']} | {c['start']:.1f}–{c['end']:.1f}s | {c['type']} "
                  f"| {c['text']} | {c['seconds']:.1f}s |")
    with open(os.path.join(args.work_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print(f"成片：{args.out}（{final_dur:.1f} 秒，原片 {duration:.1f} 秒，"
          f"删 {len(approved)} 处省 {saved:.1f} 秒）")
    print(f"字幕：{srt_path}（{len(lines)} 行）；报告：{os.path.join(args.work_dir, 'report.md')}")


if __name__ == "__main__":
    main()
