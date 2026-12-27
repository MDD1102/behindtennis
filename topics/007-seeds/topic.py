from bt import data, svg

META = dict(column="大满贯密码", license="nc")
BANDS = (("1–2 号", 1, 2), ("3–4 号", 3, 4), ("5–8 号", 5, 8), ("9–32 号", 9, 32))

def build():
    res = {}
    for t in ("atp", "wta"):
        seeds = [int(r["winner_seed"]) if r["winner_seed"].isdigit() else None for _, r in data.slam_finals(t, 2002, 2025)]
        c = [sum(s is not None and a <= s <= b for s in seeds) for _, a, b in BANDS]
        c.append(len(seeds) - sum(c))
        res[t] = (c, len(seeds))
    names = [b[0] for b in BANDS] + ["非种子/其他"]
    (m, mt), (w, wt) = res["atp"], res["wta"]
    bars = [(nm, [(a / mt * 100, f"{a/mt*100:.0f}%"), (b / wt * 100, f"{b/wt*100:.0f}%")], f"{nm}|男单 {a}/{mt}|女单 {b}/{wt}")
            for nm, a, b in zip(names, m, w)]
    return dict(
        title="男单冠军，多半是前两号种子", sub="2002–2025 大满贯冠军的种子号", legend=[("a", "男单"), ("b", "女单")],
        chart=svg.hbars("大满贯冠军种子分布", bars, 100, ("a", "b")),
        points=[f"男单 {mt} 个冠军里，{m[0]} 个是 1–2 号种子；女单 {wt} 个里 {w[0]} 个。",
                f"8 号种子以外（含非种子）夺冠：男单 {m[3]+m[4]} 次，女单 {w[3]+w[4]} 次。",
                "这段时间男单高度集中在少数几人身上。"],
        head=("种子号", "男单冠军数", "女单冠军数"), rows=list(zip(names, m, w)),
        scope=f"2002–2025 年四大满贯单打决赛胜者（大满贯设 32 个种子的时期），男单 {mt}、女单 {wt} 个冠军。“非种子/其他”含外卡、资格赛球员。")
