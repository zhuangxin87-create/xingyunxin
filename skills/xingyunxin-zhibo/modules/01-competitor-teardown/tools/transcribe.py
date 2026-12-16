#!/usr/bin/env python3
"""本地转写直播录屏，输出「[hh:mm:ss] 文字」格式的文字稿。视频不会上传。

依赖：
    pip install faster-whisper     （还需要电脑上装有 ffmpeg）
用法：
    python transcribe.py 直播录屏.mp4 -o 文字稿.txt
    python transcribe.py 直播录屏.mp4 -o 文字稿.txt --model small    # 电脑慢时用小模型
    python transcribe.py 直播录屏.mp4 -o 文字稿.txt --srt 直播.srt   # 同时导出 SRT
"""
import argparse
import shutil
import subprocess
import sys


def load_audio(path):
    """用 ffmpeg 解码成 16kHz 单声道，避免不同版本解码库的兼容问题。没有 ffmpeg 时交给 faster-whisper 自己解码。"""
    if not shutil.which("ffmpeg"):
        return path
    import numpy as np
    raw = subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def fmt(sec, srt=False):
    ms = int(round((sec - int(sec)) * 1000))
    sec = int(sec)
    base = f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"
    return f"{base},{ms:03d}" if srt else base


def main():
    ap = argparse.ArgumentParser(description="本地转写直播录屏")
    ap.add_argument("media", help="视频或音频文件")
    ap.add_argument("-o", "--out", default="文字稿.txt")
    ap.add_argument("--model", default="medium", help="tiny / base / small / medium / large-v3，越大越准越慢")
    ap.add_argument("--srt", help="同时导出 SRT 文件的路径")
    ap.add_argument("--device", default="auto", help="auto / cpu / cuda")
    a = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("请先安装：pip install faster-whisper")

    compute = "int8" if a.device in ("auto", "cpu") else "float16"
    print(f"加载模型 {a.model}（第一次运行会自动下载）……", file=sys.stderr)
    model = WhisperModel(a.model, device=a.device, compute_type=compute)
    segments, info = model.transcribe(
        load_audio(a.media),
        language="zh",
        vad_filter=True,                      # 跳过静音和背景音乐
        initial_prompt="以下是中文直播带货的录音，包含价格、库存、链接等内容。",
    )
    print(f"音频时长约 {info.duration / 60:.1f} 分钟，开始转写……", file=sys.stderr)

    lines, srt = [], []
    for i, seg in enumerate(segments, 1):
        text = seg.text.strip()
        if not text:
            continue
        lines.append(f"[{fmt(seg.start)}] {text}")
        srt.append(f"{i}\n{fmt(seg.start, True)} --> {fmt(seg.end, True)}\n{text}\n")
        if i % 50 == 0:
            print(f"  已转写到 {fmt(seg.start)}", file=sys.stderr)

    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    if a.srt:
        with open(a.srt, "w", encoding="utf-8") as f:
            f.write("\n".join(srt))
    print(f"完成：{a.out}（{len(lines)} 行）", file=sys.stderr)


if __name__ == "__main__":
    main()
