"""界面流程测试：先「学一学」再闯关，用模拟鼠标点击/按键走完整流程（无窗口模式）。"""
import pygame
import pytest

from math_planet.app import ANSWER_RECT, LESSON_DEMO, LESSON_PRIMARY, PRIMARY_RECT, STAGE_RECT, App
from math_planet.lessons import LESSONS

RESET_CONFIRM_BTN = (748, 436)
SKIP_LESSON_BTN = (1171, 39)  # 顶栏“跳过教学 →”
NEXT_LEVEL_BTN = (862, 634)  # 结算页“下一关”


def make_app(tmp_path, seed=5):
    return App(save_path=tmp_path / "progress.json", seed=seed, headless=True)


def centers_in(app, region):
    app.draw()
    return [r.center for r, _ in app.hotspots if region.contains(r) and r.w > 20]


def answer_by_clicking(app, q):
    """完全通过鼠标点击选出答案，返回是否成功。"""
    if q.kind in ("choice", "compare", "compass"):
        for c in centers_in(app, ANSWER_RECT):
            app.click(c)
            if app._build_response() == q.answer:
                return True
        return False
    if q.kind == "shade":
        target = int(q.answer)
        cells = centers_in(app, STAGE_RECT)
        assert len(cells) >= target
        for c in cells[:target]:
            app.click(c)
        return len(app.selected_cells) == target
    if q.kind == "input":
        for ch in q.answer:
            app._handle_key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1, unicode=ch))
        return app.input_text == q.answer
    raise AssertionError(q.kind)


def key(k, ch=""):
    app_event = pygame.event.Event(pygame.KEYDOWN, key=k, unicode=ch)
    return app_event


def test_map_shows_eight_cards_per_volume(tmp_path):
    app = make_app(tmp_path)
    app.draw()
    cards = [r for r, _ in app.hotspots if r.w >= 180 and r.h >= 110 and r.top > 100]
    assert len(cards) == 8
    assert app.volume == "上"
    app.switch_volume("下")
    app.draw()
    lower = [r for r, _ in app.hotspots if r.w >= 180 and r.h >= 110 and r.top > 100]
    assert len(lower) == 8
    assert app.volume == "下"


def test_click_level_card_opens_lesson_not_practice(tmp_path):
    app = make_app(tmp_path)
    app.draw()
    cards = [r for r, _ in app.hotspots if r.w >= 180 and r.h >= 110 and r.top > 100]
    app.click(cards[0].center)
    assert app.scene == "learn"
    assert app.session is None  # 还没开始做题
    assert app.level is not None and app.level.id == "mul_basic"
    assert app.lesson_steps == LESSONS["mul_basic"]
    assert app.lesson_index == 0
    assert app.lesson_t == 0.0


def test_lesson_next_button_walks_steps_then_starts_practice(tmp_path):
    app = make_app(tmp_path)
    app.open_lesson("mul_basic")
    n = len(LESSONS["mul_basic"])
    app.draw()
    for i in range(n - 1):
        app.click(LESSON_PRIMARY.center)
        assert app.scene == "learn"
        assert app.lesson_index == i + 1
        assert app.lesson_t == 0.0
    # 最后一步：按钮变成“学完了，开始练习 →”
    app.click(LESSON_PRIMARY.center)
    assert app.scene == "play"
    assert app.session is not None and len(app.session.questions) == 5
    assert app.feedback == "idle"
    # 未作答时点击提交按钮不会计入尝试次数
    app.click(pygame.Rect(PRIMARY_RECT).center)
    assert app.session.current_record.attempts == 0


