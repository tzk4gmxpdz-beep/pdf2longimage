#!/usr/bin/env python3
"""PDF 转长图 / 单页图片 — 纯 Python，零系统依赖。

用法:
    # PDF 转长图（默认）
    python3 pdf2longimage.py report.pdf
    python3 pdf2longimage.py report.pdf -o output.png --zoom 3

    # 输出单页图片到目录
    python3 pdf2longimage.py report.pdf --pages -o ./pages/

    # 横排拼接
    python3 pdf2longimage.py report.pdf --direction horizontal
"""

import argparse
import os
import sys

import fitz  # PyMuPDF
from PIL import Image


def pdf_to_long_image(
    pdf_path: str,
    output_path: str,
    zoom: float = 2.0,
    direction: str = "vertical",
    gap: int = 0,
    background: str = "white",
) -> tuple[int, int]:
    """将 PDF 所有页面拼接为一张长图。

    Returns:
        (width, height) of the output image.
    """
    doc = fitz.open(pdf_path)
    mat = fitz.Matrix(zoom, zoom)
    images = []

    for i in range(len(doc)):
        pix = doc[i].get_pixmap(matrix=mat)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        images.append(img)

    if direction == "vertical":
        total_w = max(img.width for img in images)
        total_h = sum(img.height for img in images) + gap * (len(images) - 1)
        stitched = Image.new("RGB", (total_w, total_h), background)
        y = 0
        for img in images:
            x = (total_w - img.width) // 2
            stitched.paste(img, (x, y))
            y += img.height + gap
    else:  # horizontal
        total_w = sum(img.width for img in images) + gap * (len(images) - 1)
        total_h = max(img.height for img in images)
        stitched = Image.new("RGB", (total_w, total_h), background)
        x = 0
        for img in images:
            y = (total_h - img.height) // 2
            stitched.paste(img, (x, y))
            x += img.width + gap

    stitched.save(output_path, "PNG", optimize=True)
    return total_w, total_h


def pdf_to_pages(pdf_path: str, output_dir: str, zoom: float = 2.0) -> list[str]:
    """将 PDF 每页输出为独立 PNG 文件。

    Returns:
        List of output file paths.
    """
    os.makedirs(output_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    mat = fitz.Matrix(zoom, zoom)
    paths = []

    base = os.path.splitext(os.path.basename(pdf_path))[0]
    for i in range(len(doc)):
        pix = doc[i].get_pixmap(matrix=mat)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        out = os.path.join(output_dir, f"{base}_p{i+1:02d}.png")
        img.save(out, "PNG", optimize=True)
        paths.append(out)

    return paths


def main():
    parser = argparse.ArgumentParser(
        description="PDF 转长图 / 单页图片",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例:
  python3 pdf2longimage.py report.pdf                    # 输出 report_长图.png
  python3 pdf2longimage.py report.pdf -o long.png --zoom 3  # 3x 分辨率
  python3 pdf2longimage.py report.pdf --pages -o ./imgs/     # 每页独立 PNG
  python3 pdf2longimage.py report.pdf --direction horizontal  # 横排拼接
        """,
    )
    parser.add_argument("pdf", help="PDF 文件路径")
    parser.add_argument(
        "-o", "--output",
        help="输出路径（长图默认 <原名>_长图.png；分页模式默认 ./pages/）",
    )
    parser.add_argument(
        "--zoom", type=float, default=2.0,
        help="缩放倍数，越大越清晰 (default: 2.0)",
    )
    parser.add_argument(
        "--direction", choices=["vertical", "horizontal"], default="vertical",
        help="拼接方向 (default: vertical)",
    )
    parser.add_argument(
        "--gap", type=int, default=0,
        help="页面间距，单位像素 (default: 0)",
    )
    parser.add_argument(
        "--background", default="white",
        help="背景色 (default: white)",
    )
    parser.add_argument(
        "--pages", action="store_true",
        help="输出每页独立 PNG 而非拼接",
    )
    parser.add_argument(
        "--count", action="store_true",
        help="仅输出页数，不转换",
    )

    args = parser.parse_args()

    if not os.path.isfile(args.pdf):
        print(f"错误: 文件不存在 — {args.pdf}", file=sys.stderr)
        sys.exit(1)

    # Page count only
    if args.count:
        doc = fitz.open(args.pdf)
        print(len(doc))
        return

    # Per-page mode
    if args.pages:
        out_dir = args.output or "./pages"
        paths = pdf_to_pages(args.pdf, out_dir, args.zoom)
        print(f"已输出 {len(paths)} 页到 {out_dir}/")
        for p in paths:
            print(f"  {p}")
        return

    # Long image mode
    pdf_name = os.path.splitext(os.path.basename(args.pdf))[0]
    out = args.output or f"{pdf_name}_长图.png"
    w, h = pdf_to_long_image(args.pdf, out, args.zoom, args.direction, args.gap, args.background)
    size_mb = os.path.getsize(out) / 1024 / 1024
    pages = len(fitz.open(args.pdf))
    print(f"{pdf_name}.pdf ({pages} 页) → {out}")
    print(f"尺寸: {w}×{h}  |  大小: {size_mb:.1f} MB  |  缩放: {args.zoom}x")


if __name__ == "__main__":
    main()
