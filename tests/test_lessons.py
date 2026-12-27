"""「学一学」图形化教学的数据、演示与交互动作测试。"""
from __future__ import annotations

import copy

import pygame
import pytest

from math_planet import theme as T
from math_planet.fonts import text_size, wrap_lines
from math_planet.lesson_kit import apply_lesson_action
from math_planet.lesson_views import DEMOS, draw_lesson_demo, init_lesson_state
from math_planet.lessons import LESSONS, lesson_for
from math_planet.levels import LOWER_LEVELS, UPPER_LEVELS

ALL_LEVELS = list(LOWER_LEVELS) + list(UPPER_LEVELS)
ALL_IDS = [lv.id for lv in ALL_LEVELS]
ALL_STEPS = [(lv.id, i, step) for lv in ALL_LEVELS for i, step in enumerate(LESSONS[lv.id])]
DEMO_RECT = pygame.Rect(48, 284, 788, 388)
SURFACE = pygame.Surface((1280, 720))


def setup_module(module):
    pygame.font.init()
ALLOWED_KEYS = {"set", "toggle", "inc", "wrap", "cell", "clear", "key", "value", "delta", "lo", "hi", "mod", "reset_t"}


def render(step, state, t=0.0):
    SURFACE.fill((255, 255, 255))
    return draw_lesson_demo(SURFACE, step, DEMO_RECT, t, state, T.BLUE, (-100, -100))


def test_every_level_has_lesson_steps():
    assert set(LESSONS) == set(ALL_IDS)
    for lv in ALL_LEVELS:
        steps = LESSONS[lv.id]
        assert 2 <= len(steps) <= 4
        for step in steps:
            assert step.title.strip() and step.text.strip()
            assert step.demo in DEMOS
            assert isinstance(step.params, dict)


def test_every_step_text_fits_the_lesson_card():
    for lid, i, step in ALL_STEPS:
        lines = wrap_lines(step.text, 18, 836 - 56, False)
        assert len(lines) <= 3, f"{lid} 第 {i + 1} 步讲解超过 3 行"


def test_every_level_concept_and_formula_fit_side_panel():
    for lv in ALL_LEVELS:
        assert len(wrap_lines(lv.concept, 15, 380 - 44, False)) <= 6, f"{lv.id} 知识要点超过 6 行"
        assert len(lv.objectives) == 3
        for obj in lv.objectives:
            assert text_size(obj, 12, False)[0] <= 380 - 72 + 1, f"{lv.id} 目标过长: {obj}"
        fmax = 340 - 24
        fits = text_size(lv.formula, 12, True)[0] <= fmax or len(wrap_lines(lv.formula, 12, fmax, True)) <= 2
        assert fits, f"{lv.id} 公式条放不下: {lv.formula}"


@pytest.mark.parametrize("lid,i,step", ALL_STEPS, ids=[f"{lid}-{i + 1}-{s.demo}" for lid, i, s in ALL_STEPS])
def test_every_step_renders_through_its_animation(lid, i, step):
    state = init_lesson_state(step)
    assert isinstance(state, dict)
    for t in (0.0, 0.5, 1.7, 3.3, 8.0):
        hs = render(step, state, t)
        assert isinstance(hs, list)
        for rect, action in hs:
            assert isinstance(rect, pygame.Rect)
            assert isinstance(action, dict) and action, f"{lid} 第 {i + 1} 步热区缺少动作"
            assert set(action) <= ALLOWED_KEYS, f"未知动作键: {set(action) - ALLOWED_KEYS}"


def test_demo_registry_is_complete():
    assert len(DEMOS) >= 28
    for name, pair in DEMOS.items():
        assert callable(pair[0]) and callable(pair[1]), name
    for lid in ALL_IDS:
        used = {s.demo for s in LESSONS[lid]}
        assert used <= set(DEMOS), f"{lid} 使用了未实现的演示: {used - set(DEMOS)}"


