"""手机竖版图表。颜色走 CSS 类，深浅色由页面决定。"""
import html, statistics
esc = html.escape
W = 360

def _svg(h, label, parts):
    return f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}">' + "".join(parts) + "</svg>"

def _text(x, y, s, cls="tick", anchor="start"):
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{esc(str(s))}</text>'

def scatter(label, points, xr, yr, xstep, ystep, xlabel, ylabel, xfmt="{}%", yfmt="{}%", nudge=None):
    """points: (x, y, 标签或 None, 提示文字)"""
    H, L, R, T, B = 360, 36, 12, 24, 40
    X = lambda v: L + (v - xr[0]) / (xr[1] - xr[0]) * (W - L - R)
    Y = lambda v: T + (yr[1] - v) / (yr[1] - yr[0]) * (H - T - B)
    for x, y, *_ in points:
        assert xr[0] <= x <= xr[1] and yr[0] <= y <= yr[1], (label, x, y)
    s = [_text(2, 12, ylabel)]
    for v in range(yr[0], yr[1] + 1, ystep):
        s += [f'<line class="grid" x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>', _text(L - 6, Y(v) + 4, yfmt.format(v), anchor="end")]
    for v in range(xr[0], xr[1] + 1, xstep):
        s.append(_text(X(v), H - 24, xfmt.format(v), anchor="middle"))
    s.append(_text((L + W - R) / 2, H - 6, xlabel + " →", anchor="middle"))
    mx, my = statistics.median(p[0] for p in points), statistics.median(p[1] for p in points)
    s.append(f'<line class="med" x1="{X(mx):.1f}" x2="{X(mx):.1f}" y1="{T}" y2="{H-B}"/><line class="med" x1="{L}" x2="{W-R}" y1="{Y(my):.1f}" y2="{Y(my):.1f}"/>')
    for x, y, name, tip in sorted(points, key=lambda p: p[2] is not None):
        s.append(f'<circle class="dot {"a" if name else "m"}" cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4"/>')
        if name:
            end = X(x) > W * .65
            dx, dy = (nudge or {}).get(name, (0, 4))
            s.append(_text(X(x) + (-7 if end else 7) + dx, Y(y) + dy, name, "lab", "end" if end else "start"))
        s.append(f'<circle class="hit" cx="{X(x):.1f}" cy="{Y(y):.1f}" r="9" data-tip="{esc(tip)}"/>')
    return _svg(H, label, s)

def hbars(label, rows, vmax, groups=("a",)):
    """rows: (名称, [每组 (值, 显示文字)], 提示)。水平条，从 0 起。"""
    L, R, bh, gap = 92, 52, 14 if len(groups) == 1 else 11, 14
    s, y = [], 4
    for name, vals, tip in rows:
        block = len(vals) * (bh + 2)
        s.append(_text(L - 8, y + block / 2 + 3, name, "lab", "end"))
        for i, (v, shown) in enumerate(vals):
            w = max(v / vmax * (W - L - R), 0)
            yy = y + i * (bh + 2)
            s.append(f'<rect class="bar {groups[i]}" x="{L}" y="{yy}" width="{w:.1f}" height="{bh}" rx="3"/>')
            s.append(_text(L + w + 6, yy + bh - 2, shown, "tick"))
        s.append(f'<rect class="hit" x="0" y="{y}" width="{W}" height="{block}" data-tip="{esc(tip)}"/>')
        y += block + gap
    return _svg(y, label, s)

def lines(label, xs, series, yr, ystep, xticks, tips):
    """series: (类名, 标签, [y])"""
    H, L, R, T, B = 300, 30, 40, 12, 26
    X = lambda v: L + (v - xs[0]) / (xs[-1] - xs[0]) * (W - L - R)
    Y = lambda v: T + (yr[1] - v) / (yr[1] - yr[0]) * (H - T - B)
    s = []
    for v in range(yr[0], yr[1] + 1, ystep):
        s += [f'<line class="grid" x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>', _text(L - 6, Y(v) + 4, v, anchor="end")]
    for v in xticks:
        s.append(_text(X(v), H - 8, v, anchor="middle"))
    for cls, name, ys in series:
        s.append(f'<polyline class="line {cls}" points="{" ".join(f"{X(x):.1f},{Y(v):.1f}" for x, v in zip(xs, ys))}"/>')
        s.append(f'<circle class="dot {cls}" cx="{X(xs[-1]):.1f}" cy="{Y(ys[-1]):.1f}" r="4"/>')
        s.append(_text(X(xs[-1]) + 7, Y(ys[-1]) + 4, name, "lab"))
    w = (W - L - R) / (len(xs) - 1)
    for x, tip in zip(xs, tips):
        s.append(f'<rect class="hit" x="{X(x)-w/2:.1f}" y="{T}" width="{w:.1f}" height="{H-T-B}" data-tip="{esc(tip)}"/>')
    return _svg(H, label, s)
