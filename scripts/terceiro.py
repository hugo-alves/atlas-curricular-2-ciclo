"""Lê as colunas dos objetivos das edições do 3.º ciclo fixadas no manifesto."""

import hashlib
import re
import xml.etree.ElementTree as ET

# Primeira página das tabelas. A DGE publica algumas componentes por ciclo.
START = {
    "pt": 5,
    "mat": 12,
    "ef": 5,
    "ing": 5,
    "tic": 6,
    "cn": 7,
    "ev": 6,
    "et": 9,
    "em": 8,
    "al": 6,
    "es": 8,
    "fr": 7,
    "hist": 6,
    "fq": 5,
    "emrc": 8,
    "emre": 8,
}
GEOGRAPHY = {
    "geo7": (7, 11, (241, 418, 602, 794)),
    "geo8": (6, 12, (242, 428, 614, 800)),
    "geo9": (7, 13, (242, 428, 614, 800)),
}
GEO_TOPICS = [
    "Localizar e compreender os lugares e as regiões",
    "Problematizar e debater as inter-relações entre fenómenos e espaços geográficos",
    "Comunicar e participar",
]


def clean(text):
    text = re.sub(r"[Ѻ\uf096\uf0a7\uf0b7\u00ad]", "", text).replace("\uf02d", "–")
    text = re.sub(r" +([,.;:!?)])", r"\1", text).replace("( ", "(")
    return " ".join(text.split())


def blocks(page, top, left, right, gap):
    """Reconstrói os parágrafos de uma coluna sem misturar as outras."""
    lines = []
    for x, y, font, text in page:
        if not (top <= y < 829 and left <= x < right):
            continue
        if lines and y - lines[-1][0] <= 6:
            lines[-1][1].append((x, font, text))
        else:
            lines.append((y, [(x, font, text)]))
    out = []
    previous = 0
    for y, parts in lines:
        parts.sort()
        text = clean(" ".join(t for _, _, t in parts))
        if not text:
            continue
        if (
            not out
            or y - previous > gap
            or (parts[0][1] == "1" and out[-1][1] != "1" and parts[0][0] < 270)
            or (out[-1][1] == "1" and parts[0][1] in ("8", "9") and gap < 30)
        ):
            out.append([y, parts[0][1], text])
        else:
            out[-1][2] = clean(out[-1][2] + " " + text)
        previous = y
    return out


def domain_name(s):
    s = s.replace("TRANSFORMAÇÃ O", "TRANSFORMAÇÃO").replace(
        "SUSTENTABILI- DADE", "SUSTENTABILIDADE"
    )
    s = s.replace("REPRESENTA- ÇÕES", "REPRESENTAÇÕES").replace(
        "DESENVOL- VIMENTO", "DESENVOLVIMENTO"
    )
    s = s.replace("ECONOMICAS", "ECONÓMICAS").replace(
        "temáticas/ situacionais", "temáticas/situacionais"
    )
    if s.isupper():
        s = s.capitalize()
        s = re.sub(
            r"\b(?:x[ivx]+|ii|portugal|europa|terra|mediterrâneo)\b",
            lambda m: m[0].upper() if m[0].startswith(("x", "i")) else m[0].title(),
            s,
        )
    return s


