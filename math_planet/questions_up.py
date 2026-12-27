"""三年级上册 8 个知识星球的题目生成器（每个函数返回一道新题）。"""
from __future__ import annotations

import random

from .helpers import (
    fmt_span,
    fraction_options,
    make_question,
    numeric_options,
    pick,
    pick_angle,
    shuffled_options,
    time_str,
)
from .models import Question


def _eq(text: str, caption: str = "") -> dict:
    return {"type": "equation", "text": text, "caption": caption}


# ============================================================================
# 1. 乘法营地
# ============================================================================
def mul_oral_ten(rng: random.Random, lid: str) -> Question:
    a = rng.randint(2, 9)
    tens = rng.randint(2, 9)
    b = tens * 10
    ans = a * b
    return make_question(
        lid, "input", f"口算：{b} × {a} = ？", ans, "mul_oral_ten",
        hint=f"先算 {a}×{tens}，再在末尾添 1 个 0。",
        explanation=f"{b} 是 {tens} 个十，{a}×{tens}={a * tens}，也就是 {a * tens} 个十，所以 {b}×{a}={ans}。",
        visual=_eq(f"{b} × {a} = ？"),
    )


def mul_oral_hundred(rng: random.Random, lid: str) -> Question:
    a = rng.randint(2, 9)
    hundreds = rng.randint(2, 9)
    b = hundreds * 100
    ans = a * b
    return make_question(
        lid, "input", f"口算：{b} × {a} = ？", ans, "mul_oral_hundred",
        hint=f"先算 {a}×{hundreds}，再在末尾添 2 个 0。",
        explanation=f"{b} 是 {hundreds} 个百，{a}×{hundreds}={a * hundreds}，再添 2 个 0，得 {ans}。",
        visual=_eq(f"{b} × {a} = ？"),
    )


def mul_two_digit(rng: random.Random, lid: str) -> Question:
    ones = rng.choice([3, 4, 6, 7, 8, 9])
    tens = rng.randint(1, 4)
    a = tens * 10 + ones
    b = rng.randint(3, 8)
    ans = a * b
    carry = ones * b // 10
    unit_digit = ones * b % 10
    return make_question(
        lid, "input", f"用竖式计算：{a} × {b} = ？", ans, "mul_two_digit",
        hint="从个位乘起，个位满几十就向十位进几。",
        explanation=f"个位：{ones}×{b}={ones * b}，写 {unit_digit} 进 {carry}；十位：{tens}×{b}={tens * b}，再加进位 {carry}，得 {ans}。",
        visual=_eq(f"{a} × {b} = ？"),
    )


def mul_three_digit(rng: random.Random, lid: str) -> Question:
    h = rng.randint(1, 3)
    t = rng.randint(1, 9)
    o = rng.randint(2, 9)
    a = h * 100 + t * 10 + o
    b = rng.randint(2, 6)
    ans = a * b
    return make_question(
        lid, "input", f"用竖式计算：{a} × {b} = ？", ans, "mul_three_digit",
        hint="从个位乘起，哪一位上的积满几十，就向前一位进几。",
        explanation=f"{a}={h * 100}+{t * 10}+{o}，分别乘 {b} 再相加：{h * 100 * b}+{t * 10 * b}+{o * b}={ans}。",
        visual=_eq(f"{a} × {b} = ？", "三位数乘一位数，从个位算起"),
    )


def mul_zero_rule(rng: random.Random, lid: str) -> Question:
    b = rng.randint(2, 9)
    correct = f"0 × {b}"
    options = shuffled_options(correct, [f"0 + {b}", f"{b} − 0", f"{b} × 1"], rng)
    return make_question(
        lid, "choice", "下面哪个算式的结果是 0？", correct, "mul_zero_rule",
        options=options,
        hint="想一想：0 和任何数相乘，得多少？",
        explanation="0 和任何数相乘都得 0；0 加一个数或一个数减 0，结果还是这个数。",
        visual=_eq(f"0 × {b} = ？　　{b} × 0 = ？"),
    )


def mul_estimate(rng: random.Random, lid: str) -> Question:
    a = rng.choice([38, 49, 58, 62, 68, 71, 79, 82, 98])
    b = rng.randint(3, 9)
    rounded = int(round(a / 10.0)) * 10
    est = rounded * b
    actual = a * b
    wrongs = [actual, (rounded - 10) * b, (rounded + 10) * b, rounded + b]
    opts = numeric_options(est, rng, wrongs)
    return make_question(
        lid, "choice", f"估算：{a} × {b} 大约是多少？把 {a} 看作整十数。", est, "mul_estimate",
        options=opts,
        hint="把两位数看成最接近它的整十数，再乘一位数。",
        explanation=f"把 {a} 看作 {rounded}，{rounded}×{b}={est}，所以 {a}×{b} 大约是 {est}。",
        visual=_eq(f"{a} × {b} ≈ ？", f"提示：把 {a} 看作 {rounded}"),
    )


def mul_compare(rng: random.Random, lid: str) -> Question:
    a = rng.randint(12, 48)
    b = rng.randint(3, 8)
    p = a * b
    mode = rng.choice(["equal", "near", "bigger"])
    if mode == "equal":
        right = p
    elif mode == "near":
        right = p + rng.choice([-12, -5, -2, 2, 5, 12])
    else:
        right = p + rng.choice([-30, -20, 20, 30, 50])
    right = max(1, right)
    rel = ">" if p > right else ("<" if p < right else "=")
    return make_question(
        lid, "compare", f"在 ○ 里填上 >、< 或 =：{a} × {b} ○ {right}", rel, "mul_compare",
        hint="先算出左边的积，再和右边的数比较。",
        explanation=f"{a}×{b}={p}，{p} {rel} {right}，所以填“{rel}”。",
        visual=_eq(f"{a} × {b} ○ {right}"),
    )


def mul_word(rng: random.Random, lid: str) -> Question:
    a = rng.randint(24, 68)
    b = rng.randint(3, 8)
    ans = a * b
    return make_question(
        lid, "input", f"学校买来 {b} 箱彩笔，每箱 {a} 支。一共有多少支彩笔？", ans, "mul_word",
        unit="支",
        hint="每箱的支数 × 箱数 = 总支数。",
        explanation=f"求 {b} 个 {a} 是多少，用乘法：{a}×{b}={ans}（支）。",
        visual={"type": "groups", "count": b, "label": f"{a} 支", "caption": f"{b} 箱，每箱 {a} 支"},
    )


# ============================================================================
# 2. 长度侦探
# ============================================================================
def len_km_m(rng: random.Random, lid: str) -> Question:
    n = rng.randint(2, 9)
    if rng.random() < 0.5:
        ans = n * 1000
        return make_question(
            lid, "input", f"{n} 千米 =（ ）米", ans, "len_km_m", unit="米",
            hint="1 千米 = 1000 米。",
            explanation=f"1 千米是 1000 米，{n} 千米是 {n} 个 1000 米，即 {ans} 米。",
            visual=_eq(f"{n} 千米 = ？米"),
        )
    return make_question(
        lid, "input", f"{n * 1000} 米 =（ ）千米", n, "len_km_m", unit="千米",
        hint="1000 米 = 1 千米。",
        explanation=f"{n * 1000} 米里面有 {n} 个 1000 米，所以是 {n} 千米。",
        visual=_eq(f"{n * 1000} 米 = ？千米"),
    )


