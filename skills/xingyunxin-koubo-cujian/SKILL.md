---
name: xingyunxin-koubo-cujian
display_name: "幸运鑫口播粗剪"
display_name_en: "Xingyunxin Talking-Head Rough Cut"
description: "口播粗剪，由 AI幸运鑫 提供。把真人口播原片转成逐字稿，自动标出建议删除的口误重复、说错重说、语气词、废话垫词和长停顿，生成删除线审阅稿给人确认，确认后用 ffmpeg 剪辑拼接并烧录竖版字幕（720x1280 安全区），附删点报告。当用户有口播原片要粗剪、去口误、去停顿、加字幕，或说「帮我剪一下这条口播」时使用。"
description_zh: "由 AI幸运鑫 提供。口播原片→逐字稿删点清单→人工确认→剪辑+字幕烧录成片，删几处省几秒有报告。"
description_en: "By AI Xingyunxin. Talking-head rough cut: transcript with strikethrough cut suggestions, human approval gate, then ffmpeg edit with burned-in vertical subtitles and a cut report."
examples_zh:
  - "用幸运鑫口播粗剪，帮我把这条口播原片粗剪一下"
  - "这条视频口误和停顿太多，先给我删点清单看看再剪"
  - "口播剪完顺便把字幕烧上去，竖版的"
examples_en:
  - "Use Xingyunxin Talking-Head Rough Cut on this raw talking video"
  - "Show me the cut list first, I'll approve before you edit"
version: "1.0.0"
author: "AI幸运鑫"
---

# 幸运鑫口播粗剪

by AI幸运鑫｜专注AI工具实测和品牌AI商业应用

真人口播最费时间的不是拍，是剪：找口误、掐停顿、对字幕。这个 Skill 把粗剪拆成两步，中间加一道人工确认闸门——**先出删点清单给人看，确认了才剪**，不让机器自作主张删话。

管线概念（逐字稿删除线审阅）受 jinchenma-ai-video-editing（MIT）启发，代码全部原创实现；剪辑与字幕烧录走 ffmpeg，不依赖任何非商用工具。

## 触发场景

- 用户给了一条真人口播原片（竖版/横版均可），要粗剪、去口误、去长停顿
- 用户要给口播加字幕（烧录进画面 + SRT 文件）
- 用户说「先给我看看要删哪里」——这正是本 Skill 的默认流程

不适用：多机位精剪、动效包装、BGM 混音、变速卡点——那是精剪的活，本 Skill 只做粗剪到「能看、能发」的程度。

## 管线（两步 + 一道闸门）

```
口播原片.mp4
  │  第一步 transcribe_suggest.py：转写（WhisperX / faster-whisper 词级时间戳）
  ▼
逐字稿 + 删点清单 cuts.md（删除线审阅稿）+ cuts.json
  │  ★ 人工确认闸门：人看清单，逐条 approved=true/false，或明确说「全部同意」
  ▼
  │  第二步 cut_render.py：ffmpeg 按确认删点剪辑拼接 + 字幕重排时间轴 + 烧录
  ▼
成片.mp4（720x1280，字幕在平台安全区）+ 成片.srt + 删点报告 report.md
```

一条命令入口 `scripts/koubo.py`：`suggest` / `cut` / `all` 三个子命令。`all --approve-all` 是「删点全部同意」时的一步到位；**默认推荐分两步走闸门**，尤其是第一次用、或原片里有不能误删的内容时。

## 删点判定规则（只建议，不自动删）

| 类型 | 判据 | 置信度 |
|---|---|---|
| 长停顿 | 词间停顿 >0.9 秒（可调），压缩保留 0.35 秒；片头/片尾长静音同样处理 | 高 |
| 口误重复 | 同一句话紧接着重说一遍（相邻重复 ≥3 字，含隔垫词型），删前一份留后一份；单字连说 ≥3 次只留最后一个 | 中高 |
| 说错重说 | 一句说完紧接着用同样开头（公共前缀 ≥5 字）重说，删第一遍 | 中 |
| 语气词 | 嗯/啊/呃/额 独立成词且前后有停顿 | 中 |
| 废话垫词 | 那个那个/就是就是 等垫词连续重复，删前一份 | 中 |

宁可漏删、不乱删：合法叠词（谢谢/妈妈/看看等）有白名单保护；排比句式（「我们要做私域，我们要做直播」）公共前缀不够长，不会误报。置信度写在清单里，低置信的条目请人重点看。

## 人工确认闸门（硬规则）

1. 第一步只出清单，**绝不直接剪**。
2. 把 `cuts.md`（删除线审阅稿）给用户看：删哪里、为什么删、省几秒，一目了然。
3. 用户逐条确认（改 `cuts.json` 的 `approved`）或明确说全部同意（`--approve-all`），才跑第二步。
4. `cuts.json` 里没有任何 `approved=true` 又没加 `--approve-all` 时，`cut_render.py` 直接拒绝执行——闸门在代码里，不靠自觉。

## 字幕规格

- 竖版 720x1280（横版原片自动缩放裁切居中；也可 `--width/--height` 改）
- 中文主字幕白字粗体 + 深描边，字顶约 y≈980，避开平台顶部/底部 UI 安全区
- 每行 ≤14 字，遇标点/停顿断行；时间轴按剪辑后的新片重排
- 同时输出同名 `.srt`，方便导入剪映等工具二次加工

## 能力边界（诚实标注）

- **转写准确率受口音、噪音、背景音乐影响**：普通话清晰口播 small 模型基本可用；方言重、环境吵、带 BGM 时错字明显增多，可换 `--model medium/large-v3`（更慢更占内存）。实测例：带音乐的旁白片出现「灯火可亲→灯火可清」「田里→甜蜜」类错字。
- **删点是建议不是判决**：规则基于文本重复与停顿，判断不了语义——有意强调的重复、包袱停顿可能被误报，所以必须过人工确认闸门。
- **字幕为识别生成，发布前必须校对一遍**（专有名词、人名、数字最容易错）。
- 结巴/口误如果被识别模型「听顺」了（如「我我我」识别成「呜呜」），规则就抓不到——漏删靠人看清单时补。
- 只做粗剪：不做动效、不混 BGM、不调色、不做多机位。成片是「干净能发」的底子，精剪在此之上做。
- 转写在本地 CPU 跑（int8），不上传云端；时长参考：32 秒原片 small 模型转写约 15–20 秒（普通电脑量级，视 CPU 而定）。

## 脚本清单

| 脚本 | 作用 |
|---|---|
| `scripts/koubo.py` | 一条命令入口：suggest / cut / all |
| `scripts/transcribe_suggest.py` | 第一步：转写 + 删点建议（逐字稿/cuts.json/cuts.md） |
| `scripts/cut_render.py` | 第二步：按确认删点剪辑 + 字幕烧录 + 删点报告 |

安装与用法见 README.md；真实跑通的示例删点审阅稿、报告、抽帧图在 `examples/`。