def events(key, pages):
    sub = key[:-1]
    if sub == "cd":
        for n, page in enumerate(pages, 1):
            if not any("3.º CICLO" in s for x, y, f, s in page if y < 150):
                continue
            yield (
                n,
                "domain",
                " ".join(t for _, _, t in blocks(page, 220, 120, 310, 33)),
            )
            for _, _, s in blocks(page, 220, 333, 775, 26):
                yield n, "text", s
        return
    start = GEOGRAPHY[key][0] if sub == "geo" else (7 if key == "emrc7" else START[sub])
    for n, page in enumerate(pages, 1):
        if n < start or (sub == "pt" and n >= 12):
            continue
        top = (245 if sub == "emre" else 266) if n == start else 200
        if sub == "geo":
            _, end, bounds = GEOGRAPHY[key]
            if n > end:
                break
            top = 330 if n == start else 235
            labels = blocks(page, top, 80, 230, 25)
            split = labels[0][0] if labels else 850
            for lower, upper in [(top, split), (split, 850)]:
                if lower == split and labels:
                    yield n, "domain", labels[0][2]
                for i, (l, r) in enumerate(zip(bounds, bounds[1:])):
                    for y, font, s in blocks(page, lower, l - 1, r - 1, 23):
                        if y < upper and font != ("36" if key == "geo8" else "35"):
                            yield n, "geo" + str(i), s
            continue
        if sub == "mat":
            header = next(
                ((x, y) for x, y, f, s in page if s.startswith("OBJETIVOS DE")), None
            )
            if header:
                left, y = header
                right = next(
                    x for x, _, _, s in page if s.startswith("AÇÕES ESTRATÉGICAS")
                )
                top = y + (70 if n == 12 else 45)
            else:
                top = 85
            gap = 21
        else:
            left, right, gap = 235, 708, 23
            if sub in ("em", "et", "ev", "tic", "pt", "ing", "fr", "emrc", "al", "ef"):
                gap = 25
            if sub == "fr":
                page = [t for t in page if t[3] != "-"]
                top = 295 if n == start else 220
        labels = blocks(page, top, 80, left - 4, 32 if sub == "cn" else gap)
        rows = [(y - 4, "label", f, s) for y, f, s in labels]
        if sub == "pt" and n in (5, 6):
            # Oralidade tem duas colunas até ao início da Leitura.
            split = next((y for y, _, s in labels if s == "LEITURA"), 850)
            for l, r in [(235, 464), (464, 708)]:
                rows.extend(
                    (y, "body", f, s)
                    for y, f, s in blocks(page, top, l, r, gap)
                    if y < split
                )
            top = split
        rows.extend(
            (y, "body", f, s) for y, f, s in blocks(page, top, left - 3, right - 1, gap)
        )
        if sub == "pt" and n in (5, 6):
            rows.sort(key=lambda t: t[0] if t[1] == "label" or t[0] >= split else 300)
        else:
            rows.sort()
        for y, role, f, s in rows:
            if role == "label":
                if sub != "mat" or s.isupper():
                    yield n, "domain", s
                elif f in ("23", "33" if key == "mat9" else "32"):
                    if s.startswith("recursos para a divulgação"):
                        continue
                    if s == "Público-alvo e":
                        s += " recursos para a divulgação do estudo"
                    yield n, "leaf", s
                else:
                    yield n, "topic", s
            elif (
                sub in ("pt", "ing", "fr", "al", "es", "hist", "fq", "cn") and f == "1"
            ):
                yield n, "topic", s
            else:
                yield n, "text", s


def read(key, xml):
    pages = []
    for page in ET.parse(xml).findall("page"):
        parts = [
            (
                int(t.get("left")),
                int(t.get("top")),
                t.get("font"),
                clean("".join(t.itertext())),
            )
            for t in page.findall("text")
        ]
        pages.append(sorted((p for p in parts if p[3]), key=lambda p: (p[1], p[0])))
    return list(events(key, pages))


# Agrupamentos editoriais onde os PDF não dão títulos intermédios.
TOPICS = {
    "pt7": {
        13: "Géneros e leitura em voz alta",
        15: "Interpretação e organização da informação",
        20: "Publicidade e opinião",
        24: "Obras e interpretação literária",
        30: "Expressão e projeto de leitura",
        33: "Produção e revisão de textos",
        41: "Classes de palavras e flexão verbal",
        45: "Sintaxe e classificação de orações",
        47: "Léxico, variação e pontuação",
    },
    "pt8": {
        12: "Géneros e leitura em voz alta",
        15: "Interpretação e organização da informação",
        20: "Obras e interpretação literária",
        25: "Expressão e projeto de leitura",
        29: "Produção e revisão de textos",
        37: "Classes de palavras e flexão verbal",
        40: "Sintaxe e subordinação",
        44: "Léxico e variação linguística",
    },
    "pt9": {
        11: "Géneros e leitura em voz alta",
        13: "Interpretação e organização da informação",
        20: "Obras e interpretação literária",
        24: "Expressão e projeto de leitura",
        28: "Argumentação e resumo",
        30: "Planeamento, redação e revisão",
        38: "Evolução e variação da língua",
        42: "Sintaxe e uso da língua",
        45: "Semântica e comunicação",
    },
    "cn8": {
        1: "Condições da Terra para a vida",
        6: "Células e organização biológica",
        10: "Ecossistemas e interações",
        15: "Cadeias tróficas e ciclos de matéria",
        21: "Sucessão ecológica e conservação",
        24: "Catástrofes e poluição",
        28: "Recursos naturais e ordenamento do território",
        34: "Gestão de resíduos e sustentabilidade",
    },
    "cn9": {
        1: "Saúde e qualidade de vida",
        8: "Organização do corpo humano",
        10: "Alimentação e nutrição",
        14: "Sistema digestivo",
        17: "Sangue, imunidade e circulação",
        25: "Sistema linfático",
        26: "Sistema respiratório",
        31: "Suporte básico de vida",
        34: "Excreção e pele",
        38: "Sistema nervoso",
        41: "Sistema hormonal",
        43: "Reprodução e saúde sexual",
        49: "Genética e hereditariedade",
    },
}


