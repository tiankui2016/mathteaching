"""题库自检：每关每道题都必须自洽、可答、选项不重复。"""
import re

import pytest

from math_planet.engine import is_correct
from math_planet.levels import LEVELS
from math_planet.question_bank import ALL_TEMPLATES, generate_session, template_coverage
from math_planet.questions_down import DIRS

_NUM = re.compile(r"^\d+(\.\d+)?$")
SEEDS = list(range(1, 61))


def all_questions():
    for lv in LEVELS:
        for seed in SEEDS:
            for q in generate_session(lv.id, 5, seed=seed):
                yield lv, seed, q


ALL = list(all_questions())


def test_all_levels_and_templates():
    assert len(LEVELS) == 16
    assert {lv.volume for lv in LEVELS} == {"上", "下"}
    counts = template_coverage()
    assert set(counts) == {lv.id for lv in LEVELS}
    assert all(n >= 6 for n in counts.values()), counts
    assert sum(counts.values()) >= 100
    assert set(ALL_TEMPLATES) == {lv.id for lv in LEVELS}


def test_session_basics():
    for lv in LEVELS:
        qs = generate_session(lv.id, 5, seed=7)
        assert len(qs) == 5
        assert all(q.level_id == lv.id for q in qs)
        assert len({q.prompt for q in qs}) == 5, f"{lv.id} 同一局出现重复题目"
        assert len({q.template for q in qs}) == 5, f"{lv.id} 同一局出现重复模板"


def test_every_question_is_well_formed():
    problems = []
    for lv, seed, q in ALL:
        tag = f"{lv.id}/{q.template}/seed{seed}"
        if not q.prompt.strip():
            problems.append(f"{tag}: 题干为空")
        if not q.hint.strip():
            problems.append(f"{tag}: 缺少提示")
        if not q.explanation.strip():
            problems.append(f"{tag}: 缺少讲解")
        if q.kind == "choice":
            if not q.options:
                problems.append(f"{tag}: 没有选项")
            if len(set(q.options)) != len(q.options):
                problems.append(f"{tag}: 选项重复 {q.options}")
            if q.answer not in q.options:
                problems.append(f"{tag}: 答案 {q.answer} 不在选项 {q.options}")
            if len(q.options) < 2:
                problems.append(f"{tag}: 选项少于 2 个")
            if not any(o != q.answer for o in q.options):
                problems.append(f"{tag}: 没有干扰项")
        elif q.kind == "input":
            if not _NUM.match(q.answer):
                problems.append(f"{tag}: 填空答案不是数字 {q.answer!r}")
        elif q.kind == "compare":
            if q.answer not in (">", "<", "="):
                problems.append(f"{tag}: 比大小答案非法 {q.answer!r}")
        elif q.kind == "compass":
            if q.answer not in DIRS:
                problems.append(f"{tag}: 方向答案非法 {q.answer!r}")
        elif q.kind == "shade":
            parts = int(q.visual.get("parts", 0))
            target = int(q.visual.get("target", 0))
            if not (2 <= parts <= 12):
                problems.append(f"{tag}: 涂色份数异常 parts={parts}")
            if not (1 <= target < parts):
                problems.append(f"{tag}: 涂色目标异常 target={target}")
            if str(target) != q.answer:
                problems.append(f"{tag}: 涂色答案与 visual 不一致 {q.answer}/{target}")
        else:
            problems.append(f"{tag}: 未知题型 {q.kind}")
        if q.visual is None:
            problems.append(f"{tag}: 缺少图形/情境")
        elif isinstance(q.visual, dict) and q.visual.get("type") == "equation" and not q.visual.get("text"):
            problems.append(f"{tag}: 算式图为空")
    assert not problems, "\n".join(problems[:40])


def test_answers_are_accepted_by_judge():
    problems = []
    for lv, seed, q in ALL[:800]:
        if not is_correct(q, q.answer):
            problems.append(f"{lv.id}/{q.template}: 标准答案 {q.answer!r} 未被判定为正确")
    assert not problems, "\n".join(problems[:20])


def test_numeric_options_are_distinct():
    """纯数字选项不能数值等价重复（如 12 与 12.0），否则会出现两个正确答案。"""
    from decimal import Decimal
    problems = []
    for lv, seed, q in ALL:
        if q.kind != "choice" or not all(_NUM.match(o) for o in q.options):
            continue
        vals = [Decimal(o) for o in q.options]
        if len(set(vals)) != len(vals):
            problems.append(f"{lv.id}/{q.template}: 数值等价的选项 {q.options}")
    assert not problems, "\n".join(problems[:20])


def test_compare_questions_have_visual():
    for lv, seed, q in ALL:
        if q.kind == "compare":
            assert q.visual and q.visual.get("type") in ("equation", "angle", "fraction_bars", "decimal_bar")
