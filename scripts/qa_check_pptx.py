#!/usr/bin/env python3
"""
PPTX 交付前强制几何碰撞、越界、表格溢出与字体一致性检查脚本 (Pre-Delivery QA Gate v12)
支持：
1. 识别 CardBG_* / bg_* 卡片容器与内部子文本的合法嵌套关系，并跳过 AccentBar_* / Divider_* 装饰细条；
2. 逐行逐单元格估算表格（shape.has_table）真实换行高度，防止表格向下溢出压盖页脚；
3. 检测原生图表（shape.has_chart）与其他前景元素的边界碰撞；
4. 检查全篇文本框、表格单元格的字体一致性。
用法: python3 qa_check_pptx.py <path_to_presentation.pptx> [--expected-font "微软雅黑"] [--strict-visual]
"""
import sys
import math
import argparse
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

EMU_PER_INCH = 914400
CONTAINER_PREFIXES = ("cardbg", "bg_")
DECORATOR_PREFIXES = ("accentbar", "divider", "line_", "connector_")

def emu_to_in(val):
    return round(val / EMU_PER_INCH, 3)

def classify_shape(shape):
    name_lower = (shape.name or "").strip().lower()
    if shape.shape_type == MSO_SHAPE_TYPE.LINE or name_lower.startswith(DECORATOR_PREFIXES):
        return "decorator"
    if any(name_lower.startswith(p) for p in CONTAINER_PREFIXES):
        return "container"
    if not shape.has_text_frame or not (shape.text_frame.text or "").strip():
        if not shape.has_table and not shape.has_chart and shape.shape_type != MSO_SHAPE_TYPE.PICTURE:
            if shape.height <= int(0.08 * EMU_PER_INCH) or shape.width <= int(0.08 * EMU_PER_INCH):
                return "decorator"
    return "foreground"

def is_visual_carrier(shape):
    return (
        shape.has_table or shape.has_chart
        or shape.shape_type in (MSO_SHAPE_TYPE.PICTURE, MSO_SHAPE_TYPE.LINE)
        or (shape.name or "").strip().lower().startswith((*CONTAINER_PREFIXES, "connector_"))
    )

def estimate_text_frame_height_emu(tf, box_width_emu, fallback_height_emu=0):
    width_in = max(0.4, (box_width_emu - tf.margin_left - tf.margin_right) / EMU_PER_INCH)
    total_height_pt = (tf.margin_top + tf.margin_bottom) / 12700.0
    for p in tf.paragraphs:
        text = p.text or ""
        font_size_pt = 15.0
        if p.font and p.font.size:
            font_size_pt = p.font.size.pt
        else:
            for r in p.runs:
                if r.font and r.font.size:
                    font_size_pt = r.font.size.pt
                    break
        eff_chars = sum(1.0 if ord(c) > 127 else 0.55 for c in text)
        chars_per_line = max(1.0, (width_in * 72.0) / font_size_pt)
        lines = max(1, math.ceil(eff_chars / chars_per_line))
        total_height_pt += lines * (font_size_pt * 1.35) + 4.0
    est_emu = int(total_height_pt * 12700)
    return max(fallback_height_emu, est_emu)

def estimate_shape_height_emu(shape):
    if shape.has_table:
        tbl = shape.table
        total_h = 0
        col_widths = [c.width for c in tbl.columns]
        for row in tbl.rows:
            row_max_h = row.height
            for c_idx, cell in enumerate(row.cells):
                c_w = col_widths[c_idx] if c_idx < len(col_widths) else int(1.5 * EMU_PER_INCH)
                cell_h = estimate_text_frame_height_emu(cell.text_frame, c_w, row.height)
                if cell_h > row_max_h:
                    row_max_h = cell_h
            total_h += row_max_h
        return max(shape.height, total_h)
    if shape.has_text_frame:
        return estimate_text_frame_height_emu(shape.text_frame, shape.width, shape.height)
    return shape.height

def rects_overlap(a, b, min_gap_emu=0):
    if a[2] + min_gap_emu <= b[0] or b[2] + min_gap_emu <= a[0]:
        return False
    if a[3] + min_gap_emu <= b[1] or b[3] + min_gap_emu <= a[1]:
        return False
    return True

def rect_contains(outer, inner, tol_emu=int(0.05 * EMU_PER_INCH)):
    return (
        outer[0] - tol_emu <= inner[0]
        and outer[1] - tol_emu <= inner[1]
        and outer[2] + tol_emu >= inner[2]
        and outer[3] + tol_emu >= inner[3]
    )

def collect_fonts_from_tf(tf, fonts_found):
    for p in tf.paragraphs:
        if p.font and p.font.name:
            fonts_found.add(p.font.name)
        for r in p.runs:
            if r.font and r.font.name:
                fonts_found.add(r.font.name)
            for east in r._r.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}ea'):
                if east.get('typeface'):
                    fonts_found.add(east.get('typeface'))

