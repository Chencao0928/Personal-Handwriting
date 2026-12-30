# Layout comparisons · 手写排版对照

The left column contains excerpts of six handwriting photographs supplied for this project. Permission covers the excerpts and the comparison pages. The complete photos are private, and their copyright remains with their respective owners.

左栏为项目提供者授权展示的六张笔迹照片局部。完整照片仅留在本地，笔迹照片的版权归各自权利人所有。项目许可不改变这些材料的授权范围。

## Method · 对照方法

1. We selected a handwriting font for each reference and typeset a fixed two-line passage. Both results in each panel share that same source, including the same starting slant, proportions and line breaks.
2. The upper example shows the typeset text directly. For the lower example we analyzed the reference with `notes.py init`, chose the mode and spacing, and passed the same text image to `notes.py render`. We rendered the writing area of the resulting vector PDF for display.
3. This is a layout comparison. We did not use a generative model to reconstruct the writers’ letterforms. The size of each preview is fitted to its panel. Compare local spacing and baseline changes rather than physical print size.

1. 根据每份参考字迹人工选择一款手写字体，排出固定的两行正文。每组上下图使用同一份字稿，起始倾角、字形比例和断行一致。
2. 右上展示直接排版的字稿。右下先用 `notes.py init` 分析参考照，按样本选择模式和行距，再把同一份字稿交给 `notes.py render`，展示矢量 PDF 的正文区域。
3. 这组对照展示字距、行距、字形大小与基线的变化。未调用图像模型重建个人字形。预览图按展示区域等比缩放，不代表实际打印尺寸。

## Settings · 参数

| Sample · 样本 | Typeface · 字体 | Mode · 模式 | Cursiveness · 连写强度 | Gap · 行距 |
| --- | --- | --- | --- | --- |
| 01 · 紧凑行楷 | [LXGW WenKai TC](https://github.com/google/fonts/tree/main/ofl/lxgwwenkaitc) | daily | default | 15 mm |
| 02 · 舒展行书 | [Long Cang](https://github.com/google/fonts/tree/main/ofl/longcang) | cursive | 71 | 18 mm |
| 03 · 倾斜速记 | [Zhi Mang Xing](https://github.com/google/fonts/tree/main/ofl/zhimangxing) | cursive | 97 | 15.5 mm |
| 04 · 直立窄体 | [Edu NSW ACT Foundation](https://github.com/google/fonts/tree/main/ofl/edunswactfoundation) | neat | 12 | 14 mm |
| 05 · 松散分写 | [Kalam Light](https://github.com/google/fonts/tree/main/ofl/kalam) | daily | 30 | 16 mm |
| 06 · 斜体连写 | [Playwrite AU NSW](https://github.com/google/fonts/tree/main/ofl/playwriteaunsw) | cursive | 85 | 16.5 mm |

All six use `--width 164`, `--threshold 110` and the default seed. The font files are not distributed with the project.

六组的画布宽度均为 164 毫米，矢量化阈值为 110，使用默认随机种子。发布包只含排版后的示例，不含字体文件。

[English](../../README.md) · [简体中文](../../README.zh-CN.md) · [Image generation examples / 图像生成示例](../gallery/CREDITS.md)
