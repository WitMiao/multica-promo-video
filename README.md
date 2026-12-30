# Multica 宣传片

[Multica](https://github.com/multica-ai/multica) 的两版宣传片，成片和源代码都在这里。两个文件夹互相独立，各自的构建步骤见其中的 README。

| 版本 | 内容 | 成片 |
| --- | --- | --- |
| [`v1/`](v1/README.md) | 90 秒，1080p60，用 Remotion（React）制作 | [`multica-promo.mp4`](v1/dist/multica-promo.mp4) |
| [`v2/`](v2/README.md) | 《一条线》，96 秒，1080p60，用 three.js 制作 | [`multica-one-line-1080p60.mp4`](v2/dist/multica-one-line-1080p60.mp4) |

视频和音频用 Git LFS 存放。先安装 `git-lfs`，再克隆：

```bash
git lfs install
git clone https://github.com/WitMiao/multica-promo-video.git
```

如果克隆时还没装 LFS，装好后在仓库里运行 `git lfs install && git lfs pull`。
