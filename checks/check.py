#!/usr/bin/env python3
"""发布前的自动检查：结果表能复算、标题不超长、授权标记有效、网站与数据一致。"""
import csv, io, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build

bad = []
page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
cards = []
for folder, meta, t in build.topics():
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(t["head"]); w.writerows(t["rows"])
    if (folder / "result.csv").read_text(encoding="utf-8") != buf.getvalue():
        bad.append(f"{folder.name}: result.csv 与复算结果不一致")
    if len(t["title"]) > 20:
        bad.append(f"{folder.name}: 标题超过 20 字")
    if meta["license"] not in build.CREDIT:
        bad.append(f"{folder.name}: 未知授权标记 {meta['license']}")
    if len(t["points"]) > 3:
        bad.append(f"{folder.name}: 注解超过 3 条")
    if build.card(folder.name[4:], meta, t) not in page:
        bad.append(f"{folder.name}: docs/index.html 不是最新，重跑 build.py")
if any(m["license"] == "nc" for _, m, _ in build.topics(commercial=True)):
    bad.append("非商业数据进入了商用队列")
print("\n".join(bad) or "检查通过")
sys.exit(bool(bad))
