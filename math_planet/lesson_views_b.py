"""「学一学」演示画面（二）：单位、测量、角、周长、时间、年月日、方向、统计。"""
from __future__ import annotations

import math

import pygame

from . import theme as T
from .fonts import draw_fraction, draw_text, fit_size, font, wrap_lines
from .lesson_kit import add, badge, caption, chip, ink, on, token
from .visuals import _draw_clock, darken, lighten, rrect


def _cl(v: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, v))


def _smooth(p: float) -> float:
    p = _cl(p)
    return p * p * (3 - 2 * p)


# ---------------------------------------------------------------------------
# 1. 单位阶梯（长度 / 质量 / 面积）
# ---------------------------------------------------------------------------
def init_unit_ladder(p):
    return {"sel": 0}


def draw_unit_ladder(s, p, rect, t, st, accent, mouse):
    hs = []
    units = p.get("units", [("千米", "km"), ("米", "m")])
    rates = p.get("rates", [10])
    examples = p.get("examples", [""] * len(rates))
    n = len(units)
    links = n - 1
    sel = int(_cl(int(st.get("sel", 0)), 0, links - 1))
    st["sel"] = sel
    bw, bh = (104, 68) if n <= 3 else (92, 68)
    gap = 88 if n <= 3 else (64 if n == 4 else 54)
    total = n * bw + (n - 1) * gap
    x0 = rect.centerx - total // 2
    by = rect.y + 62
    title = p.get("title", "")
    if title:
        draw_text(s, title, (rect.centerx, rect.y + 14), 21, ink(accent), True, anchor="midtop")

    def box_cx(i: int) -> float:
        return x0 + i * (bw + gap) + bw / 2

    # 连接箭头
    for i in range(links):
        ax1 = x0 + i * (bw + gap) + bw + 4
        ax2 = x0 + (i + 1) * (bw + gap) - 6
        yy = by + bh // 2
        on_link = i == sel
        col = accent if on_link else lighten(accent, 0.5)
        pygame.draw.line(s, col, (ax1, yy), (ax2, yy), 4 if on_link else 3)
        pygame.draw.polygon(s, col, [(ax2 + 6, yy), (ax2 - 4, yy - 7), (ax2 - 4, yy + 7)])
        draw_text(s, f"×{rates[i]}", ((ax1 + ax2) / 2, yy - 8), 16 if on_link else 14, darken(accent, 0.28) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="midbottom")
        draw_text(s, f"÷{rates[i]}", ((ax1 + ax2) / 2, yy + 8), 13, T.MUTED, False, anchor="midtop")
        add(hs, pygame.Rect(ax1 - 10, by - 8, ax2 - ax1 + 20, bh + 16), {"set": "sel", "value": i, "reset_t": True})
    # 单位盒
    for i, (name, sym) in enumerate(units):
        active = i in (sel, sel + 1)
        r = pygame.Rect(int(x0 + i * (bw + gap)), by, bw, bh)
        rrect(s, r, lighten(accent, 0.88) if active else (255, 255, 255), 18, border=3 if active else 2,
              border_color=accent if active else lighten(accent, 0.5), shadow=lighten(accent, 0.85) if active else None, shadow_offset=(0, 3))
        draw_text(s, name, (r.centerx, r.centery - 10), fit_size(name, bw - 12, 22, True, 14), T.INK, True, anchor="center")
        draw_text(s, sym, (r.centerx, r.centery + 16), 14, T.MUTED, False, anchor="center")
        add(hs, r, {"set": "sel", "value": min(i, links - 1), "reset_t": True})
    # 动画小光点沿选中的链接移动
    if t < 1.1:
        pr = _smooth(t / 1.0)
        gx = box_cx(sel) + (box_cx(sel + 1) - box_cx(sel)) * pr
        pygame.draw.circle(s, accent, (int(gx), by + bh // 2), 10)
        pygame.draw.circle(s, (255, 255, 255), (int(gx), by + bh // 2), 4)

    # 换算例子
    pill = pygame.Rect(rect.centerx - 330, by + bh + 40, 660, 74)
    rrect(s, pill, (255, 255, 255), 22, border=2, border_color=lighten(accent, 0.45), shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
    ex = examples[sel] if sel < len(examples) else ""
    draw_text(s, ex, pill.center, fit_size(ex, pill.w - 40, 34, True, 20), darken(accent, 0.28) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
    up, low = units[sel][0], units[sel + 1][0]
    rule = f"1 {up} = {rates[sel]} {low}　大单位化小单位 ×{rates[sel]}，小单位化大单位 ÷{rates[sel]}"
    draw_text(s, rule, (rect.centerx, pill.bottom + 18), fit_size(rule, rect.w - 70, 20, True, 14), T.INK_SOFT, True, anchor="midtop")
    draw_text(s, "点一点箭头或单位，看它们之间的换算。", (rect.centerx, rect.bottom - 16), 16, T.MUTED, False, anchor="midbottom")
    return hs


# ---------------------------------------------------------------------------
# 2. 给物体选单位（翻卡片）
# ---------------------------------------------------------------------------
def init_unit_cards(p):
    return {"rev": []}


def draw_unit_cards(s, p, rect, t, st, accent, mouse):
    hs = []
    items = p.get("items", [])
    n = max(1, len(items))
    rev = [i for i in st.get("rev", []) if 0 <= i < n]
    st["rev"] = rev
    gap = 18
    cw = min(210, (rect.w - 72 - gap * (n - 1)) // n)
    ch = 212
    total = n * cw + (n - 1) * gap
    x0 = rect.centerx - total // 2
    y0 = rect.centery - ch // 2 + 8
    draw_text(s, "点一点卡片，选出合适的单位", (rect.centerx, rect.y + 16), 21, T.MUTED, True, anchor="midtop")
    for i, (name, amount, unit) in enumerate(items):
        r = pygame.Rect(int(x0 + i * (cw + gap)), y0, cw, ch)
        revealed = i in rev
        hov = r.collidepoint(mouse)
        rrect(s, r, lighten(accent, 0.88) if revealed else (lighten(accent, 0.94) if hov else (255, 255, 255)), 22,
              border=3 if revealed else 2, border_color=accent if revealed else lighten(accent, 0.5),
              shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
        lines = wrap_lines(name, 18, cw - 24, True)[:2]
        ty = r.y + 18
        for ln in lines:
            draw_text(s, ln, (r.centerx, ty), 18, T.INK_SOFT, True, anchor="midtop")
            ty += 24
        draw_text(s, amount, (r.centerx, r.y + 96), fit_size(amount, cw - 30, 52, True, 30), T.INK, True, anchor="center")
        if revealed:
            badge(s, (r.centerx, r.y + 158), unit, T.GREEN_DARK, 26, 20, lighten(T.GREEN, 0.86), T.GREEN_DARK)
        else:
            draw_text(s, "？", (r.centerx, r.y + 156), 34, T.MUTED, True, anchor="center")
            draw_text(s, "点我看看", (r.centerx, r.bottom - 18), 14, T.MUTED, False, anchor="midbottom")
        hs.append((r, {"cell": i, "key": "rev"}))
    draw_text(s, f"已翻开 {len(rev)} / {n} 张", (rect.centerx, rect.bottom - 14), 17, T.MUTED, False, anchor="midbottom")
    return hs


# ---------------------------------------------------------------------------
# 3. 直尺与毫米
# ---------------------------------------------------------------------------
def init_ruler_demo(p):
    return {}


def draw_ruler_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    cm = int(p.get("cm", 4))
    mm = int(p.get("mm", 5))
    total_cm = 8
    x0, x1 = rect.x + 44, rect.right - 44
    px = (x1 - x0) / total_cm
    ry = rect.centery + 20
    rh = 84
    ruler = pygame.Rect(int(x0), ry, int(px * total_cm), rh)
    rrect(s, ruler, (255, 246, 222), 10, border=3, border_color=(214, 186, 120))
    # 1 厘米高亮
    rrect(s, pygame.Rect(int(x0), ry, int(px), rh), lighten(accent, 0.62), 8, border=2, border_color=accent)
    for m in range(total_cm * 10 + 1):
        x = x0 + m * px / 10
        is_cm = m % 10 == 0
        tl = 26 if is_cm else 13
        pygame.draw.line(s, (150, 120, 70) if is_cm else (180, 156, 110), (x, ry), (x, ry + tl), 3 if is_cm else 1)
        if is_cm:
            draw_text(s, str(m // 10), (x, ry + tl + 6), 16, (120, 96, 56), True, anchor="midtop")
    # 铅笔
    full_len = (cm + mm / 10) * px
    pr = _smooth((t - 0.2) / 1.2)
    L = full_len * pr
    py = ry - 52
    if L > 6:
        body = pygame.Rect(int(x0), py, int(max(8, L - 22)), 24)
        rrect(s, body, lighten(accent, 0.35), 6, border=2, border_color=darken(accent, 0.2))
        tip_x = body.right
        pygame.draw.polygon(s, (244, 208, 158), [(tip_x, py), (int(x0 + L), py + 12), (tip_x, py + 24)])
        pygame.draw.polygon(s, T.INK, [(int(x0 + L) - 8, py + 9), (int(x0 + L), py + 12), (int(x0 + L) - 8, py + 15)])
    if pr >= 1.0:
        lab = f"{cm} 厘米 {mm} 毫米 = {cm * 10 + mm} 毫米"
        draw_text(s, lab, (x0 + full_len / 2, py - 12), 26, T.INK, True, anchor="midbottom")
        # 测量的起点 / 终点竖线
        for xx in (x0, x0 + full_len):
            pygame.draw.line(s, T.PRIMARY, (xx, py - 4), (xx, ry - 2), 2)
    # 1 厘米 = 10 毫米 括号
    by = ry + rh + 8
    pygame.draw.line(s, accent, (x0, by), (x0 + px, by), 3)
    for xx in (x0, x0 + px):
        pygame.draw.line(s, accent, (xx, by - 5), (xx, by + 5), 3)
    draw_text(s, "1 厘米 = 10 毫米", (x0 + px / 2, by + 8), 18, darken(accent, 0.28) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="midtop")
    msg = f"1 厘米 = 10 毫米，{cm} 厘米 = {cm * 10} 毫米，再加 {mm} 毫米就是 {cm * 10 + mm} 毫米。"
    draw_text(s, msg, (rect.centerx, rect.bottom - 26), fit_size(msg, rect.w - 50, 20, True, 14), T.INK_SOFT, True, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 4. 等量代换（天平）
# ---------------------------------------------------------------------------
def init_balance_demo(p):
    return {"swapped": False}


def _pan_tokens(s, ex, pan_y, labels, color, r):
    k = len(labels)
    if k == 1:
        token(s, (ex, pan_y - r - 8), r, color, labels[0])
        return
    per_row = 2 if k <= 4 else 3
    rows = math.ceil(k / per_row)
    for i, lab in enumerate(labels):
        row, col = divmod(i, per_row)
        cnt = min(per_row, k - row * per_row)
        dx = (col - (cnt - 1) / 2) * (r * 2 + 6)
        token(s, (ex + dx, pan_y - r - 8 - (rows - 1 - row) * (r * 2 + 2)), r, color, lab)


def draw_balance_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    left = p.get("left", ("狗", 1))
    right = p.get("right", ("猫", 4))
    show_weight = bool(p.get("show_weight", False))
    weight = p.get("weight", 3)
    unit = p.get("unit", "千克")
    swapped = bool(st.get("swapped", False))

    cx = rect.centerx
    beam_y = rect.y + 98
    half = 200
    base_y = rect.y + 236
    pan_y = beam_y + 70
    # 支柱、横梁
    pygame.draw.line(s, T.INK_SOFT, (cx, beam_y + 6), (cx, base_y), 7)
    rrect(s, pygame.Rect(cx - 58, base_y - 8, 116, 16), T.INK_SOFT, 8)
    pygame.draw.line(s, T.INK_SOFT, (cx - half, beam_y), (cx + half, beam_y), 8)
    for ex in (cx - half, cx + half):
        pygame.draw.circle(s, T.INK_SOFT, (int(ex), beam_y), 6)
        pygame.draw.line(s, (188, 184, 176), (ex, beam_y), (ex - 46, pan_y), 2)
        pygame.draw.line(s, (188, 184, 176), (ex, beam_y), (ex + 46, pan_y), 2)
        pygame.draw.ellipse(s, lighten(accent, 0.7), pygame.Rect(int(ex - 64), pan_y - 8, 128, 22))
        pygame.draw.ellipse(s, darken(accent, 0.1), pygame.Rect(int(ex - 64), pan_y - 8, 128, 22), 2)
    pygame.draw.circle(s, T.INK, (cx, beam_y), 11)
    pygame.draw.circle(s, lighten(accent, 0.4), (cx, beam_y), 5)

    left_labels = [right[0]] * right[1] if swapped else [left[0]] * left[1]
    _pan_tokens(s, cx - half, pan_y, left_labels, T.BLUE if not swapped else T.ORANGE, 34 if not swapped else 21)
    _pan_tokens(s, cx + half, pan_y, [right[0]] * right[1], T.ORANGE, 21)
    draw_text(s, "平衡 = 两边一样重", (rect.centerx, rect.y + 14), 18, T.MUTED, True, anchor="midtop")
    if show_weight:
        draw_text(s, f"每只{right[0]}重 {weight} {unit}", (cx + half, pan_y + 20), 16, T.ORANGE_DARK, True, anchor="midtop")
        if swapped:
            draw_text(s, f"每只{right[0]} {weight} {unit}", (cx - half, pan_y + 20), 16, T.ORANGE_DARK, True, anchor="midtop")

    eq_y = rect.y + 282
    if not show_weight:
        if swapped:
            msg = f"{right[1]} 只{right[0]} 和 {right[1]} 只{right[0]} —— 天平还是平衡的！"
        else:
            msg = f"1 只{left[0]} = {right[1]} 只{right[0]}，两边一样重。点“换一换”试试。"
    else:
        if swapped:
            msg = f"1 只{left[0]} = {right[1]} 只{right[0]} = {right[1]} × {weight} = {right[1] * weight}（{unit}）"
        else:
            msg = f"1 只{left[0]} = {right[1]} 只{right[0]}，每只{right[0]}重 {weight} {unit}，点“换一换”算一算。"
    draw_text(s, msg, (rect.centerx, eq_y), fit_size(msg, rect.w - 50, 24, True, 15), T.GREEN_DARK if (swapped and show_weight) else ink(accent), True, anchor="center")
    chip(s, hs, pygame.Rect(rect.centerx - 98, rect.bottom - 48, 196, 40), "换回去" if swapped else "换一换", accent, mouse,
         {"toggle": "swapped", "reset_t": True}, size=19)
    return hs


# ---------------------------------------------------------------------------
# 5. 有序搭配
# ---------------------------------------------------------------------------
def init_matching_demo(p):
    return {"sel": 0}


def draw_matching_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    tops = p.get("tops", ["上衣1", "上衣2", "上衣3", "上衣4"])
    bottoms = p.get("bottoms", ["下装1", "下装2", "下装3"])
    nt, nb = len(tops), len(bottoms)
    sel = int(_cl(int(st.get("sel", 0)), 0, nt - 1))
    st["sel"] = sel
    cw, ch, gap = 136, 40, 12
    lx = rect.x + 50
    rx = rect.right - 50 - cw
    ly0 = rect.centery - (nt * ch + (nt - 1) * gap) // 2 + 14
    ry0 = rect.centery - (nb * ch + (nb - 1) * gap) // 2 + 14
    # 连线
    sy = ly0 + sel * (ch + gap) + ch // 2
    sx = lx + cw + 6
    for j in range(nb):
        pr = _cl((t - 0.35 - j * 0.18) / 0.35)
        if pr <= 0:
            continue
        ex = rx - 6
        ey = ry0 + j * (ch + gap) + ch // 2
        ex_p = sx + (ex - sx) * pr
        ey_p = sy + (ey - sy) * pr
        pygame.draw.line(s, accent, (sx, sy), (ex_p, ey_p), 3)
        if pr >= 1:
            pygame.draw.circle(s, accent, (int(ex), int(ey)), 6)
        else:
            pygame.draw.circle(s, accent, (int(ex_p), int(ey_p)), 5)
    # 上衣
    for i, lab in enumerate(tops):
        r = pygame.Rect(lx, ly0 + i * (ch + gap), cw, ch)
        active = i == sel
        hov = r.collidepoint(mouse)
        if active:
            rrect(s, r, accent, 14, shadow=lighten(accent, 0.55), shadow_offset=(0, 3))
            draw_text(s, lab, r.center, 19, on(accent), True, anchor="center")
        else:
            rrect(s, r, lighten(accent, 0.88) if hov else (255, 255, 255), 14, border=2, border_color=lighten(accent, 0.5))
            draw_text(s, lab, r.center, 19, T.INK_SOFT, True, anchor="center")
        hs.append((r, {"set": "sel", "value": i, "reset_t": True}))
    # 下装
    for j, lab in enumerate(bottoms):
        r = pygame.Rect(rx, ry0 + j * (ch + gap), cw, ch)
        rrect(s, r, lighten(T.BLUE, 0.86), 14, border=2, border_color=lighten(T.BLUE, 0.5))
        draw_text(s, lab, r.center, 19, T.BLUE_DARK, True, anchor="center")
    info = f"1 件上衣配 {nb} 条下装：{nt} × {nb} = {nt * nb}（种）"
    draw_text(s, info, (rect.centerx, rect.y + 18), 23, ink(accent) if t > 0.9 else T.MUTED, True, anchor="midtop")
    draw_text(s, "点一点不同的上衣，看看它分别能和哪几条下装搭配。", (rect.centerx, rect.bottom - 16), 17, T.MUTED, False, anchor="midbottom")
    return hs


# ---------------------------------------------------------------------------
# 6. 活动角
# ---------------------------------------------------------------------------
def init_angle_lab(p):
    return {"angle": 60, "ghost": False}


def _angle_type(deg: int):
    if deg < 90:
        return "锐角", T.BLUE, "比直角小"
    if deg == 90:
        return "直角", T.GREEN_DARK, "正好是直角"
    return "钝角", T.ORANGE_DARK, "比直角大"


def _draw_angle_at(s, vx, vy, deg, L, accent, arc_r=52):
    rad = math.radians(deg)
    ex, ey = vx + L, vy
    ux, uy = vx + L * math.cos(rad), vy - L * math.sin(rad)
    for px, py in ((ex, ey), (ux, uy)):
        pygame.draw.line(s, T.INK, (vx, vy), (px, py), 7)
        pygame.draw.circle(s, T.INK, (int(px), int(py)), 6)
    pygame.draw.circle(s, T.INK, (vx, vy), 7)
    try:
        pygame.draw.arc(s, accent, pygame.Rect(int(vx - arc_r), int(vy - arc_r), arc_r * 2, arc_r * 2), 0, rad, 5)
    except ValueError:
        pass
    return rad


def draw_angle_lab(s, p, rect, t, st, accent, mouse):
    hs = []
    variant = p.get("variant", "basic")
    if variant == "compare":
        top = rect.y + 12
        title = "这两个角一样大吗？"
        draw_text(s, title, (rect.centerx, top), 24, T.INK, True, anchor="midtop")
        result = "∠1 = ∠2 = 50°，一样大！角的大小和边的长短没有关系。"
        if t > 1.0:
            badge(s, (rect.centerx, rect.y + 58), result, T.GREEN_DARK, 21, 18, lighten(T.GREEN, 0.88), T.GREEN_DARK)
        # 角 1：短边；角 2：长边
        vy = rect.bottom - 86
        for name, vx, L, arc_r in (("∠1", rect.x + 128, 112, 38), ("∠2", rect.x + 420, 212, 52)):
            _draw_angle_at(s, vx, vy, 50, L, accent, arc_r)
            rad = math.radians(25)
            draw_text(s, "50°", (vx + (arc_r + 30) * math.cos(rad), vy - (arc_r + 30) * math.sin(rad)), 24, darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
            draw_text(s, name, (vx - 4, vy + 18), 24, T.INK, True, anchor="midtop")
        draw_text(s, "角的大小看两条边张开的程度，和边画多长无关。", (rect.centerx, rect.bottom - 22), 19, T.MUTED, False, anchor="center")
        return hs

    deg = int(_cl(int(st.get("angle", 60)), 10, 170))
    st["angle"] = deg
    ghost = bool(st.get("ghost", False))
    tt, tcol, tdesc = _angle_type(deg)
    vx, vy = rect.x + 140, rect.y + rect.h - 92
    L = 252
    if variant == "classify":
        hint = "比直角小的是锐角，比直角大的是钝角"
    else:
        hint = "开口越大，角就越大"
    draw_text(s, hint, (rect.x + 32, rect.y + 18), 19, T.MUTED, True, anchor="midleft")

    # 直角参照
    if variant == "classify" and ghost:
        for k in range(0, L, 22):
            pygame.draw.line(s, (196, 192, 184), (vx, vy - k), (vx, vy - min(k + 13, L)), 5)
        pygame.draw.line(s, (196, 192, 184), (vx + 30, vy), (vx + L, vy), 5)
        draw_text(s, "直角参照 90°", (vx - 8, vy - L - 4), 16, T.MUTED, True, anchor="midleft")
    _draw_angle_at(s, vx, vy, deg, L, accent, 56)
    # 角的类型 / 度数
    rcx = rect.right - 132
    draw_text(s, f"{deg}°", (rcx, rect.y + 64), 56, ink(accent), True, anchor="center")
    draw_text(s, tt, (rcx, rect.y + 120), 32, tcol, True, anchor="center")
    draw_text(s, tdesc, (rcx, rect.y + 150), 16, T.MUTED, False, anchor="center")

    if variant == "basic":
        draw_text(s, "顶点", (vx - 8, vy + 14), 19, ink(accent), True, anchor="topleft")
        draw_text(s, "边", (vx + L * 0.62, vy + 10), 19, ink(accent), True, anchor="midtop")
        rad = math.radians(deg)
        mx, my = vx + L * 0.62 * math.cos(rad), vy - L * 0.62 * math.sin(rad)
        draw_text(s, "边", (mx - math.sin(rad) * 22, my - math.cos(rad) * 22), 19, ink(accent), True, anchor="center")
        by = rect.bottom - 46
        chip(s, hs, pygame.Rect(rect.centerx - 176, by, 168, 40), "小一点 −10°", accent, mouse, {"inc": "angle", "delta": -10, "lo": 10, "hi": 170}, size=18, enabled=deg > 10)
        chip(s, hs, pygame.Rect(rect.centerx + 8, by, 168, 40), "大一点 +10°", accent, mouse, {"inc": "angle", "delta": 10, "lo": 10, "hi": 170}, size=18, enabled=170 > deg)
    else:
        by = rect.bottom - 46
        specs = [("锐角 45°", 45), ("直角 90°", 90), ("钝角 130°", 130)]
        x = rect.centerx - 262
        for lab, val in specs:
            chip(s, hs, pygame.Rect(x, by, 118, 40), lab, accent, mouse, {"set": "angle", "value": val}, size=17, active=(deg == val))
            x += 128
        chip(s, hs, pygame.Rect(x, by, 136, 40), "直角参照", accent, mouse, {"toggle": "ghost"}, size=17, active=ghost)
    return hs


# ---------------------------------------------------------------------------
# 7. 周长（走一圈 / 长方形 / 正方形）
# ---------------------------------------------------------------------------
def init_perimeter_demo(p):
    return {}


def draw_perimeter_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    mode = p.get("mode", "walk")
    w = int(p.get("w", 8))
    h = int(p.get("h", 5))
    unit = p.get("unit", "米")
    scale = min(440 / w, 176 / h)
    rw, rh = int(w * scale), int(h * scale)
    x = rect.centerx - rw // 2
    y = rect.y + 62
    box = pygame.Rect(x, y, rw, rh)
    rrect(s, box, lighten(accent, 0.92), 6)
    if mode == "walk":
        p0 = (x, y)
        p1 = (x + rw, y)
        p2 = (x + rw, y + rh)
        p3 = (x, y + rh)
        pts = [p0, p1, p2, p3, p0]
        lens = [rw, rh, rw, rh]
        total = sum(lens)
        per = (t / 4.2) % 1.0
        dist = per * total
        # 已走过的轨迹
        remain = dist
        cur = p0
        for i in range(4):
            if remain <= 0:
                break
            seg = min(remain, lens[i])
            frac = seg / lens[i]
            nx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * frac
            ny = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * frac
            pygame.draw.line(s, accent, cur, (nx, ny), 8)
            cur = (nx, ny)
            remain -= seg
        pygame.draw.rect(s, T.INK_SOFT, box, 2)
        # 起点小旗
        pygame.draw.circle(s, T.GREEN, p0, 8)
        # 小蚂蚁
        ax, ay = cur
        for dx, dy in ((-8, -8), (8, -8)):
            pygame.draw.line(s, T.INK, (ax, ay), (ax + dx, ay + dy), 2)
        pygame.draw.circle(s, T.INK, (int(ax), int(ay)), 11)
        pygame.draw.circle(s, (255, 255, 255), (int(ax), int(ay)), 5)
        draw_text(s, f"长 {w} {unit}", (box.centerx, box.y - 10), 21, ink(accent), True, anchor="midbottom")
        draw_text(s, f"宽 {h} {unit}", (box.x - 10, box.centery), 21, T.BLUE_DARK, True, anchor="midright")
        msg = f"围一圈的长度 = 周长 = {2 * (w + h)} {unit}"
        badge(s, (rect.centerx, rect.bottom - 66), msg, darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, 25, 20, (255, 255, 255), T.INK)
        draw_text(s, "小蚂蚁从起点出发，沿着边线走一圈，走的路程就是图形的周长。", (rect.centerx, rect.bottom - 22), 18, T.MUTED, False, anchor="center")
        return hs

    # rect / square：逐条边高亮
    if mode == "square":
        edges = [((x, y), (x + rw, y), "top"), ((x + rw, y), (x + rw, y + rh), "right"), ((x + rw, y + rh), (x, y + rh), "bottom"), ((x, y + rh), (x, y), "left")]
        colors = {k: accent for k in ("top", "right", "bottom", "left")}
        draw_text(s, f"边长 {w} {unit}", (box.centerx, box.y - 10), 21, ink(accent), True, anchor="midbottom")
        draw_text(s, f"边长 {w} {unit}", (box.x - 10, box.centery), 21, T.BLUE_DARK, True, anchor="midright")
        formula = f"周长 = 边长 × 4 = {w} × 4 = {4 * w}（{unit}）"
        sub = "正方形四条边一样长，用一条边的长度乘 4。"
    else:
        edges = [((x, y), (x + rw, y), "top"), ((x + rw, y), (x + rw, y + rh), "right"), ((x + rw, y + rh), (x, y + rh), "bottom"), ((x, y + rh), (x, y), "left")]
        colors = {"top": accent, "bottom": accent, "left": T.BLUE, "right": T.BLUE}
        draw_text(s, f"长 {w} {unit}", (box.centerx, box.y - 10), 21, ink(accent), True, anchor="midbottom")
        draw_text(s, f"宽 {h} {unit}", (box.x - 10, box.centery), 21, T.BLUE_DARK, True, anchor="midright")
        formula = f"周长 =（长 + 宽）× 2 =（{w} + {h}）× 2 = {2 * (w + h)}（{unit}）"
        sub = "两条长、两条宽，先算长 + 宽，再乘 2。"
    idx = int((t - 0.4) / 0.6) if t >= 0.4 else -1
    for k, (a, b, kind) in enumerate(edges):
        if k <= idx:
            col = colors[kind]
            pygame.draw.line(s, col, a, b, 11 if k == idx else 8)
        else:
            pygame.draw.line(s, (226, 222, 214), a, b, 4)
    draw_text(s, formula, (rect.centerx, rect.bottom - 68), fit_size(formula, rect.w - 60, 28, True, 17), T.GREEN_DARK, True, anchor="center")
    draw_text(s, sub, (rect.centerx, rect.bottom - 26), 18, T.MUTED, False, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 8. 24 时计时法（可拨动的钟）
# ---------------------------------------------------------------------------
def init_clock_24(p):
    return {"hour": 15}


def _plain_time(h: int) -> str:
    if h == 0:
        return "夜里 12 时"
    if 1 <= h <= 4:
        return f"凌晨 {h} 时"
    if 5 <= h <= 7:
        return f"早上 {h} 时"
    if 8 <= h <= 11:
        return f"上午 {h} 时"
    if h == 12:
        return "中午 12 时"
    if 13 <= h <= 17:
        return f"下午 {h - 12} 时"
    return f"晚上 {h - 12} 时"


def draw_clock_24(s, p, rect, t, st, accent, mouse):
    hs = []
    hour = int(st.get("hour", 15)) % 24
    st["hour"] = hour
    draw_text(s, "拨一拨钟面，看看两种计时法怎么对应。", (rect.centerx, rect.y + 14), 18, T.MUTED, True, anchor="midtop")
    _draw_clock(s, hour, 0, (rect.x + 178, rect.y + 208), 104, accent)
    x0 = rect.x + 356
    bw, bh = 384, 84
    b1 = pygame.Rect(x0, rect.y + 78, bw, bh)
    b2 = pygame.Rect(x0, rect.y + 236, bw, bh)
    draw_text(s, "普通计时法", (b1.x + 4, b1.y - 16), 15, T.MUTED, True, anchor="midleft")
    rrect(s, b1, (255, 255, 255), 20, border=2, border_color=lighten(accent, 0.5), shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
    draw_text(s, _plain_time(hour), b1.center, 34, T.INK, True, anchor="center")
    draw_text(s, "24 时计时法", (b2.x + 4, b2.y - 16), 15, T.MUTED, True, anchor="midleft")
    rrect(s, b2, lighten(accent, 0.88) if accent != T.YELLOW else T.YELLOW_SOFT, 20, border=3, border_color=accent, shadow=lighten(accent, 0.82), shadow_offset=(0, 4))
    draw_text(s, f"{hour} 时", b2.center, 38, darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
    # 箭头与换算说明
    ax = b1.x + 40
    pygame.draw.line(s, accent, (ax, b1.bottom + 6), (ax, b2.y - 10), 4)
    pygame.draw.polygon(s, accent, [(ax, b2.y - 4), (ax - 7, b2.y - 14), (ax + 7, b2.y - 14)])
    if hour >= 13:
        conv = f"下午时刻 + 12：{hour - 12} + 12 = {hour}"
    elif hour == 12:
        conv = "中午 12 时，两种说法都是 12 时"
    elif hour == 0:
        conv = "夜里 12 时就是 0 时，新的一天开始"
    else:
        conv = "12 时以前，两种计时法的时数相同"
    draw_text(s, conv, (ax + 18, (b1.bottom + b2.y) // 2 + 1), fit_size(conv, x0 + bw - ax - 24, 19, True, 13), darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="midleft")
    by = rect.bottom - 46
    chip(s, hs, pygame.Rect(rect.centerx - 166, by, 152, 38), "− 1 小时", accent, mouse, {"wrap": "hour", "delta": -1, "mod": 24}, size=18)
    chip(s, hs, pygame.Rect(rect.centerx + 14, by, 152, 38), "+ 1 小时", accent, mouse, {"wrap": "hour", "delta": 1, "mod": 24}, size=18)
    return hs


# ---------------------------------------------------------------------------
# 9. 经过时间（分段到整点）
# ---------------------------------------------------------------------------
def init_elapsed_demo(p):
    return {}


def draw_elapsed_demo(s, p, rect, t, st, accent, mouse):
    hs = []
    sh, sm = int(p.get("start_h", 8)), int(p.get("start_m", 20))
    eh, em = int(p.get("end_h", 9)), int(p.get("end_m", 5))
    start = sh * 60 + sm
    end = eh * 60 + em
    total = end - start
    cross = eh > sh
    mid_min = 60 - sm if cross else total
    rest = total - mid_min
    left, right = rect.x + 100, rect.right - 100
    ly = rect.centery + 30
    p_prog = _cl(t / 2.4)
    cur = left + (right - left) * p_prog
    xm = left + (right - left) * (mid_min / total)
    # 轨道
    pygame.draw.line(s, lighten(accent, 0.78), (left, ly), (right, ly), 14)
    if cur > left:
        pygame.draw.line(s, accent, (left, ly), (cur, ly), 8)
    pts = [(left, f"{sh}:{sm:02d}")]
    if cross:
        pts.append((xm, f"{sh + 1}:00"))
    pts.append((right, f"{eh}:{em:02d}"))
    for i, (x, lab) in enumerate(pts):
        reached = cur >= x - 1
        pygame.draw.circle(s, (255, 255, 255), (int(x), ly), 13)
        pygame.draw.circle(s, accent if reached else lighten(accent, 0.55), (int(x), ly), 13, 4)
        if reached:
            pygame.draw.circle(s, accent, (int(x), ly), 5)
        is_end = i in (0, len(pts) - 1)
        draw_text(s, lab, (x, ly - (28 if is_end else 54)), 32 if is_end else 24, T.INK if is_end else T.INK_SOFT, True, anchor="midbottom")
    # 分段标签
    segs = [(left, xm, mid_min)] if cross else [(left, right, total)]
    if cross:
        segs.append((xm, right, rest))
    for i, (a, b, mins) in enumerate(segs):
        if cur >= b - 1:
            badge(s, ((a + b) / 2, ly + 44), f"{mins} 分", darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, 21, 16, (255, 255, 255), T.INK)
    if p_prog < 1:
        draw_text(s, f"从 {sh}:{sm:02d} 到 {eh}:{em:02d}，经过了多长时间？", (rect.centerx, rect.y + 30), fit_size(f"从 {sh}:{sm:02d} 到 {eh}:{em:02d}，经过了多长时间？", rect.w - 80, 23, True, 16), T.INK_SOFT, True, anchor="midtop")
    else:
        badge(s, (rect.centerx, rect.y + 42), f"一共经过 {total} 分", darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, 26, 22)
        if cross:
            eq = f"{mid_min} 分 + {rest} 分 = {total} 分（先算到 {sh + 1}:00，再加剩下的）"
        else:
            eq = f"{total} 分（都在同一个小时内）"
        draw_text(s, eq, (rect.centerx, rect.bottom - 28), fit_size(eq, rect.w - 60, 22, True, 15), T.GREEN_DARK, True, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 10. 年月日（12 个月 / 平年闰年 / 一年多少天）
# ---------------------------------------------------------------------------
def init_calendar_year(p):
    return {"leap": False}


_BIG_MONTHS = {1, 3, 5, 7, 8, 10, 12}


def draw_calendar_year(s, p, rect, t, st, accent, mouse):
    hs = []
    variant = p.get("variant", "year")
    leap = bool(st.get("leap", False))
    st["leap"] = leap
    feb = 29 if leap else 28
    total_days = 366 if leap else 365

    def leap_chips(cy: int):
        chip(s, hs, pygame.Rect(rect.centerx - 168, cy, 160, 38), "平年 365 天", accent, mouse, {"set": "leap", "value": False}, size=17, active=not leap)
        chip(s, hs, pygame.Rect(rect.centerx + 8, cy, 160, 38), "闰年 366 天", accent, mouse, {"set": "leap", "value": True}, size=17, active=leap)

    if variant == "year":
        leap_chips(rect.y + 14)
        cols, gap = 6, 10
        bw, bh = 104, 70
        x0 = rect.centerx - (cols * bw + (cols - 1) * gap) // 2
        y0 = rect.y + 74
        for i in range(12):
            m = i + 1
            r, c = divmod(i, cols)
            mr = pygame.Rect(x0 + c * (bw + gap), y0 + r * (bh + gap), bw, bh)
            if m == 2:
                fill, border = lighten(T.GREEN, 0.84), T.GREEN
                days = feb
            elif m in _BIG_MONTHS:
                fill, border = lighten(T.ORANGE, 0.84), T.ORANGE
                days = 31
            else:
                fill, border = lighten(T.BLUE, 0.86), T.BLUE
                days = 30
            rrect(s, mr, fill, 14, border=2, border_color=border)
            draw_text(s, f"{m} 月", (mr.centerx, mr.y + 10), 20, T.INK, True, anchor="midtop")
            draw_text(s, f"{days} 天", (mr.centerx, mr.y + 40), 17, darken(border, 0.28), True, anchor="midtop")
        legend = "大月 31 天：1、3、5、7、8、10、12 月　　小月 30 天：4、6、9、11 月　　二月 28 / 29 天"
        draw_text(s, legend, (rect.centerx, y0 + 2 * bh + gap + 8), fit_size(legend, rect.w - 50, 16, True, 12), T.MUTED, False, anchor="midtop")
        msg = f"{'闰年' if leap else '平年'}全年 {total_days} 天"
        badge(s, (rect.centerx, rect.bottom - 24), msg, T.GREEN_DARK if leap else T.BLUE_DARK, 23, 22, lighten(T.GREEN if leap else T.BLUE, 0.88), T.GREEN_DARK if leap else T.BLUE_DARK)
        return hs

    if variant == "leap":
        cards = [("2024", "2024 ÷ 4 没有余数", True), ("2025", "2025 ÷ 4 有余数", False), ("2100", "整百年：2100 ÷ 400 有余数", False), ("2000", "整百年：2000 ÷ 400 没有余数", True)]
        n = len(cards)
        cw, ch, gap = 170, 190, 14
        x0 = rect.centerx - (n * cw + (n - 1) * gap) // 2
        y0 = rect.y + 58
        draw_text(s, "是平年还是闰年？", (rect.centerx, rect.y + 14), 23, T.INK, True, anchor="midtop")
        for i, (year, rule, is_leap) in enumerate(cards):
            r = pygame.Rect(x0 + i * (cw + gap), y0, cw, ch)
            rrect(s, r, (255, 255, 255), 20, border=2, border_color=lighten(accent, 0.5), shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
            draw_text(s, year, (r.centerx, r.y + 26), 40, T.INK, True, anchor="midtop")
            lines = wrap_lines(rule, 15, cw - 24, False)[:2]
            ty = r.y + 84
            for ln in lines:
                draw_text(s, ln, (r.centerx, ty), 15, T.MUTED, False, anchor="midtop")
                ty += 21
            if t > 0.9 + i * 0.7:
                col = T.GREEN_DARK if is_leap else T.BLUE_DARK
                bg = lighten(T.GREEN if is_leap else T.BLUE, 0.86)
                badge(s, (r.centerx, r.bottom - 32), f"{'闰年' if is_leap else '平年'} {366 if is_leap else 365} 天", col, 18, 14, bg, col)
            else:
                draw_text(s, "？", (r.centerx, r.bottom - 34), 30, T.MUTED, True, anchor="center")
        note = "公历年份是 4 的倍数的一般是闰年；整百年份要是 400 的倍数才是闰年。"
        draw_text(s, note, (rect.centerx, rect.bottom - 16), fit_size(note, rect.w - 50, 16, True, 12), T.MUTED, False, anchor="midbottom")
        return hs

    # days
    leap_chips(rect.y + 12)
    items = [("大月（7 个）", f"7 × 31 = {7 * 31}（天）", T.ORANGE), ("小月（4 个）", f"4 × 30 = {4 * 30}（天）", T.BLUE), ("二月", f"1 × {feb} = {feb}（天）", T.GREEN)]
    bw, bh, gap = 202, 132, 22
    x0 = rect.centerx - (3 * bw + 2 * gap) // 2
    y0 = rect.y + 72
    for i, (title, formula, col) in enumerate(items):
        if t < 0.3 + i * 0.35:
            continue
        r = pygame.Rect(x0 + i * (bw + gap), y0, bw, bh)
        rrect(s, r, lighten(col, 0.87), 18, border=2, border_color=col)
        draw_text(s, title, (r.centerx, r.y + 18), 21, T.INK, True, anchor="midtop")
        draw_text(s, formula, (r.centerx, r.centery + 14), fit_size(formula, bw - 24, 26, True, 17), darken(col, 0.3), True, anchor="center")
    if t > 1.5:
        eq = f"{7 * 31} + {4 * 30} + {feb} = {total_days}（天）"
        badge(s, (rect.centerx, y0 + bh + 54), eq, T.GREEN_DARK, 30, 24, (255, 255, 255), T.GREEN_DARK)
        draw_text(s, f"{'闰年' if leap else '平年'}全年 {total_days} 天。", (rect.centerx, rect.bottom - 34), 21, T.INK_SOFT, True, anchor="center")
    return hs


# ---------------------------------------------------------------------------
# 11. 吨的认识（装袋子）
# ---------------------------------------------------------------------------
def init_mass_bags(p):
    return {"bags": 0}


def draw_mass_bags(s, p, rect, t, st, accent, mouse):
    hs = []
    bag_kg = int(p.get("bag_kg", 50))
    target = 1000
    max_bags = target // bag_kg
    bags = int(_cl(int(st.get("bags", 0)), 0, max_bags))
    st["bags"] = bags
    draw_text(s, f"1 吨 = {target} 千克　　每袋 {bag_kg} 千克", (rect.centerx, rect.y + 14), 22, T.INK, True, anchor="midtop")
    cols = 10
    gap = 6
    bw = min(54, (rect.w - 130 - (cols - 1) * gap) // cols)
    bh = 38
    x0 = rect.centerx - (cols * bw + (cols - 1) * gap) // 2
    y0 = rect.y + 58
    for i in range(max_bags):
        r, c = divmod(i, cols)
        br = pygame.Rect(int(x0 + c * (bw + gap)), y0 + r * (bh + 8), int(bw), bh)
        if i < bags:
            rrect(s, br, (255, 238, 204), 8, border=2, border_color=(206, 164, 92))
            pygame.draw.line(s, (206, 164, 92), (br.x + 6, br.y + 7), (br.right - 6, br.y + 7), 2)
            draw_text(s, f"{bag_kg}kg", br.center, 12, (140, 104, 52), True, anchor="center")
        else:
            rrect(s, br, (247, 245, 240), 8, border=2, border_color=(228, 224, 216))
    # 进度条
    px0, px1 = rect.x + 112, rect.right - 112
    py = y0 + 2 * (bh + 8) + 12
    rrect(s, pygame.Rect(px0, py, px1 - px0, 22), (238, 235, 228), 11)
    frac = bags / max_bags
    if frac > 0:
        col = T.GREEN if bags == max_bags else accent
        rrect(s, pygame.Rect(px0, py, max(22, int((px1 - px0) * frac)), 22), col, 11)
    draw_text(s, "0", (px0, py + 28), 15, T.MUTED, True, anchor="midtop")
    draw_text(s, f"{target} 千克 = 1 吨", (px1, py + 28), 15, T.MUTED, True, anchor="midtop")
    # 计数
    count = f"已装 {bags} 袋 = {bags * bag_kg} 千克"
    draw_text(s, count, (rect.centerx, rect.y + 224), 32, ink(accent), True, anchor="center")
    if bags == max_bags:
        msg = f"{max_bags} 袋 × {bag_kg} 千克 = {target} 千克 = 1 吨，正好装满 1 吨！"
        draw_text(s, msg, (rect.centerx, rect.y + 264), fit_size(msg, rect.w - 60, 23, True, 15), T.GREEN_DARK, True, anchor="center")
    by = rect.bottom - 46
    total_w = 236 + 120 + 104 + 24
    sx = rect.centerx - total_w // 2
    chip(s, hs, pygame.Rect(sx, by, 236, 40), f"再加一袋 +{bag_kg} 千克", accent, mouse, {"inc": "bags", "delta": 1, "lo": 0, "hi": max_bags}, size=18, enabled=bags < max_bags)
    chip(s, hs, pygame.Rect(sx + 248, by, 120, 40), "减一袋", accent, mouse, {"inc": "bags", "delta": -1, "lo": 0, "hi": max_bags}, size=18, enabled=bags > 0)
    chip(s, hs, pygame.Rect(sx + 380, by, 104, 40), "重来", accent, mouse, {"set": "bags", "value": 0}, size=18, enabled=bags > 0)
    return hs


# ---------------------------------------------------------------------------
# 12. 方向（八个方向 / 看图说方向 / 相对方向）
# ---------------------------------------------------------------------------
MAP_ITEMS = {"北": "公园", "东北": "书店", "东": "超市", "东南": "医院", "南": "邮局", "西南": "食堂", "西": "图书馆", "西北": "体育馆"}
DIRS8 = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
DIR_CELL = {"北": (0, 1), "东北": (0, 2), "东": (1, 2), "东南": (2, 2), "南": (2, 1), "西南": (2, 0), "西": (1, 0), "西北": (0, 0)}


def init_map_lab(p):
    return {"sel": -1}


def _mini_compass(s, cx: int, cy: int, accent):
    pygame.draw.circle(s, (255, 255, 255), (cx, cy), 34)
    pygame.draw.circle(s, lighten(accent, 0.5), (cx, cy), 34, 2)
    pygame.draw.line(s, (208, 204, 196), (cx - 24, cy), (cx + 24, cy), 2)
    pygame.draw.line(s, (208, 204, 196), (cx, cy - 24), (cx, cy + 24), 2)
    draw_text(s, "北", (cx, cy - 22), 13, ink(accent), True, anchor="center")
    draw_text(s, "南", (cx, cy + 22), 13, T.MUTED, True, anchor="center")
    draw_text(s, "西", (cx - 24, cy), 13, T.MUTED, True, anchor="center")
    draw_text(s, "东", (cx + 24, cy), 13, T.MUTED, True, anchor="center")


def draw_map_lab(s, p, rect, t, st, accent, mouse):
    hs = []
    variant = p.get("variant", "map")
    sel = int(st.get("sel", -1))
    if variant == "rose":
        cx, cy = rect.x + 224, rect.centery + 6
        R = 98
        for r, col, w in ((R, lighten(accent, 0.86), 0), (R, (255, 255, 255), 3)):
            pass
        pygame.draw.circle(s, lighten(accent, 0.88), (cx, cy), R)
        pygame.draw.circle(s, (255, 255, 255), (cx, cy), R - 16)
        pygame.draw.circle(s, lighten(accent, 0.45), (cx, cy), R, 3)
        opp = (sel + 4) % 8 if sel >= 0 else -1
        for i, name in enumerate(DIRS8):
            rad = math.radians(i * 45)
            rr = 70
            ex, ey = cx + math.sin(rad) * rr, cy - math.cos(rad) * rr
            if i == sel:
                col, w = accent, 8
            elif i == opp:
                col, w = T.BLUE, 7
            else:
                col, w = (206, 202, 194), 4
            pygame.draw.line(s, col, (cx, cy), (ex, ey), w)
            if i == sel or i == opp:
                pygame.draw.circle(s, col, (int(ex), int(ey)), 7)
        pygame.draw.circle(s, (255, 255, 255), (cx, cy), 10)
        pygame.draw.circle(s, ink(accent), (cx, cy), 10, 3)
        for i, name in enumerate(DIRS8):
            rad = math.radians(i * 45)
            px, py = cx + math.sin(rad) * (R + 38), cy - math.cos(rad) * (R + 38)
            r = pygame.Rect(0, 0, 60, 34)
            r.center = (int(px), int(py))
            active = i == sel
            if active:
                rrect(s, r, accent, 17, shadow=lighten(accent, 0.5), shadow_offset=(0, 3))
                draw_text(s, name, r.center, 20, on(accent), True, anchor="center")
            elif i == opp:
                rrect(s, r, T.BLUE, 17, shadow=lighten(T.BLUE, 0.5), shadow_offset=(0, 3))
                draw_text(s, name, r.center, 20, T.WHITE, True, anchor="center")
            else:
                hov = r.collidepoint(mouse)
                rrect(s, r, lighten(accent, 0.88) if hov else (255, 255, 255), 17, border=2, border_color=lighten(accent, 0.5))
                draw_text(s, name, r.center, 20, T.INK_SOFT, True, anchor="center")
            hs.append((r, {"set": "sel", "value": i, "reset_t": True}))
        x0 = rect.x + 438
        if sel >= 0:
            name = DIRS8[sel]
            opp_name = DIRS8[opp]
            draw_text(s, name, (x0, rect.y + 82), 58, ink(accent), True, anchor="midleft")
            draw_text(s, f"它的对面是「{opp_name}」", (x0 + 4, rect.y + 146), 28, T.BLUE_DARK, True, anchor="midleft")
            note = "东与西相对，南与北相对；东北与西南相对，东南与西北相对。"
            y = rect.y + 200
            for ln in wrap_lines(note, 19, rect.right - x0 - 36, False)[:5]:
                draw_text(s, ln, (x0 + 4, y), 19, T.INK_SOFT, False)
                y += 29
        else:
            note = "点一点方向，看看它的对面是哪里。"
            y = rect.y + 130
            for ln in wrap_lines(note, 23, rect.right - x0 - 36, True)[:4]:
                draw_text(s, ln, (x0 + 4, y), 23, T.MUTED, True)
                y += 34
        return hs

    # map / reverse：3×3 地图
    cw, ch, gap = 122, 80, 8
    gx = rect.x + 34
    gy = rect.y + 64
    selected_dir = DIRS8[sel] if sel >= 0 else None
    cells = {}
    for name, (r, c) in DIR_CELL.items():
        cr = pygame.Rect(gx + c * (cw + gap), gy + r * (ch + gap), cw, ch)
        cells[name] = cr
        active = name == selected_dir
        hov = cr.collidepoint(mouse)
        if active:
            rrect(s, cr, lighten(accent, 0.84), 14, border=3, border_color=accent)
        else:
            rrect(s, cr, lighten(accent, 0.94) if hov else (255, 255, 255), 14, border=2, border_color=lighten(accent, 0.55))
        draw_text(s, MAP_ITEMS[name], cr.center, 21, ink(accent) if active else T.INK, True, anchor="center")
        idx = DIRS8.index(name)
        hs.append((cr, {"set": "sel", "value": idx, "reset_t": True}))
    center = pygame.Rect(gx + 1 * (cw + gap), gy + 1 * (ch + gap), cw, ch)
    rrect(s, center, accent, 14, shadow=lighten(accent, 0.5), shadow_offset=(0, 3))
    draw_text(s, "学校", center.center, 23, on(accent), True, anchor="center")
    if selected_dir:
        tr = cells[selected_dir]
        sx, sy = center.center
        ex, ey = tr.center
        dx, dy = ex - sx, ey - sy
        dist = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / dist, dy / dist
        ax, ay = ex - ux * 46, ey - uy * 44
        pygame.draw.line(s, T.PRIMARY, (sx + ux * 32, sy + uy * 30), (ax, ay), 5)
        pygame.draw.polygon(s, T.PRIMARY, [(ax + ux * 12, ay + uy * 12), (ax - uy * 9, ay + ux * 9), (ax + uy * 9, ay - ux * 9)])
    # 右侧文字
    x0 = rect.x + 452
    if selected_dir:
        place = MAP_ITEMS[selected_dir]
        opp = DIRS8[(sel + 4) % 8]
        lines = [f"{place}在学校的{selected_dir}方向"]
        if variant == "reverse":
            lines.append(f"学校在{place}的{opp}方向")
        y = rect.y + 84
        for i, ln in enumerate(lines):
            size = 27 if i == 0 else 25
            for part in wrap_lines(ln, size, rect.right - x0 - 24, True)[:3]:
                draw_text(s, part, (x0, y), size, T.INK if i == 0 else T.BLUE_DARK, True)
                y += size + 12
            y += 14
        if variant == "reverse":
            badge(s, (x0 + 110, rect.bottom - 64), "方向是相对的", T.BLUE_DARK, 18, 16, lighten(T.BLUE, 0.88), T.BLUE_DARK)
    else:
        note = "点一点周围的地点，看看它在学校的什么方向。"
        y = rect.y + 110
        for ln in wrap_lines(note, 22, rect.right - x0 - 24, True)[:4]:
            draw_text(s, ln, (x0, y), 22, T.MUTED, True)
            y += 34
    _mini_compass(s, rect.right - 58, rect.bottom - 74, accent)
    draw_text(s, "地图上：上北、下南、左西、右东", (rect.x + 36, rect.bottom - 16), 16, T.MUTED, True, anchor="midleft")
    return hs


# ---------------------------------------------------------------------------
# 13. 统计图阅读
# ---------------------------------------------------------------------------
CHART_CATS = ["跳绳", "篮球", "足球", "乒乓球", "羽毛球"]
CHART_VALS = [8, 6, 10, 5, 7]


def init_chart_lab(p):
    return {"sel": -1}


def _bar_chart(s, rect, x0, x1, top_y, base_y, accent, t, highlight=None, dim_others=False):
    """画 5 根直条，返回每根直条的中心 x 与顶部 y。"""
    max_v = 10
    for gv in range(0, 11, 2):
        y = base_y - (base_y - top_y) * gv / max_v
        pygame.draw.line(s, (236, 232, 224), (x0, y), (x1, y), 2 if gv == 0 else 1)
        draw_text(s, str(gv), (x0 - 12, y), 15, T.MUTED, True, anchor="midright")
    pygame.draw.line(s, T.INK_SOFT, (x0, top_y), (x0, base_y), 3)
    slot = (x1 - x0) / len(CHART_CATS)
    bw = 56
    out = []
    for i, (cat, val) in enumerate(zip(CHART_CATS, CHART_VALS)):
        if t < 0.2 + i * 0.15:
            out.append((x0 + slot * i + slot / 2, base_y, None))
            continue
        h = (base_y - top_y) * val / max_v
        bx = x0 + slot * i + slot / 2 - bw / 2
        br = pygame.Rect(int(bx), int(base_y - h), bw, int(h))
        if highlight and i in highlight:
            col = highlight[i]
            rrect(s, br, col, 8, border=2, border_color=darken(col, 0.2))
            draw_text(s, str(val), (br.centerx, br.y - 6), 23, darken(col, 0.25), True, anchor="midbottom")
        elif dim_others:
            rrect(s, br, (230, 227, 220), 8, border=2, border_color=(214, 210, 202))
            draw_text(s, str(val), (br.centerx, br.y - 6), 19, T.MUTED, True, anchor="midbottom")
        else:
            col = lighten(accent, 0.45)
            rrect(s, br, col, 8, border=2, border_color=accent)
            draw_text(s, str(val), (br.centerx, br.y - 6), 21, T.INK, True, anchor="midbottom")
        draw_text(s, cat, (br.centerx, base_y + 10), 18, T.INK_SOFT, True, anchor="midtop")
        out.append((br.centerx, br.y, br))
    return out


def draw_chart_lab(s, p, rect, t, st, accent, mouse):
    hs = []
    variant = p.get("variant", "read")
    if variant == "read":
        sel = int(st.get("sel", -1))
        x0, x1 = rect.x + 84, rect.right - 256
        top_y, base_y = rect.y + 50, rect.bottom - 86
        bars = _bar_chart(s, rect, x0, x1, top_y, base_y, accent, t)
        slot = (x1 - x0) / len(CHART_CATS)
        for i in range(len(CHART_CATS)):
            add(hs, pygame.Rect(int(x0 + slot * i), top_y, int(slot), base_y - top_y), {"set": "sel", "value": i})
        if sel >= 0:
            cx_, cy_, br = bars[sel]
            if br is not None:
                rrect(s, br, accent, 8, border=3, border_color=darken(accent, 0.2), shadow=lighten(accent, 0.55), shadow_offset=(0, 3))
                draw_text(s, str(CHART_VALS[sel]), (br.centerx, br.y - 6), 24, darken(accent, 0.28), True, anchor="midbottom")
                draw_text(s, CHART_CATS[sel], (br.centerx, base_y + 10), 19, ink(accent), True, anchor="midtop")
        box = pygame.Rect(rect.right - 236, rect.y + 50, 202, 174)
        rrect(s, box, (255, 255, 255), 20, border=2, border_color=lighten(accent, 0.5), shadow=lighten(accent, 0.86), shadow_offset=(0, 4))
        draw_text(s, "我读到的信息", (box.x + 16, box.y + 12), 15, T.MUTED, True)
        if sel >= 0:
            draw_text(s, CHART_CATS[sel], (box.centerx, box.y + 62), 28, T.INK, True, anchor="center")
            draw_text(s, f"{CHART_VALS[sel]} 人", (box.centerx, box.y + 116), 44, darken(accent, 0.28) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
        else:
            draw_text(s, "点一点直条", (box.centerx, box.y + 74), 22, T.MUTED, True, anchor="center")
            draw_text(s, "读出人数", (box.centerx, box.y + 108), 22, T.MUTED, True, anchor="center")
        draw_text(s, "1 格表示 2 人", (box.centerx, box.bottom + 12), 15, T.MUTED, True, anchor="midtop")
        draw_text(s, "看统计图：先看标题，再看每格表示几，最后数直条。", (rect.centerx, rect.bottom - 16), 17, T.MUTED, False, anchor="midbottom")
        return hs

    # calc：足球(10) 与 篮球(6)
    x0, x1 = rect.x + 84, rect.right - 56
    top_y, base_y = rect.y + 44, rect.bottom - 138
    _bar_chart(s, rect, x0, x1, top_y, base_y, accent, t, highlight={2: accent, 1: T.BLUE}, dim_others=True)
    if t > 1.0:
        l1 = "一共：10 + 6 = 16（人）"
        draw_text(s, l1, (rect.centerx, rect.bottom - 88), 27, T.GREEN_DARK, True, anchor="center")
    if t > 2.0:
        l2 = "足球比篮球多：10 − 6 = 4（人）"
        draw_text(s, l2, (rect.centerx, rect.bottom - 46), 27, darken(accent, 0.28) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
    return hs


RENDERERS = {
    "unit_ladder": (init_unit_ladder, draw_unit_ladder),
    "unit_cards": (init_unit_cards, draw_unit_cards),
    "ruler_demo": (init_ruler_demo, draw_ruler_demo),
    "balance_demo": (init_balance_demo, draw_balance_demo),
    "matching_demo": (init_matching_demo, draw_matching_demo),
    "angle_lab": (init_angle_lab, draw_angle_lab),
    "perimeter_demo": (init_perimeter_demo, draw_perimeter_demo),
    "clock_24": (init_clock_24, draw_clock_24),
    "elapsed_demo": (init_elapsed_demo, draw_elapsed_demo),
    "calendar_year": (init_calendar_year, draw_calendar_year),
    "mass_bags": (init_mass_bags, draw_mass_bags),
    "map_lab": (init_map_lab, draw_map_lab),
    "chart_lab": (init_chart_lab, draw_chart_lab),
}
