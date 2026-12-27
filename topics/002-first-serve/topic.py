import statistics
from bt import data, svg

META = dict(column="打法研究所", license="nc")

def build():
    P = data.season("atp", 2025)
    r = statistics.correlation([p["first_in"] for p in P], [p["first_won"] for p in P])
    by = {p["name"]: p for p in P}
    mark = {"Jannik Sinner", "Carlos Alcaraz", "Alexander Zverev", "Taylor Fritz", "Sebastian Baez"}
    pts = [(p["first_in"], p["first_won"], data.zh(p["name"]) if p["name"] in mark else None,
            f"{data.zh(p['name'])}|一发成功率 {p['first_in']:.1f}%|一发得分率 {p['first_won']:.1f}%|{p['m']} 场") for p in P]
    chart = svg.scatter("2025 男子一发成功率与得分率", pts, (50, 75), (55, 85), 5, 5, "一发成功率", "一发得分率",
                        nudge={"阿尔卡拉斯": (0, 14), "兹维列夫": (0, -5), "弗里茨": (8, -5), "辛纳": (0, -5)})
    z, s = by["Alexander Zverev"], by["Jannik Sinner"]
    top = max(P, key=lambda p: p["first_in"])
    assert top is z
    return dict(
        title="一发进得多，得分率未必高", sub="2025 赛季男子球员，虚线为中位数", legend=[], chart=chart,
        points=[f"两项相关系数 {r:.2f}：进区率高的人，一发得分率并不更高。",
                f"兹维列夫进区最多（{z['first_in']:.1f}%）；辛纳只进 {s['first_in']:.1f}%，但得分 {s['first_won']:.1f}%。",
                "这里说的是一发得分，不是胜负，也不代表因果。"],
        head=("球员", "场", "一发成功率%", "一发得分率%"),
        rows=[(data.zh(p["name"]), p["m"], f"{p['first_in']:.1f}", f"{p['first_won']:.1f}") for p in sorted(P, key=lambda p: -p["first_won"])],
        scope=f"一发成功率＝一发进区数÷总发球分；一发得分率＝一发得分÷一发进区数。2025 年巡回赛级别单打中有发球统计的场次，至少 {data.MIN_MATCHES} 场的 {len(P)} 人。未按场地和对手分层。")
