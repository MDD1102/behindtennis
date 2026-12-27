import statistics
from bt import data, svg

META = dict(column="打法研究所", license="nc")

def build():
    P = data.season("atp", 2025)
    r2 = statistics.correlation([p["second_won"] for p in P], [p["win"] for p in P])
    r1 = statistics.correlation([p["first_in"] for p in P], [p["win"] for p in P])
    mark = {"Jannik Sinner", "Carlos Alcaraz", "Novak Djokovic", "Alexander Zverev"}
    pts = [(p["second_won"], p["win"], data.zh(p["name"]) if p["name"] in mark else None,
            f"{data.zh(p['name'])}|二发得分率 {p['second_won']:.1f}%|胜率 {p['win']:.1f}%|{p['m']} 场") for p in P]
    chart = svg.scatter("2025 男子二发得分率与胜率", pts, (40, 65), (0, 100), 5, 20, "二发得分率", "胜率")
    top = sorted(P, key=lambda p: -p["second_won"])
    return dict(
        title="二发得分高的人，胜率也高", sub="2025 赛季男子球员，虚线为中位数", legend=[], chart=chart,
        points=[f"二发得分率与胜率的相关系数 {r2:.2f}。",
                f"一发成功率与胜率只有 {r1:.2f}。",
                "强者各项往往都好，这是相关，不是因果。"],
        head=("球员", "场", "二发得分率%", "胜率%"),
        rows=[(data.zh(p["name"]), p["m"], f"{p['second_won']:.1f}", f"{p['win']:.1f}") for p in top],
        scope=f"二发得分率＝二发得分÷（总发球分－一发进区数）。胜率只计有发球统计的场次。2025 年至少 {data.MIN_MATCHES} 场的 {len(P)} 名男子球员。")
