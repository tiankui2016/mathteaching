"""答题判定、关卡会话与进度存档（纯逻辑，便于单元测试）。"""
from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .levels import LEVEL_BY_ID, LEVELS
from .models import Question
from .theme import QUESTION_COUNT

_NUM_RE = re.compile(r"^-?\d+(\.\d*)?$")


# ---------------------------------------------------------------------------
# 判定
# ---------------------------------------------------------------------------
def normalize_response(value: object) -> str:
    """清理输入：去掉空格与全角空格，统一全角符号。"""
    s = "" if value is None else str(value)
    s = s.replace(" ", "").replace("\u3000", "").replace("\t", "")
    s = s.replace("。", ".").replace("．", ".")
    s = s.replace("＞", ">").replace("＜", "<").replace("＝", "=")
    s = s.replace("−", "-").replace("—", "-")
    return s


def is_correct(question: Question, response: object) -> bool:
    """判断作答是否正确，兼容 12 与 12.0 这类数值等价写法。"""
    got = normalize_response(response)
    expected = normalize_response(question.answer)
    if not got:
        return False
    if question.kind in ("choice", "compare", "compass"):
        return got == expected
    if question.kind == "shade":
        # response 是涂色份数（字符串整数）
        return got == expected
    if question.kind == "input":
        if not _NUM_RE.match(got) or not _NUM_RE.match(expected):
            return False
        try:
            return Decimal(got) == Decimal(expected)
        except InvalidOperation:
            return False
    return False


# ---------------------------------------------------------------------------
# 会话
# ---------------------------------------------------------------------------
@dataclass
class AttemptRecord:
    question: Question
    attempts: int = 0
    status: str = "answering"  # answering | correct | revealed
    points: int = 0
    first_try_correct: bool = False
    answers: list[str] = field(default_factory=list)

    @property
    def done(self) -> bool:
        return self.status != "answering"


@dataclass
class Outcome:
    correct: bool
    finished: bool          # 本题是否结束（答对，或两次机会用完揭示答案）
    revealed: bool          # 是否因两次答错而直接揭示答案
    points: int
    record: AttemptRecord
    attempt: int


@dataclass
class LevelSummary:
    level_id: str
    score: int
    max_score: int
    first_try_count: int
    total: int
    stars: int
    max_streak: int
    records: list[AttemptRecord]

    @property
    def first_try_rate(self) -> float:
        return self.first_try_count / self.total if self.total else 0.0


def stars_for(first_try_count: int, total: int) -> int:
    if total <= 0:
        return 0
    if first_try_count >= total:
        return 3
    if first_try_count >= total - 1:
        return 2
    return 1


class LevelSession:
    """一局 5 题的答题状态机。

    规则：
      - 第 1 次答对：+100 分，计为“一次答对”；
      - 第 1 次答错：+0 分，显示提示，可再答一次；
      - 第 2 次答对：+60 分；
      - 第 2 次仍答错：揭示答案与讲解，+10 分（完成但不计一次答对）。
    """

    def __init__(self, level_id: str, questions: list[Question]):
        if level_id not in LEVEL_BY_ID:
            raise KeyError(f"未知关卡: {level_id}")
        if not questions:
            raise ValueError("questions 不能为空")
        self.level_id = level_id
        self.questions = questions
        self.records = [AttemptRecord(q) for q in questions]
        self.index = 0
        self.score = 0
        self.streak = 0
        self.max_streak = 0

    @property
    def current(self) -> Question:
        return self.questions[self.index]

    @property
    def current_record(self) -> AttemptRecord:
        return self.records[self.index]

    @property
    def total(self) -> int:
        return len(self.questions)

    @property
    def max_score(self) -> int:
        return self.total * 100

    @property
    def first_try_count(self) -> int:
        return sum(1 for r in self.records if r.first_try_correct)

    @property
    def is_last(self) -> bool:
        return self.index == self.total - 1

    def submit(self, response: object) -> Outcome:
        rec = self.current_record
        q = rec.question
        if rec.done:
            return Outcome(rec.status == "correct", True, rec.status == "revealed", 0, rec, rec.attempts)
        got = normalize_response(response)
        rec.attempts += 1
        rec.answers.append(got)
        if is_correct(q, response):
            if rec.attempts == 1:
                pts = 100
                rec.first_try_correct = True
                self.streak += 1
                self.max_streak = max(self.max_streak, self.streak)
                rec.status = "correct"
            elif rec.attempts == 2:
                pts = 60
                self.streak = 0
                rec.status = "correct"
            else:
                pts = 20
                self.streak = 0
                rec.status = "correct"
            rec.points = pts
            self.score += pts
            return Outcome(True, True, False, pts, rec, rec.attempts)
        self.streak = 0
        if rec.attempts >= 2:
            pts = 10
            rec.points = pts
            rec.status = "revealed"
            self.score += pts
            return Outcome(False, True, True, pts, rec, rec.attempts)
        return Outcome(False, False, False, 0, rec, rec.attempts)

    def advance(self) -> bool:
        """进入下一题；已是最后一题则返回 False。"""
        if self.index + 1 >= self.total:
            return False
        self.index += 1
        return True

    def summary(self) -> LevelSummary:
        total = self.total
        ft = self.first_try_count
        return LevelSummary(
            level_id=self.level_id,
            score=self.score,
            max_score=self.max_score,
            first_try_count=ft,
            total=total,
            stars=stars_for(ft, total),
            max_streak=self.max_streak,
            records=list(self.records),
        )


