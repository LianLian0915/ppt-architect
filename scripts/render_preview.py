#!/usr/bin/env python3
"""
PPTX 视觉缩略图网格生成脚本 (Contact Sheet Visual QA Helper)
若环境安装了 LibreOffice (soffice) 与 pdftoppm + Pillow，将 .pptx 渲染为逐页缩略图并拼接为单张预览网格图。
用法: python3 render_preview.py <presentation.pptx> [--out preview_grid.png]
"""
import os
import sys
import math
import shutil
import tempfile
from pathlib import Path
import subprocess
import argparse

def render_contact_sheet(pptx_path, out_path="preview_grid.png", cols=3):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    pdftoppm = shutil.which("pdftoppm")
    if not soffice or not pdftoppm:
        print("[SKIP] 当前环境未安装 LibreOffice 或 pdftoppm，跳过 PNG 缩略图渲染（请以 qa_check_pptx.py 结果为准）。")
        return 0

    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("[SKIP] 当前环境未安装 Pillow (PIL)，跳过缩略图网格拼接。")
        return 0

    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            [soffice, "-env:UserInstallation=" + Path(tmpdir,"profile").as_uri(), "--headless", "--convert-to", "pdf", "--outdir", tmpdir, pptx_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        base_name = os.path.splitext(os.path.basename(pptx_path))[0]
        pdf_path = os.path.join(tmpdir, f"{base_name}.pdf")
        png_prefix = os.path.join(tmpdir, "slide")
        subprocess.run(
            [pdftoppm, "-png", "-r", "120", pdf_path, png_prefix],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        slide_imgs = sorted([
            os.path.join(tmpdir, fn) for fn in os.listdir(tmpdir)
            if fn.startswith("slide-") and fn.endswith(".png")
        ])
        if not slide_imgs:
            print("[WARN] 未能从 PDF 提取出页面图像。")
            return 1

        opened = [Image.open(p).convert("RGB") for p in slide_imgs]
        thumb_w = 480
        thumb_h = int(thumb_w * opened[0].height / opened[0].width)
        pad = 20
        rows = math.ceil(len(opened) / cols)
        grid_w = cols * thumb_w + (cols + 1) * pad
        grid_h = rows * thumb_h + (rows + 1) * pad
        canvas = Image.new("RGB", (grid_w, grid_h), (226, 232, 240))
        draw = ImageDraw.Draw(canvas)

        for idx, img in enumerate(opened):
            r = idx // cols
            c = idx % cols
            x = pad + c * (thumb_w + pad)
            y = pad + r * (thumb_h + pad)
            resized = img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            canvas.paste(resized, (x, y))
            draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline=(100, 116, 139), width=2)

        canvas.save(out_path)
        print(f"[OK] 已生成 {len(opened)} 页视觉缩略图拼接网格: {out_path}")
        return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx_path", help="待渲染的 .pptx 文件路径")
    parser.add_argument("--out", default="preview_grid.png", help="输出缩略图网格路径")
    args = parser.parse_args()
    sys.exit(render_contact_sheet(args.pptx_path, args.out))
