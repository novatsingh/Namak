"""Print medians and quartiles. Regenerate chart.svg from raw results."""
import json
import statistics as stats
import sys
from html import escape
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit("Usage: report.py results.json [reverse.json]")
data = json.loads(Path(sys.argv[1]).read_text())
for path in sys.argv[2:]:
    extra = json.loads(Path(path).read_text())
    for field in ("cpu", "logical_cpu", "os", "python", "versions"):
        assert extra[field] == data[field], field
    for key, first in data["results"].items():
        second = extra["results"][key]
        for field in ("expected", "bytes", "sha256", "limit"):
            assert first.get(field) == second.get(field), (key, field)
        for name, samples in first["samples"].items():
            samples.extend(second["samples"][name])
    data["rounds"] += extra["rounds"]
rows = data["results"]
columns = [
    ("lines-regular", "Newlines", "Repeated"),
    ("lines-varied", "Newlines", "Varied"),
    ("words-regular", "Word count", "Repeated"),
    ("words-varied", "Word count", "Varied"),
    ("primes", "Primes", "< 200,000"),
]
names = data["order"]
times = {}
for key, title, subtitle in columns:
    times[key] = {}
    print(key)
    for name in names:
        samples = rows[key]["samples"][name]
        assert len(samples) == data["rounds"]
        ms = [s[0] for s in samples]
        q1, m, q3 = stats.quantiles(ms, method="inclusive")
        times[key][name] = m
        print(f"{name:6} {m:7.2f} ms    middle 50% {q1:7.2f} to {q3:7.2f} ms")

ink, muted, accent, teal = "#142138", "#44546B", "#AB401D", "#00695D"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="1110" viewBox="0 0 1560 1110">',
    '<title>Namak 0.38 and five compiled implementations on one Linux CPU</title>',
    '<desc>Median elapsed milliseconds. Each column has its own zero-based scale. '
    'The lowest time in each column has a green dot.</desc>',
    '<g font-family="Inter, Arial, sans-serif">',
]


def rect(x, y, w, h, color):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')


def label(x, y, text, size, color=ink, weight=400, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
               f'text-anchor="{anchor}" fill="{color}">{escape(text)}</text>')


rect(0, 0, 1560, 1110, "#FFFFFF")
rect(0, 0, 1560, 12, accent)
label(60, 76, "NAMAK  0.38.0", 29, accent, 700)
label(1500, 76, "LINUX  /  AMD EPYC 9V74  /  ONE LOGICAL CPU", 24, muted, 700, "end")
label(57, 164, "Six languages, five timing tests", 67, ink, 700)
label(60, 222, f"Median of {data['rounds']} runs in milliseconds, including startup. Lower is faster.", 32, muted)
rect(60, 262, 1440, 2, ink)
label(60, 349, "Language", 30, ink, 700)
for index, (key, title, subtitle) in enumerate(columns):
    x = 370 + index * 250
    label(x, 311, title, 29, ink, 700, "middle")
    label(x, 350, subtitle, 26, muted, 400, "middle")
for i, name in enumerate(names):
    y = 376 + i * 88
    if name == "Namak":
        rect(42, y, 1476, 88, "#FFF1E9")
    rect(60, y, 1440, 1, "#D0D8E2")
    label(60, y + 55, name, 35, accent if name == "Namak" else ink, 700)
    for j, (key, _, _) in enumerate(columns):
        x = 370 + j * 250
        values = times[key]
        low = values[name] == min(values.values())
        color = teal if low else (accent if name == "Namak" else ink)
        label(x, y + 44, f"{values[name]:.2f}", 36, color, 700 if low or i == 0 else 400, "middle")
        if low:
            svg.append(f'<circle cx="{x-83}" cy="{y+31}" r="7" fill="{teal}"/>')
        rect(x - 94, y + 61, 188, 8, "#E1E7ED")
        bar = teal if low else (accent if i == 0 else "#8294AD")
        rect(x - 94, y + 61, round(188 * values[name] / max(values.values()), 2), 8, bar)
rect(60, 904, 1440, 2, ink)
svg.append(f'<circle cx="69" cy="951" r="8" fill="{teal}"/>')
label(91, 960, "Lowest median", 26, teal, 700)
label(355, 960, "Each column has its own scale starting at zero.", 26, muted)
label(60, 1012, "64 MiB of cached text per file test. Word count includes lines and bytes. Primes use trial division.", 26, muted)
label(60, 1070, "github.com/novatsingh/Namak/tree/main/bench/six38", 26, ink, 700)
Path("chart.svg").write_text("\n".join(svg + ["</g></svg>"]) + "\n")
