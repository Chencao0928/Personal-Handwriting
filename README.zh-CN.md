# Personal Handwriting · 个人手写笔记

[English](README.md) · **简体中文** · [一键复制安装提示词](#安装) · v0.0.1 · [MITNC-1.1](LICENSE)

给智能体几行你的字迹，再给它一段新正文。先看一页试写，调好风格后，导出适合打印的**矢量 PDF** 或**每页嵌入一张图稿的 Word 文档**。

## 先看效果

左边是来自维基共享资源的真实手写原件。右边由图像模型参考对应字迹，写下**另一段正文**，再由 Personal Handwriting 排成矢量 PDF。这里展示的是 PDF 的正文区域。

| 真实字迹 | 生成效果 |
| --- | --- |
| **中文 · 横线本日常手写**<br>![横线本上的中文手写原件](examples/gallery/zh-source.jpg)<br>[Bdubbs09](https://commons.wikimedia.org/wiki/File:Chinese_handwriting.jpg) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | **中文 · 日常模式**<br>![重新书写的四行纸飞机故事](examples/gallery/zh-result.png)<br>看同一行里字的高低变化，以及逗号前后留下的空隙。 |
| **英文 · 圆润的圆珠笔字迹**<br>![同一人分别用蓝色圆珠笔和红色水笔书写](examples/gallery/print-source.png)<br>[Max Naylor](https://commons.wikimedia.org/wiki/File:Handwriting.png) · 公有领域 | **英文 · 少量连笔**<br>![英文字母分写，g 的下伸笔画较长](examples/gallery/print-result.png)<br>取上半部分的蓝笔字作参考。留意圆润的字身和 *village* 里向下绕回的 *g*。 |
| **英文 · 横线本连写**<br>![横线本上连续书写的英文](examples/gallery/cursive-source.jpg)<br>[Vacuumfan7072](https://commons.wikimedia.org/wiki/File:Cursive_Writing_on_Notebook_paper.jpg) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | **英文 · 快速连写**<br>![与上一组相同的英文正文，字母之间连续运笔](examples/gallery/cursive-result.png)<br>正文和上一组相同。对比 *village* 中两个 *l* 的回环，再看 *left* 里字母如何连在一起。 |

[图片来源、授权与试写参数](examples/gallery/CREDITS.md) · 安装验证使用另外一组合成样例。

## 为什么做这个 Skill

记笔记时，同一个字写两次，大小和收笔常常不一样。写得快时，几个字会挤在一起。停一下再落笔，中间又会多留一点空白。Personal Handwriting 会参考这些习惯，让新写的一页保留你熟悉的书写节奏。

- **中英文分别处理**。中文关注连笔、省笔和字间疏密。英文尽量整词换行，给上下伸出的笔画留出空间。
- **先看一页，再做整份**。对照原文查看本地 OCR 标出的疑点。写错一行可以单独重做，长文支持分批确认和中断续作。
- **用自己的纸张**。可选白纸、横线纸、方格纸，也可以套用自己的纵向 A4 模板。

## 安装

### 方式一 · 一键复制给智能体

点击代码块右上角的复制按钮，把整段发给能下载文件、执行本地命令的智能体。安装验证只用项目自带的合成样例，无需 API 密钥。

```text
请帮我从 https://github.com/Chencao0928/Personal-Handwriting 安装 Personal Handwriting。
请在当前电脑上完成安装并验证效果。

1. 安装到你使用的用户级 Skills 目录。Codex 请使用 ~/.agents/skills/personal-handwriting。
   确保 SKILL.md 位于该目录顶层。保留已有安装和本地修改。
   如果无法访问 GitHub，请使用我附带的项目 ZIP，或请我提供压缩包。
2. 阅读 README.zh-CN.md 和 SKILL.md，检查 Python、Node.js 和 npm，优先使用 Python 3.12 和 Node.js 22。
   创建独立虚拟环境，用其中的 Python 安装 requirements-ocr.txt，在 Skill 根目录运行 npm ci。
   后续运行脚本也请使用该虚拟环境的 Python。
3. 执行 python scripts/notes.py --version，再按中文版 README 运行中文离线示例。
   使用新的工作目录，打开预览 PDF，确认有一页手写正文。
   请勿上传文件、索取 API 密钥或调用生图服务。
4. 完成后告诉我安装路径、版本号、预览文件位置和调用方式。如果失败，说明卡在哪一步并给出报错。
```

### 方式二 · 手动安装

以 [Codex](https://developers.openai.com/codex/skills/) 为例，先准备 Git、Python 3.12、Node.js 22 和 npm。其他智能体请换成对应的 Skills 目录。如果下载的是 ZIP，解压到同一位置后跳过第一条命令。

```sh
git clone https://github.com/Chencao0928/Personal-Handwriting.git "$HOME/.agents/skills/personal-handwriting"
cd "$HOME/.agents/skills/personal-handwriting"
python -m venv .venv
```

在 PowerShell 中执行 `.\.venv\Scripts\Activate.ps1`，在 Bash 或 Zsh 中执行 `source .venv/bin/activate`。激活虚拟环境后，在 Skill 根目录运行以下命令。

```sh
python -m pip install -r requirements-ocr.txt
npm ci
python scripts/notes.py --version
```

如果 Codex 里还看不到这个 Skill，可以重启 Codex。只想手动校对时，改装 `requirements.txt`，并去掉下方命令中的 `--ocr local`。

## 用自己的字迹试写

上传 1 至 5 张清晰的日常字迹照片或扫描件，再附上要写的文本、Word 或 PDF。正文也可以直接粘贴到对话里。

```text
请用 $personal-handwriting。照片是我的字迹样本，Word 文档是要写的正文。
保留原文和标点，参考我写得快时的连笔、行内高低和字间疏密。
先用 A4 白纸试写一页，等我确认后再做剩下的内容。
最后导出矢量 PDF 和 Word 两个版本。
```

**生成新字迹需要支持参考图的生图工具。** Skill 负责准备请求、排版和校对，项目没有内置生图模型。智能体没有生图工具时，也可以提供已经写好目标正文的白底笔迹图，直接进入排版。

请使用本人或已获授权的样本，提前移除签名和个人编号。分享图片前，请了解智能体如何处理上传的素材。使用可选外部服务需要明确授权，详见[生成渠道](references/providers.md)。

## 跑一遍中文离线示例

依赖安装完成后，下面三条命令会把[自带的中文笔迹图](examples/ink.png)排到[纸飞机信纸](examples/airmail.pdf)上。请在已激活虚拟环境的 Skill 根目录运行。重复试跑时换一个新的任务目录和输出文件名。

```sh
python scripts/notes.py init work/demo --samples examples/sample.png --text examples/content.txt --template examples/airmail.pdf --top 48 --width 163 --gap 14.2
python scripts/notes.py render work/demo --page 1 --plate examples/ink.png --threshold 56 --ocr local
python scripts/notes.py export work/demo --batch 1 --pdf work/preview.pdf
```

打开 `work/preview.pdf`，对照 `examples/content.txt` 和 `work/demo/p001-v001/review.txt` 逐行检查。如果看到 `OCR review differences`，表示有疑点需要复核。只要 PDF 能正常打开并显示手写正文，就通过了安装验证。OCR 可能误读连笔或漏掉整行。确认页面无误后再执行以下命令。如已核实所有疑点均为误报，或已完成人工校对，在第一条命令末尾加上 `--accept-diff`。

```sh
python scripts/notes.py review work/demo --page 1
python scripts/notes.py approve work/demo --batch 1
python scripts/notes.py export work/demo --pdf work/notes.pdf --word work/notes.docx
```

## 调成自己的风格

| 想要的效果 | 新建任务时可用的参数 |
| --- | --- |
| 日常笔记 | `--mode daily` |
| 快速连写 | `--mode cursive`，默认强度 85，满值 100 |
| 更潦草，给长笔画多留一点空间 | `--mode cursive --cursiveness 95 --gap 17` |
| 贴着横线写 | `--paper ruled` |
| 保留样本中特有的习惯 | `--details "收笔短，偏旁紧凑，行首稍有错落。"` |

行距单位为毫米。想改变连笔方式，需要重新生成笔迹图。只调行距时可以复用图稿。PDF 中的字迹是矢量路径，Word 中是整页图片，请保留原文以便后续修改。

## 工作原理

[SKILL.md](SKILL.md) 指引智能体分析样本、整理正文、分批确认。脚本把笔迹轮廓转为曲线，逐行放到底纸上，再按需用本地 OCR 与原文比对。打印前尤其要核对姓名、数字和标点。

[英文示例](README.md) · [操作指南](references/workflow.md) · [英文笔迹参数](references/english.md) · [开发指南](CONTRIBUTING.md) · [变更记录](CHANGELOG.md)

## 许可

本项目原创内容采用 [MIT + No Capture License 1.1](LICENSE)（`LicenseRef-MITNC-1.1`）。这是有使用方限制的源码可用协议，允许符合条款的商业使用。再分发时请保留版权声明、标识符和完整许可文本，详见[协议上游](https://github.com/the-shop/mitnc/tree/v1.1)。

第三方依赖单独安装，各自遵循原许可。其中 `potrace` 2.1.8 标注 GPL-2.0，详见[第三方依赖说明](THIRD_PARTY.md)。
