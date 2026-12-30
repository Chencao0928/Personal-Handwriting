# 生成渠道与边界

## 默认宿主

执行 request 时默认 --provider host，只在本地生成包含 prompt、reference_paths 和 expected_lines 的 JSON 请求。宿主或用户可以把它交给支持参考图的模型。路径仅供本地寻址。不要把整个请求 JSON、任务目录或用户的其他文件上传。宿主工具是否在云端处理取决于具体服务。已有白底图稿可以直接进入 render。

## 可选的两个服务适配器

这些接口均要求用户主动选择服务并允许发送指定参考图和目标文字。服务可能收费。图片的完整字节（可能含元数据）、风格描述和本页正文将发送给所选提供商，先在本地备好适合共享的样本副本。不要使用含定位信息、签章或无关身份资料的文件。

1. 配置相应环境变量 OPENAI_API_KEY 或 GEMINI_API_KEY，不要在命令行粘贴密钥。脚本不读取 .env 文件。
2. 选择账号可用、支持参考图输入和 PNG 输出的图像模型。将下面的 MODEL_ID 改为实际模型 ID，命令二选一。也可添加 --line N 仅请求特定行。

```sh
python scripts/notes.py request work/book --page 1 --provider openai --model MODEL_ID --output work/book/incoming/001.png --allow-upload
python scripts/notes.py request work/book --page 1 --provider gemini --model MODEL_ID --output work/book/incoming/001.png --allow-upload
```

3. 每条命令至多请求一次。只允许对应的固定服务地址，不自动跟随重定向或重试。返回的图稿会保存到指定的新 PNG 文件。失败时先检查模型能力、服务状态、返回格式和权限，不自动更换服务。确认图片没有缺行后再 resume 或 render。

API 实现参考 [OpenAI Images Edit](https://developers.openai.com/api/reference/resources/images/methods/edit) 和 [Google generateContent](https://ai.google.dev/api/generate-content)。本地测试覆盖请求构造、模拟返回解析和上传开关。没有针对实际账号或具体付费模型做线上验收。
