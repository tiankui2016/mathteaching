"""16 个知识星球：依据北京版三年级数学上册、下册教材整理。"""
from __future__ import annotations

from .models import Level
from . import theme

LEVELS: list[Level] = [
    # ------------------------- 三年级上册 -------------------------
    Level(
        id="mul_basic", order=1, volume="上", unit="一 乘法",
        title="乘法营地", tagline="口算、笔算、估算，样样都拿手",
        concept="两位数、三位数乘一位数，从个位乘起，哪一位上乘得的积满几十，就向前一位进几。0 和任何数相乘都得 0。",
        formula="先分拆，再相乘，最后相加；估算时看成整十、整百数",
        icon="mul", color=theme.PRIMARY, textbook="上册 第1～16页",
        objectives=("会口算整十、整百数乘一位数", "能笔算两位数、三位数乘一位数", "会用估算判断结果的大致范围"),
        intro_tip="先算准，再算快；别忘了加上进位的数哦。",
    ),
    Level(
        id="length", order=2, volume="上", unit="二 千米、分米和毫米的认识",
        title="长度侦探", tagline="给每个长度找到合适的单位",
        concept="1 千米 = 1000 米，1 米 = 10 分米，1 分米 = 10 厘米，1 厘米 = 10 毫米。相邻的长度单位之间，进率都是 10（千米和米之间是 1000）。",
        formula="大单位 → 小单位：乘进率；小单位 → 大单位：除以进率",
        icon="ruler", color=theme.BLUE, textbook="上册 第17～21页",
        objectives=("认识千米、分米和毫米", "会进行简单的长度单位换算", "能结合生活经验选择合适的长度单位"),
        intro_tip="测量较长的路程用千米，测量很短的长度用毫米。",
    ),
    Level(
        id="division", order=3, volume="上", unit="三 除法",
        title="除法基地", tagline="平均分、竖式计算和有余数除法",
        concept="除数是一位数的除法，从被除数的高位除起，除到哪一位，商就写在那一位上面。哪一位不够商 1，就在那一位上商 0；每次除得的余数必须比除数小。",
        formula="被除数 ÷ 除数 = 商 …… 余数（余数 < 除数）",
        icon="divide", color=theme.TEAL, textbook="上册 第22～46页",
        objectives=("会口算整十、整百数除以一位数", "能笔算两位数、三位数除以一位数", "理解“商中间或末尾有 0”的除法，会验算"),
        intro_tip="先看被除数的最高位，够除就商；每一步都要检查余数。",
    ),
    Level(
        id="problem_up", order=4, volume="上", unit="四 解决问题",
        title="应用题工坊", tagline="读题、画图、分步思考",
        concept="解决两步或多步问题时，可以先想“先求什么，再求什么”；遇到“原来有多少”这类问题，可以从结果倒着推。混合运算中，先算乘除，后算加减，有括号先算括号里面的。",
        formula="先找中间量 → 再求最终答案；倒推时“加变减、减变加”",
        icon="problem", color=theme.ORANGE, textbook="上册 第47～61页",
        objectives=("会分析两步计算的实际问题", "掌握混合运算的运算顺序", "会用倒推、移多补少等方法解决问题"),
        intro_tip="读题时圈出关键信息，想一想：先求什么？",
    ),
    Level(
        id="angle", order=5, volume="上", unit="五 角的初步认识",
        title="角度研究所", tagline="认识锐角、直角和钝角",
        concept="角有一个顶点和两条边。角的大小与两条边张开的大小有关，与边的长短无关。比直角小的角是锐角，比直角大的角是钝角。",
        formula="锐角 < 直角 < 钝角",
        icon="angle", color=theme.PURPLE, textbook="上册 第62～65页",
        objectives=("知道角的各部分名称", "会判断锐角、直角和钝角", "会比较角的大小"),
        intro_tip="用三角尺上的直角比一比，就能分清三种角。",
    ),
    Level(
        id="perimeter", order=6, volume="上", unit="六 长方形和正方形的周长",
        title="周长建造局", tagline="给图形围上一圈边线",
        concept="封闭图形一周的长度就是它的周长。长方形的对边相等，正方形的四条边都相等，所以可以用公式计算周长。",
        formula="长方形周长 =（长 + 宽）× 2　正方形周长 = 边长 × 4",
        icon="perimeter", color=theme.GREEN, textbook="上册 第66～75页",
        objectives=("理解周长的含义", "会计算长方形和正方形的周长", "能解决围篱笆、跑圈等实际问题"),
        intro_tip="周长是围图形一周边线的总长度，别和面积弄混哦。",
    ),
    Level(
        id="time24", order=7, volume="上", unit="七 24时计时法",
        title="时光钟楼", tagline="看懂钟表，算准经过时间",
        concept="一天有 24 小时，钟面上的时针一天要走两圈。下午或晚上的时刻，用普通计时法的时数加 12，就是 24 时计时法。计算经过时间，可以分段算到整点。",
        formula="下午/晚上时刻 + 12 小时 = 24 时计时法；结束时刻 − 开始时刻 = 经过时间",
        icon="clock", color=theme.PINK, textbook="上册 第78～84页",
        objectives=("会用 24 时计时法表示时刻", "会计算简单的经过时间", "能根据作息时间表获取信息"),
        intro_tip="中午 12 时以后的时刻要加 12；算时间可以借整点来帮忙。",
    ),
    Level(
        id="logic_up", order=8, volume="上", unit="八 数学百花园",
        title="智慧搭配屋", tagline="等量代换、合理搭配、找规律",
        concept="天平两边一样重，就可以用相等的物品互相替换；搭配时按顺序想，做到不重复、不遗漏。找规律时，先观察相邻两个数之间的关系。",
        formula="搭配总数 = 一类数量 × 另一类数量",
        icon="logic", color=theme.YELLOW, textbook="上册 第85～87页",
        objectives=("会用等量代换解决简单问题", "能有顺序地找出所有搭配", "能发现简单数列的规律"),
        intro_tip="先找“谁和谁一样重”，再动手换一换。",
    ),
    # ------------------------- 三年级下册 -------------------------
    Level(
        id="calendar", order=9, volume="下", unit="一 年月日",
        title="年月日星球", tagline="大月、小月、平年和闰年",
        concept="一年有 12 个月。大月（1、3、5、7、8、10、12 月）有 31 天，小月（4、6、9、11 月）有 30 天；平年二月 28 天，闰年二月 29 天。公历年份是 4 的倍数的一般是闰年。",
        formula="平年 365 天　闰年 366 天　一年 = 12 个月",
        icon="calendar", color=theme.BLUE, textbook="下册 第1～7页",
        objectives=("认识时间单位年、月、日", "知道大月、小月、平年、闰年的天数", "会计算简单的经过天数"),
        intro_tip="一三五七八十腊，三十一天永不差；四六九冬三十整。",
    ),
    Level(
        id="mul_advanced", order=10, volume="下", unit="二 乘法",
        title="乘法进阶", tagline="两位数乘两位数，估算有妙招",
        concept="两位数乘两位数，先用第二个因数的个位去乘第一个因数，再用十位去乘第一个因数（积的末位和十位对齐），最后把两次的积相加。",
        formula="第二个因数 = 整十数 + 一位数，分别相乘再相加",
        icon="mul2", color=theme.TEAL, textbook="下册 第8～19页",
        objectives=("会口算两位数乘整十数", "能笔算两位数乘两位数", "会用估算解决简单实际问题"),
        intro_tip="用十位上的数去乘时，积的末位要和十位对齐。",
    ),
    Level(
        id="mass", order=11, volume="下", unit="三 吨的认识",
        title="质量码头", tagline="克、千克和吨，称出物体有多重",
        concept="计量比较轻的物体用克，一般物体用千克，比较重的物体用吨。吨可以用字母 t 表示。",
        formula="1 吨 = 1000 千克　1 千克 = 1000 克",
        icon="mass", color=theme.ORANGE, textbook="下册 第20～25页",
        objectives=("认识质量单位吨", "会进行吨、千克、克之间的换算", "能结合生活选择合适的质量单位"),
        intro_tip="1 吨很重：大约相当于 20 个 50 千克的同学那么重。",
    ),
    Level(
        id="area", order=12, volume="下", unit="五 长方形和正方形的面积",
        title="面积工坊", tagline="面积单位、面积公式与单位换算",
        concept="物体表面或平面图形的大小叫做它们的面积。常用的面积单位有平方厘米、平方分米、平方米。相邻两个面积单位之间的进率是 100。",
        formula="长方形面积 = 长 × 宽　正方形面积 = 边长 × 边长",
        icon="area", color=theme.PURPLE, textbook="下册 第37～54页",
        objectives=("理解面积的含义，认识面积单位", "会计算长方形和正方形的面积", "会进行简单的面积单位换算"),
        intro_tip="周长是一周边线的长度，面积是面的大小，可别混淆。",
    ),
    Level(
        id="fraction", order=13, volume="下", unit="六 分数的初步认识",
        title="分数乐园", tagline="认识分数、比较大小、同分母加减",
        concept="把一个整体平均分成若干份，表示这样的一份或几份的数，叫做分数。分母表示平均分成的份数，分子表示取了多少份。分子和分母相同的分数（0 除外）等于 1。",
        formula="同分母分数：分母不变，分子相加减　1 = n/n",
        icon="fraction", color=theme.PINK, textbook="下册 第55～67页",
        objectives=("能结合图形理解分数的含义", "会比较同分母分数和分子是 1 的分数", "会计算同分母分数的加减法"),
        intro_tip="分数一定要“平均分”，每一份同样大才能用分数表示。",
    ),
    Level(
        id="decimal", order=14, volume="下", unit="七 小数的初步认识",
        title="小数商店", tagline="认识一位小数，学会比较和加减",
        concept="像 0.1、0.6、3.5 这样的数叫做小数。分母是 10 的分数可以写成一位小数。比较小数先比整数部分，再比小数部分；计算小数加减法要把小数点对齐。",
        formula="0.1 = 1/10　小数点对齐，相同数位相加减",
        icon="decimal", color=theme.YELLOW, textbook="下册 第68～78页",
        objectives=("认识一位小数，会读、会写", "会比较一位小数的大小", "会计算简单的小数加减法"),
        intro_tip="小数点对齐，就是相同数位对齐；满十进一，退一当十。",
    ),
    Level(
        id="direction", order=15, volume="下", unit="八 认识方向",
        title="方向罗盘", tagline="上北下南，左西右东",
        concept="地图通常是按“上北、下南、左西、右东”绘制的。除了东、南、西、北，还有东北、东南、西北、西南四个方向。",
        formula="北与南相对，东与西相对；东北与西南相对，东南与西北相对",
        icon="compass", color=theme.GREEN, textbook="下册 第79～81页",
        objectives=("认识东、南、西、北和东北等八个方向", "会看地图说出物体的相对方向", "能根据描述确定方向关系"),
        intro_tip="先找“以谁为中心”，再画一个十字方向标。",
    ),
    Level(
        id="data", order=16, volume="下", unit="九 整理数据",
        title="数据小站", tagline="看统计表、读统计图、找信息",
        concept="整理数据可以用统计表和统计图。读图时先看清每项表示什么、数量是多少，再比较多少或求总数。",
        formula="总数 = 各项数量相加　相差数 = 较大数 − 较小数",
        icon="chart", color=theme.PRIMARY, textbook="下册 第82～84页",
        objectives=("能从统计表和统计图中读取信息", "会求总数、比较多少、计算相差数", "感受数据中蕴含的信息"),
        intro_tip="先看标题和每一项的名称，再仔细数一数直条对应的人数。",
    ),
]

LEVEL_BY_ID = {lv.id: lv for lv in LEVELS}
LEVEL_INDEX = {lv.id: i for i, lv in enumerate(LEVELS)}
UPPER_LEVELS = [lv for lv in LEVELS if lv.volume == "上"]
LOWER_LEVELS = [lv for lv in LEVELS if lv.volume == "下"]


def next_level(level_id: str) -> Level | None:
    idx = LEVEL_INDEX.get(level_id)
    if idx is None or idx + 1 >= len(LEVELS):
        return None
    return LEVELS[idx + 1]
