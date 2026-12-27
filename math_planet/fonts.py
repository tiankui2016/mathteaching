"""字体加载与文本排版工具（基于 pygame.font 的字体封装）。"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import pygame

_BUNDLED_FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"

_FONT_DIRS = [
    _BUNDLED_FONT_DIR,            # 随应用打包的字体（Android / 任意平台优先）
    Path("C:/Windows/Fonts"),
    Path("/usr/share/fonts/truetype"),
    Path("/system/fonts"),        # Android 系统字体目录
    Path("/System/Library/Fonts"),
]
_BOLD_CANDIDATES = ["msyhbd.ttc", "simhei.ttf", "Dengb.ttf", "msyh.ttc", "PingFang.ttc", "NotoSansCJK-Bold.ttc", "NotoSansCJK-Regular.ttc"]
_REG_CANDIDATES = ["msyh.ttc", "simhei.ttf", "Deng.ttf", "simsun.ttc", "PingFang.ttc", "NotoSansCJK-Regular.ttc"]
_BOLD_FILES = {"msyhbd.ttc", "simhei.ttf", "Dengb.ttf", "NotoSansCJK-Bold.ttc"}

FRACTION_RE = re.compile(r"^(\d+)/(\d+)$")
_TOKEN_RE = re.compile(r"[A-Za-z0-9./:%+\-×÷≈]+|.", re.S)


def _find_font(names: list[str]) -> Path | None:
    for d in _FONT_DIRS:
        if not d.exists():
            continue
        for name in names:
            p = d / name
            if p.exists():
                return p
    return None


@lru_cache(maxsize=None)
def font(size: int, bold: bool = False) -> pygame.font.Font:
    """按字号取字体。优先使用微软雅黑（系统自带），找不到时退回默认字体。"""
    size = int(size)
    path = _find_font(_BOLD_CANDIDATES if bold else _REG_CANDIDATES)
    if path is not None:
        f = pygame.font.Font(str(path), size)
        if bold and path.name not in _BOLD_FILES:
            f.set_bold(True)
        return f
    f = pygame.font.SysFont("microsoftyahei,simhei,notosanscjk,arial", size)
    f.set_bold(bool(bold))
    return f


def text_size(text: str, size: int, bold: bool = False) -> tuple[int, int]:
    return font(size, bold).size(text)


def fit_size(text: str, max_width: int, start: int, bold: bool = False, minimum: int = 14) -> int:
    """从 start 向下寻找能放进 max_width 的最大字号。"""
    size = start
    while size > minimum and font(size, bold).size(text)[0] > max_width:
        size -= 1
    return size


def draw_text(
    surface: pygame.Surface,
    text: str,
    pos: tuple[int, int] | tuple[float, float],
    size: int,
    color: tuple[int, int, int],
    bold: bool = False,
    anchor: str = "topleft",
    shadow: tuple[int, int, int] | None = None,
) -> pygame.Rect:
    img = font(size, bold).render(text, True, color)
    rect = img.get_rect(**{anchor: (int(pos[0]), int(pos[1]))})
    if shadow is not None:
        sh = font(size, bold).render(text, True, shadow)
        surface.blit(sh, (rect.x + 2, rect.y + 3))
    surface.blit(img, rect)
    return rect


def wrap_lines(text: str, size: int, max_width: int, bold: bool = False) -> list[str]:
    """按像素宽度换行；数字、算式等连续 token 尽量不被拆开。"""
    f = font(size, bold)
    lines: list[str] = []
    for para in str(text).split("\n"):
        if not para:
            lines.append("")
            continue
        line = ""
        for tok in _TOKEN_RE.findall(para):
            if f.size(line + tok)[0] <= max_width:
                line += tok
                continue
            if line:
                lines.append(line.rstrip())
                line = ""
            if f.size(tok)[0] <= max_width:
                line = tok
            else:
                # 超长连续 token：逐字符拆开
                for ch in tok:
                    if line and f.size(line + ch)[0] > max_width:
                        lines.append(line)
                        line = ""
                    line += ch
        if line:
            lines.append(line.rstrip())
    # 行首禁则：句号、逗号、问号等标点不要落在新行开头，允许它“悬挂”在上一行行尾
    no_line_start = "，。、；：！？）》」』”’…％%,.;:!?)"
    for i in range(1, len(lines)):
        while lines[i] and lines[i][0] in no_line_start and lines[i - 1]:
            lines[i - 1] += lines[i][0]
            lines[i] = lines[i][1:]
    return lines


def draw_wrapped(
    surface: pygame.Surface,
    text: str,
    x: int,
    y: int,
    max_width: int,
    size: int,
    color: tuple[int, int, int],
    bold: bool = False,
    line_h: int | None = None,
    max_lines: int | None = None,
    align: str = "left",
    ellipsis: str = "…",
) -> int:
    """绘制自动换行文本，返回最后一行的底部 y 坐标。"""
    lines = wrap_lines(text, size, max_width, bold)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and font(size, bold).size(last + ellipsis)[0] > max_width:
            last = last[:-1]
        lines[-1] = last + ellipsis
    lh = line_h if line_h is not None else int(font(size, bold).get_height() * 1.32)
    cur_y = y
    for line in lines:
        if not line:
            cur_y += int(lh * 0.6)
            continue
        if align == "center":
            draw_text(surface, line, (x + max_width // 2, cur_y), size, color, bold, anchor="midtop")
        elif align == "right":
            draw_text(surface, line, (x + max_width, cur_y), size, color, bold, anchor="topright")
        else:
            draw_text(surface, line, (x, cur_y), size, color, bold)
        cur_y += lh
    return cur_y


def is_fraction_token(s: str) -> bool:
    return bool(FRACTION_RE.match(s.strip()))


def draw_fraction(
    surface: pygame.Surface,
    token: str,
    center: tuple[int, int],
    color: tuple[int, int, int],
    num_size: int = 26,
    den_size: int = 26,
) -> pygame.Rect:
    """把 '3/4' 画成上下结构的分数。"""
    m = FRACTION_RE.match(token.strip())
    if not m:
        return draw_text(surface, token, center, max(num_size, den_size), color, True, anchor="center")
    num, den = m.group(1), m.group(2)
    fn, fd = font(num_size, True), font(den_size, True)
    ni, di = fn.render(num, True, color), fd.render(den, True, color)
    w = max(ni.get_width(), di.get_width(), 26) + 10
    gap = 4
    h = ni.get_height() + di.get_height() + gap * 2 + 3
    cx, cy = center
    line_y = cy - 2
    ni_rect = ni.get_rect(midbottom=(cx, line_y - 2))
    di_rect = di.get_rect(midtop=(cx, line_y + 3))
    surface.blit(ni, ni_rect)
    surface.blit(di, di_rect)
    pygame.draw.line(surface, color, (cx - w // 2, line_y), (cx + w // 2, line_y), 3)
    return pygame.Rect(cx - w // 2, cy - h // 2, w, h)


def draw_option_label(
    surface: pygame.Surface,
    text: str,
    center: tuple[int, int],
    color: tuple[int, int, int],
    max_width: int,
    max_height: int = 70,
    bold: bool = True,
) -> None:
    """选项文本：分数画成上下结构，其余自动缩放字号并居中。"""
    text = str(text)
    if is_fraction_token(text):
        scale = min(1.0, max_height / 72, max_width / 70)
        num = max(16, int(28 * max(0.7, scale)))
        draw_fraction(surface, text, center, color, num, num)
        return
    size = fit_size(text, max_width - 16, 28 if bold else 24, bold, minimum=15)
    draw_text(surface, text, center, size, color, bold, anchor="center")
