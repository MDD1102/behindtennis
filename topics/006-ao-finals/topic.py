import re
from bt import data, svg

META = dict(column="大满贯密码", license="nc")

def build():
    finals = [(y, r) for y, r in data.slam_finals("atp", 1970, 2026)
              if r["tourney_name"].startswith("Australian") and r["best_of"] == "5"]
    decades = {}
    five, back = [], []
    for y, r in finals:
        sets = re.findall(r"(\d+)-(\d+)(?:\(\d+\))?", r["score"])
        d = decades.setdefault(y // 10 * 10, [0, 0])
        d[0] += 1
        if len(sets) == 5:
            d[1] += 1
            five.append((y, data.zh(r["winner_name"]), r["score"]))
            if all(int(a) < int(b) for a, b in sets[:2]):
                back.append(y)
    bars = [(f"{d} 年代", [(k / t * 100, f"{k}/{t}")], f"{d} 年代|{t} 场决赛|{k} 场打满五盘") for d, (t, k) in sorted(decades.items())]
    return dict(
        title=f"澳网男单决赛，{len(five)}次打满五盘", sub="各年代决赛中打满五盘的比例（数字为 五盘场次/决赛场次）", legend=[],
        chart=svg.hbars("澳网男单决赛打满五盘比例", bars, 100),
        points=[f"统计范围内共 {len(finals)} 场五盘三胜制决赛。",
                f"先丢两盘再逆转：{'、'.join(map(str, back)) or '无'} 年。",
                "最近一个年代还没过完，样本小。"],
        head=("年份", "冠军", "比分（胜者在前）"), rows=five,
        scope=f"1970–2026 年澳网男单决赛中采用五盘三胜制的 {len(finals)} 场（快照含 2026 年 1 月赛事）。")
