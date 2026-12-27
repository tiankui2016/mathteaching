"""数学星球探险记 —— pygame 图形界面主程序（全部操作可用鼠标完成）。"""
from __future__ import annotations

import math
import os
import random
import time
from typing import Callable

import pygame

from . import theme as T
from .audio import SoundBank
from .engine import LevelSession, LevelSummary, ProgressStore, is_correct, normalize_response
from .fonts import (
    draw_fraction,
    draw_option_label,
    draw_text,
    fit_size,
    font,
    is_fraction_token,
    text_size,
    wrap_lines,
    draw_wrapped,
)
from .levels import LOWER_LEVELS, UPPER_LEVELS, Level, next_level
from .lesson_kit import apply_lesson_action
from .lesson_views import draw_lesson_demo, init_lesson_state
from .lessons import LESSONS
from .platform_compat import DisplayAdapter, IS_ANDROID, is_back_key
from .question_bank import generate_session
from .visuals import (
    darken,
    draw_default_stage,
    draw_icon,
    draw_mascot,
    draw_shade_visual,
    draw_star,
    draw_visual,
    icon_fg,
    lighten,
    make_background,
    mix,
    rrect,
)

W, H = T.SCREEN_W, T.SCREEN_H
MAP_TOP = pygame.Rect(24, 14, 1232, 58)
MAIN_RECT = pygame.Rect(24, 80, 872, 616)
STAGE_RECT = pygame.Rect(52, 250, 816, 174)
ANSWER_RECT = pygame.Rect(52, 440, 816, 220)
PROGRESS_RECT = pygame.Rect(916, 80, 340, 122)
HINT_RECT = pygame.Rect(916, 212, 340, 318)
PRIMARY_RECT = pygame.Rect(916, 542, 340, 70)
SECONDARY_Y = 624

# 「学一学」页面布局
LESSON_CARD = pygame.Rect(24, 82, 836, 618)
LESSON_DEMO = pygame.Rect(48, 284, 788, 388)
LESSON_INFO = pygame.Rect(876, 82, 380, 322)
LESSON_GOALS = pygame.Rect(876, 418, 380, 128)
LESSON_ACTIONS = pygame.Rect(876, 560, 380, 140)
LESSON_PRIMARY = pygame.Rect(892, 576, 348, 56)
LESSON_PREV = pygame.Rect(892, 642, 168, 40)
LESSON_REPLAY = pygame.Rect(1072, 642, 168, 40)

KIND_TAG = {"choice": "选择题", "input": "填空题", "compare": "比大小", "shade": "涂色题", "compass": "方向题"}
CONFETTI_COLORS = [T.PRIMARY, T.BLUE, T.TEAL, T.YELLOW, T.PURPLE, T.GREEN, T.PINK, T.ORANGE]

COMPASS_ORDER = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
COMPASS_GRID = [
    ["西北", "北", "东北"],
    ["西", None, "东"],
    ["西南", "南", "东南"],
]


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


