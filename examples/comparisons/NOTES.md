# Handwriting comparisons · 笔迹生成对照

Each of the six panels pairs an authorized excerpt from a handwriting photo with two independent outputs from the same image generation tool. The complete photographs stay outside the repository and the release ZIP. Their owners retain the rights to them.

六组对照均使用获准展示的笔迹局部。每组右侧是同一生图工具独立生成的两份字迹。仓库和发布包均不含完整原照，原照片的权利归各自权利人所有。

## Generation settings · 生成设置

All 12 original PNGs identify the image model as OpenAI GPT Image (`gpt-image`) in their C2PA metadata. OpenAI [announced Images 2.6](https://openai.com/index/introducing-images-2-6/) for Codex on November 4, 2026. The December 30, 2026 sample files do not identify a specific model version. Codex used **high** reasoning effort for both runs in each pair. This setting applies to the agent. The cursiveness values below control handwriting style.

12 张原始 PNG 的 C2PA 元数据均标注为 OpenAI GPT Image（`gpt-image`），未注明更具体的版本号。OpenAI 于 2026 年 11 月 4 日[宣布 Codex 支持 Images 2.6](https://openai.com/index/introducing-images-2-6/)，但无法据此确认 2026 年 12 月 30 日这批样图实际使用的版本。每组两次生成时，Codex 的思考强度均为**高**（`high`）。这项设置用于智能体推理，表格中的连写强度用于控制书写风格。

## Reading the panels · 如何看图

| Position · 位置 | Method · 方法 |
| --- | --- |
| Left · 左侧 | An excerpt of the original photo. 原笔迹照片局部。 |
| Top right · 右上 | The model received the photo, text and a short instruction to imitate the writing. 用参考照、固定正文和简短仿写指令直接生图。 |
| Bottom right · 右下 | The Skill analyzed the sample, prepared a detailed prompt and laid out the generated writing as a vector PDF. 由 Skill 分析样本、编写提示词并将模型新生成的字迹排成矢量 PDF，图中展示正文区域。 |

Both requests used the **same reference photo, wording, punctuation and line breaks**. We asked for two lines in dark ink on plain white paper. Neither sample uses a handwriting font. We fit each pair to a common width while preserving proportions. The outputs are independent, so differences can reflect generation variability as well as prompting and layout. One pair per style illustrates the workflow and cannot establish an accuracy score.

每组两次请求使用**同一张参考照片、同一段正文、相同的标点和断行**，均要求两行深色笔迹、纯白背景。正文全部由生图工具书写，展示时等比缩放到相同的文字宽度。两次独立生成本身也有随机差异，不能把所有差异归因于 Skill，或据此给出相似度分数。

## Prompts and settings · 提示词与参数

The direct prompt began with “Please imitate the handwriting in the reference photo to write this new passage.” For the second request, we ran `notes.py init` and `notes.py request`, including visual observations in `--details`. We used the same image tool with that prompt, then ran `notes.py render` and checked the rendered text against the passage. The table lists the final line spacing in millimetres.

中文直接生图的指令以“请模仿参考照片中正文的字迹，写下面这段话”开头。第二次先用 `notes.py init` 分析样本，把观察到的特点写入 `--details`，再由 `notes.py request` 准备提示词。生图后运行 `notes.py render`，对照原文复核。下表列出各组最终使用的行距。

| Sample · 样本 | Features · 观察重点 | Mode · 模式 | Cursiveness · 连写强度 | Gap · 行距 |
| --- | --- | --- | --- | --- |
| 01 · 紧凑行楷 | Narrow forms and short hooks · 窄长字形、短钩 | daily | default | 18.5 mm |
| 02 · 舒展行书 | Varying character sizes and extended strokes · 大小变化、撇捺舒展 | cursive | 71 | 23 mm |
| 03 · 倾斜速记 | Right lean and rapid joins · 右倾、快速连笔 | cursive | 97 | 25 mm |
| 04 · 直立窄体 | Tall lowercase stems and frequent pen lifts · 上伸笔画高、字母分写 | neat | 12 | 14 mm |
| 05 · 松散分写 | Small lowercase bodies and wide word gaps · 小写字身低、词距宽 | daily | 30 | 13 mm |
| 06 · 斜体连写 | Long loops and joined letters · 长回环、词内连写 | cursive | 85 | 16.5 mm |

All six PDF layouts use `--width 164`, `--threshold 110` and the default layout seed. This seed controls layout only. Check cursive text visually, since OCR can miss joins or whole lines.

六组 PDF 的画布宽度均为 164 毫米，矢量化阈值为 110。默认种子只固定排版，无法复现生图结果。连笔可能导致 OCR 漏字或漏行，应以原图逐行核对。

[English](../../README.md) · [简体中文](../../README.zh-CN.md) · [More examples / 更多示例](../gallery/CREDITS.md)
