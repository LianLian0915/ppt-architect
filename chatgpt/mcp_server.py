#!/usr/bin/env python3
"""
PPT Architect — ChatGPT 桌面版本地 MCP 插件入口 (FastMCP Server v0.22.0)
在不修改核心 scripts/*.py 接口的前提下，将解构、QA 门禁与视觉预览封装为标准 MCP Tools 与 Resources。
"""
import os
import io
import sys
import contextlib

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
SCRIPTS_DIR = os.path.join(ROOT_DIR, "scripts")
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
REFS_DIR = os.path.join(ROOT_DIR, "references")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:
    sys.stderr.write(
        "缺少 MCP 依赖库，请先执行: pip install mcp\n"
        f"原始错误: {exc}\n"
    )
    sys.exit(1)

import inspect_pptx
import qa_check_pptx
import render_preview

mcp = FastMCP("ppt-architect")


@mcp.tool()
def inspect_pptx_tool(pptx_path: str, json_out: str = "") -> str:
    """解构旧 PPTX 文件的画布尺寸、可用母版版式、主题色板、字体分布及每页形状坐标与字数密度。"""
    if not os.path.exists(pptx_path):
        return f"[ERROR] 文件不存在: {pptx_path}"
    buf = io.StringIO()
    out_file = json_out.strip() or None
    with contextlib.redirect_stdout(buf):
        inspect_pptx.inspect_pptx(pptx_path, out_file)
    return buf.getvalue()


@mcp.tool()
def qa_check_pptx_tool(pptx_path: str, expected_font: str = "", strict_visual: bool = False) -> str:
    """对生成的 .pptx 执行交付前强制 QA 门禁：检测元素重叠、表格换行溢出、越界、字体一致性及纯文字视觉密度。"""
    if not os.path.exists(pptx_path):
        return f"[ERROR] 文件不存在: {pptx_path}"
    buf = io.StringIO()
    font_arg = expected_font.strip() or None
    with contextlib.redirect_stdout(buf):
        exit_code = qa_check_pptx.check_pptx(pptx_path, font_arg, strict_visual)
    return f"EXIT_CODE={exit_code}\n" + buf.getvalue()


@mcp.tool()
def render_preview_tool(pptx_path: str, out_path: str = "preview_grid.png", cols: int = 3) -> str:
    """调用本机 LibreOffice 与 pdftoppm 将 .pptx 渲染为逐页缩略图拼接网格，供视觉巡检。"""
    if not os.path.exists(pptx_path):
        return f"[ERROR] 文件不存在: {pptx_path}"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exit_code = render_preview.render_contact_sheet(pptx_path, out_path, cols)
    return f"EXIT_CODE={exit_code}\n" + buf.getvalue()


@mcp.resource("ppt://template/html")
def get_html_template() -> str:
    """获取标准 1280x720 (16:9) 咨询与科研级演示文稿 HTML 母版（含 5 套主题色板、战略路线图和决策页）。"""
    path = os.path.join(ASSETS_DIR, "template.html")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@mcp.resource("ppt://rules/rewrite")
def get_rewrite_rules() -> str:
    """获取旧 PPTX 深度解构、母版克隆与安全合并改写规范。"""
    path = os.path.join(REFS_DIR, "route_rewrite.md")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@mcp.resource("ppt://rules/new-deck")
def get_new_deck_rules() -> str:
    """获取新稿策划、样张选择与版式规则。"""
    path = os.path.join(REFS_DIR, "route_new_deck.md")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@mcp.resource("ppt://rules/visual-charts")
def get_visual_chart_rules() -> str:
    """获取工程图表、可编辑对象和渲染复核规范。"""
    path = os.path.join(REFS_DIR, "visual_and_charts.md")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@mcp.resource("ppt://rules/planning")
def planning_rules() -> str:
    """主动策划、论证图和语义复核。"""
    with open(os.path.join(REFS_DIR, "planning.md"), encoding="utf-8") as f:
        return f.read()


@mcp.resource("ppt://rules/workflow")
def get_workflow() -> str:
    """获取 v0.22.0 分轮确认、项目保存与预览操作说明。"""
    with open(os.path.join(REFS_DIR, "workflow.md"), encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    mcp.run()
