"""「学一学」演示画面（一）：乘法、除法、分数、小数、面积等数形结合演示。"""
from __future__ import annotations

import math

import pygame

from . import theme as T
from .fonts import draw_fraction, draw_text, fit_size, font, wrap_lines
from .lesson_kit import add, badge, caption, chip, ink, on, token
from .visuals import darken, lighten, rrect


def _cl(v: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, v))


# ---------------------------------------------------------------------------
# 1. 点子图：拆开算乘法
# ---------------------------------------------------------------------------
def init_mul_split(p):
    return {"split": False}


def draw_mul_split(s, p, rect, t, st, accent, mouse):
    hs = []
    a = int(p.get("a", 12))
    b = int(p.get("b", 3))
    extra = int(p.get("extra_zero", 0))
    shown_a = a * (10 ** extra)
    split = bool(st.get("split", False))
    head = f"{shown_a} × {b}" + (f" = {shown_a * b}" if split else " = ？")
    draw_text(s, head, (rect.centerx, rect.y + 14), 30, T.INK, True, anchor="midtop")

    gap = 24 if a * 24 <= rect.w - 120 else 20
    grid_w = a * gap
    grid_h = b * gap
    gx = rect.centerx - grid_w // 2
    gy = rect.y + 104
    tens = (a // 10) * 10
    ones = a % 10

    if split:
        pad = 14
        rrect(s, pygame.Rect(gx - pad, gy - pad + 4, tens * gap + pad, grid_h + pad),
              lighten(accent, 0.84), 14, border=2, border_color=lighten(accent, 0.45))
        if ones > 0:
            rrect(s, pygame.Rect(gx + tens * gap - pad + 4, gy - pad + 4, ones * gap + pad - 4, grid_h + pad),
                  lighten(T.BLUE, 0.85), 14, border=2, border_color=lighten(T.BLUE, 0.45))

    r = 6 if gap >= 24 else 5
    total_dots = a * b
    for i in range(total_dots):
        col, row = i % a, i // a
        if t < 0.08 + i * (0.5 / max(1, total_dots)):
            continue
        cx = gx + col * gap + gap // 2
        cy = gy + row * gap + gap // 2
        colr = accent if col < tens else (T.BLUE if split else accent)
        pygame.draw.circle(s, colr, (cx, cy), r)
        pygame.draw.circle(s, (255, 255, 255), (cx, cy), max(1, r - 4))

    grid_bottom = gy + grid_h
    if split:
        size = fit_size(f"{tens}×{b}={tens * b}", max(120, tens * gap - 8), 20, True, 13)
        draw_text(s, f"{tens} × {b} = {tens * b}", (gx + tens * gap / 2, gy - pad - 6), size, darken(accent, 0.28), True, anchor="midbottom")
        if ones > 0:
            size2 = fit_size(f"{ones}×{b}={ones * b}", max(70, ones * gap + 20), 20, True, 13)
            draw_text(s, f"{ones} × {b} = {ones * b}", (gx + tens * gap + ones * gap / 2, gy - pad - 6), size2, T.BLUE_DARK, True, anchor="midbottom")

    lines = []
    if split:
        if ones > 0:
            lines.append((f"{a} × {b} = {tens * b} + {ones * b} = {a * b}", darken(accent, 0.3)))
        else:
            lines.append((f"{a} × {b} = {tens * b}", darken(accent, 0.3)))
        if extra:
            lines.append((f"{shown_a} × {b} = {a * b}{'0' * extra} = {shown_a * b}（末尾添 {extra} 个 0）", T.BLUE_DARK))
    else:
        lines.append((f"{shown_a} × {b} = ？   想一想：把 {a} 分成几和几？", T.INK_SOFT))
    y = grid_bottom + 34
    for text, col in lines:
        fs = fit_size(text, rect.w - 90, 25, True, 15)
        draw_text(s, text, (rect.centerx, y), fs, col, True, anchor="midtop")
        y += 38

    btn = pygame.Rect(rect.x + 46, rect.bottom - 50, 190, 40)
    chip(s, hs, btn, "合起来" if split else "拆开算一算", accent, mouse, {"toggle": "split", "reset_t": True}, size=19)
    tip = "把两位数拆成整十数和一位数，分别相乘再相加。" if not split else "看：两块合起来就是原来的乘法！"
    draw_text(s, tip, (rect.x + 256, rect.bottom - 30), 17, T.MUTED, False, anchor="midleft")
    return hs


# ---------------------------------------------------------------------------
# 2. 竖式乘法（一位数乘两位数/三位数）
# ---------------------------------------------------------------------------
def init_column_mul(p):
    return {}


def _mul_steps(a: int, b: int):
    digits = [int(ch) for ch in reversed(str(a))]
    carry = 0
    steps = []
    for i, d in enumerate(digits):
        total = d * b + carry
        out = total % 10
        new_carry = total // 10
        note = f"{d} × {b}"
        if carry:
            note += f" + {carry}"
        note += f" = {total}，写 {out}"
        if new_carry:
            note += f"，向{'十位' if i == 0 else '前一位'}进 {new_carry}"
        steps.append({"i": i, "d": d, "out": out, "carry_in": carry, "carry_out": new_carry, "note": note})
        carry = new_carry
    prod_digits = [st["out"] for st in steps]
    if carry:
        prod_digits.append(carry)
    return steps, prod_digits


def draw_column_mul(s, p, rect, t, st, accent, mouse):
    hs = []
    a = int(p.get("a", 24))
    b = int(p.get("b", 3))
    a_str = str(a)
    steps, prod_digits = _mul_steps(a, b)
    n_prod = len(prod_digits)
    cw = 48
    x_right = rect.centerx + (n_prod * cw) // 2 + (1 * cw if n_prod > len(a_str) else 0) - cw // 2

    def cx(j: int) -> int:
        return int(x_right - j * cw)

    top = rect.y + 34
    row_h = 56
    draw_text(s, "×", (cx(len(a_str) - 1) - cw, top + row_h + 26), 34, T.INK_SOFT, True, anchor="center")
    for j, ch in enumerate(reversed(a_str)):
        draw_text(s, ch, (cx(j), top + 26), 40, T.INK, True, anchor="center")
    draw_text(s, str(b), (cx(0), top + row_h + 26), 40, T.INK, True, anchor="center")
    line_y = top + 2 * row_h + 4
    pygame.draw.line(s, T.INK, (cx(0) - cw, line_y), (cx(max(len(a_str), n_prod) - 1) + cw, line_y), 4)

    base = 0.7
    step_dur = 1.6
    active = -1
    for i, step in enumerate(steps):
        start = base + i * step_dur
        if start <= t < start + step_dur:
            active = i
        # 乘积数字
        if t >= start + 0.55:
            col = darken(accent, 0.25) if t < start + step_dur else T.INK
            draw_text(s, str(step["out"]), (cx(i), line_y + 34), 40, col, True, anchor="center")
        # 进位小字
        if step["carry_out"] and t >= start + 0.55:
            draw_text(s, str(step["carry_out"]), (cx(i + 1), top - 6), 24, T.ORANGE_DARK, True, anchor="center")
        if t >= start and t < start + step_dur:
            pygame.draw.circle(s, accent, (cx(i), top + 26), 27, 3)
    # 最高位进位（结果的最高位）
    if len(prod_digits) > len(a_str) and t >= base + (len(steps) - 1) * step_dur + 0.55:
        draw_text(s, str(prod_digits[-1]), (cx(len(prod_digits) - 1), line_y + 34), 40, T.INK, True, anchor="center")

    if active >= 0:
        note = steps[active]["note"]
        draw_text(s, note, (rect.centerx, rect.bottom - 86), fit_size(note, rect.w - 80, 23, True, 15), darken(accent, 0.3), True, anchor="center")
    elif t >= base + len(steps) * step_dur:
        note = f"{a} × {b} = {a * b}，算对啦！"
        draw_text(s, note, (rect.centerx, rect.bottom - 86), 26, T.GREEN_DARK, True, anchor="center")
    else:
        draw_text(s, "从个位乘起，满几十就向前一位进几", (rect.centerx, rect.bottom - 86), 20, T.MUTED, False, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 3. 竖式乘法（两位数乘两位数）
# ---------------------------------------------------------------------------
def init_column_mul2(p):
    return {}


def draw_column_mul2(s, p, rect, t, st, accent, mouse):
    hs = []
    a = int(p.get("a", 23))
    b = int(p.get("b", 14))
    a_str, b_str = str(a), str(b)
    p1 = a * (b % 10)
    p2 = a * (b // 10) * 10
    total = a * b
    cw = 42
    n = max(len(a_str), len(b_str), len(str(p1)), len(str(p2)), len(str(total)))
    x_right = rect.centerx + (n * cw) // 2
    top = rect.y + 18
    row_h = 46

    def cx(j: int) -> int:
        return int(x_right - cw // 2 - j * cw)

    def row(text: str, y: int, col, size=36, right_j: int = 0):
        for j, ch in enumerate(reversed(text)):
            draw_text(s, ch, (cx(right_j + j), y), size, col, True, anchor="center")

    row(a_str, top + 22, T.INK)
    draw_text(s, "×", (cx(len(b_str)) + 2, top + row_h + 22), 30, T.INK_SOFT, True, anchor="center")
    row(b_str, top + row_h + 22, T.INK)
    line1 = top + 2 * row_h + 2
    pygame.draw.line(s, T.INK, (cx(len(a_str)) + 6, line1), (cx(0) + cw // 2, line1), 4)

    t1 = 0.9
    t2 = 2.3
    t3 = 3.8
    if t >= t1:
        row(str(p1), line1 + 26, darken(accent, 0.25) if t < t2 else T.INK)
    if t >= t2:
        # 230：末尾的 0 单独用浅色画出，帮助理解“十位对齐”
        row(str(p2), line1 + row_h + 26, T.BLUE_DARK if t < t3 else T.INK)
    line2 = line1 + 2 * row_h + 8
    if t >= t2 + 0.3:
        pygame.draw.line(s, T.INK, (cx(len(str(p2))) + 6, line2), (cx(0) + cw // 2, line2), 4)
    if t >= t3:
        row(str(total), line2 + 28, T.GREEN_DARK)
    if t1 <= t < t2:
        note = f"先用个位 {b % 10} 乘 {a}：{a} × {b % 10} = {p1}"
        pygame.draw.circle(s, accent, (cx(0), top + row_h + 22), 25, 3)
    elif t2 <= t < t3:
        note = f"再用十位 {b // 10} 乘 {a} 得 {p2 // 10} 个十：{a} × {b // 10}0 = {p2}"
        pygame.draw.circle(s, T.BLUE, (cx(1), top + row_h + 22), 25, 3)
    elif t >= t3:
        note = f"最后把两次的积相加：{p1} + {p2} = {total}"
    else:
        note = "先用个位乘，再用十位乘，最后把两次的积相加"
    draw_text(s, note, (rect.centerx, rect.bottom - 44), fit_size(note, rect.w - 70, 23, True, 14), darken(accent, 0.3) if t >= t1 else T.MUTED, True, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 4. 0 的乘法：空盘子
# ---------------------------------------------------------------------------
def init_zero_plates(p):
    return {}


def draw_zero_plates(s, p, rect, t, st, accent, mouse):
    hs = []
    n = int(p.get("plates", 4))
    gap = min(170, (rect.w - 120) // n)
    total_w = gap * n
    x0 = rect.centerx - total_w // 2 + gap // 2
    py = rect.centery - 18
    for i in range(n):
        if t < 0.2 + i * 0.22:
            continue
        cx = x0 + i * gap
        # 盘子
        pygame.draw.ellipse(s, (238, 234, 226), pygame.Rect(cx - 58, py + 12, 116, 34))
        pygame.draw.ellipse(s, (255, 255, 255), pygame.Rect(cx - 58, py + 4, 116, 34))
        pygame.draw.ellipse(s, lighten(accent, 0.45), pygame.Rect(cx - 58, py + 4, 116, 34), 3)
        draw_text(s, "0 个", (cx, py - 14), 22, T.MUTED, True, anchor="midbottom")
        # 空空的虚线小圈
        for dx in (-24, 0, 24):
            pygame.draw.circle(s, (228, 224, 216), (cx + dx, py + 20), 8, 2)
    draw_text(s, f"{' + '.join(['0'] * n)} = 0", (rect.centerx, rect.y + 44), 38, T.INK, True, anchor="center")
    draw_text(s, f"0 × {n} = 0", (rect.centerx, rect.y + 104), 42, darken(accent, 0.25), True, anchor="center")
    draw_text(s, f"每盘 0 个苹果，{n} 个盘子合起来还是 0 个。", (rect.centerx, rect.bottom - 88), 21, T.INK_SOFT, False, anchor="center")
    if t > 1.6:
        badge(s, (rect.centerx, rect.bottom - 40), "0 和任何数相乘都得 0", darken(T.ORANGE, 0.2), 20, 18, lighten(T.ORANGE, 0.88), T.ORANGE_DARK)
    return hs


# ---------------------------------------------------------------------------
# 5. 估算数轴
# ---------------------------------------------------------------------------
def init_estimate_line(p):
    return {}


def draw_estimate_line(s, p, rect, t, st, accent, mouse):
    hs = []
    val = int(p.get("value", 29))
    rounded = int(p.get("rounded", 30))
    factor = int(p.get("factor", 3))
    lo, hi = rounded - 10, rounded + 10
    left, right = rect.x + 70, rect.right - 70
    ly = rect.centery + 26

    def px(v: float) -> float:
        return left + (right - left) * (v - lo) / (hi - lo)

    draw_text(s, f"{val} × {factor} ≈ ？", (rect.centerx, rect.y + 12), 32, T.INK, True, anchor="midtop")
    pygame.draw.line(s, T.INK_SOFT, (left, ly), (right, ly), 4)
    for v in range(lo, hi + 1):
        x = px(v)
        if v % 5 == 0:
            pygame.draw.line(s, T.INK_SOFT, (x, ly - 10), (x, ly + 10), 3)
            draw_text(s, str(v), (x, ly + 20), 17, T.MUTED, True, anchor="midtop")
        else:
            pygame.draw.line(s, lighten(T.INK_SOFT, 0.55), (x, ly - 5), (x, ly + 5), 2)
    # 29 的位置
    x_val = px(val)
    x_round = px(rounded)
    p_move = _cl((t - 0.7) / 1.1)
    x_now = x_val + (x_round - x_val) * p_move
    pygame.draw.circle(s, T.PRIMARY, (int(x_now), ly), 11)
    pygame.draw.circle(s, (255, 255, 255), (int(x_now), ly), 4)
    draw_text(s, str(val), (x_val, ly - 26), 28, T.PRIMARY_DARK, True, anchor="midbottom")
    if t > 0.7:
        pygame.draw.circle(s, T.GREEN, (int(x_round), ly), 12)
        pygame.draw.circle(s, (255, 255, 255), (int(x_round), ly), 4)
        draw_text(s, f"{rounded}（整十数）", (x_round, ly - 62), 22, T.GREEN_DARK, True, anchor="midbottom")
    if t > 1.8:
        steps = [f"{val} 接近 {rounded}", f"{rounded} × {factor} = {rounded * factor}", f"所以 {val} × {factor} ≈ {rounded * factor}"]
        x = left
        for i, text in enumerate(steps):
            if t > 1.8 + i * 0.45:
                badge(s, (rect.centerx - 250 + i * 250, rect.bottom - 104), text, darken(accent, 0.28), 22, 16, (255, 255, 255), T.INK)
        draw_text(s, f"实际算一算：{val} × {factor} = {val * factor}，和估算的 {rounded * factor} 很接近。", (rect.centerx, rect.bottom - 40), 19, T.MUTED, False, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 6. 分小棒（笔算除法的直观理解）
# ---------------------------------------------------------------------------
def init_stick_division(p):
    return {"stage": 0}


def _bundle(s, cx: int, cy: int, accent, small: bool = False):
    w, h = (32, 46) if small else (38, 54)
    r = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
    rrect(s, r, (255, 240, 208), 8, border=3, border_color=(208, 164, 92))
    for k in range(1, 5):
        x = r.x + k * w // 5
        pygame.draw.line(s, (206, 160, 96), (x, r.y + 6), (x, r.bottom - 6), 2)
    pygame.draw.line(s, (236, 150, 60), (r.x, r.centery), (r.right, r.centery), 4)
    return r


def _stick(s, cx: int, bottom: int, col=(206, 160, 96)):
    pygame.draw.line(s, col, (cx, bottom), (cx, bottom - 34), 5)
    pygame.draw.circle(s, col, (cx, bottom - 34), 3)


def draw_stick_division(s, p, rect, t, st, accent, mouse):
    hs = []
    dividend = int(p.get("dividend", 72))
    divisor = int(p.get("divisor", 3))
    bundles = dividend // 10
    loose = dividend % 10
    stage = int(_cl(int(st.get("stage", 0)), 0, 3))
    per_bundles = bundles // divisor
    rem_bundles = bundles % divisor
    loose_total = rem_bundles * 10 + loose
    per_loose = loose_total // divisor
    cy = rect.centery - 12

    def group_boxes(active: bool, with_sticks: bool, done: bool):
        n = divisor
        gap = 14
        bw = min(196, (rect.w - 120 - (1 if not done and stage == 1 else 0) * 110 - gap * (n - 1)) // n)
        total = n * bw + (n - 1) * gap
        x0 = rect.centerx - total // 2 - (40 if (stage == 1 and not done) else 0)
        for g in range(n):
            gr = pygame.Rect(x0 + g * (bw + gap), cy - 66, bw, 132)
            rrect(s, gr, lighten(accent, 0.92) if not done else lighten(T.GREEN, 0.9), 16, border=2,
                  border_color=lighten(accent, 0.55) if not done else T.GREEN)
            draw_text(s, f"第 {g + 1} 份", (gr.centerx, gr.y + 8), 16, T.MUTED, True, anchor="midtop")
            if not with_sticks:
                for k in range(per_bundles):
                    _bundle(s, gr.centerx - (per_bundles - 1) * 22 + k * 44, gr.centery + 8, accent)
            else:
                total_per = per_bundles + per_loose
                start_x = gr.centerx - (total_per - 1) * 13
                k = 0
                for _ in range(per_bundles):
                    _bundle(s, start_x + k * 26, gr.centery - 6, accent, small=True)
                    k += 1
                for _ in range(per_loose):
                    _stick(s, start_x + k * 26 + 4, gr.bottom - 18)
                    k += 1
                if done:
                    draw_text(s, f"= {per_bundles * 10 + per_loose} 根", (gr.centerx, gr.bottom - 22), 18, T.GREEN_DARK, True, anchor="center")
        return x0, bw

    if stage == 0:
        total_w = bundles * 48 + loose * 18
        x = rect.centerx - total_w // 2 + 24
        for i in range(bundles):
            if t < 0.1 + i * 0.12:
                continue
            _bundle(s, x, cy, accent)
            x += 48
        x += 6
        for i in range(loose):
            _stick(s, x, cy + 26)
            x += 18
        caption(s, rect, f"{dividend} 根 = {bundles} 捆（每捆 10 根）+ {loose} 根", T.INK_SOFT, 21, -74)
    elif stage == 1:
        x0, bw = group_boxes(False, False, False)
        rx = x0 + divisor * bw + (divisor - 1) * 14 + 70
        if t > 0.4:
            _bundle(s, rx, cy - 8, accent)
            draw_text(s, "还剩", (rx, cy - 48), 18, T.ORANGE_DARK, True, anchor="midbottom")
            draw_text(s, f"{rem_bundles} 捆", (rx, cy + 38), 18, T.ORANGE_DARK, True, anchor="midtop")
        caption(s, rect, f"{bundles} 捆平均分成 {divisor} 份：每份 {per_bundles} 捆，还剩 {rem_bundles} 捆", T.INK_SOFT, 21, -74)
    elif stage == 2:
        group_boxes(False, True, False)
        caption(s, rect, f"剩下的 {rem_bundles} 捆拆成 {rem_bundles * 10} 根，和 {loose} 根合起来是 {loose_total} 根，每份再分 {per_loose} 根", T.INK_SOFT, 20, -74)
    else:
        group_boxes(False, True, True)
        draw_text(s, f"{dividend} ÷ {divisor} = {dividend // divisor}", (rect.centerx, rect.bottom - 66), 32, T.GREEN_DARK, True, anchor="center")

    by = rect.bottom - 48
    if stage < 3:
        chip(s, hs, pygame.Rect(rect.x + 46, by, 170, 40), "继续分 →", accent, mouse, {"inc": "stage", "delta": 1, "lo": 0, "hi": 3, "reset_t": True}, size=19)
    chip(s, hs, pygame.Rect(rect.x + 230, by, 120, 40), "重来", accent, mouse, {"set": "stage", "value": 0, "reset_t": True}, size=18)
    return hs


# ---------------------------------------------------------------------------
# 7. 余数演示（分糖）
# ---------------------------------------------------------------------------
def init_remainder_demo(p):
    return {"plates": 0}


def draw_remainder_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    total = int(p.get("total", 14))
    per = int(p.get("per", 4))
    max_plates = total // per
    plates = int(_cl(int(st.get("plates", 0)), 0, max_plates))
    rem = total - plates * per
    # 盘子
    px0 = rect.x + 96
    py = rect.centery - 30
    for i in range(max_plates):
        cx = px0 + i * 148
        filled = i < plates
        pygame.draw.circle(s, lighten(accent, 0.86) if filled else (245, 243, 238), (cx, py), 52)
        pygame.draw.circle(s, accent if filled else (214, 210, 202), (cx, py), 52, 3)
        if filled:
            for k in range(per):
                dx = (-15, 15, -15, 15)[k % 4]
                dy = (-15, -15, 15, 15)[k % 4] if per == 4 else 0
                if per == 4:
                    px, pyy = cx + dx, py + dy
                else:
                    px, pyy = cx - (per - 1) * 9 + k * 18, py
                pygame.draw.circle(s, (236, 120, 140), (px, pyy), 9)
                pygame.draw.circle(s, (255, 220, 226), (px - 2, pyy - 3), 3)
        draw_text(s, f"第 {i + 1} 盘", (cx, py + 62), 15, T.MUTED, True, anchor="midtop")
    # 剩下的糖
    rx = px0 + max_plates * 148 + 20
    draw_text(s, "还剩", (rx, py - 70), 18, T.ORANGE_DARK, True, anchor="midbottom")
    for k in range(rem):
        row, col = divmod(k, 7)
        pygame.draw.circle(s, (236, 120, 140), (rx + col * 26, py - 34 + row * 28), 9)
        pygame.draw.circle(s, (255, 220, 226), (rx + col * 26 - 2, py - 37 + row * 28), 3)
    draw_text(s, f"{rem} 颗", (rx + min(rem, 7) * 13, py + 44), 20, T.ORANGE_DARK, True, anchor="midtop")
    # 算式
    eq = f"{total} ÷ {per} = {plates} …… {rem}"
    draw_text(s, eq, (rect.centerx, rect.bottom - 124), 36, darken(accent, 0.28), True, anchor="center")
    if rem >= per:
        msg = "剩下的还够再放一盘，点“再放一盘”继续！"
        col = T.MUTED
    elif plates == max_plates:
        msg = f"剩下 {rem} 颗，不够 {per} 颗，不能再放了：余数 {rem} < 除数 {per} ✓"
        col = T.GREEN_DARK
    else:
        msg = "点“再放一盘”，看看能放满几盘。"
        col = T.MUTED
    draw_text(s, msg, (rect.centerx, rect.y + 14), fit_size(msg, rect.w - 80, 21, True, 15), col, True, anchor="midtop")
    by = rect.bottom - 48
    chip(s, hs, pygame.Rect(rect.x + 46, by, 190, 40), "再放一盘 +1", accent, mouse,
         {"inc": "plates", "delta": 1, "lo": 0, "hi": max_plates, "reset_t": True}, size=19, enabled=plates < max_plates)
    chip(s, hs, pygame.Rect(rect.x + 250, by, 120, 40), "重来", accent, mouse, {"set": "plates", "value": 0, "reset_t": True}, size=18, enabled=plates > 0)
    return hs


# ---------------------------------------------------------------------------
# 8. 23 × 14 面积模型
# ---------------------------------------------------------------------------
def init_mul_area_demo(p):
    return {}


def draw_mul_area_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    a = int(p.get("a", 23))
    b = int(p.get("b", 14))
    sx = (a // 10) * 10
    sy = (b // 10) * 10
    avail_w = rect.w - 150
    avail_h = rect.h - 140
    scale = min(avail_w / a, avail_h / b)
    W, H = a * scale, b * scale
    ox = rect.centerx - W / 2
    oy = rect.y + 74
    regs = [
        (0, 0, sx, sy, lighten(T.YELLOW, 0.74), T.YELLOW_DARK),
        (sx, 0, a - sx, sy, lighten(T.GREEN, 0.78), T.GREEN_DARK),
        (0, sy, sx, b - sy, lighten(T.BLUE, 0.8), T.BLUE_DARK),
        (sx, sy, a - sx, b - sy, lighten(T.PURPLE, 0.8), T.PURPLE_DARK),
    ]
    notes = []
    for i, (rx, ry, rw, rh, fill, col) in enumerate(regs):
        start = 0.5 + i * 0.8
        if t < start:
            continue
        r = pygame.Rect(int(ox + rx * scale), int(oy + ry * scale), int(rw * scale), int(rh * scale))
        rrect(s, r, fill, 6, border=2, border_color=col)
        text = f"{rw}×{rh}={rw * rh}"
        if r.w >= 92:
            fs = fit_size(text, r.w - 12, 21, True, 13)
            draw_text(s, text, r.center, fs, col, True, anchor="center")
        else:
            draw_text(s, f"{rw}×{rh}", (r.centerx, r.centery - 10), fit_size(f"{rw}×{rh}", r.w - 4, 15, True, 10), col, True, anchor="center")
            draw_text(s, f"={rw * rh}", (r.centerx, r.centery + 12), fit_size(f"={rw * rh}", r.w - 4, 16, True, 10), col, True, anchor="center")
        notes.append(f"{rw * rh}")
    pygame.draw.rect(s, T.INK, pygame.Rect(int(ox), int(oy), int(W), int(H)), 3)
    # 上方标注：23 = 20 + 3
    draw_text(s, str(a), (ox + W / 2, oy - 30), 22, T.INK, True, anchor="midbottom")
    if sx < a:
        draw_text(s, str(sx), (ox + sx * scale / 2, oy - 8), 17, T.MUTED, True, anchor="midbottom")
        draw_text(s, str(a - sx), (ox + sx * scale + (a - sx) * scale / 2, oy - 8), 17, T.MUTED, True, anchor="midbottom")
    else:
        draw_text(s, str(a), (ox + W / 2, oy - 8), 17, T.MUTED, True, anchor="midbottom")
    # 左侧标注：14 = 10 + 4
    draw_text(s, str(b), (ox - 12, oy + H / 2), 22, T.INK, True, anchor="midright")
    if sy < b:
        draw_text(s, str(sy), (ox - 12, oy + sy * scale / 2), 17, T.MUTED, True, anchor="midright")
        draw_text(s, str(b - sy), (ox - 12, oy + sy * scale + (b - sy) * scale / 2), 17, T.MUTED, True, anchor="midright")
    draw_text(s, "23", (ox + W / 2, oy - 30), 22, T.INK, True, anchor="midbottom")
    draw_text(s, "× 14", (ox - 12, oy - 30), 18, T.MUTED, True, anchor="midbottom")
    if t > 3.6:
        eq = f"{a} × {b} = " + " + ".join(notes) + f" = {a * b}"
        draw_text(s, eq, (rect.centerx, rect.bottom - 34), fit_size(eq, rect.w - 60, 26, True, 15), T.GREEN_DARK, True, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 9. 分步流程（先求什么，再求什么 / 倒推 / 运算顺序）
# ---------------------------------------------------------------------------
def init_flow_demo(p):
    return {}


def draw_flow_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    boxes = p.get("boxes", [])
    caps = p.get("captions", [])
    n = max(1, len(boxes))
    bw = min(212, (rect.w - 60 - 96 * (n - 1)) // n)
    gap = 96
    total = n * bw + (n - 1) * gap
    x0 = rect.centerx - total // 2
    by = rect.centery - 56

    for i, item in enumerate(boxes):
        main, sub = (item if isinstance(item, (tuple, list)) else (str(item), ""))
        appear = 0.4 + i * 1.0
        if t < appear:
            continue
        r = pygame.Rect(x0 + i * (bw + gap), by, bw, 112)
        last = i == n - 1
        rrect(s, r, lighten(T.GREEN, 0.9) if last else (255, 255, 255), 20, border=3,
              border_color=T.GREEN if last else lighten(accent, 0.5), shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
        lines = wrap_lines(main, 21, bw - 24, True)
        fs = 21
        if len(lines) > 2:
            fs = 18
            lines = wrap_lines(main, fs, bw - 24, True)
        elif len(lines) == 2 and min(len(ln) for ln in lines) <= 2:
            # 只剩一两个字被挤到第二行时，缩小字号尽量排成一行
            for cand in (19, 17):
                one = wrap_lines(main, cand, bw - 24, True)
                if len(one) == 1:
                    fs, lines = cand, one
                    break
        lh = fs + 9
        ty = r.centery - (len(lines) * lh + 20) // 2
        for ln in lines:
            draw_text(s, ln, (r.centerx, ty), fs, T.INK, True, anchor="midtop")
            ty += lh
        if sub:
            draw_text(s, sub, (r.centerx, r.bottom - 12), 13, T.MUTED, False, anchor="midbottom")
        if i > 0 and t >= appear:
            x1 = x0 + i * (bw + gap) - gap + 10
            x2 = x0 + i * (bw + gap) - 12
            yy = by + 56
            pygame.draw.line(s, accent, (x1, yy), (x2, yy), 4)
            pygame.draw.polygon(s, accent, [(x2 + 6, yy), (x2 - 4, yy - 8), (x2 - 4, yy + 8)])
            if i - 1 < len(caps):
                cap = str(caps[i - 1])
                draw_text(s, cap, ((x1 + x2) / 2, yy - 12), fit_size(cap, gap - 14, 16, True, 11), ink(accent), True, anchor="midbottom")
    cap = "先想一想：要先求什么，再求什么？"
    draw_text(s, cap, (rect.centerx, rect.bottom - 30), 17, T.MUTED, False, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 10. 移多补少（条形方块动画）
# ---------------------------------------------------------------------------
def init_bars_transfer(p):
    return {}


def draw_bars_transfer(s, p, rect, t, st, accent, mouse):
    hs = []
    a = int(p.get("a", 34))
    b = int(p.get("b", 22))
    unit = p.get("unit", "本")
    name_a = p.get("name_a", "甲")
    name_b = p.get("name_b", "乙")
    diff = a - b
    move_n = diff // 2
    final = (a + b) // 2
    # 方块尺寸
    max_n = max(a, b + move_n)
    bw = 15
    gap = 3
    while max_n * (bw + gap) > rect.w - 150 and bw > 10:
        bw -= 1
    x0 = rect.x + 96
    y1 = rect.centery - 46
    y2 = rect.centery + 18
    bh = 30
    t0 = 0.7
    per = 0.5
    # 每块移动进度
    prog = []
    for i in range(move_n):
        st_i = t0 + i * per
        prog.append(_cl((t - st_i) / per))
    landed = sum(1 for k in prog if k >= 1.0)
    flying = sum(1 for k in prog if 0 < k < 1.0)
    a_now = a - landed - flying
    b_now = b + landed
    # 条形 A
    draw_text(s, name_a, (x0 - 22, y1 + bh // 2), 24, T.INK, True, anchor="midright")
    for i in range(a):
        is_fly = (i >= a - landed - flying)
        if is_fly:
            continue
        r = pygame.Rect(x0 + i * (bw + gap), y1, bw, bh)
        rrect(s, r, accent, 4)
    draw_text(s, f"{a_now} {unit}", (x0 + a * (bw + gap) + 10, y1 + bh // 2), 22, ink(accent), True, anchor="midleft")
    # 条形 B
    draw_text(s, name_b, (x0 - 22, y2 + bh // 2), 24, T.INK, True, anchor="midright")
    for i in range(b_now):
        r = pygame.Rect(x0 + i * (bw + gap), y2, bw, bh)
        rrect(s, r, T.BLUE, 4)
    draw_text(s, f"{b_now} {unit}", (x0 + (b_now + 1) * (bw + gap) + 4, y2 + bh // 2), 22, T.BLUE_DARK, True, anchor="midleft")
    # 飞行中的方块
    for k, pr in enumerate(prog):
        if 0 < pr < 1:
            sx = x0 + (a - 1 - k) * (bw + gap)
            sy = y1
            ex = x0 + (b + landed) * (bw + gap)
            ey = y2
            x = sx + (ex - sx) * pr
            y = sy + (ey - sy) * pr - math.sin(pr * math.pi) * 26
            rrect(s, pygame.Rect(int(x), int(y), bw, bh), T.ORANGE, 4)
    # 说明
    done = landed >= move_n
    top = rect.y + 14
    if done:
        msg = f"移了 {move_n} {unit}后，两人都是 {final} {unit}，一样多！相差 {diff}，移相差的一半。"
        col = T.GREEN_DARK
    else:
        msg = f"{name_a}比{name_b}多 {diff} {unit}：把多出来的一半（{move_n} {unit}）移给{name_b}，就一样多了。"
        col = T.INK_SOFT
    draw_text(s, msg, (rect.centerx, top), fit_size(msg, rect.w - 60, 21, True, 14), col, True, anchor="midtop")
    if done:
        eq = f"{a} − {move_n} = {final}　　{b} + {move_n} = {final}"
        draw_text(s, eq, (rect.centerx, rect.bottom - 62), 26, ink(accent), True, anchor="center")
        draw_text(s, f"相差：{a} − {b} = {diff}（{unit}）　　移：{diff} ÷ 2 = {move_n}（{unit}）", (rect.centerx, rect.bottom - 26), 19, T.MUTED, False, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 11. 找规律
# ---------------------------------------------------------------------------
def init_pattern_demo(p):
    return {"next": False}


def draw_pattern_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    seq = list(p.get("seq", [2, 5, 8, 11]))
    step = int(p.get("step", 3))
    revealed = bool(st.get("next", False))
    nums = seq + [seq[-1] + step]
    n = len(nums)
    bw, bh = 82, 74
    gap = (rect.w - 120 - n * bw) // max(1, n - 1)
    gap = min(gap, 70)
    total = n * bw + (n - 1) * gap
    x0 = rect.centerx - total // 2
    y0 = rect.centery - 46
    for i, v in enumerate(nums):
        hide = (i == n - 1) and not revealed
        if t < 0.15 + i * 0.16:
            continue
        r = pygame.Rect(x0 + i * (bw + gap), y0, bw, bh)
        last = i == n - 1
        fill = lighten(accent, 0.86) if not last else (lighten(T.GREEN, 0.86) if revealed else (255, 255, 255))
        border = ink(accent) if not last else (T.GREEN if revealed else lighten(accent, 0.4))
        rrect(s, r, fill, 16, border=3, border_color=border, shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
        draw_text(s, "?" if hide else str(v), r.center, 34, T.INK if not hide else T.MUTED, True, anchor="center")
        if i > 0 and t > 0.15 + i * 0.16 + 0.05:
            ax1 = x0 + (i - 1) * (bw + gap) + bw + 6
            ax2 = x0 + i * (bw + gap) - 8
            yy = y0 + bh // 2
            if not (last and not revealed):
                pygame.draw.line(s, ink(accent), (ax1, yy), (ax2, yy), 3)
                pygame.draw.polygon(s, ink(accent), [(ax2 + 4, yy), (ax2 - 4, yy - 6), (ax2 - 4, yy + 6)])
                draw_text(s, f"+{step}", ((ax1 + ax2) / 2, yy - 12), 18, ink(accent), True, anchor="midbottom")
            else:
                draw_text(s, "?", ((ax1 + ax2) / 2, yy), 24, T.MUTED, True, anchor="center")
    if revealed:
        draw_text(s, f"相邻两个数都多 {step}，所以下一个数是 {seq[-1]} + {step} = {nums[-1]}。", (rect.centerx, rect.bottom - 70), 22, T.GREEN_DARK, True, anchor="center")
    btn = pygame.Rect(rect.centerx - 100, rect.bottom - 50, 200, 40)
    chip(s, hs, btn, "藏起来" if revealed else "下一个数 →", accent, mouse, {"toggle": "next", "reset_t": True}, size=19)
    return hs


# ---------------------------------------------------------------------------
# 12. 分数实验室：平均分与涂色
# ---------------------------------------------------------------------------
def init_fraction_lab(p):
    return {"parts": 4, "cells": [0]}


def _frac_bar(s, hs, rect, parts, selected, accent, mouse, cell_h=86, interactive=True, key="cells", bar_y=None):
    """画一条平均分成 parts 份的长条，返回 (bar_rect, cell_w)。"""
    gap = 4
    bar_w = min(rect.w - 130, 620)
    x0 = rect.centerx - bar_w // 2
    y0 = bar_y if bar_y is not None else rect.centery + 6
    cw = (bar_w - gap * (parts - 1)) / parts
    for i in range(parts):
        cr = pygame.Rect(int(x0 + i * (cw + gap)), y0, int(round(cw)), cell_h)
        sel = i in selected
        hov = interactive and cr.collidepoint(mouse) and not sel
        if sel:
            rrect(s, cr, accent, 9, border=3, border_color=darken(accent, 0.15))
            # 小勾
            cx, cy = cr.center
            pygame.draw.lines(s, on(accent), False, [(cx - 9, cy), (cx - 2, cy + 8), (cx + 10, cy - 8)], 4)
        else:
            rrect(s, cr, lighten(accent, 0.85) if hov else (255, 255, 255), 9, border=2,
                  border_color=lighten(accent, 0.45) if hov else lighten(accent, 0.55))
        if interactive:
            hs.append((cr, {"cell": i, "key": key}))
    return pygame.Rect(x0, y0, bar_w, cell_h), cw


def draw_fraction_lab(s, p, rect, t, st, accent, mouse):
    hs = []
    parts = int(_cl(int(st.get("parts", 4)), 2, 12))
    cells = [c for c in st.get("cells", []) if c < parts]
    st["cells"] = cells
    k = len(cells)
    disp = "1" if k == parts else f"{k}/{parts}"
    if k == 0:
        disp = "0"
    if k == parts:
        draw_text(s, "1", (rect.x + 112, rect.y + 74), 66, darken(accent, 0.2), True, anchor="center")
        draw_text(s, f"= {parts}/{parts}", (rect.x + 186, rect.y + 92), 26, T.MUTED, True, anchor="midleft")
    elif k > 0:
        draw_fraction(s, f"{k}/{parts}", (rect.x + 118, rect.y + 76), darken(accent, 0.2) if accent != T.YELLOW else T.YELLOW_DARK, 62, 62)
    else:
        draw_text(s, "0", (rect.x + 118, rect.y + 76), 62, T.MUTED, True, anchor="center")
    tx = rect.x + 212
    draw_text(s, f"平均分成 {parts} 份，涂色 {k} 份", (tx, rect.y + 42), 24, T.INK, True)
    if k == parts:
        sub = "涂满了！涂色部分就是整个图形，等于 1。"
        col = T.GREEN_DARK
    elif k > 0:
        sub = f"{k}/{parts} 表示：把图形平均分成 {parts} 份，取其中的 {k} 份。"
        col = ink(accent)
    else:
        sub = "点一点小格涂色，涂出你想表示的分数。"
        col = T.MUTED
    draw_text(s, sub, (tx, rect.y + 82), fit_size(sub, rect.right - tx - 40, 19, False, 14), col, False)
    _frac_bar(s, hs, rect, parts, cells, accent, mouse, cell_h=92)
    # 操作按钮
    by = rect.bottom - 50
    chip(s, hs, pygame.Rect(rect.x + 46, by, 128, 40), "− 1 份", accent, mouse, {"inc": "parts", "delta": -1, "lo": 2, "hi": 12, "clear": "cells"}, size=18, enabled=parts > 2)
    chip(s, hs, pygame.Rect(rect.x + 184, by, 128, 40), "+ 1 份", accent, mouse, {"inc": "parts", "delta": 1, "lo": 2, "hi": 12, "clear": "cells"}, size=18, enabled=parts < 12)
    chip(s, hs, pygame.Rect(rect.x + 322, by, 110, 40), "清空", accent, mouse, {"clear": "cells"}, size=18, enabled=bool(cells))
    draw_text(s, "改份数时涂色会清空，重新涂一涂吧。", (rect.x + 446, by + 20), 16, T.MUTED, False, anchor="midleft")
    return hs


# ---------------------------------------------------------------------------
# 13. 两个分数比大小 / 1 减几分之几
# ---------------------------------------------------------------------------
def init_fraction_pair(p):
    return {}


def _pair_fill(t, i, shaded):
    return int(_cl((t - 0.3 - i * 0.5) * 6, 0, shaded))


def draw_fraction_pair(s, p, rect, t, st, accent, mouse):
    hs = []
    variant = p.get("variant", "compare")
    if variant == "one_minus":
        parts = int(p.get("parts", 4))
        take = int(p.get("take", 3))
        bar, cw = _frac_bar(s, hs, rect, parts, list(range(take)), accent, mouse, cell_h=92, interactive=False, bar_y=rect.centery - 82)
        # 剩下的份用绿色标出
        for i in range(take, parts):
            r = pygame.Rect(int(bar.x + i * (cw + 4)), bar.y, int(round(cw)), bar.h)
            rrect(s, r, lighten(T.GREEN, 0.85), 9, border=3, border_color=T.GREEN)
            draw_text(s, "剩", r.center, 24, T.GREEN_DARK, True, anchor="center")
        # 1 的标注
        br = badge(s, (bar.centerx, bar.y - 34), "把 1 看成 " + f"{parts}/{parts}", darken(accent, 0.25), 20, 16)
        eq = f"1 − {take}/{parts} = {parts - take}/{parts}"
        draw_text(s, eq, (rect.centerx, rect.bottom - 80), 40, T.INK, True, anchor="center")
        msg = f"从 {parts} 份里去掉 {take} 份，还剩 {parts - take} 份，就是 {parts - take}/{parts}。"
        draw_text(s, msg, (rect.centerx, rect.bottom - 32), 21, T.GREEN_DARK, True, anchor="center")
        return hs

    bars = p.get("bars", [(5, 2), (5, 3)])
    note = p.get("note", "")
    (p1, k1), (p2, k2) = bars[0], bars[1]
    rel = "<" if k1 * p2 < k2 * p1 else (">" if k1 * p2 > k2 * p1 else "=")
    top = rect.y + 44
    bar_x0 = rect.x + 170
    bar_w = rect.w - 320
    bh = 62
    for i, (parts, shaded) in enumerate(((p1, k1), (p2, k2))):
        by = top + i * 116
        gap = 4
        cw = (bar_w - gap * (parts - 1)) / parts
        shown = _pair_fill(t, i, shaded)
        draw_fraction(s, f"{shaded}/{parts}", (rect.x + 92, by + bh // 2), darken(accent, 0.2) if accent != T.YELLOW else T.YELLOW_DARK, 44, 44)
        for c in range(parts):
            cr = pygame.Rect(int(bar_x0 + c * (cw + gap)), by, int(round(cw)), bh)
            if c < shown:
                rrect(s, cr, accent, 8, border=2, border_color=darken(accent, 0.15))
            else:
                rrect(s, cr, (255, 255, 255), 8, border=2, border_color=lighten(accent, 0.5))
        draw_text(s, f"平均分成 {parts} 份", (bar_x0 + bar_w + 12, by + bh // 2), 15, T.MUTED, False, anchor="midleft")
    if t > 1.5:
        rcx, rcy = rect.x + 92 + 0, 0
        badge(s, (rect.centerx, top + 226 + 22), f"{k1}/{p1} {rel} {k2}/{p2}    {note}", darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, 22, 18, (255, 255, 255), T.INK)
        draw_text(s, "大", (rect.centerx - 250, top + 226 + 22), 1, T.WHITE)  # no-op
    return hs


# ---------------------------------------------------------------------------
# 14. 小数实验室（十格条 / 小数比较）
# ---------------------------------------------------------------------------
def init_decimal_lab(p):
    return {"cells": []}


def draw_decimal_lab(s, p, rect, t, st, accent, mouse):
    hs = []
    variant = p.get("variant", "basic")
    if variant == "basic":
        cells = [c for c in st.get("cells", []) if 0 <= c < 10]
        st["cells"] = cells
        k = len(cells)
        parts = 10
        gap = 4
        bar_w = min(rect.w - 130, 600)
        x0 = rect.centerx - bar_w // 2
        y0 = rect.centery - 14
        cw = (bar_w - gap * 9) / parts
        for i in range(parts):
            cr = pygame.Rect(int(x0 + i * (cw + gap)), y0, int(round(cw)), 92)
            sel = i in cells
            hov = cr.collidepoint(mouse) and not sel
            if sel:
                rrect(s, cr, accent, 9, border=3, border_color=darken(accent, 0.15))
                cx, cy = cr.center
                pygame.draw.lines(s, on(accent), False, [(cx - 9, cy), (cx - 2, cy + 8), (cx + 10, cy - 8)], 4)
            else:
                rrect(s, cr, lighten(accent, 0.85) if hov else (255, 255, 255), 9, border=2,
                      border_color=lighten(accent, 0.55))
            hs.append((cr, {"cell": i}))
        big = "1" if k == 10 else f"0.{k}"
        draw_text(s, big, (rect.x + 124, rect.y + 72), 62, darken(accent, 0.2) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
        if k == 10:
            draw_text(s, "= 10/10 = 1", (rect.x + 200, rect.y + 90), 26, T.MUTED, True, anchor="midleft")
            sub = "10 个 0.1 合起来就是 1。"
            col = T.GREEN_DARK
        elif k > 0:
            draw_fraction(s, f"{k}/10", (rect.x + 232, rect.y + 72), T.MUTED, 32, 32)
            sub = f"涂了 {k} 份：{k} 个 0.1 就是 {big}，也就是 {k}/10。"
            col = ink(accent)
        else:
            sub = "把 1 平均分成 10 份，1 份就是 1/10，也就是 0.1。点小格试试！"
            col = T.MUTED
        draw_text(s, "把 1 平均分成 10 份，每份是 0.1", (rect.centerx, rect.y + 22), 22, T.INK, True, anchor="midtop")
        draw_text(s, sub, (rect.centerx, y0 + 92 + 22), fit_size(sub, rect.w - 80, 20, True, 14), col, True, anchor="midtop")
        by = rect.bottom - 50
        chip(s, hs, pygame.Rect(rect.x + 46, by, 110, 40), "清空", accent, mouse, {"clear": "cells"}, size=18, enabled=bool(cells))
        chip(s, hs, pygame.Rect(rect.x + 168, by, 110, 40), "全涂", accent, mouse, {"set": "cells", "value": list(range(10))}, size=18, enabled=len(cells) < 10)
        draw_text(s, "1 份 = 0.1；2 份 = 0.2；…… 9 份 = 0.9", (rect.x + 296, by + 20), 17, T.MUTED, False, anchor="midleft")
        return hs

    # compare：0.3 与 0.6
    pairs = p.get("pairs", [(3, "0.3"), (6, "0.6")])
    bar_x0 = rect.x + 170
    bar_w = rect.w - 300
    gap = 4
    cw = (bar_w - gap * 9) / 10
    for row, (cnt, label) in enumerate(pairs):
        by = rect.y + 62 + row * 104
        shown = int(_cl((t - 0.3 - row * 0.5) * 6, 0, cnt))
        draw_text(s, label, (rect.x + 96, by + 34), 38, darken(accent if row == 0 else T.BLUE, 0.25), True, anchor="center")
        for i in range(10):
            cr = pygame.Rect(int(bar_x0 + i * (cw + gap)), by, int(round(cw)), 68)
            if i < shown:
                rrect(s, cr, accent if row == 0 else T.BLUE, 8, border=2, border_color=darken(accent if row == 0 else T.BLUE, 0.15))
            else:
                rrect(s, cr, (255, 255, 255), 8, border=2, border_color=lighten(accent if row == 0 else T.BLUE, 0.5))
    # 数轴
    ly = rect.y + 268
    lx0, lx1 = bar_x0, bar_x0 + bar_w
    pygame.draw.line(s, T.INK_SOFT, (lx0, ly), (lx1, ly), 4)
    for i in range(11):
        x = lx0 + (lx1 - lx0) * i / 10
        pygame.draw.line(s, T.INK_SOFT if i % 5 == 0 else lighten(T.INK_SOFT, 0.5), (x, ly - 7), (x, ly + 7), 3 if i % 5 == 0 else 2)
        if i in (0, 5, 10):
            lab = "0" if i == 0 else ("0.5" if i == 5 else "1")
            draw_text(s, lab, (x, ly + 12), 18, T.MUTED, True, anchor="midtop")
    for (cnt, label), col in zip(pairs, (accent, T.BLUE)):
        x = lx0 + (lx1 - lx0) * cnt / 10
        if t > 0.8 + cnt * 0.1:
            pygame.draw.circle(s, col, (int(x), ly), 11)
            pygame.draw.circle(s, (255, 255, 255), (int(x), ly), 4)
            draw_text(s, label, (x, ly - 14), 22, darken(col, 0.25), True, anchor="midbottom")
    if t > 1.8:
        msg = "0.3 < 0.6：整数部分都是 0，比十分位，3 < 6。"
        badge(s, (rect.centerx, rect.bottom - 38), msg, darken(accent, 0.25), 22, 18, (255, 255, 255), T.INK)
    return hs


# ---------------------------------------------------------------------------
# 15. 小数加法竖式（小数点对齐）
# ---------------------------------------------------------------------------
def init_decimal_calc(p):
    return {}


def draw_decimal_calc(s, p, rect, t, st, accent, mouse):
    hs = []
    a_t = int(p.get("a_t", 7))
    b_t = int(p.get("b_t", 5))
    tot = a_t + b_t
    ip, tp = tot // 10, tot % 10
    sa = f"0.{a_t}"
    sb = f"0.{b_t}"
    res = f"{ip}.{tp}"
    # 小数点对齐
    x_dec = rect.centerx - 10
    step = 50
    size = 54
    top = rect.y + 24
    row_h = 78

    def x_of(s: str, idx: int) -> int:
        # idx 是字符下标；小数点在第 1 位
        off = idx - 1
        if off <= 0:
            return x_dec + off * step - 10
        return x_dec + off * step + 10

    # 高亮列
    def col_box(ch_index: int):
        x = x_of(sa, ch_index)
        return pygame.Rect(x - 26, top - 4, 52, row_h - 6)

    phase1 = 0.7 <= t < 2.1
    phase2 = 2.1 <= t < 3.4
    if phase1:
        for r in (col_box(2), col_box(2).move(0, row_h)):
            rrect(s, r, lighten(T.ORANGE, 0.82), 10, border=2, border_color=T.ORANGE)
    if phase2:
        for r in (col_box(0), col_box(0).move(0, row_h)):
            rrect(s, r, lighten(T.BLUE, 0.84), 10, border=2, border_color=T.BLUE)
    for i, ch in enumerate(sa):
        draw_text(s, ch, (x_of(sa, i), top + 30), size, T.INK, True, anchor="center")
    draw_text(s, "+", (x_of(sb, 0) - step, top + 30 + row_h), size, T.INK_SOFT, True, anchor="center")
    for i, ch in enumerate(sb):
        draw_text(s, ch, (x_of(sb, i), top + 30 + row_h), size, T.INK, True, anchor="center")
    line_y = top + 2 * row_h + 8
    pygame.draw.line(s, T.INK, (x_of(sa, 0) - 30, line_y), (x_of(sa, 2) + 34, line_y), 4)
    # 进位 1
    if t >= 1.6:
        draw_text(s, "1", (x_of(sa, 0), top - 12), 26, T.ORANGE_DARK, True, anchor="center")
    # 结果
    res_y = line_y + 40
    if t >= 1.5:
        x = x_of(sa, 2)
        draw_text(s, str(tp), (x, res_y), size, T.GREEN_DARK if t >= 3.4 else T.INK, True, anchor="center")
    if t >= 2.4:
        draw_text(s, ".", (x_dec - 10, res_y), size, T.GREEN_DARK if t >= 3.4 else T.INK, True, anchor="center")
    if t >= 2.9:
        draw_text(s, str(ip), (x_of(sa, 0), res_y), size, T.GREEN_DARK if t >= 3.4 else T.INK, True, anchor="center")
    # 提示语
    if phase1:
        note = f"十分位：{a_t} + {b_t} = {tot}，写 {tp}，向个位进 1"
        col = T.ORANGE_DARK
    elif phase2:
        note = "个位：0 + 0 + 1（进位）= 1"
        col = T.BLUE_DARK
    elif t >= 3.4:
        note = f"{sa} + {sb} = {res}　小数点对齐，满十进一"
        col = T.GREEN_DARK
    else:
        note = "写竖式时，小数点要对齐——也就是相同数位对齐。"
        col = T.MUTED
    draw_text(s, note, (rect.centerx, rect.bottom - 40), fit_size(note, rect.w - 70, 23, True, 15), col, True, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 16. 面积：铺小方格 / 公式
# ---------------------------------------------------------------------------
def init_area_fill(p):
    return {}


def draw_area_fill(s, p, rect, t, st, accent, mouse):
    hs = []
    mode = p.get("mode", "count")
    w = int(p.get("w", 4))
    h = int(p.get("h", 3))
    unit = p.get("unit", "平方厘米")
    cell = int(min(50, (rect.w - 300) // w, (rect.h - 170) // h))
    cell = max(20, cell)
    tw, th = w * cell, h * cell
    gx = rect.centerx - tw // 2 - (30 if mode == "count" else 0)
    gy = rect.y + 66
    if mode == "count":
        n = w * h
        k = int(_cl((t - 0.4) / 3.0) * n)
        for i in range(n):
            r, c = divmod(i, w)
            cr = pygame.Rect(gx + c * cell, gy + r * cell, cell, cell)
            if i < k:
                rrect(s, cr, accent, 5, border=2, border_color=darken(accent, 0.15))
            else:
                rrect(s, cr, (255, 255, 255), 5, border=2, border_color=lighten(accent, 0.5))
        # 右侧计数
        cx = gx + tw + 80
        draw_text(s, str(k), (cx, gy + 36), 64, darken(accent, 0.25), True, anchor="center")
        draw_text(s, "个小方格", (cx, gy + 84), 20, T.INK_SOFT, True, anchor="center")
        draw_text(s, f"每行 {w} 个", (gx + tw / 2, gy - 14), 18, T.MUTED, False, anchor="midbottom")
        draw_text(s, f"共 {h} 行", (gx - 14, gy + th / 2), 18, T.MUTED, False, anchor="midright")
        if k >= n:
            msg = f"一共 {n} 个 1 {unit}，面积就是 {n} {unit}。"
            draw_text(s, msg, (rect.centerx, rect.bottom - 66), 26, T.GREEN_DARK, True, anchor="center")
            badge(s, (rect.centerx, rect.bottom - 28), f"面积 = {w} × {h} = {n}（{unit}）", darken(accent, 0.25), 21, 16, (255, 255, 255), T.INK)
        else:
            draw_text(s, f"一个一个地数，每行 {w} 个，有 {h} 行……", (rect.centerx, rect.bottom - 44), 20, T.MUTED, False, anchor="center")
    else:
        for r in range(h):
            for c in range(w):
                cr = pygame.Rect(gx + c * cell, gy + r * cell, cell, cell)
                rrect(s, cr, lighten(accent, 0.86), 5, border=2, border_color=lighten(accent, 0.45))
        # 顶部“长 w”、左侧“宽 h”
        length_unit = unit.replace("平方", "") if unit.startswith("平方") else ""
        len_lab = f"长 {w} {length_unit}".strip()
        wid_lab = f"宽 {h} {length_unit}".strip()
        draw_text(s, len_lab, (gx + tw / 2, gy - 12), 22, ink(accent), True, anchor="midbottom")
        draw_text(s, wid_lab, (gx - 12, gy + th / 2), 22, T.BLUE_DARK, True, anchor="midright")
        # 每行高亮扫过
        if t < 1.6:
            row = int(_cl(t / 0.4, 0, h - 1))
            hi = pygame.Rect(gx, gy + row * cell, tw, cell)
            pygame.draw.rect(s, T.ORANGE, hi, 3, border_radius=5)
            draw_text(s, f"每行 {w} 个", (gx + tw / 2, gy + th + 12), 17, T.ORANGE_DARK, True, anchor="midtop")
        if t > 1.2:
            eq = f"长方形面积 = 长 × 宽 = {w} × {h} = {w * h}（{unit}）"
            badge(s, (rect.centerx, rect.bottom - 42), eq, darken(accent, 0.25), 24, 20, (255, 255, 255), T.INK)
    return hs


# ---------------------------------------------------------------------------
# 17. 周长一定，面积最大
# ---------------------------------------------------------------------------
def init_area_max_demo(p):
    return {"w": 3}


def draw_area_max_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    per = int(p.get("perimeter", 20))
    half = per // 2
    w = int(_cl(int(st.get("w", 3)), 1, half - 1))
    st["w"] = w
    h = half - w
    area = w * h
    best_w = max(range(1, half), key=lambda x: x * (half - x))
    best_area = best_w * (half - best_w)
    draw_text(s, f"周长 {per} 米 → 长 + 宽 = {half} 米", (rect.centerx, rect.y + 16), 24, T.INK, True, anchor="midtop")
    # 左侧长方形
    scale = min(24, 230 / max(1, half))
    rw, rh = w * scale, h * scale
    bx = rect.x + 130
    by = rect.centery - rh / 2 + 14
    r = pygame.Rect(int(bx), int(by), int(rw), int(rh))
    rrect(s, r, lighten(accent, 0.86), 8, border=3, border_color=accent)
    for i in range(1, w):
        pygame.draw.line(s, lighten(accent, 0.45), (r.x + i * scale, r.y), (r.x + i * scale, r.bottom), 1)
    for j in range(1, h):
        pygame.draw.line(s, lighten(accent, 0.45), (r.x, r.y + j * scale), (r.right, r.y + j * scale), 1)
    draw_text(s, f"长 {w} 米", (r.centerx, r.y - 8), 20, ink(accent), True, anchor="midbottom")
    draw_text(s, f"宽 {h} 米", (r.x - 10, r.centery), 20, T.BLUE_DARK, True, anchor="midright")
    draw_text(s, f"面积 {area}", (r.centerx, r.bottom + 12), 22, T.GREEN_DARK, True, anchor="midtop")
    # 右侧：1～9 列的面积柱
    chart_x = rect.x + 470
    base_y = rect.bottom - 96
    bar_w, gap = 24, 8
    max_a = best_area
    for i in range(1, half):
        hh = half - i
        a = i * hh
        bh = int(a / max_a * 108)
        x = chart_x + (i - 1) * (bar_w + gap)
        rr = pygame.Rect(x, base_y - bh, bar_w, bh)
        is_cur = i == w
        is_best = i == best_w
        if is_cur:
            rrect(s, rr, accent if not is_best else T.GREEN, 4)
        else:
            rrect(s, rr, lighten(T.GREEN if is_best else accent, 0.7), 4, border=2 if is_best else 0, border_color=T.GREEN)
        draw_text(s, str(i), (x + bar_w / 2, base_y + 6), 15, T.INK if is_cur else T.MUTED, True, anchor="midtop")
        if is_best or is_cur:
            draw_text(s, str(a), (x + bar_w / 2, base_y - bh - 4), 15, T.GREEN_DARK if is_best else ink(accent), True, anchor="midbottom")
    draw_text(s, "宽/米", (chart_x - 12, base_y + 13), 13, T.MUTED, False, anchor="midright")
    # 按钮
    by = rect.bottom - 46
    chip(s, hs, pygame.Rect(rect.x + 40, by, 116, 38), "− 1 米", accent, mouse, {"inc": "w", "delta": -1, "lo": 1, "hi": half - 1}, size=18, enabled=w > 1)
    chip(s, hs, pygame.Rect(rect.x + 166, by, 116, 38), "+ 1 米", accent, mouse, {"inc": "w", "delta": 1, "lo": 1, "hi": half - 1}, size=18, enabled=w < half - 1)
    if w == best_w:
        msg = f"长和宽都是 {w} 米（正方形）时面积最大，是 {w * h} 平方米！"
        col = T.GREEN_DARK
    else:
        msg = f"周长不变：{w} × {h} = {area}（平方米）。试试调到 {best_w} 米和 {best_w} 米。"
        col = ink(accent)
    draw_text(s, msg, (rect.x + 300, by + 19), fit_size(msg, rect.right - rect.x - 320, 18, True, 13), col, True, anchor="midleft")
    return hs


RENDERERS = {
    "mul_split": (init_mul_split, draw_mul_split),
    "column_mul": (init_column_mul, draw_column_mul),
    "column_mul2": (init_column_mul2, draw_column_mul2),
    "zero_plates": (init_zero_plates, draw_zero_plates),
    "estimate_line": (init_estimate_line, draw_estimate_line),
    "stick_division": (init_stick_division, draw_stick_division),
    "remainder_demo": (init_remainder_demo, draw_remainder_demo),
    "mul_area_demo": (init_mul_area_demo, draw_mul_area_demo),
    "flow_demo": (init_flow_demo, draw_flow_demo),
    "bars_transfer": (init_bars_transfer, draw_bars_transfer),
    "pattern_demo": (init_pattern_demo, draw_pattern_demo),
    "fraction_lab": (init_fraction_lab, draw_fraction_lab),
    "fraction_pair": (init_fraction_pair, draw_fraction_pair),
    "decimal_lab": (init_decimal_lab, draw_decimal_lab),
    "decimal_calc": (init_decimal_calc, draw_decimal_calc),
    "area_fill": (init_area_fill, draw_area_fill),
    "area_max_demo": (init_area_max_demo, draw_area_max_demo),
}
