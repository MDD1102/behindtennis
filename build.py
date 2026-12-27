#!/usr/bin/env python3
"""一条命令：从数据快照生成结果表、网站和发布用图片。
  python3 build.py            结果表 + 网站
  python3 build.py --export   另外导出图片到 out/（需要 playwright）
  python3 build.py --commercial  只处理允许商用的选题
数据目录默认 data/raw/tennis-sackmann-archive，可用环境变量 BT_DATA 覆盖。"""
import csv, html, importlib.util, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
esc = html.escape
CREDIT = {"nc": ('数据：<a href="https://www.tennisabstract.com/">Jeff Sackmann / Tennis Abstract</a>，经'
                 '<a href="https://github.com/Aneeshers/tennis-sackmann-archive">公开存档</a>（2026 年 6 月快照）。'
                 '图与数据表按 <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans">CC BY-NC-SA 4.0</a> 发布，仅限非商业使用。')}

def load(folder):
    spec = importlib.util.spec_from_file_location(folder.name.replace("-", "_"), folder / "topic.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def topics(commercial=False):
    for folder in sorted((ROOT / "topics").iterdir()):
        if (folder / "topic.py").exists():
            mod = load(folder)
            if commercial and mod.META["license"] == "nc":
                continue
            yield folder, mod.META, mod.build()

def card(slug, meta, t):
    legend = "".join(f'<span class="key {c}"></span>{n}' for c, n in t["legend"])
    row = lambda cells, tag: "<tr>" + "".join(f"<{tag}>{esc(str(c))}</{tag}>" for c in cells) + "</tr>"
    return f'''<article id="{slug}">
<p class="kicker">{meta["column"]}</p>
<h2>{esc(t["title"])}</h2>
<p class="sub">{esc(t["sub"])}</p>
<div class="legend">{legend}</div>
{t["chart"]}
<ul>{"".join(f"<li>{esc(p)}</li>" for p in t["points"])}</ul>
<details><summary>看数据表</summary><div class="scroll"><table>{row(t["head"], "th")}{"".join(row(r, "td") for r in t["rows"])}</table></div></details>
<p class="note">口径：{esc(t["scope"])}{CREDIT[meta["license"]]}</p>
</article>'''

def main():
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    cards, nav = [], []
    for folder, meta, t in topics("--commercial" in sys.argv):
        slug = folder.name[4:]
        with open(folder / "result.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(t["head"])
            w.writerows(t["rows"])
        cards.append(card(slug, meta, t))
        nav.append(f'<a href="#{slug}">{esc(t["title"])}</a>')
    page = template.replace("<!--NAV-->", "".join(nav)).replace("<!--CARDS-->", "\n".join(cards))
    if "--commercial" not in sys.argv:
        (ROOT / "docs/index.html").write_text(page, encoding="utf-8")
    if "--export" in sys.argv:
        import subprocess
        subprocess.run(["node", str(ROOT / "export.js")], check=True)
    print(f"{len(cards)} 个选题")

if __name__ == "__main__":
    main()
