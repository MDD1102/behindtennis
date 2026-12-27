"""读取快照与自建表。指标口径全项目只在这里定义。"""
import collections, csv, os
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = Path(os.environ.get("BT_DATA", ROOT / "data/raw/tennis-sackmann-archive"))
SNAPSHOT = "83733587353df8a41f2fd4f516147d5aa83f5a8d"
MIN_MATCHES = 20   # 赛季排行门槛
SURFACE = {"Hard": "硬地", "Clay": "红土", "Grass": "草地"}

with open(ROOT / "data/curated/names-zh.csv", encoding="utf-8") as f:
    ZH = {r["name"]: r["zh"] for r in csv.DictReader(f)}
zh = lambda n: ZH.get(n, n)

@lru_cache(maxsize=None)
def matches(tour, year):
    with open(RAW / tour / f"{tour}_matches_{year}.csv", encoding="utf-8") as f:
        return tuple(csv.DictReader(f))

def years(tour, a, b):
    for y in range(a, b + 1):
        yield from ((y, r) for r in matches(tour, y))

def slam_finals(tour, a, b):
    return [(y, r) for y, r in years(tour, a, b) if r["tourney_level"] == "G" and r["round"] == "F"]

KEYS = ("ace", "svpt", "1stIn", "1stWon", "2ndWon", "SvGms", "bpSaved", "bpFaced")

@lru_cache(maxsize=None)
def season(tour, year, min_matches=MIN_MATCHES):
    """有完整发球统计的场次，按球员汇总并算好指标。"""
    st = collections.defaultdict(collections.Counter)
    for r in matches(tour, year):
        for p, o, side in (("w", "l", "winner"), ("l", "w", "loser")):
            try:
                me = {k: int(r[f"{p}_{k}"]) for k in KEYS}
                opp = {k: int(r[f"{o}_{k}"]) for k in KEYS}
            except ValueError:
                continue
            s = st[r[f"{side}_name"]]
            s.update(me)
            s["m"] += 1
            s["win"] += p == "w"
            s["ret_pts"] += opp["svpt"]
            s["ret_won"] += opp["svpt"] - opp["1stWon"] - opp["2ndWon"]
            if r[f"{side}_ht"]:
                s["ht"] = int(r[f"{side}_ht"])
    out = []
    for n, s in sorted(st.items()):
        if s["m"] < min_matches:
            continue
        out.append(dict(
            name=n, m=s["m"], ht=s["ht"] or None,
            first_in=s["1stIn"] / s["svpt"] * 100,
            first_won=s["1stWon"] / s["1stIn"] * 100,
            second_won=s["2ndWon"] / (s["svpt"] - s["1stIn"]) * 100,
            ace=s["ace"] / s["svpt"] * 100,
            hold=(s["SvGms"] - (s["bpFaced"] - s["bpSaved"])) / s["SvGms"] * 100,
            ret=s["ret_won"] / s["ret_pts"] * 100,
            win=s["win"] / s["m"] * 100))
    return out