def len_m_dm_cm(rng: random.Random, lid: str) -> Question:
    n = rng.randint(2, 9)
    kind = rng.choice(["m_dm", "dm_m", "m_cm", "cm_m", "dm_cm", "cm_dm"])
    if kind == "m_dm":
        prompt, ans, unit, text = f"{n} 米 =（ ）分米", n * 10, "分米", f"{n} 米 = ？分米"
    elif kind == "dm_m":
        prompt, ans, unit, text = f"{n * 10} 分米 =（ ）米", n, "米", f"{n * 10} 分米 = ？米"
    elif kind == "m_cm":
        prompt, ans, unit, text = f"{n} 米 =（ ）厘米", n * 100, "厘米", f"{n} 米 = ？厘米"
    elif kind == "cm_m":
        prompt, ans, unit, text = f"{n * 100} 厘米 =（ ）米", n, "米", f"{n * 100} 厘米 = ？米"
    elif kind == "dm_cm":
        prompt, ans, unit, text = f"{n} 分米 =（ ）厘米", n * 10, "厘米", f"{n} 分米 = ？厘米"
    else:
        prompt, ans, unit, text = f"{n * 10} 厘米 =（ ）分米", n, "分米", f"{n * 10} 厘米 = ？分米"
    return make_question(
        lid, "input", prompt, ans, "len_m_dm_cm", unit=unit,
        hint="1 米 = 10 分米，1 分米 = 10 厘米，1 米 = 100 厘米。",
        explanation="相邻的长度单位之间的进率是 10，先想清楚是大单位换小单位，还是小单位换大单位。",
        visual=_eq(text),
    )


def len_cm_mm(rng: random.Random, lid: str) -> Question:
    n = rng.randint(2, 9)
    if rng.random() < 0.5:
        prompt, ans, unit = f"{n} 厘米 =（ ）毫米", n * 10, "毫米"
    else:
        prompt, ans, unit = f"{n * 10} 毫米 =（ ）厘米", n, "厘米"
    return make_question(
        lid, "input", prompt, ans, "len_cm_mm", unit=unit,
        hint="1 厘米 = 10 毫米。",
        explanation=f"1 厘米 = 10 毫米，所以 {prompt.replace('（ ）', str(ans))}。",
        visual=_eq(prompt.replace("（ ）", "？")),
    )


def len_mixed_km(rng: random.Random, lid: str) -> Question:
    km = rng.randint(2, 6)
    m = rng.choice([100, 200, 300, 400, 500, 600, 700, 800])
    ans = km * 1000 + m
    return make_question(
        lid, "input", f"{km} 千米 {m} 米 =（ ）米", ans, "len_mixed_km", unit="米",
        hint="先把千米数乘 1000 换算成米，再加上后面的米数。",
        explanation=f"{km} 千米 = {km * 1000} 米，{km * 1000} + {m} = {ans}（米）。",
        visual=_eq(f"{km} 千米 {m} 米 = ？米"),
    )


def len_unit_choice(rng: random.Random, lid: str) -> Question:
    pool = [
        ("一枚 1 元硬币的厚度约 2", "毫米", ["毫米", "厘米", "分米", "米"]),
        ("教室的门高约 2", "米", ["毫米", "厘米", "分米", "米"]),
        ("课桌高约 7", "分米", ["毫米", "厘米", "分米", "米"]),
        ("数学书厚约 6", "毫米", ["毫米", "厘米", "分米", "米"]),
        ("北京到天津的路程约 120", "千米", ["米", "分米", "厘米", "千米"]),
        ("一根跳绳长约 2", "米", ["毫米", "厘米", "分米", "米"]),
        ("一支新铅笔长约 18", "厘米", ["毫米", "厘米", "分米", "米"]),
        ("操场跑道一圈约 400", "米", ["毫米", "厘米", "分米", "米"]),
    ]
    obj, unit, opts = pick(rng, pool)
    opts = list(opts)
    rng.shuffle(opts)
    return make_question(
        lid, "choice", f"在括号里填上合适的长度单位：{obj}（ ）。", unit, "len_unit_choice",
        options=opts,
        hint="联系生活想一想：这个物体有多长？",
        explanation=f"{obj} {unit}，填“{unit}”比较合适。",
        visual=_eq(f"{obj}（ ）"),
    )


def len_compare(rng: random.Random, lid: str) -> Question:
    kind = rng.choice(["km_m", "m_dm", "dm_cm", "mm_cm"])
    if kind == "km_m":
        k = rng.randint(2, 6)
        m = rng.choice([k * 1000, k * 1000 - 500, k * 1000 + 500])
        left, right = f"{k} 千米", f"{m} 米"
        lv, rv = k * 1000, m
    elif kind == "m_dm":
        m = rng.randint(2, 8)
        d = rng.choice([m * 10, m * 10 - 5, m * 10 + 5])
        left, right = f"{m} 米", f"{d} 分米"
        lv, rv = m * 10, d
    elif kind == "dm_cm":
        d = rng.randint(3, 9)
        c = rng.choice([d * 10, d * 10 - 10, d * 10 + 10])
        left, right = f"{d} 分米", f"{c} 厘米"
        lv, rv = d * 10, c
    else:
        c = rng.randint(2, 9)
        mm = rng.choice([c * 10, c * 10 - 2, c * 10 + 2])
        left, right = f"{mm} 毫米", f"{c} 厘米"
        lv, rv = mm, c * 10
    rel = ">" if lv > rv else ("<" if lv < rv else "=")
    unit_name = {"km_m": "米", "m_dm": "分米", "dm_cm": "厘米", "mm_cm": "毫米"}[kind]
    return make_question(
        lid, "compare", f"在 ○ 里填上 >、< 或 =：{left} ○ {right}", rel, "len_compare",
        hint="先把两边换算成相同的单位，再比较大小。",
        explanation=f"统一成{unit_name}：左边是 {lv} {unit_name}，右边是 {rv} {unit_name}，所以填“{rel}”。",
        visual=_eq(f"{left} ○ {right}"),
    )


