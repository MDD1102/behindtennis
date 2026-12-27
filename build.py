#!/usr/bin/env python3
"""从 Sackmann 存档快照算数并生成 docs/index.html。
用法: python3 build.py <tennis-sackmann-archive 目录>"""
import collections, csv, html, json, statistics, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
ZH = {"Jannik Sinner": "辛纳", "Carlos Alcaraz": "阿尔卡拉斯", "Novak Djokovic": "德约科维奇",
      "Alexander Zverev": "兹维列夫", "Taylor Fritz": "弗里茨", "Sebastian Baez": "贝兹"}
esc = html.escape

def rows(tour, year):
    with open(ROOT / tour / f"{tour}_matches_{year}.csv", encoding="utf-8") as f:
        yield from csv.DictReader(f)

# ---------- 图一：大满贯单打冠军年龄 ----------
def champions(tour):
    out = collections.defaultdict(list)
    for y in range(1968, 2026):
        for r in rows(tour, y):
            if r["tourney_level"] == "G" and r["round"] == "F":
                out[y].append((r["winner_name"], float(r["winner_age"])))
    return out

def mean_age(c, a, b):
    v = [age for y in range(a, b + 1) for _, age in c[y]]
    return statistics.mean(v), len(v)

def chart_age(men, women):
    W, H, L, R, T, B = 360, 300, 30, 40, 12, 26
    y0, y1, lo, hi = 1972, 2025, 18, 32
    X = lambda y: L + (y - y0) / (y1 - y0) * (W - L - R)
    Y = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="大满贯冠军平均年龄五年滑动值，1972 到 2025">']
    for v in range(18, 33, 2):
        s.append(f'<line class="grid" x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text class="tick" x="{L-6}" y="{Y(v)+4:.1f}" text-anchor="end">{v}</text>')
    for y in (1975, 1985, 1995, 2005, 2015, 2025):
        s.append(f'<text class="tick" x="{X(y):.1f}" y="{H-8}" text-anchor="middle">{y}</text>')
    series = []
    for cls, label, c in (("a", "男单", men), ("b", "女单", women)):
        pts = [(y, mean_age(c, y - 4, y)[0]) for y in range(y0, y1 + 1)]
        series.append(pts)
        s.append(f'<polyline class="line {cls}" points="{" ".join(f"{X(y):.1f},{Y(v):.1f}" for y, v in pts)}"/>')
        y, v = pts[-1]
        s.append(f'<circle class="dot {cls}" cx="{X(y):.1f}" cy="{Y(v):.1f}" r="4"/><text class="lab" x="{X(y)+7:.1f}" y="{Y(v)+4:.1f}">{label}</text>')
    for (y, a), (_, b) in zip(*series):
        tip = f"{y-4}–{y} 平均|男单 {a:.1f} 岁|女单 {b:.1f} 岁"
        s.append(f'<rect class="hit" x="{X(y)-3:.1f}" y="{T}" width="6" height="{H-T-B}" data-tip="{tip}"/>')
    return "".join(s) + "</svg>"

# ---------- 图二：一发成功率 vs 一发得分率 ----------
def serve_2025():
    st = collections.defaultdict(lambda: [0, 0, 0, 0])  # 场, 发球分, 一发进, 一发得分
    for r in rows("atp", 2025):
        for p, who in (("w", "winner_name"), ("l", "loser_name")):
            try:
                v = [int(r[f"{p}_{k}"]) for k in ("svpt", "1stIn", "1stWon")]
            except ValueError:
                continue
            s = st[r[who]]
            s[0] += 1
            for i, n in enumerate(v):
                s[i + 1] += n
    return sorted((n, m, fi / sv * 100, fw / fi * 100) for n, (m, sv, fi, fw) in st.items() if m >= 30)

def chart_serve(P):
    W, H, L, R, T, B = 360, 360, 34, 12, 14, 40
    x0, x1, y0, y1 = 52, 74, 60, 82
    X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    assert all(x0 <= p[2] <= x1 and y0 <= p[3] <= y1 for p in P)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="2025 赛季 {len(P)} 名男子球员的一发成功率与一发得分率散点图">']
    for v in range(y0, y1 + 1, 5):
        s.append(f'<line class="grid" x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text class="tick" x="{L-6}" y="{Y(v)+4:.1f}" text-anchor="end">{v}%</text>')
    for v in range(55, 75, 5):
        s.append(f'<text class="tick" x="{X(v):.1f}" y="{H-24}" text-anchor="middle">{v}%</text>')
    s.append(f'<text class="tick" x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle">一发成功率 →　（纵轴：一发得分率）</text>')
    mx, my = statistics.median(p[2] for p in P), statistics.median(p[3] for p in P)
    s.append(f'<line class="med" x1="{X(mx):.1f}" x2="{X(mx):.1f}" y1="{T}" y2="{H-B}"/><line class="med" x1="{L}" x2="{W-R}" y1="{Y(my):.1f}" y2="{Y(my):.1f}"/>')
    for n, m, a, b in P:
        hi = n in ZH
        tip = f"{ZH.get(n, n)}|一发成功率 {a:.1f}%|一发得分率 {b:.1f}%|{m} 场"
        s.append(f'<circle class="dot {"a" if hi else "m"}" cx="{X(a):.1f}" cy="{Y(b):.1f}" r="4"/>')
        if hi:
            end = a > 68 or n == "Carlos Alcaraz"
            dy = {"Taylor Fritz": -6, "Jannik Sinner": -6, "Carlos Alcaraz": 14, "Alexander Zverev": -6}.get(n, 4)
            s.append(f'<text class="lab" x="{X(a)+(-7 if end else 7):.1f}" y="{Y(b)+dy:.1f}" text-anchor="{"end" if end else "start"}">{ZH[n]}</text>')
        s.append(f'<circle class="hit" cx="{X(a):.1f}" cy="{Y(b):.1f}" r="9" data-tip="{esc(tip)}"/>')
    return "".join(s) + "</svg>"