class App:
    def __init__(self, save_path: str | None = None, seed: int | None = None, headless: bool = False):
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        try:
            pygame.mixer.pre_init(44100, -16, 1, 512)
        except pygame.error:
            pass
        pygame.init()
        pygame.font.init()
        self.display = DisplayAdapter(W, H)
        self.window = self.display.surface
        pygame.display.set_caption("数学星球探险记 · 三年级数学互动游戏")
        try:
            icon = pygame.Surface((48, 48), pygame.SRCALPHA)
            pygame.draw.circle(icon, T.YELLOW, (24, 24), 22)
            draw_star(icon, (24, 24), 15, T.INK)
            pygame.display.set_icon(icon)
        except pygame.error:
            pass

        self.clock = pygame.time.Clock()
        self.headless = headless
        self.bg = make_background()
        self.progress = ProgressStore(save_path)
        self.sound = SoundBank(self.progress.sound)

        self.rng = random.Random(seed)
        self.time_s = 0.0
        self.scene = "map"
        self.volume = "上"
        self.modal: str | None = None

        self.hotspots: list[tuple[pygame.Rect, Callable[[], None]]] = []
        self._pending_click: tuple[int, int] | None = None
        self.mouse_pos: tuple[int, int] = (-1000, -1000)

        self.level: Level | None = None
        self.session: LevelSession | None = None
        # 学一学
        self.lesson_steps: tuple = ()
        self.lesson_index = 0
        self.lesson_t = 0.0
        self.lesson_state: dict = {}

        # 当前题目的界面状态
        self.selected: str | None = None
        self.input_text = ""
        self.selected_cells: set[int] = set()
        self.hint_revealed = False
        self.feedback = "idle"  # idle | hint | correct | revealed
        self.wrong_answer: str | None = None
        self.shade_cells: list[pygame.Rect] = []

        # 结算页
        self.result: LevelSummary | None = None
        self.result_stars = 0
        self.result_time = 0.0
        self.new_best = False
        self._star_sound_count = 0

        self.particles: list[dict] = []
        self._prng = random.Random(12345)
        self._running = True

    # ======================================================================
    # 基础事件循环
    # ======================================================================
    def _register(self, rect: pygame.Rect | tuple, cb: Callable[[], None]) -> None:
        self.hotspots.append((pygame.Rect(rect), cb))

    def _flush_click(self) -> None:
        if self._pending_click is None:
            return
        pos = self._pending_click
        self._pending_click = None
        for rect, cb in reversed(self.hotspots):
            if rect.collidepoint(pos):
                cb()
                break

    def click(self, pos: tuple[int, int]) -> None:
        """模拟一次鼠标点击（自动化测试与截图脚本使用）。"""
        self.mouse_pos = pos
        self._pending_click = pos
        self.draw()
        self._flush_click()

    def _primary_action(self) -> None:
        if self.scene != "play" or self.session is None:
            return
        rec = self.session.current_record
        if rec.status == "answering":
            response = self._build_response()
            if response is not None:
                self._submit(response)
        else:
            self._next_or_finish()

    def _handle_escape(self) -> None:
        if self.modal is not None:
            self.modal = None
        elif self.scene in ("play", "result", "learn"):
            self.go_map()
        elif self.scene == "map":
            self.ask_quit()

    def _handle_key(self, event: pygame.event.Event) -> None:
        key = event.key
        if is_back_key(key):
            # Android 返回键：先关弹窗，再逐级返回
            self._handle_escape()
            return
        if key == pygame.K_ESCAPE:
            self._handle_escape()
            return
        if self.modal is not None:
            if key == pygame.K_RETURN:
                self.modal = None
            return
        if self.scene == "map":
            return
        if self.scene == "learn":
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_RIGHT):
                self._lesson_next()
            elif key == pygame.K_LEFT:
                self._lesson_prev()
            elif key == pygame.K_r:
                self._lesson_replay()
            return
        if self.scene == "result":
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.level is not None and next_level(self.level.id) is not None:
                    self._next_level_action()
                else:
                    self.go_map()
            return
        # 关卡内答题
        if self.session is None:
            return
        rec = self.session.current_record
        q = self.session.current
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._primary_action()
            return
        if rec.status != "answering":
            return
        if q.kind == "input":
            ch = getattr(event, "unicode", "")
            if ch and ch in "0123456789":
                self._input_key(ch)
            elif ch and ch in ".。" and q.allow_decimal:
                self._input_key(".")
            elif key == pygame.K_BACKSPACE:
                self._backspace()
            elif key == pygame.K_DELETE:
                self._clear_input_display()
        elif q.kind == "choice":
            ch = getattr(event, "unicode", "")
            if ch.isdigit():
                idx = int(ch) - 1
                if 0 <= idx < len(q.options):
                    self._choose_option(q.options[idx])
        elif q.kind == "compare":
            ch = getattr(event, "unicode", "")
            if ch in (">", "<", "="):
                self._choose_option(ch)
            elif key == pygame.K_COMMA:
                self._choose_option("<")
            elif key == pygame.K_PERIOD:
                self._choose_option(">")
        elif q.kind == "compass":
            pass

    def run(self, max_frames: int | None = None) -> None:
        frames = 0
        while self._running:
            dt = min(0.05, self.clock.tick(T.FPS) / 1000.0)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._running = False
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_pos = self.display.map_pos(event.pos)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.mouse_pos = self.display.map_pos(event.pos)
                    self._pending_click = self.display.map_pos(event.pos)
                elif event.type == pygame.KEYDOWN:
                    self._handle_key(event)
            self.update(dt)
            self.draw()
            self._flush_click()
            self.display.present()
            frames += 1
            if max_frames is not None and frames >= max_frames:
                break
        pygame.quit()

    # ======================================================================
    # 动画与粒子
    # ======================================================================
    def update(self, dt: float) -> None:
        self.time_s += dt
        if self.scene == "learn":
            self.lesson_t += dt
        # 粒子
        alive: list[dict] = []
        for p in self.particles:
            p["life"] -= dt
            if p["life"] <= 0:
                continue
            p["vy"] += p.get("gravity", 680) * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["rot"] += p.get("vr", 0.0) * dt
            if p["y"] < H + 40 and p["x"] > -40 and p["x"] < W + 40:
                alive.append(p)
        self.particles = alive
        # 结算页星星音效
        if self.scene == "result" and self.result is not None:
            elapsed = self.time_s - self.result_time
            for i in range(self.result_stars):
                if elapsed > 0.28 + 0.25 * i and self._star_sound_count <= i:
                    self.sound.play("star")
                    self._star_sound_count += 1

    def burst_particles(self, x: float, y: float, n: int = 36, spread: float = 1.0) -> None:
        for _ in range(n):
            angle = self._prng.uniform(-math.pi * 0.95, -math.pi * 0.05)
            speed = self._prng.uniform(220, 560) * (0.7 + 0.3 * spread)
            life = self._prng.uniform(0.9, 1.7)
            self.particles.append({
                "x": x + self._prng.uniform(-80, 80) * spread,
                "y": y + self._prng.uniform(-20, 20),
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "gravity": self._prng.uniform(650, 900),
                "life": life,
                "max_life": life,
                "color": self._prng.choice(CONFETTI_COLORS),
                "size": self._prng.randint(6, 12),
                "rot": self._prng.uniform(0, math.tau),
                "vr": self._prng.uniform(-9, 9),
                "shape": self._prng.choice(["rect", "circle"]),
            })

    def rain_particles(self, n: int, y: float = -10) -> None:
        for _ in range(n):
            life = self._prng.uniform(2.4, 4.2)
            self.particles.append({
                "x": self._prng.uniform(40, W - 40),
                "y": y + self._prng.uniform(-60, 10),
                "vx": self._prng.uniform(-40, 40),
                "vy": self._prng.uniform(60, 160),
                "gravity": self._prng.uniform(80, 160),
                "life": life,
                "max_life": life,
                "color": self._prng.choice(CONFETTI_COLORS),
                "size": self._prng.randint(6, 12),
                "rot": self._prng.uniform(0, math.tau),
                "vr": self._prng.uniform(-7, 7),
                "shape": self._prng.choice(["rect", "circle"]),
            })

    def _draw_particles(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            alpha = int(255 * min(1.0, p["life"] / 0.35))
            size = max(3, int(p["size"]))
            tmp = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            col = (*p["color"], alpha)
            if p["shape"] == "circle":
                pygame.draw.circle(tmp, col, (size, size), size - 1)
            else:
                pygame.draw.rect(tmp, col, pygame.Rect(2, 3, size * 2 - 4, size + 3), border_radius=2)
            img = pygame.transform.rotate(tmp, math.degrees(p["rot"]))
            surface.blit(img, img.get_rect(center=(int(p["x"]), int(p["y"]))))

    # ======================================================================
    # 通用按钮
    # ======================================================================
    def _draw_button(
        self,
        rect,
        label: str,
        on_click: Callable[[], None] | None,
        *,
        fill: tuple[int, int, int],
        text_color: tuple[int, int, int] | None = None,
        border: tuple[int, int, int] | None = None,
        enabled: bool = True,
        radius: int = 20,
        font_size: int = 22,
        bold: bool = True,
        shadow: bool = True,
        sound_name: str = "click",
    ) -> None:
        r = pygame.Rect(rect)
        hover = enabled and r.collidepoint(self.mouse_pos)
        base = fill
        if not enabled:
            base = (230, 227, 220)
            text_color = (160, 156, 148)
            border = None
            shadow = False
        elif hover:
            base = lighten(fill, 0.12) if fill != T.CARD else lighten(fill, 0.0)
            if fill == T.CARD:
                base = T.BLUE_SOFT
        if text_color is None:
            text_color = T.INK if base == T.YELLOW else T.INK if fill == T.CARD else T.WHITE
            if fill == T.YELLOW:
                text_color = T.INK
        if shadow and enabled:
            sh_col = darken(base, 0.2) if base != T.CARD else T.LINE
            rrect(self.window, r, base, radius, border=2 if border else 0, border_color=border, shadow=sh_col, shadow_offset=(0, 4))
        else:
            rrect(self.window, r, base, radius, border=2 if border else 0, border_color=border)
        size = fit_size(label, r.w - 18, font_size, bold, 13)
        draw_text(self.window, label, r.center, size, text_color, bold, anchor="center")
        if enabled and on_click is not None:
            def _cb():
                self.sound.play(sound_name)
                on_click()
            self._register(r, _cb)

    # ======================================================================
    # 全局动作
    # ======================================================================
    def toggle_sound(self) -> None:
        state = self.progress.toggle_sound()
        self.sound.set_enabled(state)
        if state:
            self.sound.play("click")

    def ask_reset(self) -> None:
        self.modal = "reset"

    def confirm_reset(self) -> None:
        self.progress.reset()
        self.sound.set_enabled(self.progress.sound)
        self.modal = None
        self.sound.play("click")

    def ask_quit(self) -> None:
        self.modal = "quit"
        self.sound.play("click")

    def confirm_quit(self) -> None:
        self._running = False

    def switch_volume(self, vol: str) -> None:
        self.volume = vol

    # ------------------------------------------------------------------
    # 先学后练：进入「学一学」
    # ------------------------------------------------------------------
    def open_lesson(self, level_id: str) -> None:
        """点击星球卡片：先进入图形化教学，学完再开始练习。"""
        self.level = next(lv for lv in UPPER_LEVELS + LOWER_LEVELS if lv.id == level_id)
        self.volume = self.level.volume
        self.lesson_steps = LESSONS[level_id]
        self.lesson_index = 0
        self.session = None
        self.scene = "learn"
        self.modal = None
        self.result = None
        self.particles = []
        self._enter_lesson_step()

    def _enter_lesson_step(self) -> None:
        step = self.lesson_steps[self.lesson_index]
        self.lesson_t = 0.0
        self.lesson_state = init_lesson_state(step)

    def _lesson_goto(self, index: int) -> None:
        if 0 <= index < len(self.lesson_steps) and index != self.lesson_index:
            self.lesson_index = index
            self._enter_lesson_step()
            self.sound.play("click")

    def _lesson_next(self) -> None:
        if self.level is None or not self.lesson_steps:
            return
        if self.lesson_index >= len(self.lesson_steps) - 1:
            self.start_level(self.level.id)  # 学完了，进入闯关练习
            self.sound.play("click")
            return
        self.lesson_index += 1
        self._enter_lesson_step()
        self.sound.play("click")

    def _lesson_prev(self) -> None:
        if self.lesson_index > 0:
            self.lesson_index -= 1
            self._enter_lesson_step()
            self.sound.play("click")

    def _lesson_replay(self) -> None:
        self.lesson_t = 0.0
        self.sound.play("click")

    def _lesson_action(self, action: dict) -> None:
        apply_lesson_action(self.lesson_state, action)
        if action.get("reset_t"):
            self.lesson_t = 0.0
        self.sound.play("select")

    def skip_lesson(self) -> None:
        """跳过教学，直接开始练习。"""
        if self.level is not None:
            self.sound.play("click")
            self.start_level(self.level.id)

    # ------------------------------------------------------------------
    # 闯关练习
    # ------------------------------------------------------------------
    def start_level(self, level_id: str, seed: int | None = None) -> None:
        """直接进入闯关练习（5 道题）。"""
        self.level = next(lv for lv in UPPER_LEVELS + LOWER_LEVELS if lv.id == level_id)
        self.volume = self.level.volume
        if seed is None:
            seed = self.rng.randrange(1, 2**31 - 1)
        questions = generate_session(level_id, T.QUESTION_COUNT, seed=seed)
        self.session = LevelSession(level_id, questions)
        self.scene = "play"
        self.modal = None
        self.result = None
        self.particles = []
        self._reset_question_state()

    def go_map(self) -> None:
        self.scene = "map"
        self.modal = None
        self.session = None
        self.level = None
        self.lesson_steps = ()
        self.lesson_index = 0
        self.lesson_state = {}
        self.result = None
        self.particles = []
        self.hotspots = []

    def _reset_question_state(self) -> None:
        self.selected = None
        self.input_text = ""
        self.selected_cells = set()
        self.hint_revealed = False
        self.feedback = "idle"
        self.wrong_answer = None
        self.shade_cells = []

    def _choose_option(self, value: str) -> None:
        if self.session is None:
            return
        rec = self.session.current_record
        if rec.status != "answering":
            return
        self.selected = value
        self.wrong_answer = None
        if self.feedback == "hint":
            pass
        self.sound.play("select")

    def _input_key(self, ch: str) -> None:
        if self.session is None:
            return
        rec = self.session.current_record
        if rec.status != "answering":
            return
        if len(self.input_text) >= 8:
            return
        if ch == ".":
            if "." in self.input_text:
                return
            if self.input_text == "":
                self.input_text = "0."
            else:
                self.input_text += "."
        else:
            if self.input_text == "0":
                self.input_text = ch
            elif self.input_text == "0.":
                self.input_text = "0." + ch
            else:
                self.input_text += ch
        self.wrong_answer = None

    def _backspace(self) -> None:
        if self.session is None or self.session.current_record.status != "answering":
            return
        self.input_text = self.input_text[:-1]
        self.wrong_answer = None

    def _clear_input_display(self) -> None:
        if self.session is None or self.session.current_record.status != "answering":
            return
        self.input_text = ""
        self.wrong_answer = None

    def _toggle_cell(self, idx: int) -> None:
        if self.session is None:
            return
        rec = self.session.current_record
        if rec.status != "answering":
            return
        if idx in self.selected_cells:
            self.selected_cells.discard(idx)
        else:
            self.selected_cells.add(idx)
        self.wrong_answer = None
        self.sound.play("select")

    def _clear_answer(self) -> None:
        if self.session is None:
            return
        rec = self.session.current_record
        if rec.status != "answering":
            return
        self.selected = None
        self.input_text = ""
        self.selected_cells = set()
        self.wrong_answer = None
        if self.feedback == "hint" and not self.hint_revealed:
            self.feedback = "idle"

    def _use_hint(self) -> None:
        if self.session is None:
            return
        if self.session.current_record.status != "answering":
            return
        self.hint_revealed = True
        self.feedback = "hint"
        self.sound.play("click")

    def _build_response(self) -> str | None:
        if self.session is None:
            return None
        q = self.session.current
        if q.kind in ("choice", "compare", "compass"):
            return self.selected
        if q.kind == "input":
            txt = self.input_text.strip()
            return txt if txt else None
        if q.kind == "shade":
            if not self.selected_cells:
                return None
            return str(len(self.selected_cells))
        return None

    def _answer_ready(self) -> bool:
        if self.session is None:
            return False
        rec = self.session.current_record
        if rec.status != "answering":
            return True
        return self._build_response() is not None

    def _submit(self, response: str) -> None:
        if self.session is None:
            return
        rec = self.session.current_record
        q = self.session.current
        outcome = self.session.submit(response)
        if outcome.correct:
            self.feedback = "correct"
            self.wrong_answer = None
            self.hint_revealed = True
            self.sound.play("correct")
            self.burst_particles(460, 310, 30, 0.9)
        elif outcome.revealed:
            self.feedback = "revealed"
            self.wrong_answer = normalize_response(response)
            self.hint_revealed = True
            self.sound.play("reveal")
        else:
            self.feedback = "hint"
            self.wrong_answer = normalize_response(response)
            self.hint_revealed = True
            self.sound.play("wrong")
        # 答对后，把输入文本规范化成标准答案写法（例如 12.0 -> 12），更直观
        if outcome.correct and q.kind == "input":
            self.input_text = q.answer
        if outcome.revealed and q.kind == "input":
            self.input_text = q.answer

    def _next_or_finish(self) -> None:
        if self.session is None:
            return
        if self.session.is_last:
            self._finish_level()
        else:
            self.session.advance()
            self._reset_question_state()
            self.particles = []
            self.sound.play("click")

    def _finish_level(self) -> None:
        if self.session is None or self.level is None:
            return
        summary = self.session.summary()
        prev_best = self.progress.best_score(summary.level_id)
        prev_stars = self.progress.stars(summary.level_id)
        self.progress.record_level(summary)
        self.result = summary
        self.result_stars = max(prev_stars, summary.stars)
        self.new_best = summary.score > prev_best or prev_stars == 0
        self.result_time = self.time_s
        self.scene = "result"
        self.particles = []
        self._star_sound_count = 0
        self.rain_particles(46)
        self.burst_particles(640, 160, 62, 2.0)
        self.sound.play("win")

    def _next_level_action(self) -> None:
        if self.level is None:
            return
        nxt = next_level(self.level.id)
        if nxt is not None:
            # 下一关是新内容：先去「学一学」，学完再练
            self.open_lesson(nxt.id)

    # ======================================================================
    # 绘制入口
    # ======================================================================
    def draw(self) -> None:
        self.hotspots = []
        self.window.blit(self.bg, (0, 0))
        if self.scene == "map":
            self._draw_map()
        elif self.scene == "learn":
            self._draw_lesson()
        elif self.scene == "play":
            self._draw_play()
        elif self.scene == "result":
            self._draw_result()
        if self.modal == "reset":
            self._draw_reset_modal()
        elif self.modal == "quit":
            self._draw_quit_modal()

    # ======================================================================
    # 星球地图
    # ======================================================================
    def _draw_map(self) -> None:
        s = self.window
        # 顶栏
        rrect(s, MAP_TOP, T.CARD, 24, shadow=T.SHADOW, shadow_offset=(0, 4))
        draw_star(s, (56, 43), 16, T.YELLOW, outline=T.YELLOW_DARK, width=2)
        draw_text(s, "数学星球探险记", (82, 39), 27, T.INK, True, anchor="midleft")
        draw_text(s, "三年级数学 · 互动探险", (308, 43), 15, T.MUTED, False, anchor="midleft")

        total_stars = self.progress.total_stars()
        # 星星药丸
        pill = pygame.Rect(852, 25, 142, 36)
        rrect(s, pill, T.YELLOW_SOFT, 18)
        draw_star(s, (874, 43), 10, T.YELLOW, outline=T.YELLOW_DARK, width=2)
        draw_text(s, f"{total_stars} / {T.QUESTION_COUNT * 16}", (894, 43), 19, T.INK, True, anchor="midleft")
        # 进度药丸
        pill2 = pygame.Rect(1004, 25, 130, 36)
        rrect(s, pill2, T.BLUE_SOFT, 18)
        draw_text(s, f"已探索 {self.progress.completed_count()}/16", (pill2.centerx, 43), 17, T.BLUE_DARK, True, anchor="center")
        # 音量按钮
        snd_rect = pygame.Rect(1144, 25, 42, 36)
        hover = snd_rect.collidepoint(self.mouse_pos)
        rrect(s, snd_rect, T.BLUE_SOFT if hover else T.CARD, 12, border=2, border_color=T.LINE)
        self._draw_sound_icon((snd_rect.centerx, snd_rect.centery), 11, self.progress.sound)
        # 重置按钮
        rst_rect = pygame.Rect(1194, 25, 50, 36)
        self._draw_button(rst_rect, "重置", self.ask_reset, fill=T.CARD, text_color=T.MUTED, border=T.LINE, radius=12, font_size=16, shadow=False)
        self._register(snd_rect, self.toggle_sound)

        # 分册切换
        tabs = [("上", "三年级上册", pygame.Rect(36, 88, 178, 44)), ("下", "三年级下册", pygame.Rect(224, 88, 178, 44))]
        for vol, label, r in tabs:
            active = self.volume == vol
            if active:
                rrect(s, r, T.INK, 22, shadow=T.SHADOW, shadow_offset=(0, 3))
                draw_text(s, label, r.center, 20, T.WHITE, True, anchor="center")
            else:
                hov = r.collidepoint(self.mouse_pos)
                rrect(s, r, T.BLUE_SOFT if hov else T.CARD, 22, border=2, border_color=T.LINE)
                draw_text(s, label, r.center, 20, T.INK_SOFT, True, anchor="center")
                self._register(r, lambda v=vol: self.switch_volume(v))

        rec = self.progress.recommended_level_id()
        rec_level = next((lv for lv in UPPER_LEVELS + LOWER_LEVELS if lv.id == rec), None)
        if rec_level is not None and rec_level.volume == self.volume:
            hint = f"推荐下一站：{rec_level.title}"
        elif self.volume == "上":
            hint = "上册：乘法、除法、周长、时间…… 8 个知识星球"
        else:
            hint = "下册：年月日、面积、分数、小数…… 8 个知识星球"
        draw_text(s, hint, (430, 110), 18, T.INK_SOFT, True, anchor="midleft")

        # 关卡卡片
        levels = UPPER_LEVELS if self.volume == "上" else LOWER_LEVELS
        for i, lv in enumerate(levels):
            col, row = i % 4, i // 4
            base_rect = pygame.Rect(36 + col * 306, 146 + row * 264, 290, 248)
            self._draw_level_card(lv, base_rect, recommended=(lv.id == rec))

        # 底部玩法提示
        tip = "先跟小蘑菇「学一学」，再闯关练习  ·  点击卡片开始学，学过之后可点「直接练」"
        draw_text(s, tip, (W // 2, 690), 16, T.MUTED, False, anchor="center")
        # 退出游戏按钮（右下角，带确认）
        self._draw_soft_button(pygame.Rect(1136, 670, 112, 36), "退出游戏", self.ask_quit, enabled=True, accent=T.ORANGE)

    def _draw_sound_icon(self, center: tuple[int, int], size: int, on: bool) -> None:
        s = self.window
        cx, cy = center
        col = T.BLUE_DARK if on else T.MUTED
        pygame.draw.polygon(s, col, [(cx - size, cy - size * 0.32), (cx - size * 0.45, cy - size * 0.32), (cx + size * 0.1, cy - size * 0.78), (cx + size * 0.1, cy + size * 0.78), (cx - size * 0.45, cy + size * 0.32), (cx - size, cy + size * 0.32)])
        if on:
            pygame.draw.arc(s, col, pygame.Rect(cx + 2, cy - size * 0.52, size * 0.8, size * 1.04), -0.9, 0.9, 2)
            pygame.draw.arc(s, col, pygame.Rect(cx + 5, cy - size * 0.8, size * 1.15, size * 1.6), -0.9, 0.9, 2)
        else:
            pygame.draw.line(s, col, (cx + size * 0.4, cy - size * 0.45), (cx + size * 1.1, cy + size * 0.45), 2)
            pygame.draw.line(s, col, (cx + size * 1.1, cy - size * 0.45), (cx + size * 0.4, cy + size * 0.45), 2)

    def _draw_level_card(self, lv: Level, base_rect: pygame.Rect, recommended: bool) -> None:
        s = self.window
        hover = base_rect.collidepoint(self.mouse_pos)
        rect = base_rect.move(0, -4 if hover else 0)
        stars = self.progress.stars(lv.id)
        accent = lv.color
        shadow = darken(accent, 0.25) if hover else T.SHADOW
        rrect(s, rect, T.CARD, 24, border=3 if (recommended or hover) else 2,
              border_color=accent if (recommended or hover) else T.LINE,
              shadow=shadow, shadow_offset=(0, 7 if hover else 4))
        # 图标
        draw_icon(s, lv.icon, (rect.x + 48, rect.y + 46), 30, accent)
        # 右上角标签
        pill_text = "推荐" if recommended else f"{lv.volume}册"
        tw = 54 if recommended else 46
        pill = pygame.Rect(rect.right - tw - 16, rect.y + 18, tw, 28)
        if recommended:
            rrect(s, pill, accent, 14)
            draw_text(s, pill_text, pill.center, 15, icon_fg(accent), True, anchor="center")
        else:
            rrect(s, pill, lighten(accent, 0.86), 14)
            draw_text(s, pill_text, pill.center, 15, darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
        # 标题与简介
        draw_text(s, lv.title, (rect.x + 22, rect.y + 86), 25, T.INK, True)
        ts = fit_size(lv.tagline, rect.w - 44, 16, False, 13)
        draw_text(s, lv.tagline, (rect.x + 22, rect.y + 123), ts, T.MUTED, False)
        unit_line = f"{lv.unit} · {lv.textbook.split(' ')[0]}"
        us = fit_size(unit_line, rect.w - 44, 15, True, 12)
        unit_col = accent if accent != T.YELLOW else T.YELLOW_DARK
        draw_text(s, unit_line, (rect.x + 22, rect.y + 152), us, unit_col, True)
        pygame.draw.line(s, lighten(accent, 0.82), (rect.x + 22, rect.y + 183), (rect.right - 22, rect.y + 183), 2)
        # 星星
        for j in range(3):
            c = (rect.x + 36 + j * 30, rect.y + 209)
            if j < stars:
                draw_star(s, c, 11.5, T.YELLOW, outline=T.YELLOW_DARK, width=2)
            else:
                draw_star(s, c, 11.5, (255, 255, 255), filled=False, outline=(214, 208, 198), width=2)
        # 行动按钮：主卡片先「学一学」；学过之后可直接练习
        label = "学一学" if stars == 0 else "直接练"
        btn = pygame.Rect(rect.right - 96, rect.bottom - 52, 74, 30)
        rrect(s, btn, accent, 15)
        draw_text(s, label, btn.center, 15, icon_fg(accent), True, anchor="center")
        self._register(base_rect, lambda lid=lv.id: self._on_card_click(lid))
        if stars == 0:
            self._register(btn, lambda lid=lv.id: self._on_card_click(lid))
        else:
            self._register(btn, lambda lid=lv.id: self._on_practice_click(lid))

    def _on_card_click(self, level_id: str) -> None:
        """点卡片：进入图形化教学（学一学），学完再闯关。"""
        self.sound.play("select")
        self.open_lesson(level_id)

    def _on_practice_click(self, level_id: str) -> None:
        """点卡片右下角按钮：直接进入练习。"""
        self.sound.play("select")
        self.start_level(level_id)

    def _draw_reset_modal(self) -> None:
        s = self.window
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((30, 35, 55, 125))
        s.blit(overlay, (0, 0))
        self._register(pygame.Rect(0, 0, W, H), lambda: None)
        card = pygame.Rect(400, 240, 480, 250)
        rrect(s, card, T.CARD, 26, shadow=(60, 50, 40), shadow_offset=(0, 8))
        draw_text(s, "清空探险进度？", (card.centerx, card.y + 40), 27, T.INK, True, anchor="midtop")
        draw_wrapped(s, "所有星球的星星和最佳成绩都会被清空，而且无法恢复。", card.x + 42, card.y + 88, card.w - 84, 19, T.INK_SOFT, line_h=29, align="center")
        self._draw_button(pygame.Rect(card.x + 42, card.bottom - 78, 180, 48), "再想想", lambda: setattr(self, "modal", None), fill=T.CARD, text_color=T.INK_SOFT, border=T.LINE, radius=18, font_size=20)
        self._draw_button(pygame.Rect(card.right - 222, card.bottom - 78, 180, 48), "确定清空", self.confirm_reset, fill=T.PRIMARY, radius=18, font_size=20)

    def _draw_quit_modal(self) -> None:
        s = self.window
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((30, 35, 55, 125))
        s.blit(overlay, (0, 0))
        self._register(pygame.Rect(0, 0, W, H), lambda: None)
        card = pygame.Rect(400, 240, 480, 250)
        rrect(s, card, T.CARD, 26, shadow=(60, 50, 40), shadow_offset=(0, 8))
        draw_text(s, "退出数学星球？", (card.centerx, card.y + 40), 27, T.INK, True, anchor="midtop")
        draw_wrapped(s, "探险进度已经自动保存，下次打开可以从这里继续。", card.x + 42, card.y + 88, card.w - 84, 19, T.INK_SOFT, line_h=29, align="center")
        self._draw_button(pygame.Rect(card.x + 42, card.bottom - 78, 180, 48), "继续玩", lambda: setattr(self, "modal", None), fill=T.CARD, text_color=T.INK_SOFT, border=T.LINE, radius=18, font_size=20)
        self._draw_button(pygame.Rect(card.right - 222, card.bottom - 78, 180, 48), "退出游戏", self.confirm_quit, fill=T.PRIMARY, radius=18, font_size=20)

    # ======================================================================
    # 关卡：整体布局
    # ======================================================================
    def _draw_play(self) -> None:
        if self.session is None or self.level is None:
            return
        s = self.window
        lv = self.level
        accent = lv.color
        rec = self.session.current_record
        self._draw_play_topbar(accent)

        # 主卡片
        rrect(s, MAIN_RECT, T.CARD, 28, shadow=T.SHADOW, shadow_offset=(0, 5))
        # 元信息行
        unit_fg = accent if accent != T.YELLOW else T.YELLOW_DARK
        draw_text(s, f"三年级{lv.volume}册 · {lv.unit}", (56, 100), 16, unit_fg, True)
        tag = KIND_TAG.get(self.session.current.kind, "互动题")
        tw = font(15, True).size(tag)[0] + 30
        pill = pygame.Rect(MAIN_RECT.right - 28 - tw, 93, tw, 30)
        rrect(s, pill, lighten(accent, 0.86), 15)
        tag_fg = darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK
        draw_text(s, tag, pill.center, 15, tag_fg, True, anchor="center")

        # 题干：自动选择能在 3 行内放下的字号，保证不压到下面的情境舞台
        prompt = self.session.current.prompt
        p_size, p_lh, p_lines = 27, 37, []
        for cand, lh in ((27, 37), (25, 35), (23, 33), (21, 31)):
            cand_lines = wrap_lines(prompt, cand, 808, True)
            p_size, p_lh, p_lines = cand, lh, cand_lines
            if len(cand_lines) <= 3:
                break
        py = 134
        for line in p_lines[:3]:
            draw_text(s, line, (56, py), p_size, T.INK, True)
            py += p_lh

        # 情境舞台
        rrect(s, STAGE_RECT, lighten(accent, 0.91), 24, border=2, border_color=lighten(accent, 0.78))
        stage_inner = STAGE_RECT.inflate(-8, -6)
        if rec.question.kind == "shade":
            self._draw_shade_stage(stage_inner, accent)
        else:
            self.shade_cells = []
            draw_visual(s, rec.question.visual, stage_inner, accent, self.time_s)

        # 答题区
        self._draw_answer_zone(accent)

        # 侧栏
        self._draw_side_panel(accent)

        # 粒子
        self._draw_particles(s)

    def _draw_play_topbar(self, accent: tuple[int, int, int]) -> None:
        s = self.window
        rrect(s, pygame.Rect(24, 12, 1232, 54), T.CARD, 22, shadow=T.SHADOW, shadow_offset=(0, 3))
        back = pygame.Rect(36, 21, 120, 36)
        hov = back.collidepoint(self.mouse_pos)
        rrect(s, back, lighten(accent, 0.86) if hov else (248, 245, 238), 16)
        draw_text(s, "← 星球图", back.center, 18, T.INK_SOFT, True, anchor="center")
        self._register(back, lambda: (self.sound.play("click"), self.go_map()))
        lv = self.level
        if lv is not None:
            draw_icon(s, lv.icon, (180, 39), 17, lv.color)
            draw_text(s, lv.title, (206, 38), 22, T.INK, True, anchor="midleft")
            draw_text(s, lv.unit, (206 + font(22, True).size(lv.title)[0] + 16, 40), 15, T.MUTED, False, anchor="midleft")
        # 得分
        score_pill = pygame.Rect(1052, 21, 190, 36)
        rrect(s, score_pill, T.YELLOW_SOFT, 18)
        draw_text(s, "本关得分", (score_pill.x + 18, score_pill.centery), 15, T.YELLOW_DARK, True, anchor="midleft")
        draw_text(s, str(self.session.score if self.session else 0), (score_pill.right - 18, score_pill.centery), 21, T.INK, True, anchor="midright")

    # ------------------------------------------------------------------
    # 舞台：互动涂色
    # ------------------------------------------------------------------
    def _draw_shade_stage(self, rect: pygame.Rect, accent: tuple[int, int, int]) -> None:
        if self.session is None:
            return
        rec = self.session.current_record
        q = rec.question
        parts = int(q.visual.get("parts", 5))
        target = int(q.visual.get("target", int(q.answer)))
        finished = rec.status != "answering"
        hover_idx = -1
        cells = draw_shade_visual(
            self.window, rect, parts, self.selected_cells, target,
            finished, rec.status == "correct", accent, hover_idx,
            enabled=not finished,
        )
        # 计算悬停格
        for i, cell in enumerate(cells):
            if cell.collidepoint(self.mouse_pos):
                hover_idx = i
                break
        if hover_idx >= 0 and not finished:
            # 重画一次以显示悬停高亮（开销可忽略）
            cells = draw_shade_visual(
                self.window, rect, parts, self.selected_cells, target,
                finished, rec.status == "correct", accent, hover_idx,
                enabled=True,
            )
        self.shade_cells = cells
        if not finished:
            for i, cell in enumerate(cells):
                self._register(cell, lambda idx=i: self._toggle_cell(idx))
        else:
            self.shade_cells = []

    # ------------------------------------------------------------------
    # 答题区
    # ------------------------------------------------------------------
    def _draw_answer_zone(self, accent: tuple[int, int, int]) -> None:
        if self.session is None:
            return
        q = self.session.current
        if q.kind == "choice":
            self._draw_choice_tiles(q, accent)
        elif q.kind == "compare":
            self._draw_compare_tiles(accent)
        elif q.kind == "compass":
            self._draw_compass_pad(accent)
        elif q.kind == "input":
            self._draw_input_area(q, accent)
        elif q.kind == "shade":
            self._draw_shade_info(q, accent)

    def _tile_style(self, option: str, accent: tuple[int, int, int]) -> tuple[tuple[int, int, int], tuple[int, int, int], int, bool]:
        """返回 (填充色, 边框色, 边框宽度, 是否选中/高亮)。"""
        if self.session is None:
            return T.CARD, T.LINE, 2, False
        rec = self.session.current_record
        q = rec.question
        selected = self.selected == option
        hover = False
        if rec.status == "answering":
            if selected:
                wrong_now = self.wrong_answer is not None and normalize_response(option) == self.wrong_answer and not rec.done
                if wrong_now:
                    return T.ERROR_BG, T.PRIMARY, 3, True
                return lighten(accent, 0.82), accent, 3, True
            return T.CARD, T.LINE, 2, False
        # 已结束
        correct_opt = q.answer
        if normalize_response(option) == normalize_response(correct_opt):
            return T.SUCCESS_BG, T.GREEN_DARK, 3, True
        if selected:
            return T.ERROR_BG, T.PRIMARY, 3, True
        return (250, 248, 244), T.LINE, 2, False

    def _draw_choice_tiles(self, q, accent: tuple[int, int, int]) -> None:
        s = self.window
        rec = self.session.current_record
        opts = list(q.options)
        n = len(opts)
        if n == 0:
            return
        area = ANSWER_RECT
        widths_single = (area.w - 12 * (n - 1)) / n
        max_txt_w = max(font(27, True).size(o)[0] if not is_fraction_token(o) else 44 for o in opts)
        single_row = n <= 5 and max_txt_w <= widths_single - 26
        rects: list[tuple[str, pygame.Rect]] = []
        if single_row:
            tw = int(widths_single)
            th = 94
            y = area.centery - th // 2
            x0 = area.x
            for i, opt in enumerate(opts):
                rects.append((opt, pygame.Rect(x0 + i * (tw + 12), y, tw, th)))
        else:
            cols = 2
            gap_x, gap_y = 14, 12
            rows = math.ceil(n / cols)
            th = min(64, (area.h - gap_y * (rows - 1)) // rows)
            tw = (area.w - gap_x) // 2
            total_h = rows * th + (rows - 1) * gap_y
            y0 = area.centery - total_h // 2
            for r in range(rows):
                row_items = opts[r * cols:(r + 1) * cols]
                row_w = len(row_items) * tw + (len(row_items) - 1) * gap_x
                x0 = area.centerx - row_w // 2
                for c, opt in enumerate(row_items):
                    rects.append((opt, pygame.Rect(x0 + c * (tw + gap_x), y0 + r * (th + gap_y), tw, th)))
        finished = rec.status != "answering"
        for opt, r in rects:
            hover = (not finished) and r.collidepoint(self.mouse_pos)
            fill, border, bw, highlight = self._tile_style(opt, accent)
            if hover and not highlight:
                fill, border, bw = lighten(accent, 0.9), lighten(accent, 0.45), 2
            rrect(s, r, fill, 18, border=bw, border_color=border,
                  shadow=lighten(accent, 0.75) if highlight else T.SHADOW, shadow_offset=(0, 4 if highlight else 3))
            # 数学选项中的分数用上下结构显示
            if is_fraction_token(opt):
                draw_option_label(s, opt, r.center, T.INK if not highlight else darken(accent, 0.35), r.w - 12, 72)
            else:
                size = fit_size(opt, r.w - 24, 27, True, 15)
                draw_text(s, opt, r.center, size, T.INK, True, anchor="center")
            if not finished:
                self._register(r, lambda o=opt: self._choose_option(o))

    def _draw_compare_tiles(self, accent: tuple[int, int, int]) -> None:
        s = self.window
        rec = self.session.current_record
        symbols = [">", "<", "="]
        tw, th, gap = 196, 104, 26
        total_w = 3 * tw + 2 * gap
        x0 = ANSWER_RECT.centerx - total_w // 2
        y0 = ANSWER_RECT.centery - th // 2
        finished = rec.status != "answering"
        for i, sym in enumerate(symbols):
            r = pygame.Rect(x0 + i * (tw + gap), y0, tw, th)
            fill, border, bw, highlight = self._tile_style(sym, accent)
            if not finished and r.collidepoint(self.mouse_pos) and not highlight:
                fill, border, bw = lighten(accent, 0.9), lighten(accent, 0.45), 2
            rrect(s, r, fill, 22, border=bw, border_color=border,
                  shadow=lighten(accent, 0.75) if highlight else T.SHADOW, shadow_offset=(0, 4))
            size = 58
            draw_text(s, sym, (r.centerx, r.centery - 2), size, T.INK if not highlight else darken(accent, 0.3), True, anchor="center")
            if sym == ">":
                draw_text(s, "大于", (r.centerx, r.bottom - 14), 14, T.MUTED, False, anchor="midbottom")
            elif sym == "<":
                draw_text(s, "小于", (r.centerx, r.bottom - 14), 14, T.MUTED, False, anchor="midbottom")
            else:
                draw_text(s, "等于", (r.centerx, r.bottom - 14), 14, T.MUTED, False, anchor="midbottom")
            if not finished:
                self._register(r, lambda x=sym: self._choose_option(x))

    def _draw_compass_pad(self, accent: tuple[int, int, int]) -> None:
        s = self.window
        rec = self.session.current_record
        bw, bh, gap = 168, 52, 10
        total_w = 3 * bw + 2 * gap
        total_h = 3 * bh + 2 * gap
        x0 = ANSWER_RECT.centerx - total_w // 2
        y0 = ANSWER_RECT.centery - total_h // 2
        finished = rec.status != "answering"
        for rr, row in enumerate(COMPASS_GRID):
            for cc, val in enumerate(row):
                r = pygame.Rect(x0 + cc * (bw + gap), y0 + rr * (bh + gap), bw, bh)
                if val is None:
                    rrect(s, r, lighten(accent, 0.86), 16, border=2, border_color=lighten(accent, 0.72))
                    draw_star(s, r.center, 15, accent if accent != T.YELLOW else T.YELLOW_DARK)
                    continue
                fill, border, bwid, highlight = self._tile_style(val, accent)
                if not finished and r.collidepoint(self.mouse_pos) and not highlight:
                    fill, border, bwid = lighten(accent, 0.9), lighten(accent, 0.45), 2
                rrect(s, r, fill, 16, border=bwid, border_color=border,
                      shadow=lighten(accent, 0.76) if highlight else T.SHADOW, shadow_offset=(0, 3))
                draw_text(s, val, r.center, 22, T.INK if not highlight else darken(accent, 0.32), True, anchor="center")
                if not finished:
                    self._register(r, lambda v=val: self._choose_option(v))

    def _draw_input_area(self, q, accent: tuple[int, int, int]) -> None:
        s = self.window
        rec = self.session.current_record
        finished = rec.status != "answering"
        # 提示文字
        draw_text(s, "用鼠标点击数字键盘，把答案填进方框里", (58, 450), 16, T.MUTED, False)
        box = pygame.Rect(56, 478, 482, 94)
        border_col = T.LINE
        if self.wrong_answer is not None and not finished:
            border_col = T.PRIMARY
        elif self.input_text and not finished:
            border_col = accent
        rrect(s, box, (255, 255, 255), 20, border=3, border_color=border_col, shadow=T.SHADOW, shadow_offset=(0, 4))
        # 输入内容
        if self.input_text:
            tsize = 48
            txt_w = font(tsize, True).size(self.input_text)[0]
            if txt_w > box.w - 110:
                tsize = fit_size(self.input_text, box.w - 110, 48, True, 26)
                txt_w = font(tsize, True).size(self.input_text)[0]
            draw_text(s, self.input_text, (box.x + 30, box.centery), tsize, T.INK, True, anchor="midleft")
            if not finished and int(self.time_s * 2) % 2 == 0:
                cx = box.x + 30 + txt_w + 5
                pygame.draw.line(s, accent, (cx, box.centery - 24), (cx, box.centery + 24), 3)
        else:
            draw_text(s, "？", (box.x + 48, box.centery), 44, (208, 204, 196), True, anchor="center")
            draw_text(s, "答案写在这里", (box.x + 86, box.centery), 20, (180, 176, 168), False, anchor="midleft")
        # 清空小按钮
        if not finished and self.input_text:
            clr = pygame.Rect(box.right - 68, box.y + 10, 54, 28)
            hov = clr.collidepoint(self.mouse_pos)
            rrect(s, clr, lighten(accent, 0.86) if hov else (248, 245, 238), 14)
            draw_text(s, "清空", clr.center, 14, T.INK_SOFT, True, anchor="center")
            self._register(clr, lambda: (self.sound.play("click"), self._clear_input_display()))
        # 单位与说明
        info = f"单位：{q.unit}" if q.unit else ("可以输入小数点，例如 0.6" if q.allow_decimal else "")
        if info:
            draw_text(s, info, (box.x + 4, box.bottom + 12), 18, darken(accent, 0.25) if accent != T.YELLOW else T.YELLOW_DARK, True)
        sub = "输入完成后，点击右侧“检查答案”" if not finished else "看看右侧的讲解，再继续下一题吧"
        draw_text(s, sub, (box.x + 4, box.bottom + 38), 15, T.MUTED, False)

        # 数字键盘
        keys = [["7", "8", "9"], ["4", "5", "6"], ["1", "2", "3"], [".", "0", "退格"]]
        kw, kh, gx, gy = 66, 34, 8, 6
        pad_w = 3 * kw + 2 * gx
        kx0 = 816 - pad_w
        ky0 = ANSWER_RECT.centery - (4 * kh + 3 * gy) // 2
        digit_font = 23
        for rr, row in enumerate(keys):
            for cc, key in enumerate(row):
                if key == "." and not q.allow_decimal:
                    continue
                r = pygame.Rect(kx0 + cc * (kw + gx), ky0 + rr * (kh + gy), kw, kh)
                if finished:
                    rrect(s, r, (244, 242, 236), 12)
                    draw_text(s, key if key != "退格" else "退", r.center, 18, (196, 192, 184), True, anchor="center")
                    continue
                hov = r.collidepoint(self.mouse_pos)
                rrect(s, r, lighten(accent, 0.86) if hov else (250, 249, 246), 12, border=2, border_color=accent if hov else T.LINE, shadow=T.LINE, shadow_offset=(0, 3))
                if key == "退格":
                    draw_text(s, "退格", r.center, 17, T.INK, True, anchor="center")
                    self._register(r, lambda: (self.sound.play("click"), self._backspace()))
                elif key == ".":
                    draw_text(s, ".", r.center, 26, T.INK, True, anchor="center")
                    self._register(r, lambda: (self.sound.play("click"), self._input_key(".")))
                else:
                    draw_text(s, key, r.center, digit_font, T.INK, True, anchor="center")
                    self._register(r, lambda d=key: (self.sound.play("click"), self._input_key(d)))

    def _draw_shade_info(self, q, accent: tuple[int, int, int]) -> None:
        s = self.window
        rec = self.session.current_record
        parts = int(q.visual.get("parts", 5))
        k = int(q.visual.get("target", int(q.answer)))
        finished = rec.status != "answering"
        count = len(self.selected_cells)
        # 左侧分数大展示
        frac_center = (ANSWER_RECT.x + 108, ANSWER_RECT.centery + 2)
        draw_fraction(s, f"{k}/{parts}", frac_center, darken(accent, 0.15) if accent != T.YELLOW else T.YELLOW_DARK, 54, 54)
        tx = ANSWER_RECT.x + 214
        draw_text(s, f"请涂出 {k}/{parts}", (tx, ANSWER_RECT.y + 38), 28, T.INK, True)
        if not finished:
            sub = f"已经涂了 {count} 份，一共要涂 {k} 份"
            sub_col = darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK
        elif rec.status == "correct":
            sub = "涂色正确！分母表示平均分的份数，分子表示涂色的份数。"
            sub_col = T.GREEN_DARK
        else:
            sub = f"正确答案是涂 {k} 份，也就是 {k}/{parts}。"
            sub_col = T.PRIMARY_DARK
        draw_wrapped(s, sub, tx, ANSWER_RECT.y + 86, 540, 22, sub_col, True, line_h=32, max_lines=2)
        tip = "点击上方纸条的小格涂色，再点一次可以取消。" if not finished else "点击右侧“下一题”继续，或再检查一下涂色的份数。"
        draw_text(s, tip, (tx, ANSWER_RECT.bottom - 24), 17, T.MUTED, False)
        # 右侧已涂份数进度圆点
        dots_x = ANSWER_RECT.right - 112
        dots_y = ANSWER_RECT.y + 48
        # 用小圆点表示已涂份数（最多显示 10 个）
        if parts <= 10:
            cols = 5
            for i in range(parts):
                rr, cc = divmod(i, cols)
                center = (dots_x + cc * 22, dots_y + rr * 26)
                if finished and rec.status == "correct":
                    filled = i < k
                elif finished and rec.status == "revealed":
                    filled = i < count
                else:
                    filled = i in self.selected_cells
                col = T.GREEN if (finished and rec.status == "correct") else accent
                if filled:
                    pygame.draw.circle(s, col, center, 8)
                else:
                    pygame.draw.circle(s, (255, 255, 255), center, 8)
                    pygame.draw.circle(s, lighten(accent, 0.45), center, 8, 2)

    # ------------------------------------------------------------------
    # 右侧：进度、向导气泡、按钮
    # ------------------------------------------------------------------
    def _side_text(self) -> tuple[str, str, tuple[int, int, int], str]:
        """返回 (标签, 正文, 强调色, 表情)。"""
        if self.session is None:
            return "", "", T.INK, "happy"
        rec = self.session.current_record
        q = rec.question
        if self.feedback == "correct":
            if rec.attempts == 1:
                head = "一次答对，真棒！"
            else:
                head = "这次答对啦！"
            return "讲解卡", q.explanation, T.GREEN_DARK, "cheer"
        if self.feedback == "revealed":
            return "正确答案", f"{q.display_answer()}\n{q.explanation}", T.ORANGE_DARK, "think"
        if self.feedback == "hint" or self.hint_revealed:
            prefix = "差一点点，再想一想：\n" if (self.feedback == "hint" and self.wrong_answer is not None) else "小提示：\n"
            return "小提示", prefix + q.hint, darken(self.level.color, 0.25) if self.level and self.level.color != T.YELLOW else T.YELLOW_DARK, "think"
        return "", "读懂题目，认真思考，选好答案后再点“检查答案”。遇到困难可以点下面的“看提示”哦！", T.INK_SOFT, "happy"

    def _draw_side_panel(self, accent: tuple[int, int, int]) -> None:
        s = self.window
        if self.session is None:
            return
        rec = self.session.current_record
        # 1) 进度卡
        rrect(s, PROGRESS_RECT, T.CARD, 22, shadow=T.SHADOW, shadow_offset=(0, 4))
        draw_text(s, f"第 {self.session.index + 1} / {self.session.total} 题", (PROGRESS_RECT.x + 22, PROGRESS_RECT.y + 20), 21, T.INK, True)
        draw_text(s, f"一次答对 {self.session.first_try_count} 题", (PROGRESS_RECT.right - 22, PROGRESS_RECT.y + 24), 15, T.MUTED, True, anchor="topright")
        # 圆点进度
        n = self.session.total
        step = 50
        start_x = PROGRESS_RECT.centerx - (n - 1) * step // 2
        cy = PROGRESS_RECT.y + 65
        for i, rrec in enumerate(self.session.records):
            cx = start_x + i * step
            if rrec.status == "correct":
                if rrec.first_try_correct:
                    pygame.draw.circle(s, T.GREEN, (cx, cy), 13)
                    mark_col = T.WHITE
                else:
                    pygame.draw.circle(s, T.BLUE, (cx, cy), 13)
                    mark_col = T.WHITE
                self._draw_check((cx, cy), 6, mark_col, 3)
            elif rrec.status == "revealed":
                pygame.draw.circle(s, T.ORANGE, (cx, cy), 13)
                self._draw_check((cx, cy), 6, T.WHITE, 3)
            elif i == self.session.index:
                pygame.draw.circle(s, lighten(accent, 0.82), (cx, cy), 13)
                pygame.draw.circle(s, accent, (cx, cy), 13, 3)
                draw_text(s, str(i + 1), (cx, cy), 14, darken(accent, 0.3) if accent != T.YELLOW else T.INK, True, anchor="center")
            else:
                pygame.draw.circle(s, (242, 240, 234), (cx, cy), 13)
                draw_text(s, str(i + 1), (cx, cy), 14, (170, 166, 158), True, anchor="center")
        # 底部小字
        if self.session.streak >= 2:
            streak_text = f"连续答对 {self.session.streak} 题，状态火热！"
            streak_col = T.ORANGE_DARK
        else:
            streak_text = "每次作答都有机会，慢慢想不着急。"
            streak_col = T.MUTED
        draw_text(s, streak_text, (PROGRESS_RECT.centerx, PROGRESS_RECT.bottom - 20), 15, streak_col, False, anchor="center")

        # 2) 向导提示卡
        rrect(s, HINT_RECT, T.CARD, 22, shadow=T.SHADOW, shadow_offset=(0, 4))
        tag, text, tag_col, mood = self._side_text()
        # 小蘑菇头像
        draw_mascot(s, HINT_RECT.x + 44, HINT_RECT.y + 47, 0.50, 0.0, mood)
        draw_text(s, "小蘑菇向导", (HINT_RECT.x + 82, HINT_RECT.y + 24), 18, T.INK, True)
        # 标签
        if tag:
            tw = font(14, True).size(tag)[0] + 24
            pill = pygame.Rect(HINT_RECT.right - tw - 18, HINT_RECT.y + 22, tw, 26)
            rrect(s, pill, lighten(tag_col, 0.88) if tag_col != T.INK_SOFT else (242, 240, 234), 13)
            draw_text(s, tag, pill.center, 14, tag_col, True, anchor="center")
        # 气泡
        bubble = pygame.Rect(HINT_RECT.x + 16, HINT_RECT.y + 86, HINT_RECT.w - 32, HINT_RECT.h - 102)
        rrect(s, bubble, (253, 249, 242), 18, border=2, border_color=T.LINE)
        # 自适应字号，完整显示讲解
        bw = bubble.w - 28
        bh = bubble.h - 26
        size, lines = 20, []
        for cand in (20, 19, 18, 17, 16):
            lines = wrap_lines(text, cand, bw, False)
            lh = int(cand * 1.42)
            if len(lines) * lh <= bh:
                size = cand
                break
        else:
            size = 16
            lines = wrap_lines(text, size, bw, False)
        lh = int(size * 1.42)
        ty = bubble.y + 16
        max_lines = max(1, (bubble.bottom - 10 - ty) // lh)
        for line in lines[:max_lines]:
            draw_text(s, line, (bubble.x + 14, ty), size, T.INK_SOFT, bold=(size == 20 and tag == "小提示"))
            ty += lh

        # 3) 主按钮
        finished = rec.status != "answering"
        if finished:
            label = "查看成绩  →" if self.session.is_last else "下一题  →"
            ready = True
        else:
            label = "检查答案"
            ready = self._answer_ready()
        if ready:
            fill = accent
            txt = icon_fg(accent)
            self._draw_button(PRIMARY_RECT, label, self._primary_action, fill=fill, text_color=txt, radius=24, font_size=25, shadow=True)
        else:
            self._draw_button(PRIMARY_RECT, label, None, fill=(230, 227, 220), enabled=False, radius=24, font_size=25, shadow=False)

        # 4) 次级按钮
        half_w = (PRIMARY_RECT.w - 14) // 2
        hint_rect = pygame.Rect(PRIMARY_RECT.x, SECONDARY_Y, half_w, 44)
        clear_rect = pygame.Rect(PRIMARY_RECT.right - half_w, SECONDARY_Y, half_w, 44)
        hint_enabled = not finished
        clear_enabled = (not finished) and bool(self.selected is not None or self.input_text or self.selected_cells)
        self._draw_soft_button(hint_rect, "看提示", self._use_hint, enabled=hint_enabled, accent=accent)
        self._draw_soft_button(clear_rect, "清空作答", self._clear_answer, enabled=clear_enabled, accent=accent)
        draw_text(s, "小提示：也可以按 Enter 提交答案", (PRIMARY_RECT.centerx, 684), 13, T.MUTED, False, anchor="center")

    def _draw_soft_button(self, rect: pygame.Rect, label: str, cb: Callable[[], None], enabled: bool, accent: tuple[int, int, int]) -> None:
        s = self.window
        hover = enabled and rect.collidepoint(self.mouse_pos)
        if enabled:
            rrect(s, rect, lighten(accent, 0.88) if hover else T.CARD, 16, border=2, border_color=lighten(accent, 0.45) if hover else T.LINE)
            draw_text(s, label, rect.center, 17, darken(accent, 0.28) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
            self._register(rect, lambda: (self.sound.play("click"), cb()))
        else:
            rrect(s, rect, (246, 244, 239), 16, border=2, border_color=(238, 234, 227))
            draw_text(s, label, rect.center, 17, (182, 178, 170), True, anchor="center")

    def _draw_check(self, center: tuple[int, int], size: int, color: tuple[int, int, int], width: int = 3) -> None:
        cx, cy = center
        pygame.draw.lines(self.window, color, False, [(cx - size, cy), (cx - size * 0.25, cy + size * 0.7), (cx + size, cy - size * 0.75)], width)

    # ======================================================================
    # 「学一学」：图形化教学页（先学后练）
    # ======================================================================
    def _draw_lesson(self) -> None:
        s = self.window
        if self.level is None or not self.lesson_steps:
            return
        lv = self.level
        accent = lv.color
        accent_text = accent if accent != T.YELLOW else T.YELLOW_DARK
        n = len(self.lesson_steps)
        idx = self.lesson_index
        step = self.lesson_steps[idx]

        # ---- 顶栏 ----
        rrect(s, pygame.Rect(24, 12, 1232, 54), T.CARD, 22, shadow=T.SHADOW, shadow_offset=(0, 3))
        back = pygame.Rect(36, 21, 120, 36)
        hov = back.collidepoint(self.mouse_pos)
        rrect(s, back, lighten(accent, 0.86) if hov else (248, 245, 238), 16)
        draw_text(s, "← 星球图", back.center, 18, T.INK_SOFT, True, anchor="center")
        self._register(back, lambda: (self.sound.play("click"), self.go_map()))
        draw_icon(s, lv.icon, (188, 39), 19, accent)
        draw_text(s, f"学一学 · {lv.title}", (218, 39), 22, T.INK, True, anchor="midleft")
        draw_text(s, f"三年级{lv.volume}册 · {lv.unit}", (436, 41), 15, T.MUTED, False, anchor="midleft")
        skip = pygame.Rect(1104, 21, 134, 36)
        hov = skip.collidepoint(self.mouse_pos)
        rrect(s, skip, lighten(T.ORANGE, 0.84) if hov else (250, 247, 240), 16, border=2, border_color=T.LINE)
        draw_text(s, "跳过教学 →", skip.center, 15, T.ORANGE_DARK, True, anchor="center")
        self._register(skip, self.skip_lesson)

        # ---- 左侧主卡片：步骤、标题、讲解、演示区 ----
        rrect(s, LESSON_CARD, T.CARD, 28, shadow=T.SHADOW, shadow_offset=(0, 5))
        pill = pygame.Rect(LESSON_CARD.x + 28, LESSON_CARD.y + 18, 134, 30)
        rrect(s, pill, lighten(accent, 0.87), 15)
        draw_text(s, f"第 {idx + 1} 步 / 共 {n} 步", pill.center, 15, darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")
        # 流程圆点（可点击跳转）
        for i in range(n):
            cx = LESSON_CARD.right - 40 - (n - 1 - i) * 30
            cy = LESSON_CARD.y + 33
            if i == idx:
                pygame.draw.circle(s, accent, (cx, cy), 10)
                pygame.draw.circle(s, icon_fg(accent), (cx, cy), 3)
            elif i < idx:
                pygame.draw.circle(s, lighten(accent, 0.5), (cx, cy), 10)
                self._draw_check((cx, cy), 4, T.WHITE, 2)
            else:
                pygame.draw.circle(s, (242, 239, 233), (cx, cy), 10)
                pygame.draw.circle(s, (214, 210, 202), (cx, cy), 10, 2)
            if i != idx:
                self._register(pygame.Rect(cx - 15, cy - 15, 30, 30), lambda k=i: self._lesson_goto(k))
        draw_text(s, step.title, (LESSON_CARD.x + 28, LESSON_CARD.y + 58), 30, T.INK, True)
        tx = LESSON_CARD.x + 28
        tw = LESSON_CARD.w - 56
        tsize = 21
        for cand in (21, 20, 19, 18):
            if len(wrap_lines(step.text, cand, tw, False)) <= 3:
                tsize = cand
                break
        draw_wrapped(s, step.text, tx, LESSON_CARD.y + 104, tw, tsize, T.INK_SOFT, False, line_h=int(tsize * 1.46), max_lines=3)

        rrect(s, LESSON_DEMO, lighten(accent, 0.93), 24, border=2, border_color=lighten(accent, 0.78))
        demo_hotspots = draw_lesson_demo(s, step, LESSON_DEMO, self.lesson_t, self.lesson_state, accent, self.mouse_pos)
        for r, action in demo_hotspots:
            self._register(r, lambda a=action: self._lesson_action(a))

        # ---- 右上：知识要点 ----
        rrect(s, LESSON_INFO, T.CARD, 24, shadow=T.SHADOW, shadow_offset=(0, 5))
        ix = LESSON_INFO.x + 22
        draw_text(s, "知识要点", (ix, LESSON_INFO.y + 20), 20, accent_text, True)
        cw = LESSON_INFO.w - 44
        csize = 15
        for cand in (17, 16, 15):
            if len(wrap_lines(lv.concept, cand, cw, False)) <= 6:
                csize = cand
                break
        draw_wrapped(s, lv.concept, ix, LESSON_INFO.y + 54, cw, csize, T.INK_SOFT, False, line_h=int(csize * 1.52), max_lines=6)
        frect = pygame.Rect(LESSON_INFO.x + 20, LESSON_INFO.bottom - 66, LESSON_INFO.w - 40, 48)
        rrect(s, frect, lighten(accent, 0.88), 14, border=2, border_color=lighten(accent, 0.66))
        fmax = frect.w - 24
        fsz = fit_size(lv.formula, fmax, 18, True, 12)
        fcol = darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK
        if text_size(lv.formula, fsz, True)[0] <= fmax:
            draw_text(s, lv.formula, frect.center, fsz, fcol, True, anchor="center")
        else:
            flines = wrap_lines(lv.formula, 12, fmax, True)[:2]
            lh = 18
            fy = frect.centery - (len(flines) * lh) // 2 + lh // 2
            for ln in flines:
                draw_text(s, ln, (frect.centerx, fy), 12, fcol, True, anchor="center")
                fy += lh

        # ---- 右中：闯关目标 ----
        rrect(s, LESSON_GOALS, T.CARD, 24, shadow=T.SHADOW, shadow_offset=(0, 5))
        gx = LESSON_GOALS.x + 22
        gy = LESSON_GOALS.y + 14
        draw_text(s, "闯关目标", (gx, gy), 18, accent_text, True)
        gy += 28
        for obj in lv.objectives[:3]:
            pygame.draw.circle(s, accent, (gx + 8, gy + 10), 5)
            self._draw_check((gx + 8, gy + 10), 3, icon_fg(accent), 2)
            fs = fit_size(obj, LESSON_GOALS.w - 72, 16, False, 12)
            draw_text(s, obj, (gx + 22, gy), fs, T.INK_SOFT, False)
            gy += 27

        # ---- 右下：操作按钮 ----
        last = idx >= n - 1
        label = "学完了，开始练习 →" if last else "下一步 →"
        self._draw_button(LESSON_PRIMARY, label, self._lesson_next, fill=accent, text_color=icon_fg(accent), radius=22, font_size=23)
        self._draw_soft_button(LESSON_PREV, "← 上一步", self._lesson_prev, enabled=idx > 0, accent=accent)
        self._draw_soft_button(LESSON_REPLAY, "重播动画", self._lesson_replay, enabled=True, accent=accent)

    # ======================================================================
    # 结算页
    # ======================================================================
    def _draw_result(self) -> None:
        s = self.window
        if self.result is None or self.level is None:
            return
        lv = self.level
        accent = lv.color
        res = self.result
        elapsed = self.time_s - self.result_time
        # 顶部标签
        top_pill = pygame.Rect(W // 2 - 86, 34, 172, 38)
        rrect(s, top_pill, lighten(accent, 0.86), 19)
        draw_text(s, "探险完成", top_pill.center, 20, darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK, True, anchor="center")

        card = pygame.Rect(230, 84, 820, 600)
        rrect(s, card, T.CARD, 32, shadow=T.SHADOW, shadow_offset=(0, 6))
        draw_icon(s, lv.icon, (310, 158), 40, accent)
        draw_text(s, lv.title, (366, 124), 36, T.INK, True)
        draw_text(s, f"三年级{lv.volume}册 · {lv.unit}", (368, 172), 18, T.MUTED, False)
        # 右上角小蘑菇
        draw_mascot(s, card.right - 78, 164, 0.72, math.sin(self.time_s * 2.2) * 3, "cheer" if self.result_stars >= 2 else "happy")

        # 三颗大星星
        star_specs = [(-94, 0.0), (0, 0.28), (94, 0.56)]
        for i, (dx, delay) in enumerate(star_specs):
            center = (card.centerx + dx, 246)
            # 底星
            draw_star(s, center, 34, (236, 232, 224), outline=(214, 208, 198), width=3)
            if i < self.result_stars:
                t = min(1.0, max(0.0, (elapsed - delay) / 0.34))
                if t > 0:
                    scale = ease_out_back(t)
                    draw_star(s, center, 36 * scale, T.YELLOW, outline=T.YELLOW_DARK, width=3)
        # 分数
        draw_text(s, "本次得分", (card.centerx, 296), 16, T.MUTED, False, anchor="midtop")
        score_s = f"{res.score} 分"
        draw_text(s, score_s, (card.centerx, 318), 56, T.INK, True, anchor="midtop")
        if self.new_best:
            pill = pygame.Rect(card.centerx + font(56, True).size(score_s)[0] // 2 + 18, 344, 76, 28)
            rrect(s, pill, T.PRIMARY_SOFT, 14)
            draw_text(s, "新纪录", pill.center, 14, T.PRIMARY_DARK, True, anchor="center")
        rate = int(round(res.first_try_rate * 100))
        stats = f"一次答对 {res.first_try_count} / {res.total} 题    ·    最高连对 {res.max_streak} 题    ·    正确率 {rate}%"
        draw_text(s, stats, (card.centerx, 408), 19, T.INK_SOFT, True, anchor="center")
        pygame.draw.line(s, T.LINE, (card.x + 60, 434), (card.right - 60, 434), 2)

        # 知识小结
        lx = card.x + 62
        draw_text(s, "知识小结", (lx, 450), 20, accent if accent != T.YELLOW else T.YELLOW_DARK, True)
        yy = 486
        for obj in lv.objectives[:3]:
            pygame.draw.circle(s, accent, (lx + 9, yy + 11), 6)
            self._draw_check((lx + 9, yy + 11), 3, icon_fg(accent), 2)
            draw_text(s, obj, (lx + 26, yy), 19, T.INK_SOFT, False)
            yy += 30
        # 右侧小复盘：本次每题结果
        rx = card.right - 292
        box = pygame.Rect(rx, 444, 236, 128)
        rrect(s, box, lighten(accent, 0.92), 18)
        draw_text(s, "本关答题回顾", (box.x + 16, box.y + 14), 16, T.INK_SOFT, True)
        for i, rrec in enumerate(res.records[:5]):
            cx = box.x + 34 + i * 42
            cy = box.y + 68
            if rrec.status == "correct" and rrec.first_try_correct:
                pygame.draw.circle(s, T.GREEN, (cx, cy), 14)
                self._draw_check((cx, cy), 6, T.WHITE, 3)
            elif rrec.status == "correct":
                pygame.draw.circle(s, T.BLUE, (cx, cy), 14)
                self._draw_check((cx, cy), 6, T.WHITE, 3)
            else:
                pygame.draw.circle(s, T.ORANGE, (cx, cy), 14)
                draw_text(s, "!", (cx, cy - 1), 17, T.WHITE, True, anchor="center")
        draw_text(s, "绿：一次答对   蓝：订正后答对   橙：看讲解完成", (box.centerx, box.bottom - 18), 11, T.MUTED, False, anchor="center")

        # 按钮
        by = card.bottom - 76
        nxt = next_level(lv.id)
        if nxt is not None:
            bw = 214
            x1 = card.x + 58
            self._draw_button(pygame.Rect(x1, by, bw, 52), "返回星球图", self.go_map, fill=T.CARD, text_color=T.INK_SOFT, border=T.LINE, radius=22, font_size=20, shadow=False)
            self._draw_button(pygame.Rect(x1 + bw + 16, by, 198, 52), "再练一次", self._restart_level, fill=lighten(accent, 0.86), text_color=darken(accent, 0.3) if accent != T.YELLOW else T.YELLOW_DARK, border=lighten(accent, 0.55), radius=22, font_size=20, shadow=False)
            self._draw_button(pygame.Rect(x1 + bw + 16 + 198 + 16, by, 260, 52), f"下一关：{nxt.title}  →", self._next_level_action, fill=accent, text_color=icon_fg(accent), radius=22, font_size=21)
        else:
            tip = pygame.Rect(card.centerx - 190, by - 34, 380, 28)
            draw_text(s, "太厉害了，16 个知识星球全部探索完成！", (card.centerx, by - 20), 18, T.ORANGE_DARK, True, anchor="center")
            self._draw_button(pygame.Rect(card.centerx - 240, by + 8, 224, 52), "返回星球图", self.go_map, fill=T.CARD, text_color=T.INK_SOFT, border=T.LINE, radius=22, font_size=20, shadow=False)
            self._draw_button(pygame.Rect(card.centerx + 16, by + 8, 224, 52), "再练一次", self._restart_level, fill=accent, text_color=icon_fg(accent), radius=22, font_size=20)

        self._draw_particles(s)

    def _restart_level(self) -> None:
        if self.level is not None:
            self.start_level(self.level.id)
