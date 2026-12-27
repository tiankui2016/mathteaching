"""纯数据模型：关卡、题目与答题结果。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Level:
    """一个知识星球（关卡）。"""

    id: str
    order: int
    volume: str  # "上" 或 "下"
    unit: str
    title: str
    tagline: str
    concept: str
    formula: str
    icon: str
    color: tuple[int, int, int]
    textbook: str
    objectives: tuple[str, ...]
    intro_tip: str


@dataclass
class Question:
    """一道可交互的题目。

    kind:
      - choice   : 选择题（options 为选项文本，可包含 "3/4" 这样的分数）
      - input    : 数字输入题（由屏幕数字键盘输入）
      - compare  : 比较大小，固定选项 > < =
      - shade    : 点击小格涂色，answer 为需要涂色的份数
      - compass  : 点击方向罗盘，answer 为方向名称
    """

    level_id: str
    kind: str
    prompt: str
    answer: str
    options: list[str] = field(default_factory=list)
    hint: str = ""
    explanation: str = ""
    visual: dict[str, Any] = field(default_factory=dict)
    unit: str = ""
    allow_decimal: bool = False
    template: str = ""

    def display_answer(self) -> str:
        if self.kind == "shade":
            parts = self.visual.get("parts", self.answer)
            return f"{self.answer}/{parts}"
        if self.unit and self.kind == "input":
            return f"{self.answer} {self.unit}"
        return self.answer
