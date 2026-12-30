# Personal Handwriting

把自己的书写样本和另一份正文，排成可逐页校对的手写风格笔记。可交付 A4 矢量 PDF 或按页嵌入图稿的 Word 文档。

**v0.0.1** · [变更记录](CHANGELOG.md) · [开发指南](CONTRIBUTING.md) · [MITNC-1.1](LICENSE)

提供完整 Skill、脚本、合成示例与回归测试。未内置生图模型。生成新笔迹时需要支持参考图的宿主或用户选定的生成服务。运行随附示例无需上传图片或配置 API 密钥。

[英文示例与参数](references/english.md)提供英文样本分析、整词换行、词组起伏与疏密调节。可离线重排随包附带的英文图稿。

## 书写示例

![英文连写和行距示例](examples/english-preview.png)

[中文参考样本](examples/sample.png) · [中文笔迹图](examples/ink.png) · [英文参考样本](examples/english-sample.png) · [英文笔迹图](examples/english-ink.png)

## 快速试用

解压后保留 personal-handwriting 目录结构。使用支持 SKILL.md 的宿主时，将整个目录放到它的技能目录。调用示例为“请用 $personal-handwriting 参考我的字迹照片，把附件里的正文原样排成手写笔记，先做第一页给我确认。”

命令行在本目录执行。测试环境为 Windows、Python 3.12、Node.js 22。推荐使用独立 Python 环境，确保 node 与 npm 可用。首次安装需下载依赖。

```sh
python -m pip install -r requirements-ocr.txt
npm ci
python scripts/notes.py init work/demo --samples examples/sample.png --text examples/content.txt --template examples/airmail.pdf --top 48 --width 163 --gap 14.2
python scripts/notes.py render work/demo --page 1 --plate examples/ink.png --threshold 56 --ocr local
python scripts/notes.py export work/demo --batch 1 --pdf work/preview.pdf
```

打开 work/preview.pdf 和 work/demo/p001-v001/review.txt 逐行检查。若已确认 OCR 误报或处于手工模式，在 review 命令末尾添加 --accept-diff。每次试跑请使用一个新任务路径。

```sh
python scripts/notes.py review work/demo --page 1
python scripts/notes.py approve work/demo --batch 1
python scripts/notes.py export work/demo --pdf work/notes.pdf --word work/notes.docx
```

若不需要本地 OCR，改装 requirements.txt 并去掉 --ocr local。没有外部服务授权时不要打开 --allow-upload。

## 连写强度

新建任务时可设置 --mode cursive --cursiveness 85。省略数值时 cursive 默认 85。更潦草的私人速记可试 100，配合 --gap 15.5。强度越高越需要人工复核。其他模式默认仍保留原样；旧任务仍能读取。参数会改变生成时的提示和排版变化，需重新生成笔迹图才能体现字形差异。

## 用自己的照片和文章

- 先看 [操作指南](references/workflow.md)。支持照片、扫描 PDF、普通文档和聊天正文。将正文与字迹样本分开。只给字迹而未指定内容时，先确认是否转录原文。
- 可选 auto、daily、quick-notes、neat、cursive 和 template。使用空白纸、横线纸、方格纸或自备纵向 A4 底图。
- 运行 request 后，用宿主生成相应图稿。生成服务选择与上传范围见 [生成渠道](references/providers.md)。
- 示例的 sample.png 和 ink.png 分别是虚构样本及生成图稿。line12.png 用于测试单行替换。airmail.pdf 是原创纸飞机信纸。示例不含真实用户字迹。

## 测试与已知边界

```sh
python -m unittest discover -s tests -v
```

测试覆盖样本分析、文字比较、OCR、接口模拟、单行替换、模板、审批、断点续作与双格式导出。缺少可选 OCR 依赖时会跳过对应测试。

- 中英文 OCR 可能误读简写、手写数字和标点。手写风格是视觉近似。复杂表单需要手动定位，方格纸不会自动做到一格一字。
- Word 内的字迹是图稿。修改文字应修改源文并生成新版本。照片、正文及临时目录请保留在个人工作区。公开示例使用合成素材。

## 许可与分发

本项目原创内容采用 [MIT + No Capture License 1.1](LICENSE)（LicenseRef-MITNC-1.1）。这是有使用方限制的源码可用协议。允许符合条款的商业使用。复制、修改或再分发时请保留版权声明、完整许可文本和标识符。详见[协议上游](https://github.com/the-shop/mitnc/tree/v1.1)。

第三方依赖各自遵循原许可，未随源码分发。特别是独立 Node 脚本调用的 [potrace 2.1.8](https://github.com/tooolbox/node-potrace/blob/master/package.json) 标注 GPL-2.0。请勿将已安装依赖一并按 MITNC 分发。详情见[依赖说明](THIRD_PARTY.md)。
