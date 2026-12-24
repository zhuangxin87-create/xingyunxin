#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
幸运鑫口播粗剪 · 第一步：转写 + 删点建议生成
by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

管线概念（逐字稿删除线审阅：先出删点清单给人确认、再剪）受
jinchenma-ai-video-editing（MIT）启发，本文件代码为原创实现。

用法:
    python transcribe_suggest.py 口播原片.mp4 --out-dir work
    python transcribe_suggest.py 口播原片.mp4 --out-dir work --model small

产物（写进 --out-dir）:
    transcript.json  逐字稿（句 + 词级时间戳）
    transcript.md    逐字稿（带时间戳，人读版）
    cuts.json        删点清单（每条 approved=null，人工改 true/false 后再剪）
    cuts.md          删除线审阅稿（建议删除处用 ~~删除线~~ 标出 + 清单表）

转写后端自动探测: 装了 WhisperX 就用 WhisperX（带词级对齐），
否则用 faster-whisper（WhisperX 的底层引擎，同样支持词级时间戳）。
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

# ---------------------------------------------------------------- 删点规则参数

# 独立语气词：单独成词、且前后有停顿或独占一句时建议删
FILLER_SOLO = {"嗯", "啊", "呃", "额", "唔", "嗯嗯", "啊啊", "呃呃"}
# 垫词：只在「连续重复」或「句首+后面停顿」时才建议删（置信度低，宁可漏删不误删）
PAD_PHRASES = ["就是说", "怎么说呢", "你知道吧", "那个", "这个", "就是", "然后", "其实", "的话", "对吧"]
# 合法叠词保护：这些重复不是口误，不删
REDUP_WHITELIST = {"谢谢", "妈妈", "爸爸", "看看", "想想", "试试", "天天", "人人", "好好", "慢慢", "常常", "刚刚", "明明", "偏偏", "渐渐", "悄悄"}

PUNCT = set("，。！？、；：「」『』（）《》〈〉…—·,.!?;:\"'()[]{} \t\n")


def fmt_ts(sec: float) -> str:
    m, s = divmod(max(sec, 0.0), 60)
    return f"{int(m):02d}:{s:05.2f}"


# ---------------------------------------------------------------- 转写后端

def extract_wav(src: str, dst: str) -> None:
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", src,
           "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", dst]
    subprocess.run(cmd, check=True)


def probe_duration(src: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", src], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def transcribe_whisperx(wav: str, model: str, language: str):
    import whisperx  # noqa
    device = "cpu"
    asr = whisperx.load_model(model, device, compute_type="int8", language=language)
    audio = whisperx.load_audio(wav)
    result = asr.transcribe(audio, batch_size=4)
    align_model, meta = whisperx.load_align_model(language_code=language, device=device)
    result = whisperx.align(result["segments"], align_model, meta, audio, device,
                            return_char_alignments=False)
    segments = []
    for seg in result["segments"]:
        words = [{"text": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)}
                 for w in seg.get("words", []) if "start" in w and "end" in w]
        segments.append({"start": round(seg["start"], 3), "end": round(seg["end"], 3),
                         "text": seg["text"].strip(), "words": words})
    return segments, "whisperx"


def load_wav_array(wav: str):
    """自己读 16k 单声道 WAV 转 float32 数组，绕开 faster-whisper 内部
    decode_audio 与新版 PyAV 的兼容问题（实测 faster-whisper 1.2.1 + PyAV 19 报错）。"""
    import wave
    import numpy as np
    with wave.open(wav, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe_faster_whisper(wav: str, model: str, language: str):
    from faster_whisper import WhisperModel
    asr = WhisperModel(model, device="cpu", compute_type="int8")
    seg_iter, _info = asr.transcribe(
        load_wav_array(wav), language=language, word_timestamps=True,
        vad_filter=True, vad_parameters={"min_silence_duration_ms": 300},
        beam_size=5, condition_on_previous_text=False,
        initial_prompt="以下是普通话口播逐字稿，涉及私域、直播、成交、复购等商业话题，保留口语原样。")
    segments = []
    for seg in seg_iter:
        words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
                 for w in (seg.words or []) if w.word.strip()]
        segments.append({"start": round(seg.start, 3), "end": round(seg.end, 3),
                         "text": seg.text.strip(), "words": words})
    return segments, "faster-whisper"


