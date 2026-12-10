#!/usr/bin/env python3
"""
PPTX 交付前强制几何碰撞、越界与字体一致性检查脚本 (Pre-Delivery QA Gate v11)
支持识别 CardBG_* / AccentBar_* / Divider_* 卡片容器与内部子文本的合法嵌套关系，同时严格捕获越界与重叠。
用法: python3 qa_check_pptx.py <path_to_presentation.pptx> [--expected-font "微软雅黑"]
"""
import sys
import math
import argparse
from pptx import Presentation

EMU_PER_INCH = 914400
CONTAINER_PREFIXES = ("cardbg", "accentbar", "divider", "bg_")

def emu_to_in(val):
    return round(val / EMU_PER_INCH, 3)

def is_container_shape(shape):
    name_lower = (shape.name or "").strip().lower()
    if any(name_lower.startswith(p) for p in CONTAINER_PREFIXES):
        return True
    # 无文本的纯装饰细线/装饰条也视为容器/装饰元素
    if not shape.has_text_frame or not (shape.text_frame.text or "").strip():
        if shape.height <= int(0.08 * EMU_PER_INCH) or shape.width <= int(0.08 * EMU_PER_INCH):
            return True
    return False

def estimate_text_height_emu(shape):
    if not shape.has_text_frame:
        return shape.height
    tf = shape.text_frame
    width_in = max(0.5, (shape.width - tf.margin_left - tf.margin_right) / EMU_PER_INCH)
    total_height_pt = (tf.margin_top + tf.margin_bottom) / 12700.0
    for p in tf.paragraphs:
        text = p.text or ""
        font_size_pt = 16.0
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
    return max(shape.height, est_emu)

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

def check_pptx(pptx_path, expected_font=None):
    prs = Presentation(pptx_path)
    slide_w = prs.slide_width
    slide_h = prs.slide_height
    issues = []
    fonts_found = set()

    for idx, slide in enumerate(prs.slides, start=1):
        items = []
        for s in slide.shapes:
            if s.width >= slide_w * 0.95 and s.height >= slide_h * 0.95:
                continue
            left, top = s.left, s.top
            right = left + s.width
            est_h = estimate_text_height_emu(s)
            bottom = top + est_h

            if left < 0 or top < 0 or right > slide_w + int(0.05 * EMU_PER_INCH) or bottom > slide_h + int(0.05 * EMU_PER_INCH):
                issues.append(
                    f"[第 {idx} 页] 元素 '{s.name}' 越界或文本溢出画布: "
                    f"({emu_to_in(left)}, {emu_to_in(top)}) -> ({emu_to_in(right)}, {emu_to_in(bottom)}) in"
                )

            if s.has_text_frame:
                for p in s.text_frame.paragraphs:
                    if p.font and p.font.name:
                        fonts_found.add(p.font.name)
                    for r in p.runs:
                        if r.font and r.font.name:
                            fonts_found.add(r.font.name)

            items.append({
                "name": s.name,
                "rect": (left, top, right, bottom),
                "is_container": is_container_shape(s),
            })

        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a = items[i]
                b = items[j]
                if not rects_overlap(a["rect"], b["rect"], min_gap_emu=0):
                    continue
                # 合法情况：卡片容器/装饰条完全包裹其内部子元素
                if a["is_container"] and not b["is_container"] and rect_contains(a["rect"], b["rect"]):
                    continue
                if b["is_container"] and not a["is_container"] and rect_contains(b["rect"], a["rect"]):
                    continue
                # 若子文本向下溢出超出所属容器底边，仍报告溢出重叠
                if a["is_container"] and not b["is_container"] and b["rect"][3] > a["rect"][3]:
                    issues.append(
                        f"[第 {idx} 页] 文本溢出容器: '{b['name']}' 底部超出所属卡片 '{a['name']}'"
                    )
                    continue
                if b["is_container"] and not a["is_container"] and a["rect"][3] > b["rect"][3]:
                    issues.append(
                        f"[第 {idx} 页] 文本溢出容器: '{a['name']}' 底部超出所属卡片 '{b['name']}'"
                    )
                    continue

                issues.append(
                    f"[第 {idx} 页] 元素重叠冲突: '{a['name']}' 与 '{b['name']}' 发生边界框交叠"
                )

    if expected_font:
        unexpected = [f for f in fonts_found if f != expected_font]
        if unexpected:
            issues.append(f"[全局字体不一致] 期望字体 '{expected_font}'，但检测到其他字体: {unexpected}")
    elif len(fonts_found) > 2:
        issues.append(f"[全局字体警告] 全篇检测到过多字体混用 ({len(fonts_found)} 种): {sorted(fonts_found)}")

    print(f"=== PPTX QA 门禁检查报告: {pptx_path} (共 {len(prs.slides)} 页) ===")
    print(f"检测到的字体集合: {sorted(fonts_found) if fonts_found else ['(继承母版默认)']}")
    if not issues:
        print("[PASS] 0 重叠、0 越界、字体规范检查全部通过！")
        return 0
    else:
        print(f"[FAIL] 共发现 {len(issues)} 项排版/格式问题，请修复后再交付：")
        for item in issues:
            print("  -", item)
        return 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx_path", help="待检查的 .pptx 文件路径")
    parser.add_argument("--expected-font", default=None, help="期望全篇统一的字体名称")
    args = parser.parse_args()
    sys.exit(check_pptx(args.pptx_path, args.expected_font))
