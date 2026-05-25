# pdf2longimage

PDF 转长图 / 单页图片 — 纯 Python，零系统依赖（无需 ImageMagick/poppler/ghostscript）。

## 安装

```bash
pip install PyMuPDF Pillow
# 或
pip install -r requirements.txt
```

## 用法

```bash
# PDF 转长图（默认纵向拼接）
python3 pdf2longimage.py report.pdf

# 指定输出路径 + 3x 分辨率
python3 pdf2longimage.py report.pdf -o long.png --zoom 3

# 每页独立输出 PNG
python3 pdf2longimage.py report.pdf --pages -o ./images/

# 横向拼接 + 页间距
python3 pdf2longimage.py report.pdf --direction horizontal --gap 10

# 仅查页数
python3 pdf2longimage.py report.pdf --count
```

## 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-o, --output` | 输出路径 | `<原名>_长图.png` |
| `--zoom` | 缩放倍数 | 2.0 |
| `--direction` | vertical / horizontal | vertical |
| `--gap` | 页面间距 (px) | 0 |
| `--background` | 背景色 | white |
| `--pages` | 每页独立输出 | — |
| `--count` | 仅输出页数 | — |

## 原理

- **PyMuPDF** — 将 PDF 每页渲染为像素矩阵
- **Pillow** — 创建空白画布，逐页纵向拼接，输出 PNG
