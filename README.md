# Z-Image-Turbo

基于 ComfyUI + GGUF 模型的本地 AI 文生图工具。

## 功能

- 本地 GPU 推理，无需联网
- 支持自定义尺寸、步数、种子
- 自动启动 ComfyUI 服务

## 依赖

- ComfyUI（需提前安装）
- GGUF 模型文件（放在 ComfyUI/models/ 下）

## 使用

```bash
# 命令行
python generate.py -p "一只可爱的猫" -o output.png

# Windows 批处理
imgen.bat "prompt text" output.png
```

## 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-p, --prompt` | 文本描述 | 必填 |
| `-o, --output` | 输出路径 | 自动生成 |
| `-s, --steps` | 推理步数 | 8 |
| `--size` | 图片尺寸 | 1024 |
| `--width` | 宽度 | 同 size |
| `--height` | 高度 | 同 size |
| `--seed` | 随机种子 | 随机 |

## 环境变量

| 变量 | 说明 |
|------|------|
| `COMFYUI_DIR` | ComfyUI 安装目录 |
| `COMFYUI_PORT` | ComfyUI 端口（默认 8188） |
| `IMAGE_OUTPUT_DIR` | 输出目录 |
