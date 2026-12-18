"""Draws the GitHub contribution grid as a dark SVG using GitHub's own dark-mode greens."""
import re, sys, urllib.request, datetime as dt
from xml.sax.saxutils import escape

USER = sys.argv[1] if len(sys.argv) > 1 else "Rohith1460"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/contributions.svg"
COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]  # GitHub dark levels 0-4

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                             headers={"User-Agent": "profile-readme-graph"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

days = {}
for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
    d = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
    l = re.search(r'data-level="(\d)"', tag)
    if d and l:
        days[d.group(1)] = int(l.group(1))
total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
if len(days) < 300:
    sys.exit(f"only parsed {len(days)} days, leaving the old graph in place")

dates = sorted(days)
start = dt.date.fromisoformat(dates[0])
start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
end = dt.date.fromisoformat(dates[-1])

CELL, GAP, LEFT, TOP = 11, 3, 34, 26
weeks = (end - start).days // 7 + 1
W = LEFT + weeks * (CELL + GAP) + 10
H = TOP + 7 * (CELL + GAP) + 30
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{F}">',
     f'<rect width="{W}" height="{H}" rx="8" fill="#0d1117"/>']
last_month = None
d = start
while d <= end:
    w = (d - start).days // 7
    r = (d.weekday() + 1) % 7
    x = LEFT + w * (CELL + GAP)
    y = TOP + r * (CELL + GAP)
    if r == 0 and d.month != last_month and d.day <= 7:
        s.append(f'<text x="{x}" y="{TOP-8}" font-size="10" fill="#7d8590">{d.strftime("%b")}</text>')
        last_month = d.month
    lvl = days.get(d.isoformat())
    if lvl is not None:
        s.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{COLORS[lvl]}"/>')
    d += dt.timedelta(days=1)
for r, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
    s.append(f'<text x="4" y="{TOP + r*(CELL+GAP) + 9}" font-size="10" fill="#7d8590">{name}</text>')
ly = H - 14
if total:
    s.append(f'<text x="{LEFT}" y="{ly+9}" font-size="11" fill="#7d8590">{escape(total.group(1))} contributions in the last year</text>')
lx = W - 10 - 5 * (CELL + GAP) - 34
s.append(f'<text x="{lx-30}" y="{ly+9}" font-size="10" fill="#7d8590">Less</text>')
for i, c in enumerate(COLORS):
    s.append(f'<rect x="{lx + i*(CELL+GAP)}" y="{ly}" width="{CELL}" height="{CELL}" rx="2" fill="{c}"/>')
s.append(f'<text x="{lx + 5*(CELL+GAP) + 2}" y="{ly+9}" font-size="10" fill="#7d8590">More</text>')
s.append("</svg>")
open(OUT, "w").write("\n".join(s))
print(f"wrote {OUT}: {len(days)} days")