def normalize(s):
    s = s.replace("𝑥 2,", "𝑥²,").replace("simetri as", "simetrias")
    s = s.replace("preserva- ção", "preservação").replace(
        "generaliza- ções", "generalizações"
    )
    return re.sub(r"(\w)- (\w)", r"\1-\2", s)


def english_parts(item):
    split = item.pop("quebra", None)
    if item["tipo"] != "aprendizagem":
        yield item
        return
    offset = 0
    for part in item["texto"].split("; "):
        start, end = item["pagina"], item["paginaFinal"]
        if split is not None:
            if offset >= split:
                start = end
            elif offset + len(part) <= split:
                end = start
        yield dict(
            item,
            pagina=start,
            paginaFinal=end,
            texto=part[:1].upper() + part[1:].rstrip(".") + ".",
        )
        offset += len(part) + 2


def extract(key, xml):
    rows = read(key, xml)
    sub = key[:-1]
    if key == "mat9":
        # Na p. 22, o segundo objetivo ainda trata dos casos notáveis.
        i = next(
            i
            for i, (_, _, t) in enumerate(rows)
            if t.startswith("Generalizar casos notáveis")
        )
        rows[i - 1], rows[i] = rows[i], rows[i - 1]
    if key == "mat8":
        # No quadro da p. 36, a linha do volume antecede o respetivo rótulo.
        rows[-1], rows[-2] = rows[-2], rows[-1]
    domain = topic = leaf = ""
    items = []
    previous = {}
    for i, (page, role, s) in enumerate(rows):
        if role == "domain":
            domain, topic, leaf = domain_name(s), "", ""
            continue
        s = normalize(s)
        if s == "O aluno deve ser capaz de:":
            continue
        if role == "topic" or (sub == "ef" and s.startswith(("SUBÁREA", "OUTRAS"))):
            topic, leaf = s.removeprefix("Subtema: ").strip("[]"), ""
            if topic.startswith("As dificuldades económicas dos anos 30 Entre"):
                topic = topic.replace("30 Entre", "30 · Entre")
            continue
        if role == "leaf":
            if s == "Reflexão deslizante":
                items[-2]["subtema"] += " e reflexão deslizante"
            else:
                leaf = s
            continue
        if role.startswith("geo"):
            topic = GEO_TOPICS[int(role[-1])]
        topic = TOPICS.get(key, {}).get(i, topic)
        last = previous.get((domain, topic, leaf))
        if last and (
            (last["paginaFinal"] + 1 == page and last["texto"][-1] not in ".;:!?)”»]")
            or (sub == "fr" and s[0].islower())
        ):
            if sub == "ing":
                last["quebra"] = len(last["texto"])
            last["texto"] += " " + s
            last["paginaFinal"] = page
            continue
        kind = "aprendizagem"
        if domain.startswith("Áreas temáticas"):
            kind = "área temática"
        elif topic.startswith("Sugestão") or s.startswith("*"):
            kind = "sugestão"
        elif sub == "ef" and (
            s.startswith(("Nota", "Consulte", "O aluno desenvolve")) or s[0].isdigit()
        ):
            kind = "orientação"
            topic = "Orientações"
        item = {
            "fonte": key,
            "dominio": domain,
            "tema": topic,
            "subtema": leaf,
            "tipo": kind,
            "texto": s,
            "pagina": page,
            "paginaFinal": page,
        }
        items.append(item)
        previous[domain, topic, leaf] = item
    if sub == "ing":
        # Mesma granularidade das enumerações de Inglês do 2.º ciclo.
        items = [part for item in items for part in english_parts(item)]
    for item in items:
        signature = "|".join(item[k] for k in ("dominio", "tema", "subtema", "texto"))
        item["id"] = key + "-" + hashlib.sha256(signature.encode()).hexdigest()[:9]
    return items
