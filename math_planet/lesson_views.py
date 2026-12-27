"""「学一学」演示区的统一入口：按演示名称分发到对应的绘制函数。"""
from __future__ import annotations

import pygame

from .lesson_kit import apply_lesson_action
from .lesson_views_a import RENDERERS as _A
from .lesson_views_b import RENDERERS as _B
from .lessons import LessonStep

DEMOS = {**_A, **_B}


def demo_names() -> list[str]:
    return sorted(DEMOS)


def init_lesson_state(step: LessonStep) -> dict:
    init_fn, _ = DEMOS[step.demo]
    return init_fn(step.params)


def draw_lesson_demo(
    surface: pygame.Surface,
    step: LessonStep,
    rect: pygame.Rect,
    t: float,
    state: dict,
    accent: tuple[int, int, int],
    mouse: tuple[int, int],
) -> list[tuple[pygame.Rect, dict]]:
    """画当前步骤的演示区，返回可点击热区 [(rect, action)]。"""
    _, draw_fn = DEMOS[step.demo]
    return draw_fn(surface, step.params, rect, t, state, accent, mouse)


__all__ = ["DEMOS", "apply_lesson_action", "demo_names", "draw_lesson_demo", "init_lesson_state"]
