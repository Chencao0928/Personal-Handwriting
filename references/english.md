# 英文手写

## 参考样本

建议提供同一人自然书写的 5 至 10 行英文，保留完整行首和行尾，最好包含大小写、数字、短词和长词。用清晰的正面照片或扫描件，避开重阴影、强透视及混入的印刷文字。避免提交签名和无关个人信息。首次试写可只做一段，先确认字形，再调节页面疏密。

从原图查看 a、g 的结构，f、y 的回环，i 点偏移、t 横长度、重复字母的不同写法和停笔位置。用 --details 记录这些习惯。只有中文样本时可借鉴用笔和行距，无法可靠推断本人的英文字母写法。手写风格是视觉近似，静态图片无法还原真实笔压和速度。

## 用内置合成样本试跑

按 README 安装依赖，在包根目录运行。样本和新正文不同，附带的图稿只对应 examples/english.txt。示例不需要向外部服务提交数据。

```sh
python scripts/notes.py init work/en --language en --mode cursive --samples examples/english-sample.png --text examples/english.txt --template examples/airmail.pdf --top 52 --width 170 --gap 16
python scripts/notes.py request work/en --page 1
python scripts/notes.py render work/en --page 1 --plate examples/english-ink.png --ocr local
python scripts/notes.py export work/en --batch 1 --pdf work/english-preview.pdf
```

换成自己的样本和正文时，由宿主图像工具读取 requests/001.json 中的英文提示和原始参考图，生成对应的新图稿，再将 --plate 指向新文件。request 默认只准备请求。使用外部服务前取得明确授权。需要重新设计连笔、起收笔或字母写法时重新生成图稿。单独重排已有图稿只会改变几何形状和间距。

检查 preview.png 与 review.txt，尤其注意 I、l、1，rn 和 m，缩写、撇号、数字与句号。OCR 有时会漏掉连写词、空格或整行。先对照原文逐行确认，有误时修订图稿。复核、批次确认与最终导出按工作流执行。PDF 保留矢量路径，Word 以整页图片嵌入。

## 匹配书写习惯

- init 默认从正文字符选择流程。纯拉丁字母走英文流程，中英混排沿用中文。单独生成配置时使用 `python scripts/notes.py profile work/en-style.json --language en --samples examples/english-sample.png`。正文换行优先保留完整单词，--cols 22 对应约 44 个英文字符。过长的网址单独成行。
- profile.json 的 english.estimates 记录笔画倾角、上下伸展比例、连写跨度、词间留白和四种变化幅度。pitch_spread 估计行距起伏，baseline_spread 估计同一行内局部高低，gap_spread 估计词间空白差异，height_spread 估计字身高度变化。依据投影和分位数近似计算，条纹、连笔和大写字母会影响结果。少于三行有效样本时不依赖这些估计。
- 排版先在倾斜方向寻找连续空白，再改变词间距离。几个字母或一组词共享缓慢变化的高度和走势，避免逐字抖动。按相邻行局部笔画范围检查上下伸展，必要时为下一行腾出空间。段落保留额外间隔。横线纸、方格纸和 --align 固定行中心，减弱纵向起伏。
- 默认 auto 适合参考样本。--mode cursive 默认连写程度为 85，想更松散可试 --cursiveness 95。只想增加疏密差异时，可在建任务前调高配置中的 spacing，baseline 控制行内起伏和行距变化，size 控制字身大小，范围均为 0 到 1.2。用 --profile 传入修改后的配置，保留 seed 可重复比较。如有上下行拥挤，可把 --gap 从 15.5 调到 17 毫米。
- 每页 calibration.json 记录源图和排版后的近似读数与倾角修正量。指标只作参考。先比较同一个单词的字形，再看整页行距是否符合样本。
