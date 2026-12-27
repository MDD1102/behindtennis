import math
from bt import data, svg

META = dict(column="打法研究所", license="nc")

def build():
    n, w = {}, {}
    for _, r in data.years("atp", 2000, 2025):
        h = (r["winner_hand"], r["loser_hand"])
        if set(h) != {"L", "R"} or r["surface"] not in data.SURFACE or r["score"] == "W/O":
            continue
        s = r["surface"]
        n[s] = n.get(s, 0) + 1
        w[s] = w.get(s, 0) + (h[0] == "L")
    bars, rows = [], []
    for s, label in data.SURFACE.items():
        p = w[s] / n[s]
        ci = 1.96 * math.sqrt(p * (1 - p) / n[s]) * 100
        bars.append((label, [(p * 100, f"{p*100:.1f}%")], f"{label}|左手胜率 {p*100:.1f}% ± {ci:.1f}|{n[s]} 场"))
        rows.append((label, n[s], f"{p*100:.1f}", f"±{ci:.1f}"))
    vals = [float(r[2]) for r in rows]
    return dict(
        title="左手打右手，胜率只在五成上下", sub="2000–2025 男子左手对右手的比赛，左手一方胜率", legend=[],
        chart=svg.hbars("左手对右手胜率，按场地", bars, 60),
        points=[f"三种场地在 {min(vals):.1f}% 到 {max(vals):.1f}% 之间。",
                "条形从 0 起画，差距看上去小，是因为它确实小。",
                "没有控制双方排名，不能据此说左手打法本身占不占便宜。"],
        head=("场地", "场次", "左手胜率%", "95% 区间"), rows=rows,
        scope=f"2000–2025 年巡回赛级别单打，一方左手一方右手，不含退赛未开打（W/O），共 {sum(n.values())} 场。地毯场地未列。")