def transcribe(wav: str, model: str, language: str, backend: str):
    if backend in ("auto", "whisperx"):
        try:
            return transcribe_whisperx(wav, model, language)
        except ImportError:
            if backend == "whisperx":
                raise SystemExit("未安装 whisperx。请 pip install whisperx，或改用 --backend faster-whisper")
            print("[提示] 未检测到 WhisperX，改用 faster-whisper 后端（词级时间戳等价）。")
    return transcribe_faster_whisper(wav, model, language)


# ---------------------------------------------------------------- 字符流（中文按字匹配重复）

def build_chars(segments):
    """把词级时间戳摊成字符流：每个非标点字带起止时间（词内均匀插值）。"""
    chars = []
    for seg in segments:
        for w in seg["words"]:
            text = w["text"]
            keep = [c for c in text if c not in PUNCT]
            if not keep:
                continue
            span = max(w["end"] - w["start"], 0.01)
            step = span / len(keep)
            for i, c in enumerate(keep):
                chars.append({"ch": c,
                              "start": w["start"] + i * step,
                              "end": w["start"] + (i + 1) * step})
    return chars


# ---------------------------------------------------------------- 删点判定

def suggest_cuts(segments, duration, pause_threshold=0.9, keep_pause=0.35):
    words = [w for seg in segments for w in seg["words"]]
    chars = build_chars(segments)
    text = "".join(c["ch"] for c in chars)
    cuts = []          # {type,start,end,text,reason,confidence}
    used_char = [False] * len(chars)

    def add(ctype, start, end, txt, reason, conf):
        if end - start < 0.05:
            return
        cuts.append({"type": ctype, "start": round(start, 3), "end": round(end, 3),
                     "text": txt, "reason": reason, "confidence": conf})

    # 规则 1：口误重复 / 说错重说 —— 相邻重复片段（删前一份，留后一份）
    #   相邻型：ABCABC（L>=3）；隔垫词型：ABCD + 嗯/那个 + ABCD（L>=4，间隔<=3字且为垫词/语气词）
    i = 0
    while i < len(chars):
        hit = None
        for L in range(min(14, (len(chars) - i) // 2), 2, -1):
            frag = text[i:i + L]
            if frag in REDUP_WHITELIST:
                continue
            if text[i + L:i + 2 * L] == frag:
                hit = (L, i + L)          # 删 [i, i+L)
                break
            for gap in (1, 2, 3):
                j = i + L + gap
                if L >= 4 and j + L <= len(chars) and text[j:j + L] == frag:
                    gap_text = text[i + L:j]
                    if all(g in "嗯啊呃额那个就是" for g in gap_text):
                        hit = (L, j)      # 删 [i, j)（含中间垫词）
                        break
            if hit:
                break
        if hit:
            L, del_end_idx = hit
            frag = text[i:i + L]
            add("口误重复", chars[i]["start"], chars[del_end_idx - 1]["end"],
                text[i:del_end_idx],
                f"「{frag}」紧接着重说了一遍，删前一份留后一份", "中高")
            for k in range(i, del_end_idx):
                used_char[k] = True
            i = del_end_idx
        else:
            i += 1

    # 规则 1b：说错重说 —— 一句说到一半/说完发现不对，紧接着用同样开头重说一遍
    #   判据：位置 i 与稍后位置 j 的最长公共前缀 >=5 字，且第一遍长度不超过公共前缀+8 字
    #   （排比句式如「我们要做私域，我们要做直播」公共前缀只有 4 字，不会误报）
    i = 0
    while i < len(chars):
        if used_char[i]:
            i += 1
            continue
        hit = None
        for j in range(i + 4, min(i + 21, len(chars))):
            lcp = 0
            while (j + lcp < len(chars) and i + lcp < j
                   and text[i + lcp] == text[j + lcp]):
                lcp += 1
            if lcp >= 5 and (j - i) <= lcp + 8:
                hit = j
                break
        if hit:
            add("说错重说", chars[i]["start"], chars[hit - 1]["end"],
                text[i:hit],
                f"「{text[i:hit]}」说完紧接着用同样开头重说，删第一遍", "中")
            for k in range(i, hit):
                used_char[k] = True
            i = hit
        else:
            i += 1

    # 规则 2：单字结巴 —— 同一字连说 3 次以上（我我我），只留最后一个
    i = 0
    while i < len(chars):
        j = i
        while j + 1 < len(chars) and chars[j + 1]["ch"] == chars[i]["ch"]:
            j += 1
        if j - i + 1 >= 3 and not any(used_char[i:j]):
            add("口误重复", chars[i]["start"], chars[j - 1]["end"],
                text[i:j], f"「{chars[i]['ch']}」连说 {j - i + 1} 次，只留最后一个", "中高")
            for k in range(i, j):
                used_char[k] = True
        i = j + 1

    # 规则 3：语气词堆积 —— 独立语气词（前后有停顿，或独占一句）
    for idx, w in enumerate(words):
        if w["text"].strip("".join(PUNCT)) not in FILLER_SOLO:
            continue
        prev_end = words[idx - 1]["end"] if idx > 0 else 0.0
        next_start = words[idx + 1]["start"] if idx + 1 < len(words) else duration
        if (w["start"] - prev_end >= 0.25) or (next_start - w["end"] >= 0.25) \
                or (idx == 0) or (idx == len(words) - 1):
            add("语气词", w["start"], w["end"], w["text"],
                f"独立语气词「{w['text']}」，删掉不影响意思", "中")

    # 规则 4：废话垫词 —— 连续重复的垫词（那个那个 / 就是就是），删前一份
    for phrase in PAD_PHRASES:
        start = 0
        while True:
            p = text.find(phrase + phrase, start)
            if p < 0:
                break
            if not any(used_char[p:p + len(phrase)]):
                add("废话垫词", chars[p]["start"], chars[p + len(phrase) - 1]["end"],
                    phrase, f"垫词「{phrase}」连说两次，删前一份", "中")
                for k in range(p, p + len(phrase)):
                    used_char[k] = True
            start = p + len(phrase)

    # 规则 5：长停顿 —— 词间间隔 > 阈值，压缩到 keep_pause（两头各留一半）
    for a, b in zip(words, words[1:]):
        gap = b["start"] - a["end"]
        if gap > pause_threshold:
            add("长停顿", a["end"] + keep_pause / 2, b["start"] - keep_pause / 2,
                f"（停顿 {gap:.1f} 秒）",
                f"停顿 {gap:.1f} 秒，压缩保留 {keep_pause:.2f} 秒", "高")
    # 片头 / 片尾长静音
    if words and words[0]["start"] > pause_threshold:
        add("长停顿", 0.0, words[0]["start"] - 0.3, "（片头静音）",
            f"开口前静音 {words[0]['start']:.1f} 秒，保留 0.3 秒", "高")
    if words and duration - words[-1]["end"] > pause_threshold:
        add("长停顿", words[-1]["end"] + 0.3, duration, "（片尾静音）",
            f"说完后静音 {duration - words[-1]['end']:.1f} 秒，保留 0.3 秒", "高")

    # 合并重叠删点（同一段时间只删一次，类型取先到者，理由拼接）
    cuts.sort(key=lambda c: c["start"])
    merged = []
    for c in cuts:
        if merged and c["start"] < merged[-1]["end"]:
            m = merged[-1]
            m["end"] = max(m["end"], c["end"])
            if c["type"] not in m["type"]:
                m["type"] += "+" + c["type"]
            m["reason"] += "；" + c["reason"]
        else:
            merged.append(dict(c))
    for n, c in enumerate(merged, 1):
        c["id"] = n
        c["seconds"] = round(c["end"] - c["start"], 2)
        c["approved"] = None   # 人工确认闸门：改 true=删，false=保留
    return merged


# ---------------------------------------------------------------- 审阅稿渲染

def render_review_md(segments, cuts, src_name, duration, backend, model):
    lines = [f"# 删点审阅稿 · {src_name}", "",
             f"原片时长 {duration:.1f} 秒｜转写后端 {backend}（模型 {model}）｜建议删除 {len(cuts)} 处，"
             f"合计约 {sum(c['seconds'] for c in cuts):.1f} 秒", "",
             "## 逐字稿（~~删除线~~ = 建议删除，人工确认后再剪）", ""]
    for seg in segments:
        # 在句内按删点区间插入删除线
        pieces, cursor = [], seg["start"]
        seg_cuts = [c for c in cuts if c["end"] > seg["start"] and c["start"] < seg["end"]
                    and not c["text"].startswith("（")]
        words = seg["words"]
        run = []   # 连续命中的词合并成一段删除线，避免 ~~今~~~~天~~ 这种碎标记
        for w in words:
            hit = any(c["start"] - 0.05 <= w["start"] and w["end"] <= c["end"] + 0.05
                      for c in seg_cuts)
            if hit:
                run.append(w["text"])
            else:
                if run:
                    pieces.append(f"~~{''.join(run)}~~")
                    run = []
                pieces.append(w["text"])
        if run:
            pieces.append(f"~~{''.join(run)}~~")
        pause_marks = [c for c in cuts if c["text"].startswith("（停顿")
                       and seg["start"] <= c["start"] <= seg["end"] + 2]
        suffix = "".join(f" ~~{c['text']}~~" for c in pause_marks)
        lines.append(f"[{fmt_ts(seg['start'])}] {''.join(pieces)}{suffix}")
    lines += ["", "## 删点清单", "",
              "| # | 时间 | 类型 | 内容 | 省时 | 置信度 | 理由 |",
              "|---|---|---|---|---|---|---|"]
    for c in cuts:
        lines.append(f"| {c['id']} | {fmt_ts(c['start'])}–{fmt_ts(c['end'])} | {c['type']} "
                     f"| {c['text']} | {c['seconds']:.1f}s | {c['confidence']} | {c['reason']} |")
    lines += ["", "确认方式：打开同目录 `cuts.json`，把要删的条目 `approved` 改为 `true`、"
              "不删的改 `false`，再跑 cut_render.py。全部同意可直接给 cut_render.py 加 `--approve-all`。"]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- 主流程

def main():
    ap = argparse.ArgumentParser(description="幸运鑫口播粗剪·第一步：转写+删点建议")
    ap.add_argument("input", help="口播原片（mp4/mov/mp3/wav 等 ffmpeg 能读的格式）")
    ap.add_argument("--out-dir", default="koubo-work", help="产物目录（默认 koubo-work）")
    ap.add_argument("--model", default="small",
                    help="Whisper 模型：tiny/base/small/medium/large-v3（默认 small，中文口播够用且快）")
    ap.add_argument("--language", default="zh", help="语言（默认 zh）")
    ap.add_argument("--backend", choices=["auto", "whisperx", "faster-whisper"], default="auto")
    ap.add_argument("--pause-threshold", type=float, default=0.9,
                    help="长停顿阈值秒（默认 0.9，超过才建议压缩）")
    ap.add_argument("--keep-pause", type=float, default=0.35,
                    help="长停顿压缩后保留秒数（默认 0.35）")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        raise SystemExit(f"找不到输入文件：{args.input}")
    os.makedirs(args.out_dir, exist_ok=True)
    duration = probe_duration(args.input)

    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "audio.wav")
        extract_wav(args.input, wav)
        print(f"转写中（模型 {args.model}，CPU int8）……原片 {duration:.1f} 秒")
        segments, backend = transcribe(wav, args.model, args.language, args.backend)

    if not segments:
        raise SystemExit("没有识别到人声。请检查原片是否有清晰口播，或换更大模型 --model medium。")

    cuts = suggest_cuts(segments, duration, args.pause_threshold, args.keep_pause)
    src_name = os.path.basename(args.input)

    transcript = {"source": src_name, "duration": round(duration, 3),
                  "backend": backend, "model": args.model, "language": args.language,
                  "segments": segments}
    with open(os.path.join(args.out_dir, "transcript.json"), "w", encoding="utf-8") as f:
        json.dump(transcript, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out_dir, "cuts.json"), "w", encoding="utf-8") as f:
        json.dump({"source": src_name, "duration": round(duration, 3), "cuts": cuts},
                  f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out_dir, "transcript.md"), "w", encoding="utf-8") as f:
        f.write(f"# 逐字稿 · {src_name}\n\n")
        for seg in segments:
            f.write(f"[{fmt_ts(seg['start'])}] {seg['text']}\n")
    with open(os.path.join(args.out_dir, "cuts.md"), "w", encoding="utf-8") as f:
        f.write(render_review_md(segments, cuts, src_name, duration, backend, args.model))

    total = sum(c["seconds"] for c in cuts)
    print(f"完成：{len(segments)} 句逐字稿，建议删除 {len(cuts)} 处、约省 {total:.1f} 秒。")
    print(f"请先看 {os.path.join(args.out_dir, 'cuts.md')} 确认删点，"
          f"再跑 cut_render.py 剪辑（人工确认闸门，未确认不剪）。")


if __name__ == "__main__":
    main()
