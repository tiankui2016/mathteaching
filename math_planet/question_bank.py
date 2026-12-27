"""题库装配：把 16 个关卡的题目生成器组织成一次 5 题的探险。"""
from __future__ import annotations

import random

from .levels import LEVEL_BY_ID, LEVELS
from .models import Question
from .questions_down import TEMPLATES_DOWN
from .questions_up import TEMPLATES_UP
from .theme import QUESTION_COUNT

ALL_TEMPLATES: dict[str, list] = {**TEMPLATES_UP, **TEMPLATES_DOWN}


def generate_session(level_id: str, count: int = QUESTION_COUNT, seed: int | None = None) -> list[Question]:
    """为指定关卡生成一局题目。

    - 同一局里优先覆盖不同的题型模板，保证练习的广度；
    - 传 seed 可复现（测试、演示截图使用）。
    """
    if level_id not in LEVEL_BY_ID:
        raise KeyError(f"未知关卡: {level_id}")
    templates = list(ALL_TEMPLATES[level_id])
    rng = random.Random(seed)
    rng.shuffle(templates)
    chosen: list = list(templates[:count])
    while len(chosen) < count:
        chosen.append(rng.choice(templates))

    questions: list[Question] = []
    seen: set[tuple[str, tuple[str, ...]]] = set()
    for fn in chosen:
        q = fn(rng, level_id)
        tries = 0
        while (q.prompt, tuple(q.options)) in seen and tries < 8:
            q = fn(rng, level_id)
            tries += 1
        seen.add((q.prompt, tuple(q.options)))
        questions.append(q)
    return questions


def template_coverage() -> dict[str, int]:
    """返回每个关卡可用的题型模板数量，用于自检与文档。"""
    return {lv.id: len(ALL_TEMPLATES.get(lv.id, [])) for lv in LEVELS}
