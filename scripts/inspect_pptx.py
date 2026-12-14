#!/usr/bin/env python3
"""
旧 PPTX 深度解构脚本 (PPTX Inventory & Theme Extractor v12)
提取画布尺寸、可用母版版式、主题色板、已用字体及每页形状坐标与文本/表格/图表摘要。
用法: python3 inspect_pptx.py <old_deck.pptx> [--json-out inspect_report.json]
"""
import re
import sys
import json
import zipfile
import argparse
import xml.etree.ElementTree as ET
from collections import Counter
from pptx import Presentation

EMU_PER_INCH = 914400

def emu_to_in(val):
    return round(val / EMU_PER_INCH, 3)

def extract_theme_info(pptx_path):
    colors = {}
    fonts = {}
    try:
        with zipfile.ZipFile(pptx_path, "r") as zf:
            theme_files = sorted([n for n in zf.namelist() if n.startswith("ppt/theme/theme") and n.endswith(".xml")])
            if not theme_files:
                return colors, fonts
            xml_bytes = zf.read(theme_files[0])
            root = ET.fromstring(xml_bytes)
            ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
            clr_scheme = root.find(".//a:clrScheme", ns)
            if clr_scheme is not None:
                for child in clr_scheme:
                    tag = child.tag.split("}")[-1]
                    srgb = child.find(".//a:srgbClr", ns)
                    sys_clr = child.find(".//a:sysClr", ns)
                    if srgb is not None and "val" in srgb.attrib:
                        colors[tag] = "#" + srgb.attrib["val"]
                    elif sys_clr is not None and "lastClr" in sys_clr.attrib:
                        colors[tag] = "#" + sys_clr.attrib["lastClr"]
            font_scheme = root.find(".//a:fontScheme", ns)
            if font_scheme is not None:
                for kind in ("majorFont", "minorFont"):
                    node = font_scheme.find(f".//a:{kind}", ns)
                    if node is not None:
                        latin = node.find("a:latin", ns)
                        ea = node.find("a:ea", ns)
                        fonts[kind] = {
                            "latin": latin.attrib.get("typeface") if latin is not None else "",
                            "east_asian": ea.attrib.get("typeface") if ea is not None else "",
                        }
    except Exception as exc:
        colors["_error"] = str(exc)
    return colors, fonts

def inspect_pptx(pptx_path, json_out=None):
    prs = Presentation(pptx_path)
    theme_colors, theme_fonts = extract_theme_info(pptx_path)
    font_counter = Counter()
    size_counter = Counter()

    layouts = []
    for idx, layout in enumerate(prs.slide_layouts):
        layouts.append({"index": idx, "name": layout.name})

    slides_report = []
    for s_idx, slide in enumerate(prs.slides, start=1):
        shapes_info = []
        total_chars = 0
        has_table = False
        has_chart = False
        for sh in slide.shapes:
            entry = {
                "id": sh.shape_id,
                "name": sh.name,
                "layout": slide.slide_layout.name,
                "box_in": {
                    "left": emu_to_in(sh.left),
                    "top": emu_to_in(sh.top),
                    "width": emu_to_in(sh.width),
                    "height": emu_to_in(sh.height),
                },
                "has_text": sh.has_text_frame,
                "has_table": sh.has_table,
                "has_chart": sh.has_chart,
                "text_preview": "",
            }
            if sh.has_text_frame:
                txt = (sh.text_frame.text or "").strip()
                total_chars += len(txt)
                entry["text_preview"] = txt.replace("\n", " ")[:80]
                for p in sh.text_frame.paragraphs:
                    if p.font and p.font.name:
                        font_counter[p.font.name] += 1
                    if p.font and p.font.size:
                        size_counter[round(p.font.size.pt, 1)] += 1
                    for r in p.runs:
                        if r.font and r.font.name:
                            font_counter[r.font.name] += 1
                        if r.font and r.font.size:
                            size_counter[round(r.font.size.pt, 1)] += 1
            if sh.has_table:
                has_table = True
                rows = len(sh.table.rows)
                cols = len(sh.table.columns)
                entry["table_dim"] = f"{rows}x{cols}"
                for row in sh.table.rows:
                    for cell in row.cells:
                        total_chars += len((cell.text or "").strip())
                        for p in cell.text_frame.paragraphs:
                            if p.font and p.font.name:
                                font_counter[p.font.name] += 1
                            for r in p.runs:
                                if r.font and r.font.name:
                                    font_counter[r.font.name] += 1
            if sh.has_chart:
                has_chart = True
            shapes_info.append(entry)

        notes = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        notes = notes.text if notes is not None else ""
        visible = " ".join(sh.text for sh in slide.shapes if sh.has_text_frame)
        terms = r"(?<![A-Za-z0-9])\d+(?:\.\d+)?%?"
        extra = sorted(set(re.findall(terms, notes))-set(re.findall(terms, visible)))
        arrows=sum(1 for tag in slide._element.iter()
                   if str(tag.tag).endswith(('}headEnd','}tailEnd')) and tag.get('type','none')!='none')
        slides_report.append({
            "notes": notes,
            "numbers_only_in_notes": extra,
            "image_count": sum(sh.shape_type==13 for sh in slide.shapes),
            "arrow_count": arrows,
            "connector_count": sum(sh.shape_type==9 for sh in slide.shapes),
            "missing_material": len(re.findall('待提供|待补充',visible)),
            "slide_num": s_idx,
            "layout_name": slide.slide_layout.name,
            "shape_count": len(shapes_info),
            "total_chars": total_chars,
            "has_table": has_table,
            "has_chart": has_chart,
            "dense_warning": total_chars > 140,
            "shapes": shapes_info,
        })

    report = {
        "file": pptx_path,
        "slide_size_in": {
            "width": emu_to_in(prs.slide_width),
            "height": emu_to_in(prs.slide_height),
        },
        "slide_count": len(prs.slides),
        "theme_colors": theme_colors,
        "theme_fonts": theme_fonts,
        "fonts_used_top": dict(font_counter.most_common(10)),
        "font_sizes_pt_top": dict(size_counter.most_common(10)),
        "available_layouts": layouts,
        "slides": slides_report,
    }

    print(f"=== 旧 PPTX 结构解构报告: {pptx_path} ===")
    print(f"画布尺寸: {report['slide_size_in']['width']} x {report['slide_size_in']['height']} in | 总页数: {report['slide_count']}")
    print(f"主题色板: {theme_colors}")
    print(f"已用字体统计: {report['fonts_used_top'] or report['theme_fonts']}")
    layout_summary = [f"{item['index']}:{item['name']}" for item in layouts]
    print(f"可用母版版式: {layout_summary}")
    for sr in slides_report:
        flag = " [文字过密/建议重构]" if sr["dense_warning"] else ""
        print(f"  - 第 {sr['slide_num']:02d} 页 | 版式: {sr['layout_name']} | 形状数: {sr['shape_count']} | 总字数: {sr['total_chars']} | 表格: {sr['has_table']} | 图表: {sr['has_chart']}{flag}")

    if json_out:
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"[OK] 完整 JSON 报告已保存至: {json_out}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx_path", help="待解析的旧 .pptx 文件路径")
    parser.add_argument("--json-out", default=None, help="输出 JSON 结构报告路径")
    args = parser.parse_args()
    inspect_pptx(args.pptx_path, args.json_out)