def table(head, body):
    tr = lambda cells, t: "<tr>" + "".join(f"<{t}>{esc(str(c))}</{t}>" for c in cells) + "</tr>"
    return f'<details><summary>看数据表</summary><div class="scroll"><table>{tr(head,"th")}{"".join(tr(r,"td") for r in body)}</table></div></details>'

men, women, P = champions("atp"), champions("wta"), serve_2025()
periods = [(1968, 1979), (1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025)]
m80, m20 = mean_age(men, 1980, 1989), mean_age(men, 2020, 2025)
w10, w20 = mean_age(women, 2010, 2019), mean_age(women, 2020, 2025)
r = statistics.correlation([p[2] for p in P], [p[3] for p in P])
pm = {p[0]: p for p in P}
y25 = [a for c in (men,) for _, a in c[2025]]
SRC = ('数据：<a href="https://www.tennisabstract.com/">Jeff Sackmann / Tennis Abstract</a>，经'
       '<a href="https://github.com/Aneeshers/tennis-sackmann-archive">公开存档</a>（2026 年 6 月快照）；'
       '图与数据表按 <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans">CC BY-NC-SA 4.0</a> 发布。')

age_table = table(["时期", "男单平均（人次）", "女单平均（人次）"],
    [(f"{a}–{b}", "%.1f（%d）" % mean_age(men, a, b), "%.1f（%d）" % mean_age(women, a, b)) for a, b in periods])
serve_table = table(["球员", "场", "一发成功率", "一发得分率"],
    [(ZH.get(n, n), m, f"{a:.1f}%", f"{b:.1f}%") for n, m, a, b in sorted(P, key=lambda p: -p[3])])

page = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
cards = f'''
<article id="champion-age">
<p class="kicker">大满贯密码</p>
<h2>男单冠军比80年代大了约{round(m20[0]-m80[0])}岁</h2>
<p class="sub">大满贯单打冠军夺冠时的年龄，五年滑动平均</p>
<div class="legend"><span class="key a"></span>男单<span class="key b"></span>女单</div>
{chart_age(men, women)}
<ul>
<li>男单：1980 年代平均 {m80[0]:.1f} 岁，2020–2025 年 {m20[0]:.1f} 岁。</li>
<li>女单没有停在高位：2010 年代 {w10[0]:.1f} 岁，2020–2025 年 {w20[0]:.1f} 岁。</li>
<li>男单可能又在换代：2025 年四个冠军都不到 {int(max(y25))+1} 岁。</li>
</ul>
{age_table}
<p class="note">口径：公开赛时代大满贯单打决赛胜者，按夺冠时年龄；同一人多次夺冠按多次计。1968–2025，男女各 {sum(map(len,men.values()))} 和 {sum(map(len,women.values()))} 人次。{SRC}</p>
</article>
<article id="first-serve">
<p class="kicker">打法研究所</p>
<h2>一发进得多，得分率未必高</h2>
<p class="sub">2025 赛季男子球员的一发成功率与一发得分率，虚线为中位数</p>
{chart_serve(P)}
<ul>
<li>两项几乎不同步（相关系数 {r:.2f}），进区率高的人一发得分率并不更高。</li>
<li>兹维列夫进区最多（{pm["Alexander Zverev"][2]:.1f}%）；辛纳只进 {pm["Jannik Sinner"][2]:.1f}%，但得分 {pm["Jannik Sinner"][3]:.1f}%。</li>
<li>这里说的是一发得分，不是胜负，也不代表因果。</li>
</ul>
{serve_table}
<p class="note">口径：一发成功率＝一发进区数÷总发球分；一发得分率＝一发得分÷一发进区数。2025 年巡回赛级别单打正赛中有发球统计的场次，至少 30 场的 {len(P)} 人。未按场地和对手分层。{SRC}</p>
</article>'''
(Path(__file__).parent / "docs" / "index.html").write_text(page.replace("<!--CARDS-->", cards), encoding="utf-8")
print(len(P), m80, m20, w10, w20, r)
