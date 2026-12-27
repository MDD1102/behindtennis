from bt import data, svg

META = dict(column="排行榜", license="nc")

def build():
    P = data.season("atp", 2025)
    top = sorted(P, key=lambda p: -p["hold"])[:10]
    bars = [(data.zh(p["name"])[:8], [(p["hold"], f"{p['hold']:.1f}%")], f"{data.zh(p['name'])}|保发率 {p['hold']:.1f}%|{p['m']} 场") for p in top]
    return dict(
        title=f"2025年保发最稳的是{data.zh(top[0]['name'])}", sub="男子赛季保发率前 10", legend=[],
        chart=svg.hbars("2025 男子保发率前十", bars, 100),
        points=[f"第 1 名 {top[0]['hold']:.1f}%，第 10 名 {top[9]['hold']:.1f}%。",
                "保发率受场地和对手影响，这里没有分层。"],
        head=("名次", "球员", "场", "保发率%"),
        rows=[(i + 1, data.zh(p["name"]), p["m"], f"{p['hold']:.1f}") for i, p in enumerate(top)],
        scope=f"保发率＝（发球局－被破次数）÷发球局。2025 年至少 {data.MIN_MATCHES} 场的 {len(P)} 名男子球员。")
