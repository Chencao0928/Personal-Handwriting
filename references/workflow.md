# 操作指南

下列命令在解压后的 personal-handwriting 目录运行。首次安装见 [项目入口](../README.zh-CN.md)。自己的稿件建议放在仓库以外的独立目录，示例中用 work 作占位目录。所有输出均请使用新的文件名。脚本默认不访问生成服务。

## 1　整理输入

照片由宿主直接读取。以下命令分别示范渲染扫描 PDF 和抽取 Word 主文档内容。

```sh
python scripts/prepare.py reference.pdf work/scans --scan --pages 1 3
python scripts/prepare.py draft.docx work/source
```

扫描输出 page-0001.png、page-0003.png，供宿主看图。不要把整份扫描档直接传给生成服务。文字输入支持 UTF-8 TXT、MD、DOCX 和有文本层的 PDF，输出 text.txt。扫描件的目标正文需用视觉模型或 OCR 转录。复核 Word 列表、脚注、图片、表格和公式。多栏 PDF 要检查阅读顺序。直接给出的聊天正文可写入 UTF-8 文本文件。

## 2　确定字迹与版式

```sh
python scripts/notes.py profile work/style.json --samples work/scans/page-0001.png work/scans/page-0003.png --mode daily --details "字形偏方，收笔短，偏旁紧凑，短行左对齐。"
python scripts/notes.py init work/book --text work/source/text.txt --samples work/scans/page-0001.png work/scans/page-0003.png --profile work/style.json --rows 12 --cols 28
```

profile 是可选步骤，独立运行时先创建父目录。也可以直接在 init 中指定 --mode、--details。使用 --profile 时在初始化前修改配置，不能同时覆盖模式和文字风格。init 会锁定样本、模板及参数，之后使用新配置需另开任务。

- auto 模式用可辨墨迹行中心的间距变异估算排版强度。样本检查还统计分辨率、对比度、墨迹占比、边缘强度与方向。表格、阴影、多栏可能干扰估计。低质量警告要对照原图确认。只通过几何特征不能辨认书写者，也没有训练个人模型。
- daily 适合日常笔记，quick-notes 用于速记，neat 用于较规整的字，cursive 倾向连笔，template 适合约束较多的页面。模式影响生成提示和默认形变强度。
- style_notes 记录人工或宿主根据原图观察的特点。strength 调整体强度，size、spacing、baseline、slant 分别调字高变化、横向间距变化、行内高低和倾斜变化，取值 0 至 1.2。seed 只固定排版，不能保证模型再生成同一幅图。
- --cols 是软换行宽度，汉字占 1，常见半角字符占半格。保留原文已有分行，尽量避免标点独占行首。--rows 是每页最多的非空行数。换页符 U+000C 可手动分页。不适合直接拆分代码、网址和复杂公式，这类内容应先手动断行并增大 --cols。
- 默认先 1 页，之后每批最多 3 页。14 页按 3、3、3、3、2 处理可用 --plan 3,3,3,3,2。总数不匹配会在建任务前报告实际页数。一次处理 5 页可用 --plan 5。
- --paper plain、ruled、grid 分别为空白、横线、方格。横线和方格使每个非空行对齐纸张行距，方格仅作背景，不强制每个字居中。--template 可指定纵向 A4 PDF 或同宽高比 PNG/JPG。用 --template-page 选择 PDF 页，默认第 1 页。自定义背景与内置横线、方格互斥。模板被用作静态底图，不保留交互表单。
- --width 是书写画布宽度，--left 是左侧起点，--top 是首行中心距页顶的距离，--gap 是行距，单位毫米。默认宽 174、居中、距顶 30、中文行距 11.2，英文行距 15.5。英文样张与调整方法见[英文流程](english.md)。--align 强制等距行中心。短文若字太大可减小宽度。对复杂表单先量好正文区，其他分散字段另行制作。上传模板前移除隐私信息。

### 调节连写和省笔

在 profile 或 init 上使用 --mode cursive，默认强度 85。用 --cursiveness 0 到 100 的整数覆盖书写速度。原有配置若不含此字段，仍按原版处理。想使用新默认值时重新建立配置。此参数同时影响生成提示和排版。已有图稿仅重排不能产生新的连笔，需要重新 request 并获取新图。

