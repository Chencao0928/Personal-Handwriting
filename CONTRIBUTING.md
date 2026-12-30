# 开发指南

根目录就是 Skill 的源码目录。修改后用合成图片验证，避免把个人样本、实际任务和访问凭据放入版本控制。

## 本地开发

推荐 Python 3.12 和 Node.js 22。以下命令在仓库根目录运行。Windows 也可以直接用 `.venv\Scripts\python.exe` 代替激活后的 python。

```sh
python -m venv .venv
```

在 PowerShell 运行 `.\.venv\Scripts\Activate.ps1`，在 macOS 或 Linux 运行 `source .venv/bin/activate`。

```sh
python -m pip install -r requirements-ocr.txt
npm ci
python scripts/notes.py --version
python -m unittest discover -s tests -v
```

## 维护入口

| 文件 | 职责 |
| --- | --- |
| [SKILL.md](SKILL.md)、[agents/openai.yaml](agents/openai.yaml) | 宿主调用说明和展示信息 |
| [prepare.py](scripts/prepare.py)、[notes.py](scripts/notes.py) | 文本导入、分页、任务状态和命令行 |
| [style.py](scripts/style.py)、[providers.py](scripts/providers.py) | 样本分析、中文书写提示和可选服务 |
| [english.py](scripts/english.py)、[rhythm.py](scripts/rhythm.py) | 英文字形测量、词距和行内走势 |
| [trace.cjs](scripts/trace.cjs)、[layout.py](scripts/layout.py) | 矢量轮廓、排版和行间避让 |
| [paper.py](scripts/paper.py)、[proof.py](scripts/proof.py)、[export.py](scripts/export.py) | 模板、校对和导出 |

调整笔迹时固定参考图、原文和 seed，分别比较局部字形与整页行距。分别运行 [中文示例](README.zh-CN.md) 和 [英文示例](references/english.md)。新增功能时补充 tests 下的离线测试。

图像描摹只把本地图片解码后得到的 PNG 缓冲区交给 potrace。为避免引入旧版 phin，package.json 将 @jimp/core 的 phin 依赖固定在 3.7.1。该版本的网络请求接口与旧版不同，请勿直接向 Jimp 传入 URL。升级依赖时请重新检查此覆盖项，并对比中英文示例的轮廓。

## 版本与发布

1. 用 `npm version 0.0.2 --no-git-tag-version` 同步修改两份包清单，版本号按实际需要替换。命令行读取 package.json。同步更新中英文 README 和变更记录，若任务格式改变，补充旧任务兼容性测试。
2. 运行测试，检查 `git status --short` 和 `git diff --cached`。新增发布文件时同步维护 [打包清单](tools/package_skill.py)。
3. 运行 `python tools/package_skill.py`。工具按明确清单打包当前工作树，输出到 dist，并生成 SHA-256 校验文件。仅发布审核过的 Git 提交或发布包。
4. 在干净目录解压，安装依赖，再次运行测试。确认变更记录、版本号与标签一致。
