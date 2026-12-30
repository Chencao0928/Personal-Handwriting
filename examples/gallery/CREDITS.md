# Handwriting gallery · 字迹示例

The three source files are unmodified copies from Wikimedia Commons with local filenames. The right-hand previews show new text generated with a reference image, traced and laid out by Personal Handwriting. They were rendered from the text area of the output PDFs. The original writers did not write the new passages or endorse this project.

三张原件取自维基共享资源，仅更改了本地文件名。右栏是参考原件生成的新正文，经 Personal Handwriting 矢量化、排版后，从 PDF 正文区域渲染。原作者没有参与试写，展示原件不代表原作者为本项目背书。

## Sources and terms · 来源与许可

| Source and credit · 作品和作者 | Original · 原件 | Generated preview · 试写 |
| --- | --- | --- |
| [Chinese handwriting.jpg](https://commons.wikimedia.org/wiki/File:Chinese_handwriting.jpg) · Bdubbs09, 2020 | [zh-source.jpg](zh-source.jpg) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [zh-result.png](zh-result.png) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Handwriting.png](https://commons.wikimedia.org/wiki/File:Handwriting.png) · Max Naylor, 2006 | [print-source.png](print-source.png) · Public domain / 公有领域 | [print-result.png](print-result.png) · [Project license / 项目许可](../../LICENSE) |
| [Cursive Writing on Notebook paper.jpg](https://commons.wikimedia.org/wiki/File:Cursive_Writing_on_Notebook_paper.jpg) · Vacuumfan7072, 2012 | [cursive-source.jpg](cursive-source.jpg) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | [cursive-result.png](cursive-result.png) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |

Preview credits · 试写制作 — Personal Handwriting contributors, 2026. Each image is subject to the terms listed above, to the extent rights apply. MITNC does not apply to the originals or CC BY-SA previews. Please keep the relevant credits and license links when sharing those images.

每幅图片分别适用上表所列条款。项目 MITNC 许可不覆盖三张原件和两张 CC BY-SA 试写图。分享时请保留相应的署名与许可链接。

## Generated examples · 图像生成对照

| Reference · 原件 | Generated text · 试写 |
| --- | --- |
| ![Chinese reference](zh-source.jpg) | ![Chinese output](zh-result.png) |
| ![Ballpoint reference](print-source.png) | ![Ballpoint output](print-result.png) |
| ![Cursive reference](cursive-source.jpg) | ![Cursive output](cursive-result.png) |

## Comparison settings · 试写设置

| Example · 示例 | Layout · 排版参数 | Text and reference details · 正文与参考细节 |
| --- | --- | --- |
| Chinese · 中文 | `--mode daily --gap 15` | First four lines of [the paper-plane story](../content.txt). Tall shapes, uneven character heights. 取纸飞机故事前四行，参考偏高的字形和行内起伏。 |
| Ballpoint · 圆珠笔 | `--cursiveness 22 --gap 21` | Four lines. The upper blue writing guided the image model. 参照上半部分蓝笔字，分四行书写。 |
| Cursive · 连笔 | `--mode cursive --gap 17` | Two lines, using `--threshold 140` at render time. 参照原件的连笔与长回环，分两行书写。 |

Both English previews use the same two sentences. 两组英文试写都使用以下两句话。

> We left the village just after seven. A little dog followed us to the river.

Line breaks and spacing also differ. The settings alone cannot reproduce a new image exactly. The separate offline demos in the [English](../../README.md) and [Chinese](../../README.zh-CN.md) guides use bundled synthetic images.

这两组示例在换行和行距上也有区别。仅凭参数无法精确复现模型生成的图稿。中英文安装示例另用随包提供的合成素材。
