import statistics
from bt import data, svg

META = dict(column="大满贯密码", license="nc")

def build():
    champs = {t: {y: [] for y in range(1968, 2026)} for t in ("atp", "wta")}
    for t in champs:
        for y, r in data.slam_finals(t, 1968, 2025):
            champs[t][y].append(float(r["winner_age"]))
    def mean(t, a, b):
        v = [x for y in range(a, b + 1) for x in champs[t][y]]
        return statistics.mean(v), len(v)
    xs = list(range(1972, 2026))
    roll = {t: [mean(t, y - 4, y)[0] for y in xs] for t in champs}
    chart = svg.lines("大满贯冠军年龄五年滑动平均", xs,
        [("a", "男单", roll["atp"]), ("b", "女单", roll["wta"])], (18, 34), 2,
        (1975, 1985, 1995, 2005, 2015, 2025),
        [f"{y-4}–{y} 平均|男单 {a:.1f} 岁|女单 {b:.1f} 岁" for y, a, b in zip(xs, roll["atp"], roll["wta"])])
    rows = []
    for a, b in ((1968, 1979), (1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025)):
        (m, mn), (w, wn) = mean("atp", a, b), mean("wta", a, b)
        rows.append((f"{a}–{b}", f"{m:.1f}", mn, f"{w:.1f}", wn))
    m80, m20 = mean("atp", 1980, 1989)[0], mean("atp", 2020, 2025)[0]
    w10, w20 = mean("wta", 2010, 2019)[0], mean("wta", 2020, 2025)[0]
    return dict(
        title=f"男单冠军比80年代大了约{round(m20-m80)}岁",
        sub="大满贯单打冠军夺冠时的年龄，五年滑动平均", legend=[("a", "男单"), ("b", "女单")], chart=chart,
        points=[f"男单：1980 年代平均 {m80:.1f} 岁，2020–2025 年 {m20:.1f} 岁。",
                f"女单没有停在高位：2010 年代 {w10:.1f} 岁，2020–2025 年 {w20:.1f} 岁。",
                f"2025 年男单四个冠军都不到 {int(max(champs['atp'][2025]))+1} 岁。"],
        head=("时期", "男单平均年龄", "男单人次", "女单平均年龄", "女单人次"), rows=rows,
        scope=f"公开赛时代大满贯单打决赛胜者，按夺冠时年龄，多次夺冠按多次计。1968–2025，男单 {mean('atp',1968,2025)[1]} 人次，女单 {mean('wta',1968,2025)[1]} 人次。")
