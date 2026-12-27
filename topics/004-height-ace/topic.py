import statistics
from bt import data, svg

META = dict(column="打法研究所", license="nc")

def build():
    P = [p for p in data.season("atp", 2025) if p["ht"]]
    r = statistics.correlation([p["ht"] for p in P], [p["ace"] for p in P])
    rr = statistics.correlation([p["ht"] for p in P], [p["ret"] for p in P])
    mark = {"Reilly Opelka", "Giovanni Mpetshi Perricard", "Carlos Alcaraz", "Jannik Sinner"}
    pts = [(p["ht"], p["ace"], data.zh(p["name"]) if p["name"] in mark else None,
            f"{data.zh(p['name'])}|身高 {p['ht']} cm|Ace 率 {p['ace']:.1f}%|接发得分率 {p['ret']:.1f}%") for p in P]
    chart = svg.scatter("身高与 Ace 率", pts, (165, 215), (0, 35), 10 , 5, "身高 cm", "Ace 率", xfmt="{}",
                        nudge={"佩里卡尔": (0, -6), "辛纳": (0, -5), "阿尔卡拉斯": (0, 12)})
    bands = (("185 cm 以下", 0, 184), ("185–194 cm", 185, 194), ("195 cm 及以上", 195, 999))
    rows = []
    for name, a, b in bands:
        g = [p for p in P if a <= p["ht"] <= b]
        rows.append((name, len(g), f"{statistics.mean(p['ace'] for p in g):.1f}", f"{statistics.mean(p['ret'] for p in g):.1f}"))
    return dict(
        title="越高越能发Ace，接发却更吃亏", sub="2025 赛季男子球员的身高与 Ace 率，虚线为中位数", legend=[], chart=chart,
        points=[f"身高与 Ace 率相关系数 {r:.2f}，与接发得分率 {rr:.2f}。",
                f"Ace 率：185 cm 以下平均 {rows[0][2]}%，195 cm 及以上 {rows[2][2]}%。",
                f"接发得分率：同样两组是 {rows[0][3]}% 对 {rows[2][3]}%。"],
        head=("身高分组", "人数", "平均 Ace 率%", "平均接发得分率%"), rows=rows,
        scope=f"Ace 率＝Ace 数÷总发球分。2025 年至少 {data.MIN_MATCHES} 场且有身高记录的 {len(P)} 名男子球员，组内按人平均。身高为数据库登记值。")
