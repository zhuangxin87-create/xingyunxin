# 幸运鑫口播粗剪

> **口播录10分钟，剪口误剪2小时？**

![演示动画](assets/demo.gif)

- **给谁用**：拍口播的创作者和商家
- **30秒上手**：装好后直接说「把原片发给AI，说：帮我剪这条口播」
- **用之前**：逐帧找口误、停顿、重复，剪到崩溃
- **用之后**：逐字稿标好删哪里，你确认后自动剪+烧字幕

免费开源 · by AI幸运鑫 · 专注AI工具实测和品牌AI商业应用

---

by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

口播原片 → 逐字稿删点清单（删除线审阅）→ **人工确认** → ffmpeg 剪辑 + 字幕烧录成片，附删点报告（删几处、省几秒）。

删的是：口误重复、说错重说、语气词堆积、废话垫词、长停顿。**先给清单、确认再剪**——机器只提建议，删不删人说了算。

> 管线概念（逐字稿删除线审阅）受 [jinchenma-ai-video-editing](https://github.com/jinchenma-ai)（MIT）启发，本仓库代码全部原创实现。

## 环境要求

| 依赖 | 版本 | 说明 |
|---|---|---|
| Python | ≥3.10 | 脚本本体只用标准库 + 转写后端 |
| ffmpeg | ≥5.0（需含 libx264、libass） | 剪辑拼接 + 字幕烧录；`ffmpeg -version` 能跑即可 |
| faster-whisper | ≥1.0 | 默认转写后端（轻量，CPU int8，词级时间戳）。首次运行自动下载模型（small 约 500MB） |
| WhisperX（可选） | ≥3.1 | 装了就自动优先用（词级对齐更准）；没装自动走 faster-whisper，不用管 |

不需要显卡。转写全程本地跑，不上传云端。

## Windows 安装（一条命令一步）

打开 PowerShell，依次粘贴执行：

```powershell
winget install Python.Python.3.12
```

```powershell
winget install Gyan.FFmpeg
```

关掉 PowerShell 重新打开（让 PATH 生效），然后：

```powershell
pip install faster-whisper
```

把本 Skill 文件夹放到任意位置（比如 `D:\koubo`），把口播原片也放进去，就能开剪。

> 想用 WhisperX 后端（可选）：`pip install whisperx`（会连带装 PyTorch，体积大、慢；普通口播用 faster-whisper 就够了）。

## 用法

### 推荐：分两步走人工确认闸门

```powershell
# 第一步：转写 + 出删点清单（只出清单，不剪）
python scripts\koubo.py suggest 口播原片.mp4 --out-dir koubo-work
```

打开 `koubo-work\cuts.md` 看删除线审阅稿：哪句建议删、为什么、省几秒。确认后二选一：

- 全部同意 → 第二步加 `--approve-all`
- 逐条挑 → 打开 `koubo-work\cuts.json`，要删的条目 `"approved": true`，不删的 `false`

```powershell
# 第二步：按确认后的删点剪辑 + 烧字幕
python scripts\koubo.py cut 口播原片.mp4 --work-dir koubo-work --out 成片.mp4 --approve-all
```

### 一条命令全流程（删点全部同意时）

```powershell
python scripts\koubo.py all 口播原片.mp4 --out 成片.mp4 --approve-all
```

### 产物

| 文件 | 说明 |
|---|---|
| `成片.mp4` | 720x1280 竖版，字幕已烧录（字顶约 y≈980，避开平台 UI 安全区） |
| `成片.srt` | 字幕文件，可导入剪映二次加工 |
| `koubo-work\cuts.md` | 删除线审阅稿（删点清单 + 理由 + 置信度） |
| `koubo-work\report.md` | 删点报告：删几处、按类型统计、原片/成片时长、省几秒 |
| `koubo-work\transcript.md` | 带时间戳逐字稿 |

### 常用参数

```powershell
# 识别不准（口音重/有背景音乐）换大模型，更慢但更准
python scripts\koubo.py suggest 口播原片.mp4 --model medium

# 停顿别掐太狠：超过 1.2 秒才压缩，压缩后保留 0.5 秒
python scripts\koubo.py suggest 口播原片.mp4 --pause-threshold 1.2 --keep-pause 0.5

# 只要成片+SRT、不烧字幕；或横版 1920x1080
python scripts\koubo.py cut 口播原片.mp4 --out 成片.mp4 --approve-all --no-burn
python scripts\koubo.py cut 口播原片.mp4 --out 成片.mp4 --approve-all --width 1920 --height 1080 --subtitle-margin-v 90
```

全部参数：`python scripts\koubo.py suggest --help` / `python scripts\koubo.py cut --help`。

## 能力边界（先说清，免得用的时候骂人）

- **转写准确率受口音、噪音、背景音乐影响。** 清晰普通话口播 small 模型够用；方言、嘈杂、带 BGM 会错字，换 `--model medium` 或 `large-v3` 能改善，但不能保证全对。
- **删点是建议，必须人工确认。** 规则看的是文本重复和停顿，懂不了语义：有意强调的重复、留白包袱可能被误报；被识别模型「听顺」的口误（如结巴被识别成别的字）会漏报。清单里的置信度就是给人分重点看的。
- **字幕是识别生成的，发布前校对一遍**，尤其专有名词、人名、数字。
- 只做粗剪：不做动效包装、不混 BGM、不调色、不多机位。输出是干净能发的底子。
- 原片画质决定成片画质：源头糊，剪完还是糊（默认 CRF 18 不额外压糊）。

## 实测记录（2026-12-24，作者本机）

- 合成测试片（TTS 配音，植入口误重复/说错重说/语气词/垫词重复/长停顿）：31.9 秒原片 → 建议删 9 处（五类全抓到）→ 确认后成片 22.7 秒，省 9.2 秒，字幕 13 行烧录，字顶实测 y=979。
- 真实素材（720x1280 竖版旁白片 33.7 秒）：建议删 3 处长停顿 → 成片 32.1 秒，省 1.6 秒。
- 人工确认闸门实测：未确认直接跑剪辑会被拒绝并提示先看清单。
- 已知漏检：TTS 的「我我我」被识别成「呜呜」，结巴规则未触发——识别听顺了的口误抓不到，如实标注。

示例删点审阅稿、报告与抽帧图见 `examples/`。

## 许可证

MIT。免费使用，商用随意，保留署名即可。

by AI幸运鑫｜专注AI工具实测和品牌AI商业应用
