"""「学一学」演示画面的公共绘制工具与交互动作处理。"""
from __future__ import annotations

import pygame

from . import theme as T
from .fonts import draw_text, fit_size
from .visuals import darken, icon_fg, lighten, rrect


def ink(accent: tuple[int, int, int]) -> tuple[int, int, int]:
    """在浅色底上当强调文字用的深色。"""
    return T.YELLOW_DARK if accent == T.YELLOW else darken(accent, 0.32)


def on(accent: tuple[int, int, int]) -> tuple[int, int, int]:
    """强调色底上的文字颜色。"""
    return icon_fg(accent)


def add(hs: list, rect: pygame.Rect | tuple, action: dict | None) -> pygame.Rect:
    r = pygame.Rect(rect)
    if action is not None:
        hs.append((r, action))
    return r


def chip(
    surface: pygame.Surface,
    hs: list,
    rect: pygame.Rect,
    label: str,
    accent: tuple[int, int, int],
    mouse: tuple[int, int],
    action: dict | None = None,
    active: bool = False,
    size: int = 18,
    enabled: bool = True,
    soft: bool = True,
) -> None:
    """圆角小按钮：鼠标悬停高亮，点击触发 action。"""
    rect = pygame.Rect(rect)
    hover = enabled and rect.collidepoint(mouse)
    if active:
        rrect(surface, rect, accent, rect.h // 2, shadow=lighten(accent, 0.55), shadow_offset=(0, 3))
        draw_text(surface, label, rect.center, size, on(accent), True, anchor="center")
    elif not enabled:
        rrect(surface, rect, (238, 235, 228), rect.h // 2)
        draw_text(surface, label, rect.center, size, (180, 176, 168), True, anchor="center")
    else:
        fill = lighten(accent, 0.86) if hover else ((253, 251, 246) if soft else (255, 255, 255))
        border = accent if hover else lighten(accent, 0.5)
        rrect(surface, rect, fill, rect.h // 2, border=2, border_color=border)
        draw_text(surface, label, rect.center, size, ink(accent), True, anchor="center")
    if enabled and action is not None:
        hs.append((rect, action))


def token(
    surface: pygame.Surface,
    center: tuple[float, float],
    radius: float,
    color: tuple[int, int, int],
    label: str,
    size: int | None = None,
) -> None:
    cx, cy = center
    pygame.draw.circle(surface, darken(color, 0.22), (int(cx), int(cy + 3)), int(radius))
    pygame.draw.circle(surface, color, (int(cx), int(cy)), int(radius))
    pygame.draw.circle(surface, (255, 255, 255), (int(cx), int(cy)), int(radius), 3)
    fs = size if size is not None else max(13, int(radius * 0.95))
    draw_text(surface, label, (cx, cy), fs, on(color) if color != T.YELLOW else T.INK, True, anchor="center")


def caption(
    surface: pygame.Surface,
    rect: pygame.Rect,
    text: str,
    color: tuple[int, int, int] = T.MUTED,
    size: int = 18,
    dy: int = -16,
    bold: bool = False,
) -> None:
    fs = fit_size(text, rect.w - 40, size, bold, 13)
    draw_text(surface, text, (rect.centerx, rect.bottom + dy), fs, color, bold, anchor="midbottom")


def badge(
    surface: pygame.Surface,
    center: tuple[float, float],
    text: str,
    color: tuple[int, int, int],
    size: int = 20,
    pad: int = 12,
    bg: tuple[int, int, int] | None = None,
    fg: tuple[int, int, int] | None = None,
) -> pygame.Rect:
    """圆角标签（居中于 center）。"""
    from .fonts import font

    tw = font(size, True).size(text)[0] + pad * 2
    r = pygame.Rect(0, 0, int(tw), int(size + 16))
    r.center = (int(center[0]), int(center[1]))
    rrect(surface, r, bg if bg is not None else (255, 255, 255), r.h // 2, border=2, border_color=color)
    draw_text(surface, text, r.center, size, fg if fg is not None else color, True, anchor="center")
    return r


def apply_lesson_action(state: dict, action: dict) -> None:
    """把演示区里的点击动作作用到当前步骤的状态字典上。"""
    if "set" in action:
        state[action["set"]] = action["value"]
    if "toggle" in action:
        k = action["toggle"]
        state[k] = not state.get(k, False)
    if "inc" in action:
        k = action["inc"]
        v = state.get(k, 0) + action.get("delta", 1)
        lo, hi = action.get("lo"), action.get("hi")
        if lo is not None:
            v = max(lo, v)
        if hi is not None:
            v = min(hi, v)
        state[k] = v
    if "wrap" in action:
        k = action["wrap"]
        mod = action.get("mod", 24)
        state[k] = (state.get(k, 0) + action.get("delta", 1)) % mod
    if "cell" in action:
        k = action.get("key", "cells")
        lst = state.setdefault(k, [])
        i = action["cell"]
        if i in lst:
            lst.remove(i)
        else:
            lst.append(i)
    if "clear" in action:
        state[action["clear"]] = []