def analyze_pptx(prs, expected_font=None, strict_visual=False):
    slide_w = prs.slide_width
    slide_h = prs.slide_height
    issues = []
    visual_warnings = []
    fonts_found = set()
    content_slides = 0

    def add_issue(page, message):
        issues.append({"page": page, "message": message})

    for idx, slide in enumerate(prs.slides, start=1):
        items = []
        text_boxes = 0
        has_visual = False
        for s in slide.shapes:
            if s.width >= slide_w * 0.95 and s.height >= slide_h * 0.95:
                continue
            has_visual = has_visual or is_visual_carrier(s)
            if s.has_text_frame and s.text_frame.text.strip():
                text_boxes += 1
            role = classify_shape(s)
            if role == "decorator":
                continue

            left, top = s.left, s.top
            right = left + s.width
            est_h = estimate_shape_height_emu(s)
            bottom = top + est_h

            kind = "表格" if s.has_table else ("图表" if s.has_chart else "元素")
            if left < 0 or top < 0 or right > slide_w + int(0.05 * EMU_PER_INCH) or bottom > slide_h + int(0.05 * EMU_PER_INCH):
                add_issue(idx,
                    f"{kind} '{s.name}' 越界或内容换行溢出画布: "
                    f"({emu_to_in(left)}, {emu_to_in(top)}) -> ({emu_to_in(right)}, {emu_to_in(bottom)}) in"
                )

            if s.has_text_frame:
                collect_fonts_from_tf(s.text_frame, fonts_found)
            if s.has_table:
                for row in s.table.rows:
                    for cell in row.cells:
                        collect_fonts_from_tf(cell.text_frame, fonts_found)

            items.append({
                "name": s.name,
                "kind": kind,
                "rect": (left, top, right, bottom),
                "role": role,
            })

        if idx > 1 and text_boxes > 2:
            content_slides += 1
            if not has_visual:
                visual_warnings.append({
                    "page": idx,
                    "message": "缺少视觉载体。可考虑使用指标卡、统计图表或带连接线的示意图。",
                })

        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a = items[i]
                b = items[j]
                if not rects_overlap(a["rect"], b["rect"], min_gap_emu=0):
                    continue
                if a["role"] == "container" and b["role"] == "foreground":
                    if rect_contains(a["rect"], b["rect"]):
                        continue
                    if b["rect"][3] > a["rect"][3]:
                        add_issue(idx,
                            f"内容溢出容器: '{b['name']}' 底部超出所属卡片 '{a['name']}'"
                        )
                        continue
                if b["role"] == "container" and a["role"] == "foreground":
                    if rect_contains(b["rect"], a["rect"]):
                        continue
                    if a["rect"][3] > b["rect"][3]:
                        add_issue(idx,
                            f"内容溢出容器: '{a['name']}' 底部超出所属卡片 '{b['name']}'"
                        )
                        continue

                add_issue(idx,
                    f"碰撞冲突: {a['kind']} '{a['name']}' 与 {b['kind']} '{b['name']}' 发生边界框交叠"
                )

    if expected_font:
        unexpected = sorted(fonts_found - set(expected_font.split(",")))
        if unexpected:
            add_issue(None, f"[全局字体不一致] 期望字体 '{expected_font}'，但检测到其他字体: {unexpected}")
    elif len(fonts_found) > 2:
        add_issue(None, f"[全局字体警告] 全篇检测到过多字体混用 ({len(fonts_found)} 种): {sorted(fonts_found)}")

    pure_text_count = len(visual_warnings)
    if content_slides and pure_text_count / content_slides > 0.20:
        visual_warnings.append({
            "page": None,
            "message": f"纯文字内容页占比 {pure_text_count}/{content_slides}，超过 20%。",
        })
    if strict_visual:
        issues.extend(visual_warnings)
    return {"issues": issues, "fonts": sorted(fonts_found), "warnings": visual_warnings}

def check_pptx(pptx_path, expected_font=None, strict_visual=False):
    prs = Presentation(pptx_path)
    report = analyze_pptx(prs, expected_font, strict_visual)
    issues = report["issues"]
    fonts_found = report["fonts"]
    print(f"=== PPTX QA 门禁检查报告 v0.16.0: {pptx_path} (共 {len(prs.slides)} 页) ===")
    print(f"检测到的字体集合: {sorted(fonts_found) if fonts_found else ['(继承母版默认)']}")
    if report["warnings"] and not strict_visual:
        print(f"[WARN] 视觉密度建议 ({len(report['warnings'])} 项)：")
        for warning in report["warnings"]:
            prefix = f"[第 {warning['page']} 页] " if warning["page"] is not None else ""
            print("  -", prefix + warning["message"])
    if not issues:
        print("[PASS] 0 重叠、0 越界、表格与图表安全区及字体规范检查全部通过！")
        return 0
    else:
        print(f"[FAIL] 共发现 {len(issues)} 项排版/格式问题，请修复后再交付：")
        for item in issues:
            prefix = f"[第 {item['page']} 页] " if item["page"] is not None else ""
            print("  -", prefix + item["message"])
        return 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx_path", help="待检查的 .pptx 文件路径")
    parser.add_argument("--expected-font", default=None, help="逗号分隔的允许字体")
    parser.add_argument("--strict-visual", action="store_true", help="将纯文字页警告视为检查失败")
    args = parser.parse_args()
    sys.exit(check_pptx(args.pptx_path, args.expected_font, args.strict_visual))
