#!/usr/bin/env python3
"""
PPTX 交付前强制几何碰撞、越界与字体一致性检查脚本 (Pre-Delivery QA Gate)
用法: python3 qa_check_pptx.py <path_to_presentation.pptx> [--expected-font "微软雅黑"]
"""
import sys
import math
import argparse
from pptx import Presentation
from pptx.util import Emu

EMU_PER_INCH = 914400

def emu_to_in(val):
    return round(val / EMU_PER_INCH, 3)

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
        # 粗略估算中文字符宽度 ~ 1.0 * font_size_pt，英文 ~ 0.55 * font_size_pt
        eff_chars = sum(1.0 if ord(c) > 127 else 0.55 for c in text)
        chars_per_line = max(1.0, (width_in * 72.0) / font_size_pt)
        lines = max(1, math.ceil(eff_chars / chars_per_line))
        total_height_pt += lines * (font_size_pt * 1.35) + 4.0
    est_emu = int(total_height_pt * 12700)
    return max(shape.height, est_emu)

def rects_overlap(a, b, min_gap_emu=0):
    # a, b = (left, top, right, bottom)
    if a[2] + min_gap_emu <= b[0] or b[2] + min_gap_emu <= a[0]:
        return False
    if a[3] + min_gap_emu <= b[1] or b[3] + min_gap_emu <= a[1]:
        return False
    return True

def check_pptx(pptx_path, expected_font=None):
    prs = Presentation(pptx_path)
    slide_w = prs.slide_width
    slide_h = prs.slide_height
    issues = []
    fonts_found = set()

    for idx, slide in enumerate(prs.slides, start=1):
        boxes = []
        for s in slide.shapes:
            # 跳过全屏背景底板
            if s.width >= slide_w * 0.95 and s.height >= slide_h * 0.95:
                continue
            left, top = s.left, s.top
            right = left + s.width
            est_h = estimate_text_height_emu(s)
            bottom = top + est_h

            # 1. 越界检测
            if left < 0 or top < 0 or right > slide_w + int(0.05 * EMU_PER_INCH) or bottom > slide_h + int(0.05 * EMU_PER_INCH):
                issues.append(
                    f"[第 {idx} 页] 元素 '{s.name}' 越界或文本溢出画布: "
                    f"({emu_to_in(left)}, {emu_to_in(top)}) -> ({emu_to_in(right)}, {emu_to_in(bottom)}) in"
                )

            # 2. 字体收集
            if s.has_text_frame:
                for p in s.text_frame.paragraphs:
                    if p.font and p.font.name:
                        fonts_found.add(p.font.name)
                    for r in p.runs:
                        if r.font and r.font.name:
                            fonts_found.add(r.font.name)

            boxes.append((s.name, (left, top, right, bottom)))

        # 3. 两两重叠检测
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                name_a, rect_a = boxes[i]
                name_b, rect_b = boxes[j]
                if rects_overlap(rect_a, rect_b, min_gap_emu=0):
                    issues.append(
                        f"[第 {idx} 页] 元素重叠冲突: '{name_a}' 与 '{name_b}' 发生边界框交叠"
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
