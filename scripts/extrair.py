import xml.etree.ElementTree as E
import json
from pathlib import Path

# Coordenadas da coluna de objetivos nas edições identificadas em fontes.json.
# O intervalo de páginas é inclusivo e segue a ordem dos documentos do manifesto.
ranges = [
    (6, 12),
    (6, 13),
    (12, 42),
    (12, 37),
    (5, 10),
    (5, 10),
    (5, 11),
    (5, 13),
    (7, 12),
    (6, 11),
]


def tidy(s):
    return " ".join(s.replace("\xad", "").split())


def paras(items, gap):
    lines = []
    for x, y, font, s in sorted(items, key=lambda t: (t[1], t[0])):
        if lines and abs(y - lines[-1][0]) <= 2:
            lines[-1][1].append((x, s))
        else:
            lines.append([y, [(x, s)], font])
    out = []
    prev = -100
    for y, chunks, font in lines:
        s = " ".join(c[1] for c in sorted(chunks))
        if y - prev > gap:
            out.append([y, font, s])
        else:
            out[-1][2] += " " + s
        prev = y
    return out


allrows = []
for n, (start, end) in enumerate(ranges):
    math = n in (2, 3)
    rows = []
    for p in E.parse(f"{n}.xml").findall("page")[start - 1 : end]:
        page = int(p.get("number"))
        items = [
            (
                int(t.get("left")),
                int(t.get("top")),
                t.get("font"),
                tidy("".join(t.itertext())),
            )
            for t in p.findall("text")
        ]
        if math:
            header = next(
                (y for x, y, f, s in items if s.startswith("OBJETIVOS DE APREND")), None
            )
            top = header + 52 if header else 85
            bounds = (207, 535)
        else:
            top = 255 if page == start else 205
            bounds = (
                [245, 245, 0, 0, 240, 240, 240, 242, 243, 243][n],
                [708, 708, 0, 0, 708, 708, 708, 715, 718, 718][n],
            )
        items = [i for i in items if i[3] and top <= i[1] < 840]
        left, right = bounds
        cols = [("label", [(x, y, f, s) for x, y, f, s in items if 75 <= x < left - 5])]
        obj = [t for t in items if left - 3 <= t[0] < right - 1]
        if n in [0, 1] and page == 6:
            cols.extend(
                [
                    ("text", [t for t in obj if t[0] < 463]),
                    ("text2", [t for t in obj if t[0] >= 463]),
                ]
            )
        else:
            cols.append(("text", obj))
        pr = []
        for role, group in cols:
            for y, font, s in paras(group, 21 if math else 25):
                pr.append([page, y, role, font, tidy(s)])
        if n in [0, 1] and page == 6:
            pr.sort(key=lambda r: (r[2] == "text2", r[1], r[2]))
        else:
            pr.sort(key=lambda r: (r[1], r[2]))
        rows.extend(pr)
    allrows.append(rows)

Path("raw.json").write_text(json.dumps(allrows, ensure_ascii=False))