def len_word(rng: random.Random, lid: str) -> Question:
    kind = rng.choice(["walk", "track", "rope"])
    if kind == "walk":
        n = rng.randint(2, 6)
        ans = n * 1000
        prompt = f"小明家到学校有 {n} 千米，合多少米？"
        unit = "米"
        hint = "1 千米 = 1000 米。"
        explanation = f"{n}×1000={ans}（米）。"
        text = f"{n} 千米 = ？米"
    elif kind == "track":
        n = rng.randint(2, 5)
        ans = 400 * n
        prompt = f"学校跑道一圈长 400 米，小华跑了 {n} 圈，一共跑了多少米？"
        unit = "米"
        hint = f"一圈 400 米，跑 {n} 圈就是 {n} 个 400 米。"
        explanation = f"400×{n}={ans}（米）。"
        text = f"400 米 × {n} 圈 = ？米"
    else:
        n = rng.randint(2, 9)
        ans = n * 10
        prompt = f"一根彩带长 {n} 米，合多少分米？"
        unit = "分米"
        hint = "1 米 = 10 分米。"
        explanation = f"{n}×10={ans}（分米）。"
        text = f"{n} 米 = ？分米"
    return make_question(
        lid, "input", prompt, ans, "len_word", unit=unit, hint=hint, explanation=explanation,
        visual=_eq(text),
    )


# ============================================================================
# 3. 除法基地
# ============================================================================
def div_oral_ten(rng: random.Random, lid: str) -> Question:
    q = rng.randint(2, 9)
    div = rng.randint(2, 9)
    dividend = q * 10 * div
    return make_question(
        lid, "input", f"口算：{dividend} ÷ {div} = ？", q * 10, "div_oral_ten",
        hint="先想：几个十除以这个数，得几个十？",
        explanation=f"{dividend} 是 {q * div} 个十，{q * div}÷{div}={q}，所以 {dividend}÷{div}={q * 10}。",
        visual=_eq(f"{dividend} ÷ {div} = ？"),
    )


def div_oral_hundred(rng: random.Random, lid: str) -> Question:
    q = rng.randint(2, 6)
    div = rng.randint(2, 6)
    dividend = q * 100 * div
    return make_question(
        lid, "input", f"口算：{dividend} ÷ {div} = ？", q * 100, "div_oral_hundred",
        hint="先想：几个百除以这个数，得几个百？",
        explanation=f"{dividend} 是 {q * div} 个百，{q * div}÷{div}={q}，所以 {dividend}÷{div}={q * 100}。",
        visual=_eq(f"{dividend} ÷ {div} = ？"),
    )


def div_two_digit(rng: random.Random, lid: str) -> Question:
    for _ in range(50):
        div = rng.randint(2, 5)
        tens = rng.randint(1, 4)
        ones = rng.randint(1, 9)
        q = tens * 10 + ones
        dividend = q * div
        if 20 <= dividend <= 99:
            break
    else:
        div, tens, ones = 4, 1, 3
        q, dividend = 13, 52
    return make_question(
        lid, "input", f"用竖式计算：{dividend} ÷ {div} = ？", q, "div_two_digit",
        hint="从十位除起，十位除完后的余数和个位合起来继续除。",
        explanation=(
            f"先算 {tens * 10 * div}÷{div}={tens * 10}，再算 {dividend - tens * 10 * div}÷{div}={ones}，"
            f"合起来是 {q}。验算：{q}×{div}={dividend}。"
        ),
        visual=_eq(f"{dividend} ÷ {div} = ？"),
    )


def div_two_digit_rem(rng: random.Random, lid: str) -> Question:
    while True:
        div = rng.randint(3, 7)
        q = rng.randint(11, 24)
        rem = rng.randint(1, div - 1)
        dividend = q * div + rem
        if 30 <= dividend <= 99:
            break
    correct = f"{q}……{rem}"
    wrongs = [f"{q}……{rem + 1}", f"{q + 1}……{rem}", f"{q - 1}……{rem + 2}"]
    opts = shuffled_options(correct, wrongs, rng)
    return make_question(
        lid, "choice", f"{dividend} ÷ {div} =（ ）", correct, "div_two_digit_rem",
        options=opts,
        hint=f"先想：{div} 乘几最接近 {dividend}，又不超过它？余数一定要比除数小。",
        explanation=f"{div}×{q}={q * div}，{dividend}−{q * div}={rem}，余数 {rem} 比除数 {div} 小，所以商 {q} 余 {rem}。",
        visual=_eq(f"{dividend} ÷ {div} = ？……？"),
    )


def div_three_digit(rng: random.Random, lid: str) -> Question:
    for _ in range(80):
        div = rng.randint(2, 6)
        h = rng.randint(1, 3)
        t = rng.randint(0, 9)
        o = rng.randint(1, 9)
        q = h * 100 + t * 10 + o
        dividend = q * div
        if 300 <= dividend <= 999:
            break
    return make_question(
        lid, "input", f"用竖式计算：{dividend} ÷ {div} = ？", q, "div_three_digit",
        hint="从百位除起，每次除得的余数要和下一位合起来继续除。",
        explanation=f"按竖式从高位除到个位，算出商是 {q}。验算：{q}×{div}={dividend}。",
        visual=_eq(f"{dividend} ÷ {div} = ？"),
    )


def div_zero_quotient(rng: random.Random, lid: str) -> Question:
    pairs = [(612, 3), (618, 6), (630, 6), (720, 4), (840, 6), (840, 7), (306, 3), (612, 6), (840, 4), (630, 7), (816, 4), (540, 5)]
    dividend, div = pick(rng, pairs)
    q = dividend // div
    return make_question(
        lid, "input", f"用竖式计算：{dividend} ÷ {div} = ？", q, "div_zero_quotient",
        hint="商中间或末尾的 0 不能丢！哪一位不够商 1，就在那一位上商 0。",
        explanation=f"从高位除起，{dividend}÷{div}={q}。可以在草稿纸上列竖式，注意商中间或末尾的 0。验算：{q}×{div}={dividend}。",
        visual=_eq(f"{dividend} ÷ {div} = ？", "注意：商中间或末尾的 0 不能漏写"),
    )


