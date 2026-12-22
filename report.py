"""Generate a standalone SVG from the case-level benchmark results."""
import csv
from html import escape
from pathlib import Path

from benchmark import summarize

FLOW = {"0.18 LPS": "0.18 L/s", "0.47 LPS": "0.47 L/s", "ND": "No flow", "Transient": "Transient"}
KINDS = ["CC", "GL", "LC", "OL", "NL"]
COLORS = ["#c9d6e2", "#df7044", "#bd3470", "#137873"]


def render(rows):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 410" role="img">',
           '<title>Leak detection results by held-out flow and sensor pair</title>',
           '<rect width="1080" height="410" rx="16" fill="#f5f8fb"/>',
           '<g font-family="Arial, sans-serif" fill="#182f47">']

    def text(x, y, content, size=15, weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{escape(content)}</text>')

    text(28, 42, "Which leaks did each detector catch?", 26, 700)
    text(28, 70, "One square per paired recording. Each column group was excluded from training.", 17)
    for i, flow in enumerate(FLOW.values()):
        x = 174 + i * 185
        text(x + 38, 112, flow, 17, 700)
        text(x + 6, 138, "Branch", 14)
        text(x + 104, 138, "Loop", 14)
    text(925, 112, "Leaks", 15, 700)
    text(998, 112, "False", 15, 700)
    text(925, 138, "found", 14)
    text(998, 138, "alarms", 14)
    cells = {(r["model"], r["case"]): r for r in rows}
    for i, summary in enumerate(summarize(rows)):
        y = 165 + 38 * i
        name = summary["model"]
        text(28, y + 13, name, 17, 700)
        for j, flow in enumerate(FLOW):
            for k, net in enumerate(["BR", "LO"]):
                for m, kind in enumerate(KINDS):
                    row = cells[name, f"{net}_{kind}_{flow}"]
                    x = 174 + j * 185 + k * 86 + m * 16
                    color = COLORS[row["leak"] * 2 + row["alarm"]]
                    svg.append(f'<rect x="{x}" y="{y}" width="14" height="18" rx="3" fill="{color}">'
                               f'<title>{escape(row["case"])}</title></rect>')
        text(925, y + 13, f'{summary["hits"]}/32', 16)
        text(998, y + 13, f'{summary["false_alarms"]}/8', 16)
    for x, label, color in zip([28, 217, 401, 574], ["Detected leak", "Missed leak", "False alarm", "Correct control"],
                               [COLORS[3], COLORS[2], COLORS[1], COLORS[0]]):
        svg.append(f'<rect x="{x}" y="328" width="16" height="16" rx="3" fill="{color}"/>')
        text(x + 24, 342, label, 16)
    text(28, 381, "In each set of five, read left to right: circumferential crack, gasket, longitudinal crack, orifice, no leak.", 16)
    return "\n".join(svg + ["</g></svg>"])


if __name__ == "__main__":
    with Path("results/predictions.csv").open() as source:
        rows = [{**r, "leak": int(r["leak"]), "alarm": int(r["alarm"]), "score": float(r["score"])}
                for r in csv.DictReader(source)]
    Path("results/comparison.svg").write_text(render(rows), encoding="utf-8")