def test_lesson_prev_replay_goto_and_hotspots(tmp_path):
    app = make_app(tmp_path)
    app.open_lesson("area")  # 4 步
    app.draw()
    # 第一步“上一步”不可用（不注册热区），点击该位置不会改变步骤
    assert not any(r.x == 892 and r.y == 642 for r, _ in app.hotspots)
    app.click((892 + 84, 642 + 20))
    assert app.lesson_index == 0
    app._lesson_next()
    assert app.lesson_index == 1
    app.draw()
    prev_rect = next(r for r, _ in app.hotspots if r.size == (168, 40) and r.y == 642 and r.x == 892)
    app.click(prev_rect.center)
    assert app.lesson_index == 0
    app._lesson_next()
    assert app.lesson_index == 1
    app.update(0.6)
    assert app.lesson_t > 0.5
    app._lesson_replay()
    assert app.lesson_t == 0.0
    app._lesson_prev()
    assert app.lesson_index == 0
    app._lesson_goto(2)
    assert app.lesson_index == 2
    app.draw()
    # 步骤圆点可点击跳转（当前步骤的圆点不是热区）
    dots = sorted((r for r, _ in app.hotspots if r.w == 30 and r.h == 30 and r.y == 100), key=lambda r: r.x)
    assert len(dots) == 3
    app.click(dots[-1].center)
    assert app.lesson_index == 3


def test_lesson_demo_interaction_and_reset(tmp_path):
    app = make_app(tmp_path)
    app.open_lesson("time24")
    app.update(1.2)
    app.draw()
    before = app.lesson_state["hour"]
    # 点演示区里的「+ 1 小时」按钮：时数 +1
    app.click((532, 645))
    assert app.lesson_state["hour"] == (before + 1) % 24

    # 「长度单位排排队」：点“米”这个单位盒会切换选中项，并让动画从头播放
    app.open_lesson("length")
    app.update(0.8)
    app.draw()
    assert app.lesson_state["sel"] == 0
    app.click((296, 380))
    assert app.lesson_state["sel"] == 1
    assert app.lesson_t == 0.0


def test_skip_lesson_goes_straight_to_practice(tmp_path):
    app = make_app(tmp_path)
    app.open_lesson("mass")
    app.draw()
    app.click(SKIP_LESSON_BTN)
    assert app.scene == "play"
    assert app.level.id == "mass"
    assert app.session is not None and len(app.session.questions) == 5
    # 也支持从学习页返回星球图
    app.go_map()
    app.open_lesson("mass")
    app.draw()
    app.click((96, 39))
    assert app.scene == "map" and app.session is None


def test_learn_keyboard_shortcuts(tmp_path):
    app = make_app(tmp_path)
    app.open_lesson("length")  # 3 步
    n = len(LESSONS["length"])
    for i in range(n - 1):
        app._handle_key(key(pygame.K_RIGHT))
        assert app.scene == "learn" and app.lesson_index == i + 1
    app._handle_key(key(pygame.K_LEFT))
    assert app.lesson_index == n - 2
    app.update(0.5)
    app._handle_key(key(pygame.K_r))
    assert app.lesson_t == 0.0
    for _ in range(n - 1 - app.lesson_index):
        app._handle_key(key(pygame.K_RETURN, "\r"))
    assert app.scene == "learn"
    app._handle_key(key(pygame.K_SPACE, " "))
    assert app.scene == "play"
    # 学习页按 Esc 回到星球图
    app.go_map()
    app.open_lesson("length")
    app._handle_key(key(pygame.K_ESCAPE))
    assert app.scene == "map"


def test_starred_level_button_practices_directly(tmp_path):
    app = make_app(tmp_path)
    # 先把 mul_basic 刷到 3 星
    app.start_level("mul_basic", seed=3)
    for _ in range(5):
        app._submit(app.session.current.answer)
        app._next_or_finish()
    assert app.scene == "result" and app.progress.stars("mul_basic") == 3

    app.go_map()
    app.draw()
    btn = next(r for r, _ in app.hotspots if r.size == (74, 30))
    app.click(btn.center)
    assert app.scene == "play"
    assert app.level.id == "mul_basic"
    # 点卡片其他位置仍然进入「学一学」
    app.go_map()
    app.draw()
    card = next(r for r, _ in app.hotspots if r.w >= 180 and r.h >= 110 and r.top > 100)
    app.click((card.x + 40, card.y + 60))
    assert app.scene == "learn"