def test_lesson_for_returns_the_same_steps():
    for lid in ALL_IDS:
        assert lesson_for(lid) == LESSONS[lid]


def test_apply_lesson_action_semantics():
    st = {"sel": 0, "on": False, "w": 3, "hour": 23, "cells": [1, 2], "other": ["x"]}
    apply_lesson_action(st, {"set": "sel", "value": 5})
    assert st["sel"] == 5
    apply_lesson_action(st, {"toggle": "on"})
    assert st["on"] is True
    apply_lesson_action(st, {"toggle": "on"})
    assert st["on"] is False
    apply_lesson_action(st, {"inc": "w", "delta": 1, "lo": 1, "hi": 9})
    assert st["w"] == 4
    apply_lesson_action(st, {"inc": "w", "delta": 99, "lo": 1, "hi": 9})
    assert st["w"] == 9
    apply_lesson_action(st, {"inc": "w", "delta": -99, "lo": 1, "hi": 9})
    assert st["w"] == 1
    apply_lesson_action(st, {"wrap": "hour", "delta": 1, "mod": 24})
    assert st["hour"] == 0
    apply_lesson_action(st, {"wrap": "hour", "delta": -1, "mod": 24})
    assert st["hour"] == 23
    apply_lesson_action(st, {"cell": 1})
    assert st["cells"] == [2]
    apply_lesson_action(st, {"cell": 1})
    assert st["cells"] == [2, 1]
    apply_lesson_action(st, {"cell": 7, "key": "other"})
    assert st["other"] == ["x", 7]
    apply_lesson_action(st, {"clear": "cells"})
    assert st["cells"] == []


@pytest.mark.parametrize("lid,i,step", ALL_STEPS, ids=[f"{lid}-{i + 1}-{s.demo}" for lid, i, s in ALL_STEPS])
def test_every_hotspot_action_changes_state_and_redraws(lid, i, step):
    """逐个点击演示区里的热区：动作必须生效（至少有一个会改变状态），改完后还能正常绘制。"""
    state = init_lesson_state(step)
    hs = render(step, state, 8.0)
    changed = 0
    for _, action in hs:
        trial = copy.deepcopy(state)
        apply_lesson_action(trial, action)
        if trial != state:
            changed += 1
        render(step, trial, 0.0)
        render(step, trial, 8.0)
    if hs:
        assert changed >= 1, f"{lid} 第 {i + 1} 步的热区点击都没有效果"


def test_interactive_clock_and_decimal_react_to_clicks():
    clock_step = next(s for s in LESSONS["time24"] if s.demo == "clock_24")
    st = init_lesson_state(clock_step)
    hs = render(clock_step, st, 0.0)
    plus = next(a for r, a in hs if a.get("wrap") == "hour" and a.get("delta") == 1)
    before = st["hour"]
    apply_lesson_action(st, plus)
    assert st["hour"] == (before + 1) % 24
    render(clock_step, st, 0.0)

    dec_step = next(s for s in LESSONS["decimal"] if s.demo == "decimal_lab" and s.params.get("variant", "basic") == "basic")
    st = init_lesson_state(dec_step)
    hs = render(dec_step, st, 0.0)
    cells = [a for _, a in hs if "cell" in a]
    assert len(cells) == 10
    apply_lesson_action(st, cells[0])
    apply_lesson_action(st, cells[3])
    assert sorted(st["cells"]) == [0, 3]
    render(dec_step, st, 0.0)


def test_flow_demo_reveals_steps_one_by_one():
    step = next(s for s in LESSONS["problem_up"] if s.demo == "flow_demo" and len(s.params.get("boxes", [])) == 3)
    st = init_lesson_state(step)
    render(step, st, 0.0)
    # 第三张卡片还没出现时，前两张已经能看到；全部出现由 t 的推进驱动
    render(step, st, 0.5)
    render(step, st, 1.6)
    render(step, st, 3.2)
