# 第三方依赖与图片

README 中六组对照图的笔迹样本、两种生图方法及排版参数见[笔迹生成对照说明](examples/comparisons/NOTES.md)。另附三组图像生成示例，其原件和试写图按[图片来源与许可](examples/gallery/CREDITS.md)逐项标注。项目 MITNC 许可不覆盖第三方原件及采用 CC BY-SA 的试写图。

[项目许可](LICENSE)适用于本项目原创内容。以下依赖均通过包管理器单独安装。发布包不包含第三方源代码、安装目录、OCR 模型权重或外部生成服务。

| 组件 | 用途 | 安装清单 |
| --- | --- | --- |
| NumPy、Pillow | 样本统计和页面处理 | [requirements.txt](requirements.txt) |
| pypdf、pypdfium2、ReportLab | PDF 处理、渲染和底纸 | [requirements.txt](requirements.txt) |
| python-docx | Word 输入输出 | [requirements.txt](requirements.txt) |
| rapidocr-onnxruntime | 可选的本地文字识别 | [requirements-ocr.txt](requirements-ocr.txt) |
| sharp、potrace | 独立 Node 进程处理图稿并输出矢量路径 | [package-lock.json](package-lock.json) |

[potrace 2.1.8](https://github.com/tooolbox/node-potrace/blob/master/package.json) 的包元数据标注 GPL-2.0。[MITNC 上游说明](https://github.com/the-shop/mitnc/tree/v1.1)提示与 GPL 的兼容性限制。项目通过命令行调用脚本并交换 JSON 文件。若计划将依赖、运行环境或派生代码一起分发，请先逐项核查其许可证和分发条件。不要将上游组件改标为本项目许可。

使用外部服务时，需单独核查服务条款、样本授权和数据处理范围。
