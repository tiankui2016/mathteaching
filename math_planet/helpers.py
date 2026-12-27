"""出题辅助函数：选项去重、数字/时间格式化、角度选择等。"""
from __future__ import annotations

import random
from fractions import Fraction as Frac
from typing import Iterable, Sequence


def pick(rng: random.Random, seq: Sequence):
    return seq[rng.randrange(len(seq))]


def shuffled_options(correct: str, wrongs: Iterable[str], rng: random.Random, total: int = 4) -> list[str]:
    """生成包含正确答案、且文本互不相同的选项列表（已打乱）。"""
    opts: list[str] = [str(correct)]
    seen = {opts[0]}
    for w in wrongs:
        ws = str(w)
        if ws not in seen and len(opts) < total:
            opts.append(ws)
            seen.add(ws)
    # 如果候选干扰项不够，用后缀补齐（极少数边界情况）
    n = 1
    while len(opts) < total:
        cand = f"{correct} " + "·" * n
        if cand not in seen:
            opts.append(cand)
            seen.add(cand)
        n += 1
    rng.shuffle(opts)
    return opts


def numeric_options(
    answer: int | float,
    rng: random.Random,
    extras: Iterable[int | float] = (),
    total: int = 4,
    fmt=lambda x: str(x),
    lo: int = 0,
) -> list[str]:
    """围绕数值答案生成干扰项。"""
    correct = fmt(answer)
    wrongs: list[str] = []
    for e in extras:
        wrongs.append(fmt(e))
    # 常见干扰：±1、±2、加减 10、数字重排
    offsets = [1, -1, 2, -2, 10, -10, 9, 11, -9, -11, 20, -20, 100, -100]
    rng.shuffle(offsets)
    for d in offsets:
        v = answer + d
        if isinstance(answer, int) and isinstance(d, int):
            if v >= lo:
                wrongs.append(fmt(v))
    # 数字字符重排（如 144 -> 414）
    s = correct
    if s.isdigit() and len(s) >= 2:
        for _ in range(4):
            chars = list(s)
            rng.shuffle(chars)
            cand = "".join(chars)
            if cand != s and not cand.startswith("0"):
                wrongs.append(cand)
    return shuffled_options(correct, wrongs, rng, total)


def fraction_options(k: int, n: int, rng: random.Random, total: int = 4) -> list[str]:
    """同分母分数题的选项：正确值为 k/n，干扰项均不等于它。"""
    correct = Frac(k, n)
    candidates: list[tuple[int, int]] = []
    for dk in (-2, -1, 1, 2, 3):
        nk = k + dk
        if 1 <= nk <= n - 1:
            candidates.append((nk, n))
    if n - k != k:
        candidates.append((n - k, n))
    for dn in (1, -1):
        nn = n + dn
        if nn >= 2:
            for nk in (k, max(1, k - 1), min(nn - 1, k + 1)):
                candidates.append((nk, nn))
    rng.shuffle(candidates)
    wrongs: list[str] = []
    seen_vals = {correct}
    for a, b in candidates:
        if a <= 0 or b <= 0 or a >= b:
            continue
        val = Frac(a, b)
        text = f"{a}/{b}"
        if val == correct or val in seen_vals or text == f"{k}/{n}":
            continue
        if text in wrongs:
            continue
        seen_vals.add(val)
        wrongs.append(text)
        if len(wrongs) >= total - 1:
            break
    return shuffled_options(f"{k}/{n}", wrongs, rng, total)


def fmt_span(minutes: int) -> str:
    """把分钟数格式化为“X小时Y分”。"""
    minutes = int(minutes)
    h, m = divmod(minutes, 60)
    if h and m:
        return f"{h}小时{m}分"
    if h:
        return f"{h}小时"
    return f"{m}分钟"


def time_str(h: int, m: int) -> str:
    return f"{h}:{m:02d}"


def pick_angle(rng: random.Random, kind: str) -> int:
    """按“锐角/直角/钝角”挑选一个角度（仅用于画图）。"""
    if kind == "锐角":
        return rng.choice([25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80])
    if kind == "直角":
        return 90
    return rng.choice([100, 105, 110, 115, 120, 125, 130, 135, 140, 145, 150, 155])


def make_question(level_id: str, kind: str, prompt: str, answer, template: str = "", **kwargs):
    """延迟导入 Question，避免循环依赖。"""
    from .models import Question

    return Question(
        level_id=level_id,
        kind=kind,
        prompt=prompt,
        answer=str(answer),
        template=template,
        **kwargs,
    )


def is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
