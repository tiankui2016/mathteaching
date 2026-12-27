"""答题判定、一局计分与进度存档的单元测试。"""
import json

import pytest

from math_planet.engine import (
    LevelSession,
    ProgressStore,
    is_correct,
    normalize_response,
    stars_for,
)
from math_planet.helpers import make_question
from math_planet.levels import LEVELS


def _q(kind, answer, **kw):
    return make_question("mul_basic", kind, "题目", answer, "t", **kw)


class TestJudge:
    @pytest.mark.parametrize(
        "raw, expected",
        [
            (" 12 ", "12"),
            ("12。", "12."),
            ("＞", ">"),
            ("−3", "-3"),
            ("\u30004\u3000", "4"),
            (None, ""),
        ],
    )
    def test_normalize(self, raw, expected):
        assert normalize_response(raw) == expected

    @pytest.mark.parametrize("got", ["12", "12.0", " 12 ", "12。"])
    def test_numeric_equivalent(self, got):
        assert is_correct(_q("input", "12"), got)

    @pytest.mark.parametrize("got", ["", "abc", "12.5", "12.5.1", "12a", "1/2"])
    def test_numeric_wrong(self, got):
        assert not is_correct(_q("input", "12"), got)

    def test_decimal_answer(self):
        q = _q("input", "3.8", allow_decimal=True)
        assert is_correct(q, "3.8")
        assert is_correct(q, "3.80")
        assert not is_correct(q, "38")

    def test_choice_and_compare(self):
        assert is_correct(_q("choice", "钝角", options=["锐角", "钝角"]), "钝角")
        assert not is_correct(_q("choice", "钝角", options=["锐角", "钝角"]), "锐角")
        assert is_correct(_q("compare", "<"), "<")
        assert not is_correct(_q("compare", "<"), ">")

    def test_shade_counts_cells(self):
        q = _q("shade", "3", visual={"type": "fraction_shade", "parts": 8, "target": 3})
        assert is_correct(q, "3")
        assert not is_correct(q, "2")
        assert q.display_answer() == "3/8"


class TestSession:
    def test_scores_for_three_paths(self):
        qs = [_q("input", "10"), _q("input", "20"), _q("input", "30")]
        s = LevelSession("mul_basic", qs)
        assert s.max_score == 300

        o1 = s.submit("10")  # 一次答对 +100
        assert (o1.correct, o1.revealed, o1.points) == (True, False, 100)
        assert o1.record.first_try_correct

        s.advance()
        o2 = s.submit("99")  # 第一次错，还有一次机会
        assert (o2.correct, o2.finished, o2.points) == (False, False, 0)
        assert s.current_record.status == "answering"
        o2b = s.submit("20")  # 第二次答对 +60
        assert (o2b.correct, o2b.points) == (True, 60)
        assert not o2b.record.first_try_correct
        assert o2b.record.attempts == 2

        s.advance()
        s.submit("1")
        o3 = s.submit("2")  # 两次都错，揭示答案 +10
        assert (o3.correct, o3.revealed, o3.points) == (False, True, 10)
        assert o3.record.status == "revealed"
        assert not s.submit("3").correct  # 已结束后再提交不再得分

        summary = s.summary()
        assert summary.score == 170
        assert summary.first_try_count == 1
        assert summary.stars == stars_for(1, 3) == 1
        assert summary.max_streak == 1
        assert summary.first_try_rate == pytest.approx(1 / 3)

    def test_star_thresholds(self):
        assert stars_for(5, 5) == 3
        assert stars_for(4, 5) == 2
        assert stars_for(3, 5) == 1
        assert stars_for(0, 5) == 1
        assert stars_for(0, 0) == 0

    def test_advance_and_is_last(self):
        qs = [_q("input", "1"), _q("input", "2")]
        s = LevelSession("mul_basic", qs)
        assert not s.is_last
        s.submit("1")
        assert s.advance() is True
        assert s.is_last
        assert s.index == 1
        assert s.current_record.status == "answering"


class TestProgressStore:
    def test_record_and_persist(self, tmp_path):
        path = tmp_path / "progress.json"
        store = ProgressStore(path)
        assert store.total_stars() == 0
        assert store.recommended_level_id() == LEVELS[0].id

        qs = [_q("input", str(i)) for i in range(5)]
        s = LevelSession("mul_basic", qs)
        for i in range(5):
            s.submit(str(i))
            if not s.is_last:
                s.advance()
        store.record_level(s.summary())
        assert store.stars("mul_basic") == 3
        assert store.best_score("mul_basic") == 500
        assert store.plays("mul_basic") == 1
        assert store.completed_count() == 1
        assert store.recommended_level_id() == LEVELS[1].id

        again = ProgressStore(path)
        again.load()
        assert again.stars("mul_basic") == 3
        assert again.best_score("mul_basic") == 500

        # 更差的成绩不覆盖最佳成绩与星级
        s2 = LevelSession("mul_basic", qs)
        s2.submit("999")
        s2.submit("999")
        for i in range(1, 5):
            s2.advance()
            s2.submit(str(i))
        store.record_level(s2.summary())
        assert store.best_score("mul_basic") == 500
        assert store.stars("mul_basic") == 3
        assert store.plays("mul_basic") == 2

    def test_corrupt_file_falls_back(self, tmp_path):
        path = tmp_path / "progress.json"
        path.write_text("{not json", encoding="utf-8")
        store = ProgressStore(path)
        assert store.total_stars() == 0
        assert store.sound is True
        # 存档被写坏时不应崩溃；重新保存后可以正常读回
        store.toggle_sound()
        assert ProgressStore(path).sound is False

    def test_reset_and_sound(self, tmp_path):
        store = ProgressStore(tmp_path / "p.json")
        store.toggle_sound()
        assert store.sound is False
        store.reset()
        assert store.total_stars() == 0
        data = json.loads((tmp_path / "p.json").read_text(encoding="utf-8"))
        assert data["levels"] == {}

    def test_best_stars_kept_when_replaying(self, tmp_path):
        store = ProgressStore(tmp_path / "p.json")
        qs = [_q("input", "1")] * 5
        s = LevelSession("length", qs)
        for i in range(5):
            s.submit("1")
            if not s.is_last:
                s.advance()
        store.record_level(s.summary())
        assert store.stars("length") == 3