def test_result_next_level_opens_lesson(tmp_path):
    app = make_app(tmp_path)
    app.start_level("angle", seed=5)
    for _ in range(5):
        app._submit(app.session.current.answer)
        app._next_or_finish()
    assert app.scene == "result"
    app.draw()
    app.click(NEXT_LEVEL_BTN)
    assert app.scene == "learn"
    assert app.level.id == "perimeter"
    assert app.lesson_index == 0
    assert app.session is None
    # 结算页回车同样进入下一关的「学一学」
    app.start_level("angle", seed=5)
    for _ in range(5):
        app._submit(app.session.current.answer)
        app._next_or_finish()
    app._handle_key(key(pygame.K_RETURN, "\r"))
    assert app.scene == "learn" and app.level.id == "perimeter"


def test_wrong_answer_gives_hint_then_reveals(tmp_path):
    app = make_app(tmp_path)
    app.start_level("division", seed=5)
    q = app.session.current
    wrong = "1" if q.answer != "1" else "2"
    app._choose_option(wrong) if q.kind != "input" else [app._input_key(ch) for ch in str(wrong)]
    app._submit(app._build_response())
    assert app.feedback == "hint"
    assert app.wrong_answer is not None
    assert app.session.current_record.status == "answering"
    assert app.session.score == 0

    app._choose_option(wrong) if q.kind != "input" else [app._input_key(ch) for ch in str(wrong)]
    app._submit(app._build_response())
    assert app.feedback == "revealed"
    assert app.session.current_record.status == "revealed"
    assert app.session.score == 10
    assert app.input_text == q.answer if q.kind == "input" else True

    app._submit(q.answer)  # 已结束的题不再计分
    assert app.session.score == 10


def test_hint_button_does_not_look_like_wrong_answer(tmp_path):
    app = make_app(tmp_path)
    app.start_level("perimeter", seed=5)
    app._use_hint()
    tag, text, _, _ = app._side_text()
    assert tag == "小提示"
    assert text.startswith("小提示：")
    assert app.wrong_answer is None


@pytest.mark.parametrize("level_id", ["mul_basic", "length", "fraction", "direction", "data"])
def test_full_level_by_clicks(tmp_path, level_id):
    app = make_app(tmp_path, seed=7)
    app.start_level(level_id, seed=7)
    app.draw()

    for i in range(5):
        q = app.session.current
        assert app.feedback == "idle"
        assert answer_by_clicking(app, q), f"无法通过点击选出第 {i + 1} 题答案: {q.kind} {q.prompt}"
        app.click(pygame.Rect(PRIMARY_RECT).center)  # 检查答案
        assert app.session.current_record.status == "correct"
        assert app.feedback == "correct"
        assert app.session.score == (i + 1) * 100
        app.click(pygame.Rect(PRIMARY_RECT).center)  # 下一题 / 查看成绩
        if i < 4:
            assert app.scene == "play"
            assert app.session.index == i + 1
            assert app.feedback == "idle"

    assert app.scene == "result"
    assert app.result is not None
    assert app.result.score == 500
    assert app.result_stars == 3
    assert app.progress.stars(level_id) == 3
    assert app.progress.best_score(level_id) == 500
    assert (tmp_path / "progress.json").exists()


def test_second_try_scores_sixty(tmp_path):
    app = make_app(tmp_path)
    app.start_level("calendar", seed=5)
    q = app.session.current
    answer_by_clicking(app, q)
    app._choose_option("错误的选项") if q.kind != "input" else app._clear_input_display()
    if q.kind != "input":
        app._submit(app.selected)
    else:
        for ch in "999":
            app._input_key(ch)
        app._submit(app._build_response())
    assert app.feedback == "hint"
    # 再答一次正确
    app._clear_answer()
    assert answer_by_clicking(app, q)
    app._submit(app._build_response())
    assert app.feedback == "correct"
    assert app.session.current_record.first_try_correct is False
    assert app.session.score == 60


