"""三年级下册 8 个知识星球的题目生成器（每个函数返回一道新题）。"""
from __future__ import annotations

import calendar
import random
from datetime import date

from .helpers import (
    fmt_span,
    fraction_options,
    is_leap_year,
    make_question,
    numeric_options,
    pick,
    shuffled_options,
)
from .models import Question


def _eq(text: str, caption: str = "") -> dict:
    return {"type": "equation", "text": text, "caption": caption}


def _dec1(t10: int) -> str:
    """整数十分位 -> 总是保留一位小数的文本，如 62 -> '6.2'。"""
    return f"{t10 // 10}.{t10 % 10}"


def _dec_ans(t10: int) -> str:
    """答案：整十时去掉末尾 .0，如 120 -> '12'，124 -> '12.4'。"""
    if t10 % 10 == 0:
        return str(t10 // 10)
    return f"{t10 // 10}.{t10 % 10}"


# ============================================================================
# 9. 年月日星球
# ============================================================================
def cal_days_in_month(rng: random.Random, lid: str) -> Question:
    year = pick(rng, [2023, 2024, 2025, 2026, 2027, 2028, 2030])
    month = rng.randint(1, 12)
    days = calendar.monthrange(year, month)[1]
    leap = is_leap_year(year)
    if days == 31:
        why = f"{month} 月是大月，有 31 天"
    elif days == 30:
        why = f"{month} 月是小月，有 30 天"
    else:
        why = f"{year} 年是{'闰' if leap else '平'}年，二月有 {days} 天"
    return make_question(
        lid, "input", f"{year} 年 {month} 月有多少天？", days, "cal_days_in_month", unit="天",
        hint="先判断这一年是平年还是闰年，再看这个月是大月、小月还是二月。",
        explanation=f"{why}。",
        visual={"type": "calendar", "year": year, "month": month, "days": days},
    )


def cal_big_or_small(rng: random.Random, lid: str) -> Question:
    big = [1, 3, 5, 7, 8, 10, 12]
    small = [4, 6, 9, 11]
    if rng.random() < 0.5:
        answer_month = pick(rng, small)
        wrongs = rng.sample(big, 3)
        ask = "小月"
    else:
        answer_month = pick(rng, big)
        wrongs = rng.sample(small, 3)
        ask = "大月"
    correct = f"{answer_month} 月"
    opts = shuffled_options(correct, [f"{m} 月" for m in wrongs], rng)
    return make_question(
        lid, "choice", f"下面哪个月是{ask}？", correct, "cal_big_or_small",
        options=opts,
        hint="大月有 31 天：1、3、5、7、8、10、12 月；小月有 30 天：4、6、9、11 月。",
        explanation=f"{answer_month} 月是{ask}，有 {31 if ask == '大月' else 30} 天。",
    )


def cal_leap_year(rng: random.Random, lid: str) -> Question:
    leap_years = [2016, 2020, 2024, 2028, 2032, 2036, 2040, 2044]
    leap = pick(rng, leap_years)
    candidates = [y for y in range(2015, 2046) if not is_leap_year(y)]
    wrongs = rng.sample(candidates, 3)
    correct = f"{leap} 年"
    opts = shuffled_options(correct, [f"{y} 年" for y in wrongs], rng)
    return make_question(
        lid, "choice", "下面哪一年是闰年？", correct, "cal_leap_year",
        options=opts,
        hint="公历年份是 4 的倍数的一般是闰年；整百年份要是 400 的倍数才是闰年。",
        explanation=f"{leap}÷4 没有余数，所以 {leap} 年是闰年，这一年的二月有 29 天。",
    )


def cal_year_days(rng: random.Random, lid: str) -> Question:
    leap = rng.random() < 0.5
    ans = 366 if leap else 365
    return make_question(
        lid, "input", f"{'闰' if leap else '平'}年全年有多少天？", ans, "cal_year_days", unit="天",
        hint="平年全年 365 天，闰年全年 366 天。",
        explanation=f"{'闰年二月有 29 天，全年 366 天' if leap else '平年二月有 28 天，全年 365 天'}。",
        visual=_eq(f"{'闰' if leap else '平'}年 = ？天"),
    )


def cal_month_counts(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.5:
        ask, ans, hint = "大月", 7, "大月是 1、3、5、7、8、10、12 月。"
        expl = "一年中，1、3、5、7、8、10、12 月是大月，共 7 个。"
    else:
        ask, ans, hint = "小月", 4, "小月是 4、6、9、11 月。"
        expl = "一年中，4、6、9、11 月是小月，共 4 个。"
    return make_question(
        lid, "input", f"一年中有几个月是{ask}？", ans, "cal_month_counts", unit="个",
        hint=hint, explanation=expl, visual=_eq(f"一年有 12 个月，其中{ask}有 ？个"),
    )


def cal_date_diff(rng: random.Random, lid: str) -> Question:
    pool = [
        (date(2025, 9, 30), date(2025, 10, 5)),
        (date(2025, 7, 15), date(2025, 7, 20)),
        (date(2025, 10, 1), date(2025, 10, 7)),
        (date(2025, 5, 28), date(2025, 6, 2)),
        (date(2025, 8, 29), date(2025, 9, 3)),
        (date(2025, 6, 29), date(2025, 7, 2)),
        (date(2025, 4, 28), date(2025, 5, 3)),
    ]
    start, end = pick(rng, pool)
    days = (end - start).days + 1
    s_text = f"{start.month} 月 {start.day} 日"
    e_text = f"{end.month} 月 {end.day} 日"
    return make_question(
        lid, "input", f"小明 {s_text} 出发，{e_text} 返回，一共用了多少天？", days, "cal_date_diff", unit="天",
        hint="出发的当天和返回的当天都要算进去。",
        explanation=f"从 {s_text} 到 {e_text} 相隔 {(end - start).days} 天，再加上出发当天，一共 {days} 天。",
        visual=_eq(f"{s_text} 出发 → {e_text} 返回", "出发日和返回日都要算"),
    )


def cal_weeks(rng: random.Random, lid: str) -> Question:
    total = 366 if rng.random() < 0.5 else 365
    q, r = divmod(total, 7)
    correct = f"{q} 个星期零 {r} 天"
    wrongs = [f"{q} 个星期零 {r + 1} 天", f"{q - 1} 个星期零 {r + 2} 天", f"{q + 1} 个星期零 {r} 天"]
    opts = shuffled_options(correct, wrongs, rng)
    year_word = "闰年" if total == 366 else "平年"
    return make_question(
        lid, "choice", f"{year_word}全年有 {total} 天，合几个星期零几天？", correct, "cal_weeks",
        options=opts,
        hint="一个星期有 7 天。先想 52×7 等于多少，再看得数里还剩几天。",
        explanation=f"52×7=364，{total}−364={r}，所以合 {q} 个星期零 {r} 天。",
        visual=_eq(f"{total} 天 = ？个星期零 ？天", "1 个星期 = 7 天"),
    )


# ============================================================================
# 10. 乘法进阶
# ============================================================================
def mul2_ten(rng: random.Random, lid: str) -> Question:
    mode = pick(rng, ["ten", "hundred", "thousand"])
    if mode == "ten":
        n = rng.randint(12, 89)
        ans = n * 10
        prompt = f"口算：{n} × 10 = ？"
        expl = f"{n} 个十是 {ans}，所以 {n}×10={ans}。"
        text = f"{n} × 10 = ？"
    elif mode == "hundred":
        n = rng.randint(12, 89)
        ans = n * 100
        prompt = f"口算：{n} × 100 = ？"
        expl = f"在 {n} 的末尾添 2 个 0，得 {ans}。"
        text = f"{n} × 100 = ？"
    else:
        n = rng.randint(2, 9)
        ans = n * 1000
        prompt = f"口算：{n} × 1000 = ？"
        expl = f"在 {n} 的末尾添 3 个 0，得 {ans}。"
        text = f"{n} × 1000 = ？"
    return make_question(
        lid, "input", prompt, ans, "mul2_ten",
        hint="乘 10 在末尾添 1 个 0，乘 100 添 2 个 0，乘 1000 添 3 个 0。",
        explanation=expl, visual=_eq(text),
    )


def mul2_two(rng: random.Random, lid: str) -> Question:
    a = rng.randint(12, 44)
    b = rng.randint(13, 24)
    if b % 10 == 0:
        b += 1
    ans = a * b
    ones, tens = b % 10, b // 10
    p1, p2 = a * ones, a * tens * 10
    return make_question(
        lid, "input", f"用竖式计算：{a} × {b} = ？", ans, "mul2_two",
        hint=f"先用 {b} 个位上的 {ones} 乘 {a}，再用十位上的 {tens} 乘 {a}，最后把两次的积相加。",
        explanation=f"{a}×{ones}={p1}，{a}×{tens * 10}={p2}，{p1}+{p2}={ans}。",
        visual=_eq(f"{a} × {b} = ？", "用十位上的数去乘，积的末位要和十位对齐"),
    )


def mul2_big(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.35:
        a = rng.randint(38, 86)
        b = rng.randint(2, 9) * 10
        ans = a * b
        expl = f"{a}×{b // 10}={a * (b // 10)}，再在末尾添 1 个 0，得 {ans}。"
        hint = f"先算 {a}×{b // 10}，再在积的末尾添 1 个 0。"
    else:
        a = rng.randint(36, 78)
        b = rng.choice([36, 38, 42, 46, 47, 54, 56, 58, 64, 67, 76])
        ans = a * b
        ones, tens = b % 10, b // 10
        p1, p2 = a * ones, a * tens * 10
        expl = f"{a}×{ones}={p1}，{a}×{tens * 10}={p2}，{p1}+{p2}={ans}。"
        hint = "先用个位乘，再用十位乘；十位乘得的积末位要和十位对齐。"
    return make_question(
        lid, "input", f"用竖式计算：{a} × {b} = ？", ans, "mul2_big",
        hint=hint, explanation=expl, visual=_eq(f"{a} × {b} = ？"),
    )


def mul2_lunch(rng: random.Random, lid: str) -> Question:
    a = pick(rng, [88, 95, 96, 98, 99])
    b = rng.randint(22, 48)
    ans = a * b
    return make_question(
        lid, "input", f"学校有 {b} 名同学在学校吃午餐，每人交餐费 {a} 元。一共要交多少元？", ans, "mul2_lunch",
        unit="元",
        hint="总价 = 单价 × 人数。可以先估算，再列竖式精确计算。",
        explanation=f"{a}×{b}={ans}（元）。把 {a} 看成整十数估算，结果大约比实际多一些或少一些。",
        visual=_eq(f"{a} 元/人 × {b} 人 = ？元"),
    )


def mul2_boxes(rng: random.Random, lid: str) -> Question:
    a = rng.randint(12, 36)
    b = rng.randint(13, 35)
    ans = a * b
    return make_question(
        lid, "input", f"每箱有 {a} 瓶酸奶，学校订了 {b} 箱。一共有多少瓶酸奶？", ans, "mul2_boxes",
        unit="瓶",
        hint="每箱瓶数 × 箱数 = 总瓶数。",
        explanation=f"{a}×{b}={ans}（瓶）。",
        visual=_eq(f"{a} 瓶/箱 × {b} 箱 = ？瓶"),
    )


def mul2_estimate(rng: random.Random, lid: str) -> Question:
    a = pick(rng, [29, 31, 38, 42, 48, 49, 51, 58, 59, 62, 68, 71, 79, 81, 89])
    b = pick(rng, [19, 21, 22, 29, 31, 32, 39, 41, 42, 51])
    ra = ((a + 5) // 10) * 10
    rb = ((b + 5) // 10) * 10
    ans = ra * rb
    actual = a * b
    wrongs = [actual, ra * b, a * rb, (ra + 10) * rb]
    opts = numeric_options(ans, rng, wrongs)
    return make_question(
        lid, "choice", f"估算：{a} × {b} 大约是多少？把 {a} 看作 {ra}，把 {b} 看作 {rb}。", ans, "mul2_estimate",
        options=opts,
        hint="把两个因数分别看成最接近的整十数，再相乘。",
        explanation=f"{ra}×{rb}={ans}，所以 {a}×{b} 大约是 {ans}。",
        visual=_eq(f"{a} × {b} ≈ ？", f"把 {a} 看作 {ra}，把 {b} 看作 {rb}"),
    )


def mul2_compare(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.3:
        a = pick(rng, [20, 30, 40, 50, 60])
        b = pick(rng, [20, 30, 40, 50])
        c = a * b
        left_text, left = f"{a} × {b}", c
    else:
        a = rng.randint(12, 36)
        b = rng.randint(3, 9)
        left = a * b
        left_text = f"{a} × {b}"
    right = left + pick(rng, [0, 10, -10, 20, -20, 30, -30, 5, -5])
    right = max(1, right)
    rel = ">" if left > right else ("<" if left < right else "=")
    return make_question(
        lid, "compare", f"在 ○ 里填上 >、< 或 =：{left_text} ○ {right}", rel, "mul2_compare",
        hint="先算出左边的积，再和右边的数比较。",
        explanation=f"{left_text}={left}，{left} {rel} {right}，所以填“{rel}”。",
        visual=_eq(f"{left_text} ○ {right}"),
    )


def mul2_missing(rng: random.Random, lid: str) -> Question:
    factor = pick(rng, [10, 20, 30, 40, 50, 60, 100])
    k = rng.randint(2, 9)
    prod = factor * k
    return make_question(
        lid, "input", f"（ ）× {factor} = {prod}", k, "mul2_missing",
        hint="积 ÷ 已知的因数 = 另一个因数。",
        explanation=f"{prod}÷{factor}={k}，所以括号里填 {k}。",
        visual=_eq(f"？ × {factor} = {prod}"),
    )


# ============================================================================
# 11. 质量码头
# ============================================================================
def mass_t_to_kg(rng: random.Random, lid: str) -> Question:
    n = rng.randint(2, 9)
    return make_question(
        lid, "input", f"{n} 吨 =（ ）千克", n * 1000, "mass_t_to_kg", unit="千克",
        hint="1 吨 = 1000 千克。",
        explanation=f"{n} 吨就是 {n} 个 1000 千克：{n}×1000={n * 1000}（千克）。",
        visual=_eq(f"{n} 吨 = ？千克"),
    )


def mass_kg_to_t(rng: random.Random, lid: str) -> Question:
    n = rng.randint(2, 9)
    return make_question(
        lid, "input", f"{n * 1000} 千克 =（ ）吨", n, "mass_kg_to_t", unit="吨",
        hint="1000 千克 = 1 吨。",
        explanation=f"{n * 1000} 千克里面有 {n} 个 1000 千克，所以是 {n} 吨。",
        visual=_eq(f"{n * 1000} 千克 = ？吨"),
    )


def mass_mixed(rng: random.Random, lid: str) -> Question:
    t = rng.randint(2, 6)
    kg = pick(rng, [100, 200, 300, 400, 500, 600, 700, 800])
    ans = t * 1000 + kg
    return make_question(
        lid, "input", f"{t} 吨 {kg} 千克 =（ ）千克", ans, "mass_mixed", unit="千克",
        hint="先把吨数乘 1000 换算成千克，再加上后面的千克数。",
        explanation=f"{t} 吨 = {t * 1000} 千克，{t * 1000}+{kg}={ans}（千克）。",
        visual=_eq(f"{t} 吨 {kg} 千克 = ？千克"),
    )


def mass_arithmetic(rng: random.Random, lid: str) -> Question:
    mode = pick(rng, ["sub", "add", "sub2"])
    if mode == "sub":
        a = pick(rng, [200, 400, 600, 800])
        expr, ans = f"1 吨 − {a} 千克", 1000 - a
        expl = f"1 吨 = 1000 千克，1000−{a}={ans}（千克）。"
    elif mode == "add":
        t = rng.randint(2, 5)
        a = pick(rng, [100, 200, 300, 500, 700, 800])
        expr, ans = f"{t} 吨 + {a} 千克", t * 1000 + a
        expl = f"{t} 吨 = {t * 1000} 千克，{t * 1000}+{a}={ans}（千克）。"
    else:
        t = rng.randint(3, 6)
        a = pick(rng, [500, 600, 800, 900, 1200, 1500])
        expr, ans = f"{t} 吨 − {a} 千克", t * 1000 - a
        expl = f"{t} 吨 = {t * 1000} 千克，{t * 1000}−{a}={ans}（千克）。"
    return make_question(
        lid, "input", f"计算：{expr} =（ ）千克", ans, "mass_arithmetic", unit="千克",
        hint="不同单位的质量不能直接相加减，先把吨换算成千克。",
        explanation=expl, visual=_eq(f"{expr} = ？千克"),
    )


def mass_unit_choice(rng: random.Random, lid: str) -> Question:
    pool = [
        ("一头大象约重 4", "吨", ["克", "千克", "吨"]),
        ("一个鸡蛋约重 50", "克", ["克", "千克", "吨"]),
        ("一袋大米约重 25", "千克", ["克", "千克", "吨"]),
        ("一辆卡车能载货 8", "吨", ["克", "千克", "吨"]),
        ("一名三年级学生约重 32", "千克", ["克", "千克", "吨"]),
        ("一个苹果约重 200", "克", ["克", "千克", "吨"]),
        ("一头牛约重 500", "千克", ["克", "千克", "吨"]),
    ]
    obj, unit, opts = pick(rng, pool)
    opts = list(opts)
    rng.shuffle(opts)
    return make_question(
        lid, "choice", f"在括号里填上合适的质量单位：{obj}（ ）。", unit, "mass_unit_choice",
        options=opts,
        hint="计量很轻的物体用克，一般物体用千克，很重的物体用吨。",
        explanation=f"{obj} {unit}，填“{unit}”比较合适。",
        visual=_eq(f"{obj}（ ）"),
    )


def mass_compare(rng: random.Random, lid: str) -> Question:
    kind = pick(rng, ["t_kg", "kg_t", "kg_g"])
    if kind == "t_kg":
        t = rng.randint(2, 6)
        kg = pick(rng, [t * 1000, t * 1000 - 500, t * 1000 + 500])
        left, right = f"{t} 吨", f"{kg} 千克"
        lv, rv, unit = t * 1000, kg, "千克"
    elif kind == "kg_t":
        t = rng.randint(3, 6)
        kg = pick(rng, [t * 1000 - 500, t * 1000, t * 1000 + 500])
        left, right = f"{kg} 千克", f"{t} 吨"
        lv, rv, unit = kg, t * 1000, "千克"
    else:
        kg = rng.randint(2, 5)
        g = pick(rng, [kg * 1000, kg * 1000 - 200, kg * 1000 + 200])
        left, right = f"{kg} 千克", f"{g} 克"
        lv, rv, unit = kg * 1000, g, "克"
    rel = ">" if lv > rv else ("<" if lv < rv else "=")
    return make_question(
        lid, "compare", f"在 ○ 里填上 >、< 或 =：{left} ○ {right}", rel, "mass_compare",
        hint="先把两边换算成相同的质量单位，再比较大小。",
        explanation=f"统一成{unit}：左边是 {lv} {unit}，右边是 {rv} {unit}，所以填“{rel}”。",
        visual=_eq(f"{left} ○ {right}"),
    )


def mass_how_many(rng: random.Random, lid: str) -> Question:
    bag = pick(rng, [20, 25, 50, 100, 200])
    ans = 1000 // bag
    return make_question(
        lid, "input", f"每袋重 {bag} 千克，多少袋正好重 1 吨？", ans, "mass_how_many", unit="袋",
        hint="1 吨 = 1000 千克，看 1000 里面有几个这样的袋重。",
        explanation=f"1 吨 = 1000 千克，1000÷{bag}={ans}（袋）。",
        visual=_eq(f"1 吨 = 1000 千克，每袋 {bag} 千克，？袋"),
    )


def mass_word(rng: random.Random, lid: str) -> Question:
    t = rng.randint(3, 6)
    used = pick(rng, [500, 600, 700, 800, 900, 1200, 1500])
    ans = t * 1000 - used
    return make_question(
        lid, "input", f"食堂运来 {t} 吨大米，吃掉了 {used} 千克。还剩多少千克？", ans, "mass_word", unit="千克",
        hint="先把吨换算成千克，再相减。",
        explanation=f"{t} 吨 = {t * 1000} 千克，{t * 1000}−{used}={ans}（千克）。",
        visual=_eq(f"{t} 吨 − {used} 千克 = ？千克"),
    )


# ============================================================================
# 12. 面积工坊
# ============================================================================
def area_count_squares(rng: random.Random, lid: str) -> Question:
    rows = rng.randint(3, 6)
    cols = rng.randint(4, 8)
    ans = rows * cols
    return make_question(
        lid, "input", "每个小方格表示 1 平方厘米，这个图形的面积是多少平方厘米？", ans, "area_count_squares",
        unit="平方厘米",
        hint="每行有几个小方格？一共有几行？用乘法算一算。",
        explanation=f"每行 {cols} 个，有 {rows} 行，{cols}×{rows}={ans}（平方厘米）。",
        visual={"type": "grid", "rows": rows, "cols": cols, "caption": "每个小方格表示 1 平方厘米"},
    )


def area_rect(rng: random.Random, lid: str) -> Question:
    a = rng.randint(6, 20)
    b = rng.randint(3, a - 2)
    ans = a * b
    return make_question(
        lid, "input", f"一块长方形玻璃板长 {a} 厘米、宽 {b} 厘米，它的面积是多少平方厘米？", ans, "area_rect",
        unit="平方厘米",
        hint="长方形面积 = 长 × 宽。",
        explanation=f"{a}×{b}={ans}（平方厘米）。",
        visual={"type": "rect", "w": a, "h": b, "unit": "厘米", "label_w": f"长 {a} 厘米", "label_h": f"宽 {b} 厘米", "show_area": True},
    )


def area_square(rng: random.Random, lid: str) -> Question:
    s = rng.randint(4, 15)
    ans = s * s
    return make_question(
        lid, "input", f"一块正方形草坪的边长是 {s} 米，它的面积是多少平方米？", ans, "area_square",
        unit="平方米",
        hint="正方形面积 = 边长 × 边长。",
        explanation=f"{s}×{s}={ans}（平方米）。",
        visual={"type": "rect", "w": s, "h": s, "unit": "米", "label_w": f"边长 {s} 米", "square": True, "show_area": True},
    )


def area_side(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.5:
        s = rng.randint(4, 12)
        area = s * s
        return make_question(
            lid, "input", f"一个正方形的面积是 {area} 平方分米，它的边长是多少分米？", s, "area_side",
            unit="分米",
            hint="哪一个数和自己相乘等于这个面积？", explanation=f"{s}×{s}={area}，所以边长是 {s} 分米。",
            visual=_eq(f"正方形面积 {area} 平方分米，边长 ？分米"),
        )
    a = rng.randint(6, 15)
    b = rng.randint(3, 9)
    area = a * b
    return make_question(
        lid, "input", f"一个长方形的面积是 {area} 平方厘米，长是 {a} 厘米，宽是多少厘米？", b, "area_side",
        unit="厘米",
        hint="用面积除以长，就得到宽。", explanation=f"{area}÷{a}={b}（厘米）。",
        visual=_eq(f"长方形面积 {area} 平方厘米，长 {a} 厘米，宽 ？厘米"),
    )


def area_convert(rng: random.Random, lid: str) -> Question:
    kind = pick(rng, ["m2_dm2", "dm2_cm2", "n_m2_dm2", "n_dm2_cm2", "dm2_to_m2", "cm2_to_dm2", "m2_cm2", "rule"])
    n = rng.randint(2, 9)
    if kind == "rule":
        base_unit, sub_unit = pick(rng, [("平方米", "平方分米"), ("平方分米", "平方厘米")])
        ans = 100
        prompt = f"1 {base_unit} =（ ）{sub_unit}"
        unit = sub_unit
        expl = f"相邻两个面积单位之间的进率是 100，所以 1 {base_unit} = 100 {sub_unit}。"
    elif kind == "m2_dm2":
        ans, prompt, unit = 100, "1 平方米 =（ ）平方分米", "平方分米"
        expl = "1 米 = 10 分米，10×10=100，所以 1 平方米 = 100 平方分米。"
    elif kind == "dm2_cm2":
        ans, prompt, unit = 100, "1 平方分米 =（ ）平方厘米", "平方厘米"
        expl = "1 分米 = 10 厘米，10×10=100，所以 1 平方分米 = 100 平方厘米。"
    elif kind == "n_m2_dm2":
        ans, prompt, unit = n * 100, f"{n} 平方米 =（ ）平方分米", "平方分米"
        expl = f"1 平方米 = 100 平方分米，{n} 平方米就是 {n} 个 100 平方分米，即 {ans} 平方分米。"
    elif kind == "n_dm2_cm2":
        ans, prompt, unit = n * 100, f"{n} 平方分米 =（ ）平方厘米", "平方厘米"
        expl = f"1 平方分米 = 100 平方厘米，{n} 平方分米就是 {n} 个 100 平方厘米，即 {ans} 平方厘米。"
    elif kind == "dm2_to_m2":
        ans, prompt, unit = n, f"{n * 100} 平方分米 =（ ）平方米", "平方米"
        expl = f"100 平方分米 = 1 平方米，{n * 100} 平方分米里面有 {n} 个 100 平方分米。"
    elif kind == "cm2_to_dm2":
        ans, prompt, unit = n, f"{n * 100} 平方厘米 =（ ）平方分米", "平方分米"
        expl = f"100 平方厘米 = 1 平方分米，{n * 100} 平方厘米里面有 {n} 个 100 平方厘米。"
    else:
        m = rng.randint(2, 4)
        ans = m * 10000
        prompt, unit = f"{m} 平方米 =（ ）平方厘米", "平方厘米"
        expl = f"1 平方米 = 100 平方分米 = 10000 平方厘米，{m} 平方米就是 {ans} 平方厘米。"
    return make_question(
        lid, "input", prompt, ans, "area_convert", unit=unit,
        hint="相邻两个面积单位之间的进率是 100：1 平方米 = 100 平方分米，1 平方分米 = 100 平方厘米。",
        explanation=expl, visual=_eq(prompt.replace("（ ）", "？")),
    )


def area_unit_choice(rng: random.Random, lid: str) -> Question:
    pool = [
        ("课桌面的面积约是 24", "平方分米", ["平方厘米", "平方分米", "平方米"]),
        ("教室地面的面积约是 54", "平方米", ["平方厘米", "平方分米", "平方米"]),
        ("一枚 1 元硬币的圆面约是 5", "平方厘米", ["平方厘米", "平方分米", "平方米"]),
        ("数学书封面的面积约是 5", "平方分米", ["平方厘米", "平方分米", "平方米"]),
        ("一张邮票的面积约是 6", "平方厘米", ["平方厘米", "平方分米", "平方米"]),
        ("黑板面的面积约是 4", "平方米", ["平方厘米", "平方分米", "平方米"]),
    ]
    obj, unit, opts = pick(rng, pool)
    opts = list(opts)
    rng.shuffle(opts)
    return make_question(
        lid, "choice", f"在括号里填上合适的面积单位：{obj}（ ）。", unit, "area_unit_choice",
        options=opts,
        hint="联系物体表面的大小想一想：用平方厘米、平方分米还是平方米？",
        explanation=f"{obj} {unit}，填“{unit}”比较合适。",
        visual=_eq(f"{obj}（ ）"),
    )


def area_max(rng: random.Random, lid: str) -> Question:
    p = pick(rng, [16, 20, 24, 28, 32, 36, 40])
    s = p // 4
    ans = s * s
    return make_question(
        lid, "input",
        f"用 {p} 米长的绳子围一块长方形或正方形绿地（长、宽都是整米数），面积最大是多少平方米？",
        ans, "area_max", unit="平方米",
        hint="周长一定时，长和宽越接近，面积越大；围成正方形时面积最大。",
        explanation=f"围成边长 {s} 米的正方形时面积最大：{s}×{s}={ans}（平方米）。",
        visual=_eq(f"周长 {p} 米，面积最大 ？平方米", "长和宽越接近，面积越大"),
    )


def area_paint(rng: random.Random, lid: str) -> Question:
    a = rng.randint(6, 12)
    b = rng.randint(3, 5)
    total = a * b
    c = rng.randint(3, total - 4)
    ans = total - c
    return make_question(
        lid, "input",
        f"一面墙长 {a} 米、宽 {b} 米，墙上有一扇面积是 {c} 平方米的窗户。要粉刷的面积是多少平方米？",
        ans, "area_paint", unit="平方米",
        hint="先求整面墙的面积，再减去窗户的面积。",
        explanation=f"墙的面积：{a}×{b}={total}（平方米）；粉刷面积：{total}−{c}={ans}（平方米）。",
        visual=_eq(f"墙 {a} 米 × {b} 米，窗户 {c} 平方米，粉刷 ？平方米"),
    )


def area_sprinkler(rng: random.Random, lid: str) -> Question:
    speed = pick(rng, [40, 50, 60, 70, 80])
    width = pick(rng, [4, 5, 6, 8, 10])
    minutes = rng.randint(3, 6)
    length = speed * minutes
    ans = length * width
    return make_question(
        lid, "input",
        f"一辆洒水车每分钟行驶 {speed} 米，洒水的宽度是 {width} 米。行驶 {minutes} 分钟，被洒湿的地面面积是多少平方米？",
        ans, "area_sprinkler", unit="平方米",
        hint="先求洒水车行驶的路程（洒湿地面的长），再乘洒水宽度。",
        explanation=f"行驶路程：{speed}×{minutes}={length}（米）；洒水面积：{length}×{width}={ans}（平方米）。",
        visual=_eq(f"{speed} 米/分 × {minutes} 分 × 宽 {width} 米 = ？平方米"),
    )


# ============================================================================
# 13. 分数乐园
# ============================================================================
def frac_identify(rng: random.Random, lid: str) -> Question:
    n = rng.randint(4, 10)
    k = rng.randint(1, n - 1)
    opts = fraction_options(k, n, rng)
    return make_question(
        lid, "choice", "涂色部分是这个图形的几分之几？", f"{k}/{n}", "frac_identify",
        options=opts,
        hint="先数平均分成了几份，再数涂色了几份。分母是总份数，分子是涂色份数。",
        explanation=f"把图形平均分成 {n} 份，涂色部分有 {k} 份，所以是 {k}/{n}。",
        visual={"type": "fraction_bars", "bars": [{"parts": n, "shaded": k}], "join": "", "caption": f"平均分成 {n} 份"},
    )


def frac_shade(rng: random.Random, lid: str) -> Question:
    n = rng.randint(4, 10)
    k = rng.randint(1, n - 1)
    return make_question(
        lid, "shade", f"请在纸条上涂出 {k}/{n}（点击小格涂色，再检查）。", k, "frac_shade",
        hint=f"分母 {n} 表示把纸条平均分成 {n} 份，分子 {k} 表示要涂其中的 {k} 份。",
        explanation=f"平均分成 {n} 份，涂色 {k} 份，涂色部分就是 {k}/{n}。",
        visual={"type": "fraction_shade", "parts": n, "target": k},
    )


def frac_compare_same(rng: random.Random, lid: str) -> Question:
    n = rng.randint(5, 10)
    k1, k2 = rng.sample(range(1, n), 2)
    rel = ">" if k1 > k2 else "<"
    return make_question(
        lid, "compare", f"比一比：{k1}/{n} ○ {k2}/{n}", rel, "frac_compare_same",
        hint="分母相同，分子大的分数比较大。",
        explanation=f"都是平均分成 {n} 份，{max(k1, k2)} 份比 {min(k1, k2)} 份多，所以 {k1}/{n} {rel} {k2}/{n}。",
        visual={"type": "fraction_bars", "bars": [{"parts": n, "shaded": k1}, {"parts": n, "shaded": k2}], "join": "○"},
    )


def frac_compare_unit(rng: random.Random, lid: str) -> Question:
    n1, n2 = rng.sample(range(3, 11), 2)
    rel = ">" if n1 < n2 else "<"
    return make_question(
        lid, "compare", f"比一比：1/{n1} ○ 1/{n2}", rel, "frac_compare_unit",
        hint="分子都是 1，分母越大，每一份反而越小。",
        explanation=f"把同样大的图形平均分的份数越多，每一份越小。{n1} 和 {n2} 中，分母大的分数小，所以填“{rel}”。",
        visual={"type": "fraction_bars", "bars": [{"parts": n1, "shaded": 1}, {"parts": n2, "shaded": 1}], "join": "○"},
    )


def frac_add(rng: random.Random, lid: str) -> Question:
    n = rng.randint(5, 10)
    k1 = rng.randint(1, n - 3)
    k2 = rng.randint(1, n - 1 - k1)
    s = k1 + k2
    opts = fraction_options(s, n, rng)
    return make_question(
        lid, "choice", f"算一算：{k1}/{n} + {k2}/{n} = ？", f"{s}/{n}", "frac_add",
        options=opts,
        hint="同分母分数相加：分母不变，分子相加。",
        explanation=f"分母不变，分子相加：{k1}+{k2}={s}，所以结果是 {s}/{n}。",
        visual={"type": "fraction_bars", "bars": [{"parts": n, "shaded": k1}, {"parts": n, "shaded": k2}], "join": "+"},
    )


def frac_sub(rng: random.Random, lid: str) -> Question:
    n = rng.randint(5, 10)
    k1 = rng.randint(3, n - 1)
    k2 = rng.randint(1, k1 - 1)
    s = k1 - k2
    opts = fraction_options(s, n, rng)
    return make_question(
        lid, "choice", f"算一算：{k1}/{n} − {k2}/{n} = ？", f"{s}/{n}", "frac_sub",
        options=opts,
        hint="同分母分数相减：分母不变，分子相减。",
        explanation=f"分母不变，分子相减：{k1}−{k2}={s}，所以结果是 {s}/{n}。",
        visual={"type": "fraction_bars", "bars": [{"parts": n, "shaded": k1}, {"parts": n, "shaded": k2}], "join": "−"},
    )


def frac_one_minus(rng: random.Random, lid: str) -> Question:
    n = rng.randint(4, 10)
    k = rng.randint(1, n - 1)
    s = n - k
    opts = fraction_options(s, n, rng)
    return make_question(
        lid, "choice", f"算一算：1 − {k}/{n} = ？", f"{s}/{n}", "frac_one_minus",
        options=opts,
        hint=f"把 1 看成 {n}/{n}，再按同分母分数相减。",
        explanation=f"1 = {n}/{n}，{n}/{n} − {k}/{n} = {s}/{n}。",
        visual=_eq(f"1 − {k}/{n} = ？", f"把 1 看成 {n}/{n}"),
    )


def frac_same_num_den(rng: random.Random, lid: str) -> Question:
    n = rng.randint(2, 10)
    opts = shuffled_options("1", [str(n), "0", f"1/{n}"], rng)
    return make_question(
        lid, "choice", f"{n}/{n} 等于（ ）。", "1", "frac_same_num_den",
        options=opts,
        hint=f"把一个图形平均分成 {n} 份，取 {n} 份，就是整个图形。",
        explanation=f"分子和分母相同的分数（0 除外）等于 1，所以 {n}/{n}=1。",
        visual={"type": "fraction_bars", "bars": [{"parts": n, "shaded": n}], "join": "", "caption": f"{n} 份全部涂色"},
    )


# ============================================================================
# 14. 小数商店
# ============================================================================
def dec_tenths_visual(rng: random.Random, lid: str) -> Question:
    k = rng.randint(1, 9)
    correct = f"0.{k}"
    other = 10 - k if 10 - k != k else k - 1
    wrongs = [f"{k}.0", f"1.{k}", f"0.{other}"]
    opts = shuffled_options(correct, wrongs, rng)
    return make_question(
        lid, "choice", "涂色部分用小数表示是多少？", correct, "dec_tenths_visual",
        options=opts,
        hint="把正方形平均分成 10 份，1 份是 1/10，也就是 0.1。",
        explanation=f"平均分成 10 份，1 份是 0.1，{k} 份就是 {k} 个 0.1，也就是 0.{k}。",
        visual={"type": "decimal_bar", "parts": 10, "shaded": k, "caption": "把正方形平均分成 10 份"},
    )


def dec_fraction(rng: random.Random, lid: str) -> Question:
    k = rng.randint(1, 9)
    if rng.random() < 0.5:
        return make_question(
            lid, "input", f"0.{k} 表示（ ）个 0.1。", k, "dec_fraction", unit="个",
            hint="一位小数表示十分之几，0.1 就是 1/10。",
            explanation=f"0.{k} 表示 {k} 个 0.1。",
            visual=_eq(f"0.{k} = ？个 0.1"),
        )
    return make_question(
        lid, "input", f"{k}/10 写成小数是（ ）。", f"0.{k}", "dec_fraction", allow_decimal=True,
        hint="分母是 10 的分数可以写成一位小数，1/10 写成 0.1。",
        explanation=f"{k}/10 表示 {k} 个 0.1，写成小数是 0.{k}。",
        visual=_eq(f"{k}/10 = ？"),
    )


def dec_convert(rng: random.Random, lid: str) -> Question:
    pool = [
        ("5 元 4 角", "元", "5.4", "4 角 = 0.4 元，5 元和 0.4 元合起来是 5.4 元。"),
        ("6 角", "元", "0.6", "6 角 = 6/10 元 = 0.6 元。"),
        ("1 米 7 分米", "米", "1.7", "7 分米 = 0.7 米，合起来是 1.7 米。"),
        ("9 毫米", "厘米", "0.9", "1 厘米 = 10 毫米，9 毫米 = 9/10 厘米 = 0.9 厘米。"),
        ("3 厘米 8 毫米", "厘米", "3.8", "8 毫米 = 0.8 厘米，合起来是 3.8 厘米。"),
        ("1 元 5 角", "元", "1.5", "5 角 = 0.5 元，合起来是 1.5 元。"),
        ("4 分米", "米", "0.4", "1 米 = 10 分米，4 分米 = 4/10 米 = 0.4 米。"),
    ]
    phrase, unit, ans, expl = pick(rng, pool)
    return make_question(
        lid, "input", f"{phrase} =（ ）{unit}", ans, "dec_convert", unit=unit, allow_decimal=True,
        hint="1 元 = 10 角，1 米 = 10 分米，1 厘米 = 10 毫米；不够 1 的部分可以写成零点几。",
        explanation=expl, visual=_eq(f"{phrase} = ？{unit}"),
    )


def dec_compare(rng: random.Random, lid: str) -> Question:
    a = rng.randint(1, 99)
    if rng.random() < 0.2:
        b = a
    else:
        while True:
            b = rng.randint(1, 99)
            if b != a:
                break
    va, vb = _dec1(a), _dec1(b)
    rel = ">" if a > b else ("<" if a < b else "=")
    return make_question(
        lid, "compare", f"比一比：{va} ○ {vb}", rel, "dec_compare",
        hint="先比整数部分，整数部分大的小数就大；整数部分相同，再比小数部分。",
        explanation=f"先比整数部分，再比十分位：{va} {rel} {vb}，所以填“{rel}”。",
        visual=_eq(f"{va} ○ {vb}"),
    )


def dec_add(rng: random.Random, lid: str) -> Question:
    a10 = rng.randint(12, 75)
    b10 = rng.randint(8, 35)
    s = a10 + b10
    ans = _dec_ans(s)
    return make_question(
        lid, "input", f"算一算：{_dec1(a10)} + {_dec1(b10)} = ？", ans, "dec_add", allow_decimal=True,
        hint="列竖式时把小数点对齐，也就是相同数位对齐；从末位加起，满十进一。",
        explanation=f"小数点对齐后相加：{_dec1(a10)}+{_dec1(b10)}={ans}。",
        visual=_eq(f"{_dec1(a10)} + {_dec1(b10)} = ？"),
    )


def dec_sub(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.18:
        k = rng.randint(1, 9)
        ans = f"0.{10 - k}"
        return make_question(
            lid, "input", f"算一算：1 − 0.{k} = ？", ans, "dec_sub", allow_decimal=True,
            hint="1 里面有 10 个 0.1，10 个 0.1 减去几个 0.1。",
            explanation=f"1 = 1.0，1.0 − 0.{k} = {ans}。",
            visual=_eq(f"1 − 0.{k} = ？"),
        )
    a10 = rng.randint(15, 99)
    b10 = rng.randint(2, a10 - 3)
    s = a10 - b10
    ans = _dec_ans(s)
    return make_question(
        lid, "input", f"算一算：{_dec1(a10)} − {_dec1(b10)} = ？", ans, "dec_sub", allow_decimal=True,
        hint="列竖式时把小数点对齐，从末位减起，不够减时从前一位退 1 当 10。",
        explanation=f"小数点对齐后相减：{_dec1(a10)}−{_dec1(b10)}={ans}。",
        visual=_eq(f"{_dec1(a10)} − {_dec1(b10)} = ？"),
    )


def dec_word(rng: random.Random, lid: str) -> Question:
    pool = [
        ("一瓶果汁饮料有 1 升，蕾蕾喝了一些后还剩 0.7 升。她喝了多少升？", "0.3", "升",
         "用原来的 1 升减去剩下的 0.7 升。", "1 − 0.7 = 0.3（升）。", "1 − 0.7 = ？"),
        ("妈妈买一瓶番茄酱 6.2 元和一瓶凉拌醋 5.8 元，一共要付多少元？", "12", "元",
         "把两个价格相加，小数点要对齐。", "6.2 + 5.8 = 12（元）。", "6.2 + 5.8 = ？"),
        ("一本笔记本 2.8 元，一支钢笔 5.6 元，买这两样一共要多少元？", "8.4", "元",
         "把两个价格相加。", "2.8 + 5.6 = 8.4（元）。", "2.8 + 5.6 = ？"),
        ("一根竹竿全长 4.5 米，露出水面 1.6 米，水深多少米？", "2.9", "米",
         "用竹竿全长减去露出水面的部分。", "4.5 − 1.6 = 2.9（米）。", "4.5 − 1.6 = ？"),
        ("爸爸身高 1.8 米，小丽比爸爸矮 0.4 米。小丽身高多少米？", "1.4", "米",
         "比爸爸矮，就用爸爸的身高减去 0.4 米。", "1.8 − 0.4 = 1.4（米）。", "1.8 − 0.4 = ？"),
        ("妈妈买了 2.3 千克苹果和 1.5 千克香蕉，一共多少千克？", "3.8", "千克",
         "把苹果和香蕉的质量相加。", "2.3 + 1.5 = 3.8（千克）。", "2.3 + 1.5 = ？"),
        ("小红有 9.5 元，买文具用去 3.8 元，还剩多少元？", "5.7", "元",
         "用原有的钱减去用去的钱。", "9.5 − 3.8 = 5.7（元）。", "9.5 − 3.8 = ？"),
    ]
    prompt, ans, unit, hint, expl, expr = pick(rng, pool)
    return make_question(
        lid, "input", prompt, ans, "dec_word", unit=unit, allow_decimal=True,
        hint=hint, explanation=expl, visual=_eq(expr, "小数点对齐，再计算"),
    )


def dec_order(rng: random.Random, lid: str) -> Question:
    pool = [
        ("跳远比赛：小明跳了 2.9 米，小刚跳了 3 米，小强跳了 3.2 米。谁跳得最远？",
         ["小明", "小刚", "小强"], "小强", "先比较三个小数的大小，数最大的跳得最远。", "3.2 > 3 > 2.9，所以小强跳得最远。"),
        ("比身高：小红身高 1.4 米，小兰身高 1.5 米，小刚身高 1.3 米。谁最高？",
         ["小红", "小兰", "小刚"], "小兰", "先比较三个小数的大小，数最大的身高最高。", "1.5 > 1.4 > 1.3，所以小兰最高。"),
        ("三名同学跑步，小华用了 12.5 秒，小丽用了 12.8 秒，小军用了 12.3 秒。谁跑得最快？",
         ["小华", "小丽", "小军"], "小军", "路程相同，用的时间越少，跑得越快。", "12.3 < 12.5 < 12.8，小军用的时间最少，所以跑得最快。"),
    ]
    prompt, names, ans, hint, expl = pick(rng, pool)
    opts = list(names)
    rng.shuffle(opts)
    return make_question(
        lid, "choice", prompt, ans, "dec_order",
        options=opts, hint=hint, explanation=expl,
        visual=_eq("小数比较：先比整数部分，再比十分位"),
    )


# ============================================================================
# 15. 方向罗盘
# ============================================================================
DIRS = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
OPPOSITE = {"北": "南", "东北": "西南", "东": "西", "东南": "西北", "南": "北", "西南": "东北", "西": "东", "西北": "东南"}
MAP_CENTER = "学校"
MAP_ITEMS = {
    "北": "公园", "东北": "书店", "东": "超市", "东南": "医院",
    "南": "邮局", "西南": "食堂", "西": "图书馆", "西北": "体育馆",
}


def _map_visual() -> dict:
    return {"type": "map", "center": MAP_CENTER, "items": dict(MAP_ITEMS)}


def dir_map_forward(rng: random.Random, lid: str) -> Question:
    direction = pick(rng, DIRS)
    target = MAP_ITEMS[direction]
    return make_question(
        lid, "compass", f"以{MAP_CENTER}为中心，{target}在学校的什么方向？", direction, "dir_map_forward",
        hint="地图上通常是上北下南、左西右东。先找到学校，再看目标在学校的哪个方向。",
        explanation=f"从{MAP_CENTER}出发，向{direction}方向走就能到达{target}。",
        visual=_map_visual(),
    )


def dir_map_inverse(rng: random.Random, lid: str) -> Question:
    direction = pick(rng, DIRS)
    target = MAP_ITEMS[direction]
    ans = OPPOSITE[direction]
    return make_question(
        lid, "compass", f"{target}在学校的{direction}方向，那么学校在{target}的什么方向？", ans, "dir_map_inverse",
        hint="东与西相对，南与北相对，东北与西南相对，东南与西北相对。",
        explanation=f"{direction}与{ans}相对，所以学校在{target}的{ans}方向。",
        visual=_map_visual(),
    )


def dir_opposite(rng: random.Random, lid: str) -> Question:
    direction = pick(rng, DIRS)
    ans = OPPOSITE[direction]
    return make_question(
        lid, "compass", f"与{direction}相对的方向是什么方向？", ans, "dir_opposite",
        hint="南与北相对，东与西相对；东北与西南相对，东南与西北相对。",
        explanation=f"{direction}的相对方向是{ans}。",
    )


def dir_map_rule(rng: random.Random, lid: str) -> Question:
    correct = "上北下南，左西右东"
    opts = [correct, "上南下北，左东右西", "上东下西，左南右北", "上西下东，左北右南"]
    rng.shuffle(opts)
    return make_question(
        lid, "choice", "地图通常是按什么方向绘制的？", correct, "dir_map_rule",
        options=opts,
        hint="想一想地图上的方向标，箭头向上指的是哪个方向。",
        explanation="地图通常是按“上北、下南、左西、右东”绘制的。",
        visual={"type": "compass"},
    )


def dir_two_step(rng: random.Random, lid: str) -> Question:
    vert = pick(rng, ["北", "南"])
    horiz = pick(rng, ["东", "西"])
    ans = {("北", "东"): "东北", ("北", "西"): "西北", ("南", "东"): "东南", ("南", "西"): "西南"}[(vert, horiz)]
    return make_question(
        lid, "compass",
        f"学校在超市的正{vert}方向，书店在学校的正{horiz}方向。书店在超市的什么方向？",
        ans, "dir_two_step",
        hint="先以超市为中心找到学校，再以学校为中心找书店，把两次的方向合起来想。",
        explanation=f"从超市先向{vert}走到学校，再向{horiz}走到书店，所以书店在超市的{ans}方向。",
    )


def dir_life(rng: random.Random, lid: str) -> Question:
    pool = [
        ("早晨，太阳从哪个方向升起？", "东", "太阳东升西落。", "太阳从东方升起，从西方落下。"),
        ("傍晚，太阳从哪个方向落下？", "西", "太阳东升西落。", "太阳从东方升起，从西方落下。"),
        ("指南针的指针大致指向哪个方向？", "北", "指南针是用来辨别方向的工具。", "指南针的指针大致指向北方。"),
        ("夜晚，北极星所在的方向是哪个方向？", "北", "面对北极星，前面就是北。", "北极星所在的方向是北方。"),
    ]
    prompt, ans, hint, expl = pick(rng, pool)
    return make_question(
        lid, "compass", prompt, ans, "dir_life", hint=hint, explanation=expl,
    )


# ============================================================================
# 16. 数据小站
# ============================================================================
DATA_SETS = [
    ("最喜欢的课外活动", ["唱歌", "舞蹈", "田径", "朗诵", "科普"]),
    ("最爱吃的水果", ["苹果", "香蕉", "葡萄", "西瓜", "草莓"]),
    ("最爱吃的蔬菜", ["黄瓜", "西红柿", "豆角", "冬瓜", "胡萝卜"]),
]


def _dataset(rng: random.Random):
    topic, cats = pick(rng, DATA_SETS)
    vals = rng.sample(range(4, 17), 5)
    visual = {
        "type": "chart",
        "title": f"三（1）班{topic}情况统计图",
        "categories": list(cats),
        "values": list(vals),
        "unit": "人",
    }
    return topic, cats, vals, visual


def data_max(rng: random.Random, lid: str) -> Question:
    topic, cats, vals, visual = _dataset(rng)
    imax = max(range(len(vals)), key=lambda i: vals[i])
    opts = list(cats)
    rng.shuffle(opts)
    return make_question(
        lid, "choice", f"从统计图中看，{topic}人数最多的是哪一项？", cats[imax], "data_max",
        options=opts,
        hint="直条越高，表示的人数越多。",
        explanation=f"“{cats[imax]}”的直条最高，有 {vals[imax]} 人，所以人数最多。",
        visual=visual,
    )


def data_min(rng: random.Random, lid: str) -> Question:
    topic, cats, vals, visual = _dataset(rng)
    imin = min(range(len(vals)), key=lambda i: vals[i])
    opts = list(cats)
    rng.shuffle(opts)
    return make_question(
        lid, "choice", f"从统计图中看，{topic}人数最少的是哪一项？", cats[imin], "data_min",
        options=opts,
        hint="直条越矮，表示的人数越少。",
        explanation=f"“{cats[imin]}”的直条最矮，只有 {vals[imin]} 人，所以人数最少。",
        visual=visual,
    )


def data_total(rng: random.Random, lid: str) -> Question:
    topic, cats, vals, visual = _dataset(rng)
    ans = sum(vals)
    return make_question(
        lid, "input", "根据统计图，一共调查了多少名同学？", ans, "data_total", unit="人",
        hint="把每一项的人数都加起来。",
        explanation=" + ".join(str(v) for v in vals) + f" = {ans}（人）。",
        visual=visual,
    )


def data_diff(rng: random.Random, lid: str) -> Question:
    topic, cats, vals, visual = _dataset(rng)
    imax = max(range(len(vals)), key=lambda i: vals[i])
    imin = min(range(len(vals)), key=lambda i: vals[i])
    ans = vals[imax] - vals[imin]
    return make_question(
        lid, "input", f"喜欢{cats[imax]}的比喜欢{cats[imin]}的多多少人？", ans, "data_diff", unit="人",
        hint="用人数多的减去人数少的。",
        explanation=f"{cats[imax]}有 {vals[imax]} 人，{cats[imin]}有 {vals[imin]} 人，{vals[imax]}−{vals[imin]}={ans}（人）。",
        visual=visual,
    )


def data_sum_two(rng: random.Random, lid: str) -> Question:
    topic, cats, vals, visual = _dataset(rng)
    i, j = sorted(rng.sample(range(len(vals)), 2))
    ans = vals[i] + vals[j]
    return make_question(
        lid, "input", f"喜欢{cats[i]}和喜欢{cats[j]}的一共有多少人？", ans, "data_sum_two", unit="人",
        hint="把这两项的人数相加。",
        explanation=f"{cats[i]}有 {vals[i]} 人，{cats[j]}有 {vals[j]} 人，{vals[i]}+{vals[j]}={ans}（人）。",
        visual=visual,
    )


def data_pair_diff(rng: random.Random, lid: str) -> Question:
    topic, cats, vals, visual = _dataset(rng)
    i, j = rng.sample(range(len(vals)), 2)
    if vals[i] > vals[j]:
        prompt = f"喜欢{cats[i]}的比喜欢{cats[j]}的多多少人？"
    else:
        prompt = f"喜欢{cats[i]}的比喜欢{cats[j]}的少多少人？"
    ans = abs(vals[i] - vals[j])
    return make_question(
        lid, "input", prompt, ans, "data_pair_diff", unit="人",
        hint="先找出这两项各有多少人，再求它们的差。",
        explanation=f"{cats[i]}有 {vals[i]} 人，{cats[j]}有 {vals[j]} 人，{max(vals[i], vals[j])}−{min(vals[i], vals[j])}={ans}（人）。",
        visual=visual,
    )


def data_table(rng: random.Random, lid: str) -> Question:
    labels = ["21～25 千克", "26～30 千克", "31～35 千克", "36～40 千克"]
    vals = rng.sample(range(5, 14), 4)
    imax = max(range(4), key=lambda i: vals[i])
    ans = labels[imax]
    opts = list(labels)
    rng.shuffle(opts)
    visual = {
        "type": "table",
        "title": "三（1）班学生体重情况统计表",
        "unit": "单位：千克",
        "headers": ["体重", "21～25", "26～30", "31～35", "36～40"],
        "rows": [["人数"] + list(vals)],
    }
    return make_question(
        lid, "choice", "从统计表中看，哪个体重范围的人数最多？", ans, "data_table",
        options=opts,
        hint="先比较统计表里每一档的人数，找出最大的那个数。",
        explanation=f"“{ans}”有 {vals[imax]} 人，人数最多。",
        visual=visual,
    )


TEMPLATES_DOWN: dict[str, list] = {
    "calendar": [cal_days_in_month, cal_big_or_small, cal_leap_year, cal_year_days, cal_month_counts, cal_date_diff, cal_weeks],
    "mul_advanced": [mul2_ten, mul2_two, mul2_big, mul2_lunch, mul2_boxes, mul2_estimate, mul2_compare, mul2_missing],
    "mass": [mass_t_to_kg, mass_kg_to_t, mass_mixed, mass_arithmetic, mass_unit_choice, mass_compare, mass_how_many, mass_word],
    "area": [area_count_squares, area_rect, area_square, area_side, area_convert, area_unit_choice, area_max, area_paint, area_sprinkler],
    "fraction": [frac_identify, frac_shade, frac_compare_same, frac_compare_unit, frac_add, frac_sub, frac_one_minus, frac_same_num_den],
    "decimal": [dec_tenths_visual, dec_fraction, dec_convert, dec_compare, dec_add, dec_sub, dec_word, dec_order],
    "direction": [dir_map_forward, dir_map_inverse, dir_opposite, dir_map_rule, dir_two_step, dir_life],
    "data": [data_max, data_min, data_total, data_diff, data_sum_two, data_pair_diff, data_table],
}
