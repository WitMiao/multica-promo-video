# Multica 宣传片 v2：《一条线》

96 秒、60 fps，中文旁白，中英双语字幕。一条线在多个智能体窗口之间来回跑，缠成一团后突然绷直，画出 Multica 的标志，再带着一个任务走完派活、开工、验收。

![封面](dist/cover.jpg)

成片：[`dist/multica-one-line-1080p60.mp4`](dist/multica-one-line-1080p60.mp4)（H.264 + AAC 320 kbps，−14 LUFS）。4K60 母版约 111 MB，没有放进仓库，可用下面的 `npm run build` 重新渲染。

画面用 three.js 在无头 Chromium 里逐帧渲染；配乐和音效全部由 Python 合成，没有用任何采样；旁白由本机运行的 Qwen3-TTS 合成。片中界面是重做的，人名、任务和数字都是虚构的。每条说法的出处和素材授权见 [`docs/SOURCES.md`](docs/SOURCES.md)。

## 环境

- macOS（脚本用 zsh，渲染用 Metal）
- Node ≥ 22、Python ≥ 3.12、ffmpeg
- Git LFS：旁白 `.wav` 和成片 `.mp4` 存在 LFS 里，先运行 `git lfs install && git lfs pull`

## 构建

以下命令都在 `v2/` 目录里运行。

```bash
npm run setup                # playwright-core、Chromium、Python 环境 .venv
npm run still -- 24.6,64.5   # 按秒数渲染静帧，输出到 out/stills/
npm run clip -- 1440 1500    # 渲染一小段（起止帧），输出 out/clip.mkv，无声
npm run sound                # 合成配乐和音效并混音，输出 audio/master.wav
npm run build                # 渲染 4K 并封装，输出 out/ 下的 4K 和 1080p MP4
```

`build` 之前要先跑一次 `sound`。旁白已经带在仓库里，不用重新合成。完整的 4K 渲染会在 `render4k/` 里留下约 6 GB 中间文件。

要换用别的 Chromium 或 Playwright，可设置环境变量 `CHROME`（可执行文件路径）和 `PW`（playwright-core 路径）。

## 结构

| 路径 | 作用 |
| --- | --- |
| `src/timeline.json` | 时间线：旁白、字幕和关键动作的时间点，画面和声音共用（120 BPM，48 小节） |
| `src/film.js` | 各场景、运镜和重做的产品界面 |
| `src/engine.js` | 渲染器：每帧由多个抖动子帧平均而成 |
| `src/render.mjs` | 驱动无头 Chromium，把帧送进 ffmpeg |
| `build.sh`、`finish.sh` | 分段并行渲染；封装音画并输出 MP4 |
| `sheet.sh` | 审片用：把一个文件夹里的静帧拼成一张图 |
| `audio/score_music.py` | 配乐、音效、混音和响度控制 |
| `audio/lines.json` | 旁白稿（中英文） |
| `audio/vo/`、`audio/align.json` | 成片用的旁白和逐字时间 |
| `audio/takes/` | 成片选用的 17 条原始合成语音，`audio/pick.py` 从这里裁剪、对齐 |
| `audio/` 里的其他脚本 | 旁白的生成（`tts.py`、`brand.py`、`retake.py`）与检查 |

## 重做旁白（可选）

只支持 Apple Silicon，首次运行会下载语音模型：

```bash
.venv/bin/pip install -r requirements-voice.txt
.venv/bin/python audio/tts.py serena 4 L06   # 音色、每句条数、句子编号
.venv/bin/python audio/pick.py               # 先在脚本开头的 P 里选定每句用哪一条
npm run sound
```