- 0 至 19 保留完整字形。20 至 44 以字内连带为主。45 至 64 偶尔跨字连写。
- 65 至 79 适合轻度速记。80 至 94 以短语为单位连写。95 至 100 偏向高度简写的个人草稿。高档位会降低可辨性，数字和姓名建议单独核对。
- 例如使用 --mode cursive --cursiveness 100 --gap 15.5 --details "细笔急写，行首错落，三到五个字连成一组，段间留白。"。多行叠笔时可调大 --gap 或减少每页行数。
- 强度控制是分段提示与连续版式调节的组合，不能保证不同模型或不同样本在同个数值上的结果完全相同。稳定复现需保留已生成图稿、任务参数和版本。

## 3　生成和排版

```sh
python scripts/notes.py request work/book --page 1
python scripts/notes.py render work/book --page 1 --plate work/ink01.png --ocr local
python scripts/notes.py status work/book
```

默认 request 只生成 work/book/requests/001.json。宿主读取 prompt 和 reference_paths，调用可接收参考图的图像工具，保存纯白底图稿为 work/ink01.png，再运行 render。可选生成服务见 [生成渠道](providers.md)。逐行核对图中非空行数。源图应清晰、只含手写内容，单张图稿不超过 1200 万像素。保持原始样本作为后续各批的参考。

- --ocr local 需要安装 requirements-ocr.txt，对合成底纸之前的整页笔迹做本地识别。也可用 --ocr 实际转录.txt 比较独立转录。省略时为 manual，必须人工检查。不要用目标原文冒充 OCR 结果。
- 在任务中的 p001-v001 目录检查 preview.png、review.txt 和 review.json。报告按非空行编号，忽略空白，保留中英文标点差异，突出数字变化和低置信度结果。图稿与原文的空格、缩进仍需人工核对。text-match 不代表每个字的实际形状都正确。
- 若漏字、错字仅限某行，例如第 4 行，用以下命令。先把请求文件交给宿主生成一行，将结果保存为 work/row4.png，再运行第二条。换行错位或比例差异过大时重做整页。整页重做会替换当前版的所有局部修正，旧版本仍保留。

```sh
python scripts/notes.py request work/book --page 1 --line 4
python scripts/notes.py render work/book --page 1 --line 4 --plate work/row4.png --ocr local
```

排版按轮廓中心的纵向分布估计各行位置。短行、粘连或标点误判时，在 render 里传一组从上到下的源图像素纵坐标，例如三行图用 --centers 55 151 256。边缘残线可在 init 时设置 --edge 5 忽略完全落在边缘 5 像素内的轮廓，先检查是否误删标点。试印偏粗时将 render 的 --threshold 减小 5 至 10，细笔断裂时回调。该值影响黑白描摹范围。控制台笔画宽度用 600 dpi 下两倍墨迹面积除以周长估算，实际墨迹以纸面为准。

## 4　复核、批次和恢复

```sh
python scripts/notes.py export work/book --batch 1 --pdf work/check-01.pdf
python scripts/notes.py review work/book --page 1
python scripts/notes.py approve work/book --batch 1
python scripts/notes.py resume work/book --ocr local
```

- preview 可在批准前通过 export --batch 获取，须先排好本批全部页。对每页执行 review。若为 manual 或有差异，逐行确认后加 --accept-diff。只有核对完当前批各页，并且满足约定的用户审批条件后，才能执行 approve。脚本不会认证审批人身份。
- 后续请求与首批相同。把已经生成的图稿放入任务的 incoming/002.png、003.png 等目录路径，按全书页码编号。resume 只处理当前批还没有版本且已有图稿的页。它不会向云端请求图片。要替换已有页，重新执行 render。
- reopen work/book --page 2 会重新打开已批准的第 2 页，完整导出将暂停，直至该页复核并再次批准。其他已通过的页不变。状态文件和预览应保持原样。进程意外终止若留下 .busy，先确认已没有运行中的本任务进程，再手动移走该任务锁。
- 任务目录存有正文、原始文件路径、图稿、矢量轮廓和 OCR 记录。它们不能当成匿名数据。保留期间避免同步或共享。完成后按需清理自己的任务目录，不删除用户原件。

## 5　最终导出

```sh
python scripts/notes.py export work/book --word work/notes.docx --pdf work/notes.pdf
```

可仅指定一种格式。PDF 保留手写矢量路径，正文没有可搜索文本层。Word 按页嵌入图稿，默认 600 dpi，可选 --dpi 300 或 450。为容纳段落标记，Word 内图稿宽约 208 毫米。实际尺寸打印优先用 PDF。若要逐字编辑，请另存可编辑正文，修改后再生成对应页。