def div_remainder_rule(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.5:
        correct = "小"
        opts = shuffled_options(correct, ["大", "相等", "无法确定"], rng)
        return make_question(
            lid, "choice", "在有余数的除法中，余数必须比除数（ ）。", correct, "div_remainder_rule",
            options=opts, hint="余数如果和除数一样大，还可以再分一份。",
            explanation="在有余数的除法中，余数必须比除数小，否则商就小了。",
            visual=_eq("□ ÷ △ = ○ …… ☆　　☆ < △"),
        )
    div = rng.randint(4, 9)
    ans = div - 1
    opts = numeric_options(ans, rng, [div, div - 2, div + 1], lo=1)
    return make_question(
        lid, "choice", f"□ ÷ {div} = 12 …… △，△ 最大是（ ）。", ans, "div_remainder_rule",
        options=opts, hint="余数必须比除数小，余数最大只能是除数减 1。",
        explanation=f"除数是 {div}，余数必须比 {div} 小，所以余数最大是 {div}−1={ans}。",
        visual=_eq(f"□ ÷ {div} = 12 …… △"),
    )


def div_word(rng: random.Random, lid: str) -> Question:
    div = rng.randint(3, 8)
    q = rng.randint(12, 40)
    dividend = div * q
    pool = [
        ("学校买来 {d} 本练习本，平均分给 {b} 个班，每班分多少本？", "本", "总数 ÷ 份数 = 每份数。", f"{dividend}÷{div}={q}（本）。"),
        ("{d} 名同学排队做操，每 {b} 人站成一排，可以站成多少排？", "排", "总人数 ÷ 每排人数 = 排数。", f"{dividend}÷{div}={q}（排）。"),
        ("图书馆把 {d} 本新书平均放在 {b} 个书架上，每个书架放多少本？", "本", "总数 ÷ 份数 = 每份数。", f"{dividend}÷{div}={q}（本）。"),
    ]
    prompt, unit, hint, explanation = pick(rng, pool)
    return make_question(
        lid, "input", prompt.format(d=dividend, b=div), q, "div_word", unit=unit,
        hint=hint, explanation=explanation, visual=_eq(f"{dividend} ÷ {div} = ？"),
    )


# ============================================================================
# 4. 应用题工坊
# ============================================================================
def prob_truck(rng: random.Random, lid: str) -> Question:
    per = rng.randint(18, 36)
    trips = rng.randint(2, 4)
    left = rng.randint(8, 40)
    total = per * trips + left
    return make_question(
        lid, "input",
        f"货车原有 {total} 包书，每车运走 {per} 包，运了 {trips} 车后，还剩多少包？",
        left, "prob_truck", unit="包",
        hint="先算运走了多少包，再用原有的包数减去运走的。",
        explanation=f"运走：{per}×{trips}={per * trips}（包）；还剩：{total}−{per * trips}={left}（包）。",
        visual={"type": "groups", "count": trips, "label": f"{per} 包", "caption": f"原有 {total} 包，运走 {trips} 车"},
    )


def prob_fruit(rng: random.Random, lid: str) -> Question:
    a = rng.randint(30, 80)
    d = rng.randint(6, 25)
    ans = 2 * a + d
    return make_question(
        lid, "input", f"水果店有苹果 {a} 箱，梨比苹果多 {d} 箱。苹果和梨一共有多少箱？", ans, "prob_fruit",
        unit="箱",
        hint="先求梨有多少箱，再把苹果和梨的箱数相加。",
        explanation=f"梨：{a}+{d}={a + d}（箱）；一共：{a}+{a + d}={ans}（箱）。",
        visual=_eq(f"苹果 {a} 箱　梨比苹果多 {d} 箱　一共 ？箱"),
    )


def prob_tv(rng: random.Random, lid: str) -> Question:
    a = rng.randint(4, 18)
    k = rng.randint(3, 6)
    ans = a * (k + 1)
    return make_question(
        lid, "input", f"两辆车上共装了多少台电视机？小车上有 {a} 台，大车上装的是小车的 {k} 倍。", ans, "prob_tv",
        unit="台",
        hint="先求大车上有多少台，再求两辆车一共多少台。",
        explanation=f"大车：{a}×{k}={a * k}（台）；一共：{a}+{a * k}={ans}（台）。",
        visual=_eq(f"小车 {a} 台　大车是小车的 {k} 倍　一共 ？台"),
    )


def prob_mixed_ops(rng: random.Random, lid: str) -> Question:
    kind = pick(rng, ["sub_mul", "add_mul", "paren_mul", "div_add", "mul_add"])
    c = rng.randint(2, 9)
    if kind == "sub_mul":
        b = rng.randint(3, 9)
        prod = b * c
        a = prod + rng.randint(5, 40)
        expr, ans = f"{a} − {b} × {c}", a - prod
        expl = f"先算乘法：{b}×{c}={prod}，再算减法：{a}−{prod}={ans}。"
        hint = "没有括号时，先算乘除，后算加减。"
    elif kind == "add_mul":
        b = rng.randint(11, 19)
        a = b + rng.randint(10, 50)
        ans = a + b * c
        expr = f"{a} + {b} × {c}"
        expl = f"先算乘法：{b}×{c}={b * c}，再算加法：{a}+{b * c}={ans}。"
        hint = "没有括号时，先算乘除，后算加减。"
    elif kind == "paren_mul":
        a = rng.randint(10, 30)
        b = rng.randint(10, 30)
        ans = (a + b) * c
        expr = f"({a} + {b}) × {c}"
        expl = f"先算括号里的：{a}+{b}={a + b}，再算乘法：{a + b}×{c}={ans}。"
        hint = "有小括号的，先算小括号里面的。"
    elif kind == "div_add":
        b = rng.randint(2, 5)
        q = rng.randint(4, 12)
        a = b * q
        c = rng.randint(3, 15)
        ans = q + c
        expr = f"{a} ÷ {b} + {c}"
        expl = f"先算除法：{a}÷{b}={q}，再算加法：{q}+{c}={ans}。"
        hint = "先算除法，再算加法。"
    else:
        a = rng.randint(12, 25)
        b = rng.randint(2, 5)
        c = rng.randint(5, 30)
        ans = a + b * c
        expr = f"{a} + {b} × {c}"
        expl = f"先算乘法：{b}×{c}={b * c}，再算加法：{a}+{b * c}={ans}。"
        hint = "没有括号时，先算乘法，再算加法。"
    return make_question(
        lid, "input", f"先想运算顺序，再计算：{expr} = ？", ans, "prob_mixed_ops",
        hint=hint, explanation=expl, visual=_eq(f"{expr} = ？"),
    )


def prob_clothes(rng: random.Random, lid: str) -> Question:
    a = rng.randint(60, 120)
    d = rng.randint(10, 30)
    k = rng.randint(3, 6)
    pants = a - d
    ans = pants * k
    return make_question(
        lid, "input", f"一件上衣 {a} 元，一条裤子比上衣便宜 {d} 元。买 {k} 条裤子一共要多少元？", ans, "prob_clothes",
        unit="元",
        hint="先求一条裤子多少元，再乘买的条数。",
        explanation=f"裤子：{a}−{d}={pants}（元）；一共：{pants}×{k}={ans}（元）。",
        visual=_eq(f"上衣 {a} 元　裤子便宜 {d} 元　买 {k} 条裤子 ？元"),
    )


def prob_bus(rng: random.Random, lid: str) -> Question:
    get_off = rng.randint(5, 12)
    get_on = rng.randint(6, 15)
    now = rng.randint(30, 50)
    before = now - get_on + get_off
    return make_question(
        lid, "input",
        f"公交车到站后有 {get_off} 人下车，{get_on} 人上车，现在车上有 {now} 人。原来车上有多少人？",
        before, "prob_bus", unit="人",
        hint="倒着想：现在的人数加上下车的人数，再减去上车的人数。",
        explanation=f"倒推：{now}−{get_on}+{get_off}={before}（人）。检验：{before}−{get_off}+{get_on}={now}（人）。",
        visual=_eq(f"？人 −{get_off} 人 +{get_on} 人 = {now} 人"),
    )


def prob_reading(rng: random.Random, lid: str) -> Question:
    a = rng.randint(30, 80)
    d = rng.randint(5, 20)
    ans = a + (a - d)
    return make_question(
        lid, "input", f"小明看一本故事书，已经看了 {a} 页，没看的比已看的少 {d} 页。这本书一共有多少页？", ans, "prob_reading",
        unit="页",
        hint="先求没看的有多少页，再把已看的和没看的加起来。",
        explanation=f"没看：{a}−{d}={a - d}（页）；一共：{a}+{a - d}={ans}（页）。",
        visual=_eq(f"已看 {a} 页　没看比已看少 {d} 页　一共 ？页"),
    )


def prob_cards(rng: random.Random, lid: str) -> Question:
    diff = rng.randint(2, 10) * 2
    b = rng.randint(20, 55)
    a = b + diff
    ans = diff // 2
    return make_question(
        lid, "input",
        f"小明有 {a} 张卡片，小红有 {b} 张卡片。小明给小红多少张后，两人的卡片同样多？",
        ans, "prob_cards", unit="张",
        hint="先求两人相差多少张，再把相差的张数平均分成 2 份，给其中一份。",
        explanation=f"相差：{a}−{b}={diff}（张）；{diff}÷2={ans}（张）。给 {ans} 张后，两人都是 {b + ans} 张。",
        visual=_eq(f"小明 {a} 张　小红 {b} 张　移多补少"),
    )


# ============================================================================
# 5. 角度研究所
# ============================================================================
def ang_classify(rng: random.Random, lid: str) -> Question:
    kind = pick(rng, ["锐角", "直角", "钝角"])
    deg = pick_angle(rng, kind)
    return make_question(
        lid, "choice", "下面这个角是什么角？", kind, "ang_classify",
        options=["锐角", "直角", "钝角"],
        hint="和三角尺上的直角比一比：比直角小是锐角，比直角大是钝角。",
        explanation=f"这个角{'等于' if deg == 90 else ('小于' if deg < 90 else '大于')}直角，所以是{kind}。",
        visual={"type": "angle", "angles": [{"label": "∠1", "deg": deg}]},
    )


def ang_largest(rng: random.Random, lid: str) -> Question:
    degs = rng.sample([30, 45, 55, 65, 80, 100, 115, 130, 145, 155], 3)
    labels = ["∠A", "∠B", "∠C"]
    mx = max(range(3), key=lambda i: degs[i])
    angles = [{"label": labels[i], "deg": degs[i]} for i in range(3)]
    return make_question(
        lid, "choice", "下面三个角中，哪个角最大？", labels[mx], "ang_largest",
        options=labels,
        hint="角的大小与两条边张开的大小有关，开口越大，角越大。",
        explanation=f"{labels[mx]} 的两条边张开得最大，所以 {labels[mx]} 最大。角的大小和边的长短无关。",
        visual={"type": "angle", "angles": angles},
    )


def ang_smallest(rng: random.Random, lid: str) -> Question:
    degs = rng.sample([25, 40, 50, 60, 75, 85, 100, 120, 140, 155], 3)
    labels = ["∠A", "∠B", "∠C"]
    mn = min(range(3), key=lambda i: degs[i])
    angles = [{"label": labels[i], "deg": degs[i]} for i in range(3)]
    return make_question(
        lid, "choice", "下面三个角中，哪个角最小？", labels[mn], "ang_smallest",
        options=labels,
        hint="角的大小与两条边张开的大小有关，开口越小，角越小。",
        explanation=f"{labels[mn]} 的两条边张开得最小，所以 {labels[mn]} 最小。",
        visual={"type": "angle", "angles": angles},
    )


def ang_compare(rng: random.Random, lid: str) -> Question:
    if rng.random() < 0.18:
        d1 = pick(rng, [35, 50, 70, 110, 135])
        d2 = d1
    else:
        while True:
            d1 = pick(rng, [30, 40, 55, 65, 80, 95, 110, 125, 140, 155])
            d2 = pick(rng, [30, 40, 55, 65, 80, 100, 115, 130, 145])
            if d1 != d2:
                break
    rel = ">" if d1 > d2 else ("<" if d1 < d2 else "=")
    return make_question(
        lid, "compare", "比一比：∠A ○ ∠B（填 >、< 或 =）", rel, "ang_compare",
        hint="哪个角的开口更大？如果两个角一样大，就用等号。",
        explanation=f"∠A 与 ∠B 相比，{ {'>': '∠A 的开口更大', '<': '∠B 的开口更大', '=': '两个角一样大'}[rel] }，所以填“{rel}”。",
        visual={"type": "angle", "angles": [{"label": "∠A", "deg": d1}, {"label": "∠B", "deg": d2}]},
    )


def ang_fact_right(rng: random.Random, lid: str) -> Question:
    pool = [
        ("数学书的封面是一个长方形，它的 4 个角都是（ ）。", "数学书的封面是长方形，长方形的四个角都是直角。"),
        ("黑板的表面是一个长方形，它的 4 个角都是（ ）。", "长方形的四个角都是直角。"),
    ]
    prompt, expl = pick(rng, pool)
    return make_question(
        lid, "choice", prompt, "直角", "ang_fact_right",
        options=["直角", "锐角", "钝角"],
        hint="用三角尺上的直角比一比。",
        explanation=expl,
    )


def ang_parts(rng: random.Random, lid: str) -> Question:
    return make_question(
        lid, "choice", "一个角有（ ）个顶点和（ ）条边。", "1 个顶点，2 条边", "ang_parts",
        options=shuffled_options("1 个顶点，2 条边", ["2 个顶点，1 条边", "1 个顶点，1 条边", "2 个顶点，2 条边"], rng),
        hint="想一想画角的过程：先点一个点，再从这点引出两条边。",
        explanation="从一点引出两条边所组成的图形叫做角，这个点是角的顶点，两条边是角的两条边。",
        visual={"type": "angle", "angles": [{"label": "角", "deg": 55}], "caption": "顶点", "show_parts": True},
    )


def ang_vs_right(rng: random.Random, lid: str) -> Question:
    deg = pick(rng, [30, 42, 58, 72, 82, 100, 112, 128, 142, 155])
    correct = "小" if deg < 90 else "大"
    return make_question(
        lid, "choice", "下面这个角比直角（ ）。", correct, "ang_vs_right",
        options=["小", "大", "一样大"],
        hint="把三角尺上的直角顶点和角的顶点重合，一条边重合，看另一条边落在哪里。",
        explanation=f"这个角比直角{'小，是锐角' if deg < 90 else '大，是钝角'}。",
        visual={"type": "angle", "angles": [{"label": "∠1", "deg": deg}]},
    )


# ============================================================================
# 6. 周长建造局
# ============================================================================
def per_rect(rng: random.Random, lid: str) -> Question:
    a = rng.randint(8, 20)
    b = rng.randint(3, a - 2)
    ans = 2 * (a + b)
    return make_question(
        lid, "input", f"一个长方形花坛长 {a} 米、宽 {b} 米，它的周长是多少米？", ans, "per_rect", unit="米",
        hint="长方形周长 =（长 + 宽）× 2。",
        explanation=f"（{a}+{b}）×2={a + b}×2={ans}（米）。",
        visual={"type": "rect", "w": a, "h": b, "unit": "米", "label_w": f"长 {a} 米", "label_h": f"宽 {b} 米"},
    )


def per_square(rng: random.Random, lid: str) -> Question:
    a = rng.randint(4, 15)
    ans = 4 * a
    return make_question(
        lid, "input", f"一块正方形手帕的边长是 {a} 厘米，它的周长是多少厘米？", ans, "per_square", unit="厘米",
        hint="正方形周长 = 边长 × 4。",
        explanation=f"正方形有 4 条同样长的边：{a}×4={ans}（厘米）。",
        visual={"type": "rect", "w": a, "h": a, "unit": "厘米", "label_w": f"边长 {a} 厘米", "square": True},
    )


def per_rect_side(rng: random.Random, lid: str) -> Question:
    b = rng.randint(3, 12)
    a = b + rng.randint(3, 12)
    p = 2 * (a + b)
    return make_question(
        lid, "input", f"一个长方形的周长是 {p} 厘米，长是 {a} 厘米，宽是多少厘米？", b, "per_rect_side", unit="厘米",
        hint="先用周长除以 2，求出一条长和一条宽的和，再减去长。",
        explanation=f"{p}÷2={a + b}（厘米），{a + b}−{a}={b}（厘米）。",
        visual={"type": "rect", "w": a, "h": b, "unit": "厘米", "label_w": f"长 {a} 厘米", "label_h": "宽 ？厘米"},
    )


def per_square_side(rng: random.Random, lid: str) -> Question:
    s = rng.randint(4, 15)
    p = 4 * s
    return make_question(
        lid, "input", f"用一根 {p} 厘米长的铁丝正好围成一个正方形，这个正方形的边长是多少厘米？", s, "per_square_side", unit="厘米",
        hint="正方形的 4 条边一样长，周长 ÷ 4 = 边长。",
        explanation=f"{p}÷4={s}（厘米）。",
        visual={"type": "rect", "w": s, "h": s, "unit": "厘米", "label_w": "边长 ？厘米", "square": True},
    )


def per_fence(rng: random.Random, lid: str) -> Question:
    b = rng.randint(4, 12)
    a = b + rng.randint(4, 16)
    ans = a + 2 * b
    return make_question(
        lid, "input",
        f"一块长方形菜地长 {a} 米、宽 {b} 米，长边靠墙，另外三面围篱笆。篱笆至少长多少米？",
        ans, "per_fence", unit="米",
        hint="长边靠墙，篱笆只需要围一条长和两条宽。",
        explanation=f"{a}+{b}×2={a}+{b * 2}={ans}（米）。",
        visual={"type": "rect", "w": a, "h": b, "unit": "米", "label_w": f"长 {a} 米（靠墙）", "label_h": f"宽 {b} 米", "wall": True},
    )


def per_compare(rng: random.Random, lid: str) -> Question:
    while True:
        s = rng.randint(4, 12)
        b = rng.randint(3, s + 2)
        a = b + rng.randint(2, 12)
        ps, pr = 4 * s, 2 * (a + b)
        if ps != pr:
            break
    correct = "正方形" if ps > pr else "长方形"
    if ps > pr:
        expl = f"正方形：{s}×4={ps}（厘米）；长方形：({a}+{b})×2={pr}（厘米）。{ps}>{pr}，所以正方形的周长更长。"
    else:
        expl = f"正方形：{s}×4={ps}（厘米）；长方形：({a}+{b})×2={pr}（厘米）。{ps}<{pr}，所以长方形的周长更长。"
    return make_question(
        lid, "choice", f"边长 {s} 厘米的正方形和一个长 {a} 厘米、宽 {b} 厘米的长方形，哪个周长更长？", correct, "per_compare",
        options=["正方形", "长方形", "一样长"],
        hint="分别算出两个图形的周长，再比较。",
        explanation=expl,
        visual={"type": "two_rects", "rects": [
            {"w": s, "h": s, "label": "正方形", "sub": f"边长 {s} 厘米"},
            {"w": a, "h": b, "label": "长方形", "sub": f"长 {a} 厘米，宽 {b} 厘米"},
        ]},
    )


def per_run(rng: random.Random, lid: str) -> Question:
    a = rng.randint(50, 110)
    b = rng.randint(20, a - 10)
    ans = 4 * (a + b)
    return make_question(
        lid, "input", f"一个长方形足球场长 {a} 米、宽 {b} 米。小明沿着边线跑了 2 圈，一共跑了多少米？", ans, "per_run", unit="米",
        hint="先算一圈的周长，再乘 2 圈。",
        explanation=f"一圈：({a}+{b})×2={2 * (a + b)}（米）；两圈：{2 * (a + b)}×2={ans}（米）。",
        visual=_eq(f"长 {a} 米　宽 {b} 米　跑 2 圈"),
    )


def per_two_squares(rng: random.Random, lid: str) -> Question:
    s = rng.randint(3, 10)
    ans = 6 * s
    return make_question(
        lid, "input", f"用两个边长都是 {s} 厘米的正方形拼成一个长方形，这个长方形的周长是多少厘米？", ans, "per_two_squares", unit="厘米",
        hint="拼成的长方形长是 2 个边长，宽是 1 个边长；也可以想：两个正方形周长之和减去重合的 2 条边。",
        explanation=f"拼成的长方形长 {2 * s} 厘米、宽 {s} 厘米，周长：({2 * s}+{s})×2={ans}（厘米）。",
        visual={"type": "rect", "w": 2 * s, "h": s, "unit": "厘米", "label_w": f"长 {2 * s} 厘米（{s}+{s}）", "label_h": f"宽 {s} 厘米", "two_squares": True},
    )


# ============================================================================
# 7. 时光钟楼
# ============================================================================
def t24_to24(rng: random.Random, lid: str) -> Question:
    period = pick(rng, ["下午", "晚上"])
    h12 = rng.randint(1, 9) if period == "下午" else rng.randint(1, 9)
    ans = h12 + 12
    return make_question(
        lid, "input", f"{period} {h12} 时用 24 时计时法表示是（ ）时。", ans, "t24_to24", unit="时",
        hint="下午或晚上的时刻，用普通计时法的时数加 12。",
        explanation=f"中午 12 时以后要加 12：{h12}+12={ans}，所以是 {ans} 时。",
        visual={"type": "clock", "h": ans, "m": 0, "caption": f"{period} {h12} 时"},
    )


def t24_to12(rng: random.Random, lid: str) -> Question:
    h24 = pick(rng, [13, 14, 15, 16, 17, 19, 20, 21])
    m = pick(rng, [0, 10, 15, 20, 30, 40, 45])
    period = "下午" if h24 < 18 else "晚上"
    h12 = h24 - 12
    correct = f"{period}{h12}:{m:02d}"
    wrongs = [f"上午{h12}:{m:02d}", f"{period}{h12 + 1 if h12 < 11 else h12 - 1}:{m:02d}", f"{period}{h12}:{(m + 10) % 60:02d}"]
    opts = shuffled_options(correct, wrongs, rng)
    return make_question(
        lid, "choice", f"{h24}:{m:02d} 用普通计时法表示是（ ）。", correct, "t24_to12",
        options=opts,
        hint="24 时计时法的时数如果大于 12，就减去 12，并加上“下午”或“晚上”。",
        explanation=f"{h24}−12={h12}，所以 {h24}:{m:02d} 是{period}{h12}:{m:02d}。",
        visual={"type": "clock", "h": h24, "m": m, "caption": f"{h24}:{m:02d}"},
    )


def _elapsed_prompt(start_total: int, dur: int, who: str = "这节课") -> tuple[str, int, int, int, str]:
    end_total = start_total + dur
    sh, sm = divmod(start_total, 60)
    eh, em = divmod(end_total, 60)
    prompt = f"{who}从 {sh}:{sm:02d} 开始，到 {eh}:{em:02d} 结束。{who}经过了多少分钟？"
    return prompt, sh, sm, eh, em


def _elapsed_explanation(sh: int, sm: int, eh: int, em: int, dur: int) -> str:
    if sm + dur >= 60:
        to_hour = 60 - sm
        rest = dur - to_hour
        return f"分段算：{sh}:{sm:02d} 到 {sh + 1}:00 是 {to_hour} 分钟，再到 {eh}:{em:02d} 是 {rest} 分钟，共 {dur} 分钟。"
    return f"结束和开始在同一小时内，直接算分钟：{em}−{sm}={dur}（分钟）。"


def t24_elapsed_same(rng: random.Random, lid: str) -> Question:
    sh = rng.randint(8, 10)
    sm = pick(rng, [10, 20, 30, 40])
    dur = pick(rng, [35, 40, 45, 50])
    prompt, sh, sm, eh, em = _elapsed_prompt(sh * 60 + sm, dur, "这节课")
    return make_question(
        lid, "input", prompt, dur, "t24_elapsed_same", unit="分钟",
        hint="先看开始和结束时刻，再想经过了多少分钟；可以分段算到整点。",
        explanation=_elapsed_explanation(sh, sm, eh, em, dur),
        visual={"type": "timeline", "start": f"{sh}:{sm:02d}", "end": f"{eh}:{em:02d}", "label": "经过 ？分钟"},
    )


def t24_elapsed_span(rng: random.Random, lid: str) -> Question:
    om = pick(rng, [0, 30])
    cm = pick(rng, [0, 30])
    ch = pick(rng, [20, 21])
    total = (ch * 60 + cm) - (8 * 60 + om)
    correct = fmt_span(total)
    wrongs = [fmt_span(total - 60), fmt_span(total + 30), fmt_span(total - 30), fmt_span(total + 60)]
    opts = shuffled_options(correct, wrongs, rng)
    return make_question(
        lid, "choice", f"社区便民店上午 8:{om:02d} 开门，晚上 {ch}:{cm:02d} 关门。全天营业多长时间？", correct, "t24_elapsed_span",
        options=opts,
        hint="两个时刻都按 24 时计时法来看，再算从开门到关门经过的时间。",
        explanation=f"从 8:{om:02d} 到 {ch}:{cm:02d}，一共经过了 {correct}。",
        visual={"type": "timeline", "start": f"8:{om:02d}", "end": f"{ch}:{cm:02d}", "label": f"营业 ？"},
    )


def t24_clock_read(rng: random.Random, lid: str) -> Question:
    h = rng.randint(1, 12)
    m = pick(rng, [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    correct = time_str(h, m)
    alt_h = 1 if h == 12 else h + 1
    wrongs = [time_str(alt_h, m), time_str(h, (m + 10) % 60), time_str(h, (m - 5) % 60)]
    opts = shuffled_options(correct, wrongs, rng)
    if m == 0:
        expl = f"时针指向 {h}，分针指向 12，所以是 {h}:00。"
    else:
        expl = f"时针刚过 {h}，分针指向 {m} 分，所以是 {h}:{m:02d}。"
    return make_question(
        lid, "choice", "钟面上显示的是几时几分？", correct, "t24_clock_read",
        options=opts,
        hint="先看时针走过了几，再看分针指向多少分。",
        explanation=expl,
        visual={"type": "clock", "h": h, "m": m, "caption": "钟面"},
    )


def t24_movie(rng: random.Random, lid: str) -> Question:
    sh = 19
    sm = pick(rng, [0, 10, 20, 30])
    dur = pick(rng, [80, 90, 100, 110, 120, 135])
    end_total = 19 * 60 + sm + dur
    eh, em = divmod(end_total, 60)
    prompt = f"一场电影从 19:{sm:02d} 开始，到 {eh}:{em:02d} 结束。这场电影放映了多少分钟？"
    return make_question(
        lid, "input", prompt, dur, "t24_movie", unit="分钟",
        hint="从开始时刻到结束时刻，先算到整点，再算剩下的部分。",
        explanation=_elapsed_explanation(sh, sm, eh, em, dur),
        visual={"type": "timeline", "start": f"{sh}:{sm:02d}", "end": f"{eh}:{em:02d}", "label": "放映 ？分钟"},
    )


def t24_train(rng: random.Random, lid: str) -> Question:
    eh = pick(rng, [15, 16, 17, 18])
    em = pick(rng, [5, 10, 15, 20, 25, 30, 35, 40])
    total = (eh * 60 + em) - (11 * 60 + 45)
    correct = fmt_span(total)
    wrongs = [fmt_span(total - 10), fmt_span(total + 15), fmt_span(total + 60), fmt_span(total - 60)]
    opts = shuffled_options(correct, wrongs, rng)
    return make_question(
        lid, "choice", f"一列动车中午 11:45 从北京南站开出，下午 {eh - 12}:{em:02d} 到达上海虹桥站。全程一共用了多长时间？", correct, "t24_train",
        options=opts,
        hint="下午的时刻先加 12 换算成 24 时计时法，再计算经过时间。",
        explanation=f"下午 {eh - 12}:{em:02d} 就是 {eh}:{em:02d}。从 11:45 到 {eh}:{em:02d}，一共用了 {correct}。",
        visual={"type": "timeline", "start": "11:45", "end": f"{eh}:{em:02d}", "label": "全程 ？"},
    )


def t24_travel(rng: random.Random, lid: str) -> Question:
    sh = pick(rng, [7, 8])
    sm = pick(rng, [30, 35, 40, 45, 50])
    dur = pick(rng, [25, 30, 35, 40, 45, 50])
    end_total = (sh * 60 + sm) + dur
    eh, em = divmod(end_total, 60)
    prompt = f"小明上午 {sh}:{sm:02d} 从家出发，{eh}:{em:02d} 到达学校。路上用了多少分钟？"
    return make_question(
        lid, "input", prompt, dur, "t24_travel", unit="分钟",
        hint="先看分针从多少分走到多少分，跨过整点时分成两段算。",
        explanation=_elapsed_explanation(sh, sm, eh, em, dur),
        visual={"type": "timeline", "start": f"{sh}:{sm:02d}", "end": f"{eh}:{em:02d}", "label": "路上 ？分钟"},
    )


# ============================================================================
# 8. 智慧搭配屋
# ============================================================================
def logic_equal_simple(rng: random.Random, lid: str) -> Question:
    k = rng.randint(2, 4)
    w = rng.randint(3, 7)
    ans = k * w
    return make_question(
        lid, "input", f"1 只小狗的质量等于 {k} 只小猫的质量。1 只小猫重 {w} 千克，1 只小狗重多少千克？", ans, "logic_equal_simple",
        unit="千克",
        hint=f"把 1 只小狗换成 {k} 只小猫，就是求 {k} 个 {w} 千克是多少。",
        explanation=f"{w}×{k}={ans}（千克）。",
        visual={"type": "balance", "left": [("狗", 1)], "right": [("猫", k)], "caption": "天平平衡，两边一样重"},
    )


def logic_equal_apple(rng: random.Random, lid: str) -> Question:
    k = rng.randint(2, 4)
    w = pick(rng, [150, 180, 200, 250])
    ans = k * w
    return make_question(
        lid, "input", f"1 个梨的质量等于 {k} 个苹果的质量。1 个苹果重 {w} 克，1 个梨重多少克？", ans, "logic_equal_apple",
        unit="克",
        hint=f"1 个梨可以换成 {k} 个苹果，每个苹果重 {w} 克。",
        explanation=f"{w}×{k}={ans}（克）。",
        visual={"type": "balance", "left": [("梨", 1)], "right": [("苹果", k)], "caption": "1 个梨 = ？个苹果的质量"},
    )


def logic_equal_chain(rng: random.Random, lid: str) -> Question:
    k = rng.randint(2, 3)
    w_duck = rng.randint(2, 5)
    n_cat = rng.randint(2, 3)
    one_cat = k * w_duck
    ans = one_cat * n_cat
    return make_question(
        lid, "input",
        f"1 只小猫的质量等于 {k} 只小鸭的质量，1 只小鸭重 {w_duck} 千克。{n_cat} 只小猫重多少千克？",
        ans, "logic_equal_chain", unit="千克",
        hint="先求 1 只小猫重多少千克，再乘小猫的只数。",
        explanation=f"1 只猫：{w_duck}×{k}={one_cat}（千克）；{n_cat} 只猫：{one_cat}×{n_cat}={ans}（千克）。",
        visual={"type": "balance", "left": [("猫", 1)], "right": [("鸭", k)], "caption": f"1 只猫 = {k} 只鸭，1 只鸭重 {w_duck} 千克"},
    )


def logic_outfits(rng: random.Random, lid: str) -> Question:
    a = rng.randint(3, 5)
    b = rng.randint(2, 4)
    ans = a * b
    return make_question(
        lid, "input", f"小丽有 {a} 件上衣和 {b} 条下装。一件上衣搭配一条下装，一共有多少种不同的搭配？", ans, "logic_outfits",
        unit="种",
        hint="每件上衣都可以分别搭配每一条下装，按顺序连一连。",
        explanation=f"每件上衣有 {b} 种搭配，{a} 件上衣就有 {a} 个 {b} 种：{a}×{b}={ans}（种）。",
        visual={"type": "matching", "a": a, "b": b, "label_a": "上衣", "label_b": "下装"},
    )


def logic_combo(rng: random.Random, lid: str) -> Question:
    a = rng.randint(2, 4)
    b = rng.randint(3, 4)
    ans = a * b
    return make_question(
        lid, "input", f"早餐店有 {a} 种面包和 {b} 种饮料。小明想选 1 种面包和 1 种饮料，一共有多少种不同的选法？", ans, "logic_combo",
        unit="种",
        hint="选 1 种面包后，饮料有几种选法？按顺序搭配。",
        explanation=f"每种面包都可以搭配 {b} 种饮料，{a} 种面包一共有 {a}×{b}={ans}（种）选法。",
        visual={"type": "matching", "a": a, "b": b, "label_a": "面包", "label_b": "饮料"},
    )


def logic_cards(rng: random.Random, lid: str) -> Question:
    n = rng.choice([2, 3])
    cards = rng.sample([1, 2, 3, 4, 5, 6, 7, 8, 9], n)
    ans = n * (n - 1)
    cards_text = "、".join(str(c) for c in cards)
    return make_question(
        lid, "input",
        f"用数字卡片 {cards_text} 摆两位数（每个数字只用一次），一共能摆出多少个不同的两位数？",
        ans, "logic_cards", unit="个",
        hint="先选十位上的数字，再选个位上的数字，按顺序列举。",
        explanation=f"十位有 {n} 种选法，每种选法个位都有 {n - 1} 种选法，一共 {n}×{n - 1}={ans}（个）。",
        visual={"type": "cards", "cards": [str(c) for c in cards]},
    )


def logic_pattern(rng: random.Random, lid: str) -> Question:
    start = rng.randint(2, 5)
    factor = 2
    seq = [start * (factor ** i) for i in range(5)]
    ans = seq[-1] * factor
    seq_text = "，".join(str(x) for x in seq)
    return make_question(
        lid, "input", f"找规律，填出下一个数：{seq_text}，（ ）。", ans, "logic_pattern",
        hint="观察相邻两个数：后一个数是前一个数的几倍？",
        explanation=f"后一个数都是前一个数的 2 倍，{seq[-1]}×2={ans}。",
        visual={"type": "sequence", "items": [str(x) for x in seq] + ["?"]},
    )


TEMPLATES_UP: dict[str, list] = {
    "mul_basic": [mul_oral_ten, mul_oral_hundred, mul_two_digit, mul_three_digit, mul_zero_rule, mul_estimate, mul_compare, mul_word],
    "length": [len_km_m, len_m_dm_cm, len_cm_mm, len_mixed_km, len_unit_choice, len_compare, len_word],
    "division": [div_oral_ten, div_oral_hundred, div_two_digit, div_two_digit_rem, div_three_digit, div_zero_quotient, div_remainder_rule, div_word],
    "problem_up": [prob_truck, prob_fruit, prob_tv, prob_mixed_ops, prob_clothes, prob_bus, prob_reading, prob_cards],
    "angle": [ang_classify, ang_largest, ang_smallest, ang_compare, ang_fact_right, ang_parts, ang_vs_right],
    "perimeter": [per_rect, per_square, per_rect_side, per_square_side, per_fence, per_compare, per_run, per_two_squares],
    "time24": [t24_to24, t24_to12, t24_elapsed_same, t24_elapsed_span, t24_clock_read, t24_movie, t24_train, t24_travel],
    "logic_up": [logic_equal_simple, logic_equal_apple, logic_equal_chain, logic_outfits, logic_combo, logic_cards, logic_pattern],
}