def test_clear_button_resets_selection(tmp_path):
    app = make_app(tmp_path)
    app.start_level("mul_basic", seed=5)
    q = app.session.current
    answer_by_clicking(app, q)
    assert app._build_response() is not None
    app._clear_answer()
    assert app._build_response() is None


def test_answer_keyboard_input(tmp_path):
    app = make_app(tmp_path)
    app.start_level("length", seed=5)
    q = app.session.current
    assert q.kind == "input"
    for ch in q.answer:
        app._handle_key(key(pygame.K_1, ch))
    app._handle_key(key(pygame.K_BACKSPACE, "\b"))
    assert app.input_text == q.answer[:-1]
    app._handle_key(key(pygame.K_RETURN, "\r"))
    assert app.session.current_record.status == "answering"  # 还没答完，不提交
    app._handle_key(key(pygame.K_1, q.answer[-1]))
    app._handle_key(key(pygame.K_RETURN, "\r"))
    assert app.feedback == "correct"
    # Esc 回到星球图
    app._handle_key(key(pygame.K_ESCAPE))
    assert app.scene == "map"


def test_reset_modal_flow(tmp_path):
    app = make_app(tmp_path)
    app.start_level("angle", seed=5)
    for _ in range(5):
        app._submit(app.session.current.answer)
        app._next_or_finish()
    assert app.scene == "result"
    assert app.progress.stars("angle") == 3

    app.go_map()
    app.ask_reset()
    assert app.modal == "reset"
    app.draw()
    assert app.modal == "reset"
    app.click(RESET_CONFIRM_BTN)
    assert app.modal is None
    assert app.progress.stars("angle") == 0
    assert app.progress.total_stars() == 0


def test_sound_toggle_persists(tmp_path):
    app = make_app(tmp_path)
    before = app.progress.sound
    app.toggle_sound()
    assert app.progress.sound is (not before)
    again = make_app(tmp_path)
    assert again.progress.sound is (not before)


def test_back_to_map_button_in_play(tmp_path):
    app = make_app(tmp_path)
    app.start_level("mass", seed=5)
    app.click((96, 39))  # 顶栏“← 星球图”
    assert app.scene == "map"
    assert app.session is None


def test_learn_scene_click_elsewhere_does_not_start_session(tmp_path):
    app = make_app(tmp_path)
    app.open_lesson("data")
    app.draw()
    assert app.session is None
    app.click((440, 550))  # 演示区空白处
    assert app.scene == "learn" and app.session is None


def test_quit_button_on_map_opens_confirm_modal(tmp_path):
    app = make_app(tmp_path)
    assert app.scene == "map"
    app.draw()
    # 右下角“退出游戏”按钮
    quit_rect = pygame.Rect(1136, 670, 112, 36)
    assert any(r == quit_rect for r, _ in app.hotspots)
    app.click(quit_rect.center)
    assert app.modal == "quit"
    assert app._running is True  # 尚未真正退出


def test_quit_modal_confirm_stops_app(tmp_path):
    app = make_app(tmp_path)
    app.ask_quit()
    app.draw()
    app.click(RESET_CONFIRM_BTN)  # 退出确认与重置确认按钮同位
    assert app._running is False


def test_quit_modal_cancel_keeps_running(tmp_path):
    app = make_app(tmp_path)
    app.ask_quit()
    app.draw()
    app.click((530, 436))  # “继续玩”
    assert app.modal is None
    assert app._running is True


def test_escape_on_map_opens_quit_modal(tmp_path):
    app = make_app(tmp_path)
    app._handle_key(key(pygame.K_ESCAPE))
    assert app.modal == "quit"
    app._handle_key(key(pygame.K_ESCAPE))  # 再按 Esc 关闭弹窗
    assert app.modal is None
    assert app._running is True
