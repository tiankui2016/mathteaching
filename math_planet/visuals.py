"""所有图形化绘制：背景装饰、小蘑菇、关卡图标、题目情境图与统计图等。"""
from __future__ import annotations

import calendar
import math
import random
from typing import Callable

import pygame

from . import theme as T
from .fonts import draw_text, fit_size, font, wrap_lines


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------
def mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))  # type: ignore[return-value]


def lighten(c: tuple[int, int, int], t: float = 0.85) -> tuple[int, int, int]:
    return mix(c, (255, 255, 255), t)


def darken(c: tuple[int, int, int], t: float = 0.2) -> tuple[int, int, int]:
    return mix(c, (20, 24, 40), t)


def rrect(
    surface: pygame.Surface,
    rect: pygame.Rect | tuple[int, int, int, int],
    color: tuple[int, int, int],
    radius: int = 20,
    border: int = 0,
    border_color: tuple[int, int, int] | None = None,
    shadow: tuple[int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (0, 5),
) -> pygame.Rect:
    r = pygame.Rect(rect)
    if shadow is not None:
        pygame.draw.rect(
            surface, shadow,
            pygame.Rect(r.x + shadow_offset[0], r.y + shadow_offset[1], r.w, r.h),
            border_radius=radius,
        )
    pygame.draw.rect(surface, color, r, border_radius=radius)
    if border and border_color is not None:
        pygame.draw.rect(surface, border_color, r, width=border, border_radius=radius)
    return r


def draw_star(
    surface: pygame.Surface,
    center: tuple[float, float],
    radius: float,
    color: tuple[int, int, int],
    filled: bool = True,
    outline: tuple[int, int, int] | None = None,
    width: int = 2,
    points: int = 5,
    inner_ratio: float = 0.46,
    rotation: float = -math.pi / 2,
) -> None:
    pts: list[tuple[float, float]] = []
    for i in range(points * 2):
        ang = rotation + i * math.pi / points
        rr = radius if i % 2 == 0 else radius * inner_ratio
        pts.append((center[0] + math.cos(ang) * rr, center[1] + math.sin(ang) * rr))
    if filled:
        pygame.draw.polygon(surface, color, pts)
        if outline is not None:
            pygame.draw.polygon(surface, outline, pts, width)
    else:
        pygame.draw.polygon(surface, outline or color, pts, width)
        if outline is not None:
            pygame.draw.polygon(surface, color, pts, width)
    # 高光小三角（让星星更立体）
    if filled and radius >= 11:
        hi = (center[0] - radius * 0.16, center[1] - radius * 0.18)
        pygame.draw.circle(surface, lighten(color, 0.55), (int(hi[0]), int(hi[1])), max(1, int(radius * 0.10)))


def draw_icon(surface: pygame.Surface, key: str, center: tuple[int, int], radius: int, color: tuple[int, int, int], fg: tuple[int, int, int] | None = None) -> None:
    """在圆形底上画一个知识主题图标（全部用矢量图形绘制）。"""
    cx, cy = center
    if fg is None:
        fg = T.INK if color == T.YELLOW else T.WHITE
    pygame.draw.circle(surface, color, (cx, cy), radius)
    # 顶部高光
    pygame.draw.circle(surface, lighten(color, 0.28), (cx - int(radius * 0.28), cy - int(radius * 0.34)), max(2, int(radius * 0.22)))
    s = radius / 30.0
    lw = max(2, int(round(3.2 * s)))

    def P(x: float, y: float) -> tuple[int, int]:
        return int(cx + x * s), int(cy + y * s)

    if key == "mul":
        draw_text(surface, "×", (cx, cy + 1), max(16, int(34 * s)), fg, True, anchor="center")
    elif key == "mul2":
        draw_text(surface, "×", (cx - 7 * s, cy + 1), max(14, int(27 * s)), fg, True, anchor="center")
        draw_text(surface, "×", (cx + 8 * s, cy - 4 * s), max(10, int(19 * s)), fg, True, anchor="center")
        pygame.draw.line(surface, fg, P(-16, 15), P(16, 15), lw)
    elif key == "divide":
        pygame.draw.line(surface, fg, P(-13, 0), P(13, 0), lw)
        pygame.draw.circle(surface, fg, P(0, -10), max(2, int(3.2 * s)))
        pygame.draw.circle(surface, fg, P(0, 10), max(2, int(3.2 * s)))
    elif key == "ruler":
        pts = [P(-17, 9), P(-10, -11), P(16, -2), P(9, 18)]
        pts2 = [P(-17, 9), P(-11, -8), P(15, 1), P(9, 18)]
        pygame.draw.polygon(surface, fg, pts2, max(2, int(2.5 * s)))
        for i in range(4):
            x = -11 + i * 6.3
            y = -7.5 + i * 2.3
            pygame.draw.line(surface, fg, P(x, y), P(x + 1.5, y + 5.5), max(2, int(1.8 * s)))
    elif key == "problem":
        rrect(surface, pygame.Rect(cx - int(11 * s), cy - int(12 * s), int(22 * s), int(26 * s)), fg, int(4 * s))
        pygame.draw.rect(surface, color, (cx - int(5 * s), cy - int(15 * s), int(10 * s), int(5 * s)), border_radius=int(2 * s))
        draw_text(surface, "?", (cx, cy + 3 * s), max(14, int(22 * s)), color, True, anchor="center")
    elif key == "angle":
        pygame.draw.line(surface, fg, P(-12, 11), P(15, 11), lw)
        pygame.draw.line(surface, fg, P(-12, 11), P(11, -10), lw)
        arc = pygame.Rect(cx - int(12 * s), cy - int(12 * s), int(24 * s), int(24 * s))
        pygame.draw.arc(surface, fg, arc, 0, math.radians(40), max(2, int(2.4 * s)))
        pygame.draw.circle(surface, fg, P(-12, 11), max(2, int(2.8 * s)))
    elif key == "perimeter":
        rect = pygame.Rect(cx - int(15 * s), cy - int(10 * s), int(30 * s), int(20 * s))
        pygame.draw.rect(surface, fg, rect, width=lw, border_radius=int(2 * s))
        for dx, dy in [(-15, -10), (0, -10), (15, -10), (-15, 10), (0, 10), (15, 10), (0, 0), (-15, 0), (15, 0)]:
            pygame.draw.circle(surface, color, P(dx, dy), max(2, int(2.2 * s)))
            pygame.draw.circle(surface, fg, P(dx, dy), max(1, int(1.4 * s)))
    elif key == "clock":
        pygame.draw.circle(surface, fg, (cx, cy), int(15 * s), max(2, int(2.6 * s)))
        for i in range(4):
            a = i * math.pi / 2
            pygame.draw.line(surface, fg, P(math.cos(a) * 10, math.sin(a) * 10), P(math.cos(a) * 13, math.sin(a) * 13), max(2, int(2 * s)))
        pygame.draw.line(surface, fg, P(0, 0), P(0, -9), lw)
        pygame.draw.line(surface, fg, P(0, 0), P(7, 3), lw)
        pygame.draw.circle(surface, color, (cx, cy), max(2, int(2.2 * s)))
    elif key == "logic":
        pygame.draw.circle(surface, fg, P(-6, -6), max(4, int(8 * s)), max(2, int(2.6 * s)))
        pygame.draw.circle(surface, fg, P(7, -6), max(4, int(8 * s)), max(2, int(2.6 * s)))
        pygame.draw.circle(surface, fg, P(0, 8), max(4, int(8 * s)), max(2, int(2.6 * s)))
        pygame.draw.line(surface, fg, P(-3, 0), P(3, 0), max(2, int(2.2 * s)))
    elif key == "calendar":
        rrect(surface, pygame.Rect(cx - int(13 * s), cy - int(11 * s), int(26 * s), int(24 * s)), fg, int(3 * s))
        pygame.draw.rect(surface, color, (cx - int(13 * s), cy - int(2 * s), int(26 * s), max(2, int(2.2 * s))))
        for dx in (-7, 7):
            pygame.draw.line(surface, fg, P(dx, -15), P(dx, -9), lw)
        for dx, dy in [(-6, 5), (0, 5), (6, 5), (-6, 10), (0, 10)]:
            pygame.draw.circle(surface, color, P(dx, dy), max(1, int(1.7 * s)))
    elif key == "mass":
        # 砝码
        pts = [P(-9, -10), P(9, -10), P(15, 12), P(-15, 12)]
        pygame.draw.polygon(surface, fg, pts, max(2, int(2.6 * s)))
        pygame.draw.circle(surface, fg, P(0, -13), max(2, int(4.5 * s)), max(2, int(2.4 * s)))
        draw_text(surface, "t", (cx, cy + 2 * s), max(12, int(17 * s)), fg, True, anchor="center")
    elif key == "area":
        cell = int(8.5 * s)
        gap = int(2 * s)
        start_x = cx - cell - gap // 2
        start_y = cy - cell - gap // 2
        for r in range(2):
            for c in range(2):
                rr = pygame.Rect(start_x + c * (cell + gap), start_y + r * (cell + gap), cell, cell)
                if r == 0 and c == 0:
                    pygame.draw.rect(surface, fg, rr, border_radius=int(1.5 * s))
                pygame.draw.rect(surface, fg, rr, width=max(2, int(2.2 * s)), border_radius=int(1.5 * s))
    elif key == "fraction":
        pygame.draw.circle(surface, fg, (cx, cy), int(15 * s), max(2, int(2.6 * s)))
        pts = [(cx, cy)]
        for a in (0, 90):
            rad = math.radians(a)
            pts.append((cx + math.cos(rad) * 15 * s, cy - math.sin(rad) * 15 * s))
        pygame.draw.polygon(surface, fg, pts)
        pygame.draw.line(surface, fg, P(0, 0), P(15, 0), lw)
        pygame.draw.line(surface, fg, P(0, 0), P(0, -15), lw)
    elif key == "decimal":
        draw_text(surface, "0.5", (cx, cy + 1), max(12, int(16 * s)), fg, True, anchor="center")
    elif key == "compass":
        draw_star(surface, (cx, cy), 17 * s, fg, filled=True, inner_ratio=0.30)
        draw_star(surface, (cx, cy), 7 * s, color, filled=True, inner_ratio=0.30)
        pygame.draw.circle(surface, fg, (cx, cy), int(18 * s), max(1, int(1.6 * s)))
    elif key == "chart":
        base_y = cy + int(12 * s)
        pygame.draw.line(surface, fg, P(-15, 12), P(15, 12), lw)
        for dx, h in [(-10, 10), (-2, 18), (6, 13), (12, 22)]:
            pygame.draw.rect(surface, fg, pygame.Rect(int(cx + dx * s - 2.2 * s), int(base_y - h * s), max(3, int(4.4 * s)), int(h * s)), border_radius=max(1, int(1.2 * s)))
    else:
        draw_star(surface, (cx, cy), 14 * s, fg)


def icon_fg(color: tuple[int, int, int]) -> tuple[int, int, int]:
    return T.INK if color == T.YELLOW else T.WHITE


# ---------------------------------------------------------------------------
# 小蘑菇向导
# ---------------------------------------------------------------------------
def draw_mascot(surface: pygame.Surface, cx: float, cy: float, scale: float = 1.0, bob: float = 0.0, mood: str = "happy") -> None:
    """小蘑菇向导：暖心的蘑菇造型，陪孩子一起探险。"""
    s = scale
    cy = cy + bob
    # 地面阴影
    shadow = pygame.Surface((int(96 * s), int(22 * s)), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (40, 50, 80, 36), shadow.get_rect())
    surface.blit(shadow, (cx - 48 * s, cy + 44 * s))

    # 菌柄（身体）
    stem = pygame.Rect(int(cx - 21 * s), int(cy - 4 * s), int(42 * s), int(56 * s))
    rrect(surface, stem, (255, 246, 228), int(20 * s), border=max(1, int(2.2 * s)), border_color=(235, 207, 168))
    # 小脚
    for dx in (-16, 16):
        pygame.draw.ellipse(surface, (255, 246, 228), pygame.Rect(int(cx + dx * s - 9 * s), int(cy + 42 * s), int(18 * s), int(10 * s)))
        pygame.draw.ellipse(surface, (235, 207, 168), pygame.Rect(int(cx + dx * s - 9 * s), int(cy + 42 * s), int(18 * s), int(10 * s)), max(1, int(1.8 * s)))

    # 表情
    eye_y = cy + 13 * s
    for dx in (-9.5, 9.5):
        if mood == "cheer":
            pygame.draw.arc(surface, T.INK, pygame.Rect(int(cx + dx * s - 4.5 * s), int(eye_y - 2 * s), int(9 * s), int(8 * s)), 0.1, math.pi - 0.1, max(2, int(2.2 * s)))
        else:
            pygame.draw.ellipse(surface, T.INK, pygame.Rect(int(cx + dx * s - 3.2 * s), int(eye_y - 5 * s), int(6.4 * s), int(9.5 * s)))
            pygame.draw.circle(surface, (255, 255, 255), (int(cx + dx * s - 0.9 * s), int(eye_y - 2.2 * s)), max(1, int(1.5 * s)))
    # 腮红
    for dx in (-17.5, 17.5):
        cheek = pygame.Surface((int(10 * s), int(7 * s)), pygame.SRCALPHA)
        pygame.draw.ellipse(cheek, (255, 150, 150, 120), cheek.get_rect())
        surface.blit(cheek, (cx + dx * s - 5 * s, cy + 20 * s))
    # 嘴巴
    mouth_color = (120, 72, 68)
    mw = max(2, int(2.3 * s))
    if mood == "think":
        pygame.draw.circle(surface, mouth_color, (int(cx), int(cy + 25 * s)), max(2, int(2.6 * s)), mw)
    elif mood == "cheer":
        pygame.draw.ellipse(surface, mouth_color, pygame.Rect(int(cx - 6 * s), int(cy + 21 * s), int(12 * s), int(10 * s)))
        pygame.draw.ellipse(surface, (255, 150, 150), pygame.Rect(int(cx - 3.5 * s), int(cy + 26 * s), int(7 * s), int(4 * s)))
    else:
        pygame.draw.lines(surface, mouth_color, False, [(cx - 6 * s, cy + 23 * s), (cx, cy + 27 * s), (cx + 6 * s, cy + 23 * s)], mw)
        pygame.draw.circle(surface, mouth_color, (int(cx - 6 * s), int(cy + 23 * s)), max(1, int(1.1 * s)))
        pygame.draw.circle(surface, mouth_color, (int(cx + 6 * s), int(cy + 23 * s)), max(1, int(1.1 * s)))

    # 蘑菇帽（画在菌柄上方，帽檐盖住菌柄上端）
    cap_rect = pygame.Rect(int(cx - 50 * s), int(cy - 56 * s), int(100 * s), int(66 * s))
    pygame.draw.ellipse(surface, (224, 82, 92), cap_rect.move(0, int(3 * s)))
    pygame.draw.ellipse(surface, T.PRIMARY, cap_rect)
    pygame.draw.ellipse(surface, T.PRIMARY_DARK, cap_rect, max(2, int(2.4 * s)))
    # 帽子高光
    hi = pygame.Rect(int(cx - 34 * s), int(cy - 48 * s), int(32 * s), int(13 * s))
    hi_s = pygame.Surface(hi.size, pygame.SRCALPHA)
    pygame.draw.ellipse(hi_s, (255, 255, 255, 70), hi_s.get_rect())
    surface.blit(hi_s, hi)
    # 白色斑点
    spots = [(-24, -27, 8), (22, -34, 7), (-2, -40, 5), (34, -18, 5), (-37, -14, 5)]
    for dx, dy, r in spots:
        pygame.draw.circle(surface, (255, 248, 238), (int(cx + dx * s), int(cy + dy * s)), max(2, int(r * s)))
    # 帽顶小芽
    pygame.draw.line(surface, (70, 170, 95), (cx, cy - 54 * s), (cx + 4 * s, cy - 64 * s), max(2, int(3 * s)))
    leaf = pygame.Surface((int(18 * s), int(11 * s)), pygame.SRCALPHA)
    pygame.draw.ellipse(leaf, (86, 196, 112, 255), leaf.get_rect())
    leaf2 = pygame.transform.rotate(leaf, 25)
    surface.blit(leaf2, (cx + 3 * s, cy - 74 * s))


# ---------------------------------------------------------------------------
# 背景
# ---------------------------------------------------------------------------
def make_background() -> pygame.Surface:
    """预渲染一张温暖、带数学小装饰的背景。"""
    w, h = T.SCREEN_W, T.SCREEN_H
    surf = pygame.Surface((w, h))
    for y in range(h):
        t = y / h
        col = mix((255, 248, 234), (255, 239, 217), t)
        pygame.draw.line(surf, col, (0, y), (w, y))
    # 大色块（右上角与左下角）
    overlay = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.circle(overlay, (255, 202, 196, 70), (w - 70, -50), 230)
    pygame.draw.circle(overlay, (173, 224, 255, 65), (-70, h + 40), 250)
    pygame.draw.circle(overlay, (255, 233, 156, 85), (w - 220, h - 20), 140)
    surf.blit(overlay, (0, 0))
    # 淡淡的点阵
    rnd = random.Random(42)
    for _ in range(60):
        x = rnd.randint(20, w - 20)
        y = rnd.randint(20, h - 20)
        r = rnd.choice([2, 2, 3])
        color = rnd.choice([(255, 214, 178), (206, 231, 250), (250, 220, 180)])
        pygame.draw.circle(surf, color, (x, y), r)
    # 四则运算符号装饰
    deco = [("+", 72, 110, 42, (255, 205, 184)), ("×", 1204, 646, 52, (196, 230, 219)),
            ("÷", 58, 632, 44, (206, 222, 250)), ("−", 1222, 92, 50, (255, 223, 164)),
            ("+", 640, 706, 30, (255, 214, 185))]
    for txt, x, y, size, col in deco:
        draw_text(surf, txt, (x, y), size, col, True, anchor="center")
    return surf


# ---------------------------------------------------------------------------
# 题目静态情境图
# ---------------------------------------------------------------------------
def draw_default_stage(surface: pygame.Surface, rect: pygame.Rect, accent: tuple[int, int, int], t: float = 0.0) -> None:
    """没有专属图形时，展示小蘑菇和一句鼓励。"""
    bob = math.sin(t * 2.2) * 3
    draw_mascot(surface, rect.x + 112, rect.centery + 6, 1.02, bob)
    bubble = pygame.Rect(rect.x + 208, rect.centery - 34, rect.w - 248, 68)
    rrect(surface, bubble, (255, 255, 255), 24, border=2, border_color=lighten(accent, 0.62), shadow=lighten(accent, 0.82), shadow_offset=(0, 4))
    draw_text(surface, "画一画、想一想，答案就出来啦！", (bubble.centerx, bubble.centery), 24, T.INK, True, anchor="center")
    # 气泡小尾巴
    pygame.draw.polygon(surface, (255, 255, 255), [(bubble.x + 4, bubble.centery - 8), (bubble.x - 14, bubble.centery + 2), (bubble.x + 4, bubble.centery + 9)])
    pygame.draw.line(surface, lighten(accent, 0.62), (bubble.x, bubble.centery - 8), (bubble.x - 14, bubble.centery + 2), 2)
    pygame.draw.line(surface, lighten(accent, 0.62), (bubble.x - 14, bubble.centery + 2), (bubble.x, bubble.centery + 9), 2)


def _draw_equation(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    text = vis.get("text", "")
    caption = vis.get("caption", "")
    if not text:
        draw_default_stage(surface, rect, accent)
        return
    size = fit_size(text, rect.w - 80, 54, True, 24)
    pill_w = min(rect.w - 100, font(size, True).size(text)[0] + 84)
    pill_h = max(76, size + 38)
    pill = pygame.Rect(0, 0, pill_w, pill_h)
    pill.center = (rect.centerx, rect.centery - (14 if caption else 0))
    rrect(surface, pill, (255, 255, 255), 26, border=2, border_color=lighten(accent, 0.66), shadow=lighten(accent, 0.84), shadow_offset=(0, 4))
    draw_text(surface, text, pill.center, size, T.INK, True, anchor="center")
    if caption:
        draw_text(surface, caption, (rect.centerx, rect.bottom - 14), 19, T.MUTED, False, anchor="midbottom")


def _draw_groups(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    count = int(vis.get("count", 3))
    label = str(vis.get("label", ""))
    caption = str(vis.get("caption", ""))
    count = max(1, min(count, 10))
    gap = 12
    max_w = 88
    box_w = min(max_w, (rect.w - 50 - gap * (count - 1)) / count)
    box_h = 54
    total_w = count * box_w + (count - 1) * gap
    start_x = rect.centerx - total_w / 2
    top = rect.centery - 6
    for i in range(count):
        r = pygame.Rect(int(start_x + i * (box_w + gap)), int(top), int(box_w), box_h)
        rrect(surface, r, lighten(accent, 0.84), 14, border=2, border_color=lighten(accent, 0.42), shadow=lighten(accent, 0.80), shadow_offset=(0, 4))
        # 小箱子封口线
        pygame.draw.line(surface, lighten(accent, 0.48), (r.x + 10, r.y + 14), (r.right - 10, r.y + 14), 2)
        lsize = fit_size(label, r.w - 12, 21, True, 12)
        draw_text(surface, label, (r.centerx, r.centery + 7), lsize, darken(accent, 0.32), True, anchor="center")
    if caption:
        draw_text(surface, caption, (rect.centerx, rect.y + 8), 19, T.MUTED, False, anchor="midtop")


def _draw_length_labels(surface: pygame.Surface, labels: list[tuple[str, tuple[int, int], str, int]], color: tuple[int, int, int]) -> None:
    for text, pos, anchor, size in labels:
        draw_text(surface, text, pos, size, color, True, anchor=anchor)


def _draw_rect_shape(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    w = float(vis.get("w", 8))
    h = float(vis.get("h", 5))
    unit = vis.get("unit", "")
    label_w = vis.get("label_w", f"长 {w:g} {unit}")
    if "label_h" in vis:
        label_h = vis["label_h"]
    elif vis.get("square"):
        label_h = label_w.replace("长 ", "边长 ")
    else:
        label_h = f"宽 {h:g} {unit}"
    max_w, max_h = 300.0, 82.0
    scale = min(max_w / w, max_h / h)
    rw, rh = max(54, int(w * scale)), max(34, int(h * scale))
    x = rect.centerx - rw // 2
    y = rect.centery - rh // 2 + 8
    box = pygame.Rect(x, y, rw, rh)
    fill = lighten(accent, 0.86)
    if vis.get("two_squares"):
        rrect(surface, box, fill, 6, border=0)
        half = rw // 2
        for i in range(2):
            sub = pygame.Rect(x + i * half, y, half, rh)
            pygame.draw.rect(surface, accent, sub, width=4)
        pygame.draw.line(surface, accent, (x + half, y), (x + half, y + rh), 4)
    elif vis.get("show_area"):
        rrect(surface, box, fill, 6)
        # 斜线纹理表示“面”
        clip = surface.get_clip()
        surface.set_clip(box.inflate(-6, -6))
        step = 16
        for k in range(-rh, rw + 10, step):
            pygame.draw.line(surface, lighten(accent, 0.64), (x + k, y + rh), (x + k + rh, y), 2)
        surface.set_clip(clip)
        pygame.draw.rect(surface, accent, box, width=4, border_radius=4)
    else:
        pygame.draw.rect(surface, fill, box, border_radius=6)
        pygame.draw.rect(surface, accent, box, width=4, border_radius=4)
    # 宽高标注
    if vis.get("wall"):
        wall = pygame.Rect(box.x - 8, box.y - 20, box.w + 16, 14)
        rrect(surface, wall, (214, 204, 190), 5)
        for i in range(wall.x + 10, wall.right - 4, 26):
            pygame.draw.line(surface, (176, 164, 148), (i, wall.y + 2), (i, wall.bottom - 2), 2)
        pygame.draw.line(surface, (160, 146, 130), (wall.x, wall.y), (wall.right, wall.y), 2)
        draw_text(surface, "墙", (wall.centerx, wall.centery), 14, (92, 82, 70), True, anchor="center")
    # 长标签：上方居中
    lw_size = fit_size(label_w, max(rw + 120, 220), 21, True, 15)
    draw_text(surface, label_w, (box.centerx, max(rect.y + 6, box.y - 28) if vis.get("wall") else box.y - 10), lw_size, T.INK, True, anchor="midbottom")
    # 宽标签：右侧
    lh_size = fit_size(label_h, max(rh + 90, 150), 21, True, 14)
    draw_text(surface, label_h, (min(rect.right - 6, box.right + 14), box.centery), lh_size, T.INK, True, anchor="midleft")
    if vis.get("show_area"):
        area_size = fit_size("面积 = ？", max(40, box.w - 12), 20, True, 11)
        draw_text(surface, "面积 = ？", (box.centerx, box.centery), area_size, darken(accent, 0.25), True, anchor="center")


def _draw_two_rects(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    items = vis.get("rects", [])
    n = max(1, len(items))
    col_w = rect.w // n
    for i, item in enumerate(items):
        cx = rect.x + col_w * i + col_w // 2
        w, h = float(item.get("w", 5)), float(item.get("h", 5))
        scale = min(130.0 / w, 80.0 / h)
        rw, rh = max(42, int(w * scale)), max(42, int(h * scale))
        box = pygame.Rect(cx - rw // 2, rect.y + 26, rw, rh)
        color = [accent, T.BLUE, T.TEAL][i % 3]
        pygame.draw.rect(surface, lighten(color, 0.84), box, border_radius=6)
        pygame.draw.rect(surface, color, box, width=4, border_radius=4)
        draw_text(surface, item.get("label", ""), (cx, rect.y + 12), 21, darken(color, 0.2), True, anchor="midtop")
        draw_text(surface, item.get("sub", ""), (cx, min(rect.bottom - 4, box.bottom + 8)), 17, T.INK_SOFT, True, anchor="midtop")


def _draw_angle(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    angles = vis.get("angles", [])
    n = max(1, len(angles))
    show_parts = bool(vis.get("show_parts"))
    col_w = rect.w / n
    for i, item in enumerate(angles):
        deg = float(item.get("deg", 60))
        label = str(item.get("label", ""))
        cx = rect.x + col_w * (i + 0.5)
        cy = rect.centery - 4 if n > 1 else rect.centery - 2
        L = {1: 102, 2: 74, 3: 52}.get(n, 46)
        vx, vy = cx - L * 0.42, cy + 26
        # 顶点与两条边
        exc = vx + math.cos(math.radians(deg)) * L
        eyc = vy - math.sin(math.radians(deg)) * L
        ex = vx + L
        pygame.draw.line(surface, T.INK, (vx, vy), (ex, vy), 5)
        pygame.draw.line(surface, T.INK, (vx, vy), (exc, eyc), 5)
        for px, py in ((ex, vy), (exc, eyc)):
            pygame.draw.circle(surface, T.INK, (int(px), int(py)), 5)
        # 角的弧线
        arc_r = 36 if n == 1 else (26 if n == 2 else 20)
        arc_rect = pygame.Rect(int(vx - arc_r), int(vy - arc_r), arc_r * 2, arc_r * 2)
        try:
            pygame.draw.arc(surface, accent, arc_rect, 0, math.radians(deg), 4)
        except ValueError:
            pass
        if show_parts:
            pygame.draw.circle(surface, accent, (vx, vy), 7)
            draw_text(surface, "顶点", (vx - 4, vy + 10), 18, darken(accent, 0.2), True, anchor="topleft")
            draw_text(surface, "边", (ex + 6, vy), 18, darken(accent, 0.2), True, anchor="midleft")
            mx, my = (vx + exc) / 2, (vy + eyc) / 2
            draw_text(surface, "边", (mx - 4, my - 8), 18, darken(accent, 0.2), True, anchor="bottomright")
        else:
            draw_text(surface, label, (cx, rect.bottom - 10), 23, T.INK, True, anchor="midbottom")


def _draw_clock(surface: pygame.Surface, h: int, m: int, center: tuple[int, int], radius: int, accent: tuple[int, int, int], caption: str = "") -> None:
    cx, cy = center
    r = radius
    pygame.draw.circle(surface, lighten(accent, 0.86), (cx, cy + 4), r + 4)
    pygame.draw.circle(surface, (255, 255, 255), (cx, cy), r)
    pygame.draw.circle(surface, accent, (cx, cy), r, max(4, r // 11))
    # 刻度
    for i in range(60):
        ang = math.radians(i * 6)
        outer = r - 7
        if i % 5 == 0:
            inner = r - 17
            w = 3 if i % 15 == 0 else 2
            pygame.draw.line(surface, darken(accent, 0.15), (cx + math.sin(ang) * inner, cy - math.cos(ang) * inner), (cx + math.sin(ang) * outer, cy - math.cos(ang) * outer), w)
        else:
            inner = r - 11
            pygame.draw.circle(surface, lighten(accent, 0.45), (int(cx + math.sin(ang) * inner), int(cy - math.cos(ang) * inner)), 1)
    # 数字 1-12
    for num in range(1, 13):
        ang = math.radians(num * 30)
        nx = cx + math.sin(ang) * (r - 25)
        ny = cy - math.cos(ang) * (r - 25)
        draw_text(surface, str(num), (nx, ny), max(12, int(r * 0.23)), T.INK, True, anchor="center")
    # 指针
    hour_ang = math.radians((h % 12 + m / 60.0) * 30)
    min_ang = math.radians(m * 6)
    hx, hy = cx + math.sin(hour_ang) * (r * 0.46), cy - math.cos(hour_ang) * (r * 0.46)
    mx, my = cx + math.sin(min_ang) * (r * 0.68), cy - math.cos(min_ang) * (r * 0.68)
    pygame.draw.line(surface, T.INK, (cx, cy), (hx, hy), max(5, int(r * 0.095)))
    pygame.draw.line(surface, accent, (cx, cy), (mx, my), max(3, int(r * 0.06)))
    pygame.draw.circle(surface, T.INK, (cx, cy), max(4, int(r * 0.07)))
    pygame.draw.circle(surface, accent, (cx, cy), max(2, int(r * 0.035)))
    if caption:
        draw_text(surface, caption, (cx, cy + r + 16), 18, T.MUTED, False, anchor="midtop")


def _draw_timeline(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    start = str(vis.get("start", ""))
    end = str(vis.get("end", ""))
    label = str(vis.get("label", "经过 ？分钟"))
    left, right = rect.x + 95, rect.right - 95
    line_y = rect.centery + 20
    # 底轨与高亮段
    pygame.draw.line(surface, lighten(accent, 0.72), (left, line_y), (right, line_y), 10)
    pygame.draw.line(surface, accent, (left, line_y), (right, line_y), 6)
    # 端点
    for x, is_start in ((left, True), (right, False)):
        pygame.draw.circle(surface, (255, 255, 255), (x, line_y), 13)
        pygame.draw.circle(surface, accent, (x, line_y), 13, 4)
        pygame.draw.circle(surface, accent, (x, line_y), 5)
        draw_text(surface, "开始" if is_start else "结束", (x, line_y + 18), 16, T.MUTED, False, anchor="midtop")
    draw_text(surface, start, (left - 4, line_y - 26), 31, T.INK, True, anchor="midbottom")
    draw_text(surface, end, (right + 4, line_y - 26), 31, T.INK, True, anchor="midbottom")
    # 中间的经过时间标签
    tw = font(21, True).size(label)[0] + 38
    pill = pygame.Rect(0, 0, max(150, tw), 40)
    pill.center = (rect.centerx, line_y - 26)
    rrect(surface, pill, (255, 255, 255), 20, border=2, border_color=lighten(accent, 0.4), shadow=lighten(accent, 0.82), shadow_offset=(0, 3))
    draw_text(surface, label, pill.center, 21, darken(accent, 0.28), True, anchor="center")
    # 小箭头
    pygame.draw.polygon(surface, accent, [(rect.centerx, line_y - 8), (rect.centerx - 6, line_y), (rect.centerx + 6, line_y)])


def _draw_fraction_bars(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    bars = vis.get("bars", [])
    join = str(vis.get("join", ""))
    caption = str(vis.get("caption", ""))
    n = len(bars)
    if n == 0:
        return
    bar_h = 48
    if n == 1:
        bars_data = [(rect.x + 96, rect.w - 192, bars[0])]
    else:
        gap_center = 84
        bw = (rect.w - 100 - gap_center) // 2
        bars_data = [(rect.x + 50, bw, bars[0]), (rect.right - 50 - bw, bw, bars[1])]
    top = rect.centery - (26 if caption else 14) - bar_h // 2
    for bx, bw, b in bars_data:
        parts = int(b.get("parts", 4))
        shaded = int(b.get("shaded", 0))
        gap = 3
        cw = (bw - gap * (parts - 1)) / parts
        for i in range(parts):
            cell = pygame.Rect(int(bx + i * (cw + gap)), int(top), int(round(cw)), bar_h)
            if i < shaded:
                rrect(surface, cell, accent, 7)
                # 涂色高光
                pygame.draw.line(surface, lighten(accent, 0.35), (cell.x + 5, cell.y + 6), (cell.right - 5, cell.y + 6), 2)
            else:
                rrect(surface, cell, (255, 255, 255), 7, border=2, border_color=lighten(accent, 0.56))
    if n == 2 and join:
        if join in "○+-−":
            draw_text(surface, join, (rect.centerx, top + bar_h // 2), 36, darken(accent, 0.18), True, anchor="center")
        else:
            draw_text(surface, join, (rect.centerx, top + bar_h // 2), 30, accent, True, anchor="center")
    if caption:
        draw_text(surface, caption, (rect.centerx, rect.bottom - 14), 18, T.MUTED, False, anchor="midbottom")


def draw_shade_visual(
    surface: pygame.Surface,
    rect: pygame.Rect,
    parts: int,
    selected: set[int],
    target: int,
    finished: bool,
    correct: bool,
    accent: tuple[int, int, int],
    hover_idx: int = -1,
    enabled: bool = True,
) -> list[pygame.Rect]:
    """互动涂色条：返回每一格的矩形，供点击检测使用。"""
    bar_w = min(rect.w - 150, 660)
    bar_h = 68
    x0 = rect.centerx - bar_w // 2
    y0 = rect.centery - bar_h // 2 - 4
    gap = 4
    cw = (bar_w - gap * (parts - 1)) / parts
    rects: list[pygame.Rect] = []
    draw_text(surface, f"平均分成 {parts} 份，点击小格涂色（再点一次取消）", (rect.centerx, rect.y + 10), 19, T.MUTED, False, anchor="midtop")
    for i in range(parts):
        cell = pygame.Rect(int(x0 + i * (cw + gap)), int(y0), int(round(cw)), bar_h)
        rects.append(cell)
        if finished and not correct:
            # 揭示答案：正确的目标格用绿色标出，错误涂色格淡化
            if i < target:
                fill, border, bw = T.GREEN, T.GREEN_DARK, 3
            elif i in selected:
                fill, border, bw = T.ERROR_BG, T.PRIMARY, 2
            else:
                fill, border, bw = (255, 255, 255), lighten(accent, 0.56), 2
        elif finished and correct:
            fill, border, bw = (T.GREEN if i in selected else (255, 255, 255)), (T.GREEN_DARK if i in selected else lighten(accent, 0.56)), 3
        elif i in selected:
            fill, border, bw = accent, darken(accent, 0.12), 3
        else:
            fill, border, bw = (255, 255, 255), lighten(accent, 0.52), 2
        if enabled and not finished and i == hover_idx and i not in selected:
            fill = lighten(accent, 0.76)
        rrect(surface, cell, fill, 9, border=bw, border_color=border)
        # 小勾标记
        if i in selected or (finished and not correct and i < target):
            cx, cy = cell.centerx, cell.centery
            mark = (255, 255, 255) if i in selected and (not finished or correct) else T.GREEN_DARK
            pygame.draw.lines(surface, mark, False, [(cx - 8, cy), (cx - 2, cy + 7), (cx + 9, cy - 7)], 4)
        elif finished and not correct and i >= target:
            cx, cy = cell.centerx, cell.centery
            draw_text(surface, "?", (cx, cy), 22, lighten(accent, 0.2), True, anchor="center")
    # 已涂份数
    count = len(selected)
    if finished:
        tip = "涂对啦！" if correct else f"正确答案：涂 {target} 份"
        tip_color = T.GREEN_DARK if correct else T.PRIMARY_DARK
    else:
        tip = f"已涂 {count} 份 / 共 {parts} 份"
        tip_color = darken(accent, 0.22)
    draw_text(surface, tip, (rect.centerx, rect.bottom - 18), 20, tip_color, True, anchor="midbottom")
    return rects


def _draw_decimal_bar(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    parts = int(vis.get("parts", 10))
    shaded = int(vis.get("shaded", 1))
    caption = str(vis.get("caption", ""))
    cols = 5
    rows = max(1, math.ceil(parts / cols))
    cell = 44
    gap = 3
    total_w = cols * cell + (cols - 1) * gap
    total_h = rows * cell + (rows - 1) * gap
    x0 = rect.centerx - total_w // 2
    y0 = rect.centery - total_h // 2 - (14 if caption else 0)
    for i in range(parts):
        r, c = divmod(i, cols)
        cell_rect = pygame.Rect(x0 + c * (cell + gap), y0 + r * (cell + gap), cell, cell)
        if i < shaded:
            rrect(surface, cell_rect, accent, 6)
        else:
            rrect(surface, cell_rect, (255, 255, 255), 6, border=2, border_color=lighten(accent, 0.56))
    if caption:
        draw_text(surface, caption, (rect.centerx, rect.bottom - 10), 17, T.MUTED, False, anchor="midbottom")


def _draw_token(surface: pygame.Surface, center: tuple[int, int], radius: int, color: tuple[int, int, int], label: str) -> None:
    cx, cy = center
    pygame.draw.circle(surface, darken(color, 0.12), (cx, cy + 3), radius)
    pygame.draw.circle(surface, color, (cx, cy), radius)
    pygame.draw.circle(surface, lighten(color, 0.35), (cx - radius // 3, cy - radius // 3), max(2, radius // 5))
    fg = T.INK if color == T.YELLOW else T.WHITE
    draw_text(surface, label, (cx, cy), max(12, int(radius * 1.05)), fg, True, anchor="center")


def _draw_balance(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    left = vis.get("left", [("狗", 1)])
    right = vis.get("right", [("猫", 3)])
    caption = str(vis.get("caption", ""))
    cx = rect.centerx
    cap_y = rect.y + 6
    if caption:
        draw_text(surface, caption, (cx, cap_y), 18, T.MUTED, False, anchor="midtop")
    beam_y = rect.y + 46
    pan_y = rect.y + 112
    base_y = rect.y + 142
    # 立柱与底座
    pygame.draw.line(surface, T.INK_SOFT, (cx, beam_y + 7), (cx, base_y), 6)
    rrect(surface, pygame.Rect(cx - 44, base_y - 3, 88, 12), T.INK_SOFT, 6)
    # 横梁（略微倾斜也无妨，保持水平更直观）
    pygame.draw.line(surface, T.INK, (cx - 170, beam_y), (cx + 170, beam_y), 7)
    pygame.draw.circle(surface, accent, (cx, beam_y), 9)
    for side, data, pan_x, color in (("L", left, cx - 170, accent), ("R", right, cx + 170, T.BLUE)):
        # 吊绳与托盘
        pygame.draw.line(surface, T.INK_SOFT, (pan_x, beam_y), (pan_x - 42, pan_y), 2)
        pygame.draw.line(surface, T.INK_SOFT, (pan_x, beam_y), (pan_x + 42, pan_y), 2)
        rrect(surface, pygame.Rect(pan_x - 56, pan_y - 5, 112, 12), lighten(color, 0.55), 6)
        rrect(surface, pygame.Rect(pan_x - 56, pan_y - 5, 112, 12), color, 6, border=2, border_color=darken(color, 0.15))
        # 物品
        tokens: list[str] = []
        for label, cnt in data:
            tokens.extend([str(label)] * int(cnt))
        tokens = tokens[:6]
        r = 16 if len(tokens) <= 4 else 13
        step = r * 2 + 3
        total = step * len(tokens) - 3
        start_x = pan_x - total / 2 + r
        for i, tok in enumerate(tokens):
            _draw_token(surface, (int(start_x + i * step), pan_y - 7 - r), r, color, tok[0])


def _draw_matching(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    a = int(vis.get("a", 3))
    b = int(vis.get("b", 3))
    label_a = str(vis.get("label_a", "上衣"))
    label_b = str(vis.get("label_b", "下装"))
    left_x, right_x = rect.x + 195, rect.right - 195
    y_mid = rect.centery + 12
    spacing = 36 if max(a, b) <= 4 else 30
    ys_a = [y_mid + (i - (a - 1) / 2) * spacing for i in range(a)]
    ys_b = [y_mid + (j - (b - 1) / 2) * spacing for j in range(b)]
    # 连线（先画线，再画圆点盖住线头）
    for ya in ys_a:
        for yb in ys_b:
            pygame.draw.line(surface, lighten(accent, 0.58), (left_x + 17, int(ya)), (right_x - 17, int(yb)), 2)
    draw_text(surface, label_a, (left_x, rect.y + 8), 20, darken(accent, 0.2), True, anchor="midtop")
    draw_text(surface, label_b, (right_x, rect.y + 8), 20, T.BLUE_DARK, True, anchor="midtop")
    for i, y in enumerate(ys_a):
        _draw_token(surface, (left_x, int(y)), 16, accent, str(i + 1))
    for j, y in enumerate(ys_b):
        _draw_token(surface, (right_x, int(y)), 16, T.BLUE, str(j + 1))
    draw_text(surface, "按顺序连一连，不重复、不遗漏", (rect.centerx, rect.bottom - 12), 17, T.MUTED, False, anchor="midbottom")


def _draw_cards(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    cards = [str(c) for c in vis.get("cards", [])]
    n = len(cards)
    card_w, card_h, gap = 60, 78, 22
    total = n * card_w + (n - 1) * gap
    x0 = rect.centerx - total // 2
    y0 = rect.centery - card_h // 2 - 8
    for i, c in enumerate(cards):
        r = pygame.Rect(x0 + i * (card_w + gap), y0, card_w, card_h)
        rrect(surface, r, (255, 255, 255), 12, border=3, border_color=accent, shadow=lighten(accent, 0.76), shadow_offset=(0, 4))
        draw_text(surface, c, r.center, 38, darken(accent, 0.3), True, anchor="center")
    draw_text(surface, "数字卡片（每个数字只用一次）", (rect.centerx, rect.bottom - 12), 18, T.MUTED, False, anchor="midbottom")


def _draw_sequence(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    items = [str(x) for x in vis.get("items", [])]
    n = len(items)
    if not n:
        return
    gap = 8
    box_w = min(92, (rect.w - 70 - gap * (n - 1)) // n)
    box_h = 54
    total = n * box_w + (n - 1) * gap
    x0 = rect.centerx - total // 2
    y0 = rect.centery - box_h // 2
    for i, item in enumerate(items):
        r = pygame.Rect(x0 + i * (box_w + gap), y0, box_w, box_h)
        is_q = item == "?"
        rrect(surface, r, accent if is_q else (255, 255, 255), 14, border=2, border_color=accent, shadow=lighten(accent, 0.8), shadow_offset=(0, 3))
        draw_text(surface, item, r.center, 27 if len(item) <= 3 else 22, (T.INK if accent == T.YELLOW else T.WHITE) if is_q else T.INK, True, anchor="center")
        if i < n - 1:
            draw_text(surface, "→", (r.right + gap // 2 + 1, r.centery), 18, T.MUTED, True, anchor="center")


def _draw_grid(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    rows, cols = int(vis.get("rows", 4)), int(vis.get("cols", 5))
    caption = str(vis.get("caption", ""))
    gap = 4
    top = rect.y + 10
    if caption:
        draw_text(surface, caption, (rect.centerx, top), 17, T.MUTED, False, anchor="midtop")
        top += 30
    avail_h = rect.bottom - 10 - top
    cell = int(min(46, (rect.w - 110 - gap * (cols - 1)) / cols, (avail_h - gap * (rows - 1)) / rows))
    cell = max(16, cell)
    tw, th = cols * cell + (cols - 1) * gap, rows * cell + (rows - 1) * gap
    x0 = rect.centerx - tw // 2
    y0 = top + max(0, (avail_h - th) // 2)
    for r in range(rows):
        for c in range(cols):
            cr = pygame.Rect(x0 + c * (cell + gap), y0 + r * (cell + gap), cell, cell)
            rrect(surface, cr, lighten(accent, 0.86), 5, border=2, border_color=lighten(accent, 0.35))


def _draw_compass_rose(surface: pygame.Surface, center: tuple[int, int], r: int, accent: tuple[int, int, int], simple: bool = False) -> None:
    cx, cy = center
    pygame.draw.circle(surface, lighten(accent, 0.88), (cx, cy), r)
    pygame.draw.circle(surface, lighten(accent, 0.45), (cx, cy), r, 2)
    # 米字线
    for i in range(8):
        ang = math.radians(i * 45)
        rr = r - 10 if i % 2 == 0 else r - 20
        pygame.draw.line(surface, lighten(accent, 0.55), (cx, cy), (cx + math.cos(ang) * rr, cy - math.sin(ang) * rr), 2 if i % 2 else 3)
    # 指针（北向突出，画成菱形）
    pts_n = [(cx, cy - r + 9), (cx - 7, cy), (cx, cy + 6), (cx + 7, cy)]
    pygame.draw.polygon(surface, accent, pts_n)
    pts_s = [(cx, cy + r - 9), (cx - 7, cy), (cx, cy - 6), (cx + 7, cy)]
    pygame.draw.polygon(surface, lighten(accent, 0.45), pts_s)
    pygame.draw.circle(surface, (255, 255, 255), (cx, cy), 5)
    pygame.draw.circle(surface, accent, (cx, cy), 5, 2)
    labs = [("北", 0, accent, True), ("东", 90, T.MUTED, False), ("南", 180, T.MUTED, False), ("西", 270, T.MUTED, False)]
    for txt, deg, col, bold in labs:
        ang = math.radians(deg)
        off = r - (20 if simple else 19)
        x = cx + math.sin(ang) * off
        y = cy - math.cos(ang) * off
        # 文字放在指针外侧
        bx, by = cx + math.sin(ang) * (r + 12), cy - math.cos(ang) * (r + 12)
        draw_text(surface, txt, (bx, by), 20, col, bold, anchor="center")


def _draw_map(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    center_label = str(vis.get("center", "学校"))
    items: dict = vis.get("items", {})
    # 左侧简化方向标
    _draw_compass_rose(surface, (rect.x + 76, rect.centery), 44, accent, simple=True)
    # 右侧口诀
    rx = rect.right - 74
    for i, txt in enumerate(["上北", "下南", "左西", "右东"]):
        draw_text(surface, txt, (rx, rect.centery - 56 + i * 31), 18, T.MUTED, True, anchor="center")
    # 中央 3x3 地图
    chip_w, chip_h, gap = 148, 38, 8
    grid_w = 3 * chip_w + 2 * gap
    grid_h = 3 * chip_h + 2 * gap
    x0 = rect.centerx - grid_w // 2
    y0 = rect.centery - grid_h // 2
    pos = {
        "西北": (0, 0), "北": (1, 0), "东北": (2, 0),
        "西": (0, 1), "center": (1, 1), "东": (2, 1),
        "西南": (0, 2), "南": (1, 2), "东南": (2, 2),
    }
    for d, (c, r) in pos.items():
        cr = pygame.Rect(x0 + c * (chip_w + gap), y0 + r * (chip_h + gap), chip_w, chip_h)
        if d == "center":
            rrect(surface, cr, accent, 12, shadow=lighten(accent, 0.72), shadow_offset=(0, 3))
            fg = T.INK if accent == T.YELLOW else T.WHITE
            draw_text(surface, center_label, cr.center, 20, fg, True, anchor="center")
        else:
            label = str(items.get(d, ""))
            rrect(surface, cr, (255, 255, 255), 12, border=2, border_color=lighten(accent, 0.58), shadow=lighten(accent, 0.86), shadow_offset=(0, 2))
            draw_text(surface, label, cr.center, 19, T.INK, True, anchor="center")


def _draw_chart(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    card = pygame.Rect(rect.x + 16, rect.y + 2, rect.w - 32, rect.h - 4)
    rrect(surface, card, (255, 255, 255), 18, border=2, border_color=lighten(accent, 0.65), shadow=lighten(accent, 0.84), shadow_offset=(0, 4))
    title = str(vis.get("title", "统计图"))
    unit = str(vis.get("unit", "人"))
    cats = [str(c) for c in vis.get("categories", [])]
    vals = [int(v) for v in vis.get("values", [])]
    draw_text(surface, title, (card.x + 18, card.y + 10), 18, T.INK, True, anchor="topleft")
    draw_text(surface, f"单位：{unit}", (card.right - 18, card.y + 12), 15, T.MUTED, False, anchor="topright")
    if not vals:
        return
    base_y = card.bottom - 28
    top_y = card.y + 46
    left = card.x + 58
    right = card.right - 34
    max_val = max(vals)
    # 网格线
    for k in range(4):
        gy = int(top_y + (base_y - top_y) * k / 3)
        pygame.draw.line(surface, lighten(accent, 0.82), (left - 10, gy), (right, gy), 1)
    pygame.draw.line(surface, lighten(accent, 0.45), (left - 10, base_y), (right, base_y), 2)
    n = len(vals)
    slot = (right - left) / n
    bar_w = min(58, int(slot * 0.46))
    colors = [accent, T.BLUE, T.TEAL, T.ORANGE, T.PURPLE, T.PINK]
    for i, (cat, v) in enumerate(zip(cats, vals)):
        cx = left + slot * (i + 0.5)
        h = int((base_y - top_y - 20) * v / max_val)
        bar = pygame.Rect(int(cx - bar_w / 2), base_y - h, bar_w, h)
        col = colors[i % len(colors)]
        rrect(surface, bar, col, 8)
        # 顶部高光
        pygame.draw.rect(surface, lighten(col, 0.35), pygame.Rect(bar.x + 5, bar.y + 4, bar.w - 10, 3), border_radius=2)
        draw_text(surface, str(v), (cx, base_y - h - 4), 17, darken(col, 0.25), True, anchor="midbottom")
        csize = fit_size(cat, int(slot) - 6, 17, True, 12)
        draw_text(surface, cat, (cx, base_y + 6), csize, T.INK, True, anchor="midtop")


def _draw_table(surface: pygame.Surface, vis: dict, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
    title = str(vis.get("title", ""))
    unit = str(vis.get("unit", ""))
    headers = [str(h) for h in vis.get("headers", [])]
    rows = [[str(c) for c in row] for row in vis.get("rows", [])]
    cols = max(len(headers), max((len(r) for r in rows), default=0))
    table_w = min(rect.w - 120, 620)
    x0 = rect.centerx - table_w // 2
    title_h = 36
    row_h = 42
    total_h = title_h + row_h * (1 + len(rows)) + 12
    y0 = rect.centery - total_h // 2
    card = pygame.Rect(x0 - 16, y0 - 8, table_w + 32, total_h + 12)
    rrect(surface, card, (255, 255, 255), 18, border=2, border_color=lighten(accent, 0.65), shadow=lighten(accent, 0.84), shadow_offset=(0, 4))
    draw_text(surface, title, (rect.centerx, card.y + 10), 19, T.INK, True, anchor="midtop")
    if unit:
        draw_text(surface, unit, (card.right - 18, card.y + 13), 14, T.MUTED, False, anchor="topright")
    col_w = table_w / cols
    top = y0 + title_h
    # 表头
    head_rect = pygame.Rect(x0, top, table_w, row_h)
    rrect(surface, head_rect, lighten(accent, 0.82), 10)
    for c, h in enumerate(headers):
        draw_text(surface, h, (x0 + col_w * (c + 0.5), top + row_h // 2), 18, darken(accent, 0.25), True, anchor="center")
    for r, row in enumerate(rows):
        ry = top + row_h * (r + 1)
        for c, val in enumerate(row):
            draw_text(surface, val, (x0 + col_w * (c + 0.5), ry + row_h // 2), 19, T.INK, c == 0, anchor="center")
        pygame.draw.line(surface, lighten(accent, 0.8), (x0 + 8, ry + row_h), (x0 + table_w - 8, ry + row_h), 1)


def draw_visual(surface: pygame.Surface, visual: dict | None, rect: pygame.Rect, accent: tuple[int, int, int], t: float = 0.0) -> None:
    """按 visual['type'] 分派绘制；未知或空则落到默认鼓励画面。"""
    if not visual:
        draw_default_stage(surface, rect, accent, t)
        return
    vtype = visual.get("type", "")
    if vtype == "equation":
        _draw_equation(surface, visual, rect, accent)
    elif vtype == "groups":
        _draw_groups(surface, visual, rect, accent)
    elif vtype == "rect":
        _draw_rect_shape(surface, visual, rect, accent)
    elif vtype == "two_rects":
        _draw_two_rects(surface, visual, rect, accent)
    elif vtype == "angle":
        _draw_angle(surface, visual, rect, accent)
    elif vtype == "clock":
        cap = str(visual.get("caption", ""))
        _draw_clock(surface, int(visual.get("h", 3)), int(visual.get("m", 0)), (rect.centerx, rect.centery - 8), 62, accent, cap)
    elif vtype == "timeline":
        _draw_timeline(surface, visual, rect, accent)
    elif vtype == "fraction_bars":
        _draw_fraction_bars(surface, visual, rect, accent)
    elif vtype == "decimal_bar":
        _draw_decimal_bar(surface, visual, rect, accent)
    elif vtype == "balance":
        _draw_balance(surface, visual, rect, accent)
    elif vtype == "matching":
        _draw_matching(surface, visual, rect, accent)
    elif vtype == "cards":
        _draw_cards(surface, visual, rect, accent)
    elif vtype == "sequence":
        _draw_sequence(surface, visual, rect, accent)
    elif vtype == "grid":
        _draw_grid(surface, visual, rect, accent)
    elif vtype == "map":
        _draw_map(surface, visual, rect, accent)
    elif vtype == "compass":
        _draw_compass_rose(surface, (rect.centerx, rect.centery + 2), 56, accent)
    elif vtype == "chart":
        _draw_chart(surface, visual, rect, accent)
    elif vtype == "table":
        _draw_table(surface, visual, rect, accent)
    elif vtype == "fraction_shade":
        # 静态回退（正常由 App 调用 draw_shade_visual 实现交互）
        draw_shade_visual(surface, rect, int(visual.get("parts", 5)), set(), int(visual.get("target", 1)), False, False, accent)
    else:
        draw_default_stage(surface, rect, accent, t)
