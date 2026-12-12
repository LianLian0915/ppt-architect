#!/usr/bin/env python3
"""PPT Architect review panel for MCP Apps hosts."""
import argparse
import base64
import binascii
import io
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from pptx import Presentation
from lxml.etree import XMLSyntaxError
from pptx.exc import PackageNotFoundError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from qa_check_pptx import analyze_pptx

URI = "ui://ppt-architect/review.html"
MAX_FILE = 5 * 1024 * 1024
MAX_EXPANDED = 64 * 1024 * 1024
mcp = FastMCP("PPT Architect Review", host="127.0.0.1", stateless_http=True)


@mcp.resource(URI, mime_type="text/html;profile=mcp-app")
def review_page() -> str:
    html = (HERE / "panel.html").read_text(encoding="utf-8")

    # Embedded MCP views have no relative file server.
    def embed_preview(match):
        data = (HERE / match[1]).read_bytes()
        return 'src="data:image/webp;base64,' + base64.b64encode(data).decode("ascii") + '"'

    return re.sub(r'src="(previews/[a-z-]+\.webp)"', embed_preview, html)


@mcp.tool(meta={"ui": {"resourceUri": URI}})
def open_review() -> str:
    """Open the PPT Architect panel to choose a web layout reference or review a PPTX."""
    return "请在面板选择网页模板与排版参考，或上传 PPTX 检查。纯文本客户端可在对话中提供参考网页，或运行 scripts/qa_check_pptx.py。"


def slide_preview(slide, width, height):
    title = slide.shapes.title
    boxes = []
    for shape in slide.shapes:
        if len(boxes) == 24:
            break
        if shape.width <= 0 or shape.height <= 0:
            continue
        text = shape.text.strip() if shape.has_text_frame else ""
        kind = "表格" if shape.has_table else "图表" if shape.has_chart else ""
        boxes.append({
            "x": round(100 * shape.left / width, 2),
            "y": round(100 * shape.top / height, 2),
            "w": round(100 * shape.width / width, 2),
            "h": round(100 * shape.height / height, 2),
            "text": (text or kind)[:80],
        })
    heading = title.text.strip() if title is not None else next(
        (box["text"].splitlines()[0] for box in boxes if box["text"]), ""
    )
    return {"title": heading[:100], "boxes": boxes}


@mcp.tool(meta={"ui": {"visibility": ["app"]}},
          structured_output=True,
          annotations={"readOnlyHint": True, "openWorldHint": False})
def review_pptx(filename: str, content_base64: str, expected_font: str = "") -> dict[str, Any]:
    """Inspect an explicitly selected PPTX supplied as bytes, up to 5 MiB."""
    if not filename.lower().endswith(".pptx") or len(content_base64) > 4 * ((MAX_FILE + 2) // 3):
        return {"error": "请选择 5 MiB 以内的 .pptx 文件。"}
    try:
        raw = base64.b64decode(content_base64, validate=True)
        if len(raw) > MAX_FILE:
            return {"error": "请选择 5 MiB 以内的 .pptx 文件。"}
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            parts = archive.infolist()
            if len(parts) > 4000 or sum(part.file_size for part in parts) > MAX_EXPANDED:
                return {"error": "文件解压后超过处理上限。请精简媒体或拆分演示文稿。"}
            if sum(bool(re.fullmatch(r"ppt/slides/slide\d+\.xml", part.filename)) for part in parts) > 60:
                return {"error": "最多可审阅 60 页。请拆分演示文稿后重试。"}
        deck = Presentation(io.BytesIO(raw))
        if not 0 < len(deck.slides) <= 60 or min(deck.slide_width, deck.slide_height) <= 0:
            return {"error": "请选择含 1 至 60 页且画布尺寸有效的演示文稿。"}
        if any(len(slide.shapes) > 160 for slide in deck.slides):
            return {"error": "单页最多可检查 160 个形状。请精简或拆分页后重试。"}
        report = analyze_pptx(deck, expected_font.strip()[:80] or None)
        issues = report["issues"]
        return {
            "filename": filename.replace("\\", "/").rsplit("/", 1)[-1][:160],
            "aspect": deck.slide_width / deck.slide_height,
            "slides": [slide_preview(slide, deck.slide_width, deck.slide_height) for slide in deck.slides],
            "issues": [{"page": issue["page"], "message": issue["message"][:240]} for issue in issues[:120]],
            "issue_count": len(issues),
            "warnings": report["warnings"],
            "fonts": [font[:80] for font in report["fonts"][:20]],
        }
    except (binascii.Error, zipfile.BadZipFile, PackageNotFoundError, XMLSyntaxError,
            KeyError, TypeError, ValueError, AttributeError, IndexError, OSError, ZeroDivisionError, RuntimeError):
        return {"error": "无法读取文件。请在 PowerPoint 中重新另存为 .pptx 后重试。"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--http", action="store_true", help="Serve loopback Streamable HTTP on port 8000")
    args = parser.parse_args()
    mcp.run(transport="streamable-http" if args.http else "stdio")