# ---------------------------------------------------------------------------
# 进度存档
# ---------------------------------------------------------------------------
def default_save_path() -> Path:
    env = os.environ.get("MATH_PLANET_SAVE")
    if env:
        return Path(env)
    from .platform_compat import IS_ANDROID, app_storage_dir

    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
    elif IS_ANDROID:
        base = app_storage_dir()
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "save" / "progress.json"


class ProgressStore:
    """星星与最佳成绩的本地存档。文件损坏时自动回退到空进度。"""

    def __init__(self, path: str | os.PathLike | None = None):
        self.path = Path(path) if path is not None else default_save_path()
        self.last_error: str | None = None
        self.data = self._default()
        self.load()

    @staticmethod
    def _default() -> dict:
        return {"version": 1, "levels": {}, "sound": True}

    def _normalize(self, raw: object) -> dict:
        data = self._default()
        if not isinstance(raw, dict):
            return data
        if isinstance(raw.get("sound"), bool):
            data["sound"] = raw["sound"]
        levels = raw.get("levels")
        if isinstance(levels, dict):
            for lv in LEVELS:
                entry = levels.get(lv.id)
                if isinstance(entry, dict):
                    stars = entry.get("stars", 0)
                    best = entry.get("best_score", 0)
                    plays = entry.get("plays", 0)
                    data["levels"][lv.id] = {
                        "stars": int(stars) if isinstance(stars, (int, float)) else 0,
                        "best_score": int(best) if isinstance(best, (int, float)) else 0,
                        "plays": int(plays) if isinstance(plays, (int, float)) else 0,
                    }
        return data

    def load(self) -> None:
        try:
            if self.path.exists():
                with self.path.open("r", encoding="utf-8") as f:
                    self.data = self._normalize(json.load(f))
            else:
                self.data = self._default()
        except (OSError, ValueError, TypeError):
            self.data = self._default()

    def save(self) -> bool:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(self.path.suffix + ".tmp")
            with tmp.open("w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
            self.last_error = None
            return True
        except OSError as exc:
            self.last_error = str(exc)
            return False

    # ---- 查询 ----
    def stars(self, level_id: str) -> int:
        return int(self.data["levels"].get(level_id, {}).get("stars", 0))

    def best_score(self, level_id: str) -> int:
        return int(self.data["levels"].get(level_id, {}).get("best_score", 0))

    def plays(self, level_id: str) -> int:
        return int(self.data["levels"].get(level_id, {}).get("plays", 0))

    def total_stars(self) -> int:
        return sum(self.stars(lv.id) for lv in LEVELS)

    def completed_count(self) -> int:
        return sum(1 for lv in LEVELS if self.stars(lv.id) > 0)

    def recommended_level_id(self) -> str | None:
        for lv in LEVELS:
            if self.stars(lv.id) == 0:
                return lv.id
        return None

    @property
    def sound(self) -> bool:
        return bool(self.data.get("sound", True))

    # ---- 修改 ----
    def record_level(self, summary: LevelSummary) -> None:
        entry = self.data["levels"].setdefault(summary.level_id, {"stars": 0, "best_score": 0, "plays": 0})
        entry["stars"] = max(int(entry.get("stars", 0)), int(summary.stars))
        entry["best_score"] = max(int(entry.get("best_score", 0)), int(summary.score))
        entry["plays"] = int(entry.get("plays", 0)) + 1
        self.save()

    def reset(self) -> None:
        sound = self.sound
        self.data = self._default()
        self.data["sound"] = sound
        self.save()

    def toggle_sound(self) -> bool:
        self.data["sound"] = not self.sound
        self.save()
        return self.sound
