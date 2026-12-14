import re, json, hashlib
from pathlib import Path

raw = json.loads(Path("raw.json").read_text())
ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "dados/fontes.json").read_text())
# Subtemas editoriais indexados pela posição do parágrafo na edição de referência.
sub = {
    0: {
        13: "Géneros e modalidades de leitura",
        15: "Interpretação e organização da informação",
        21: "Géneros e modalidades de leitura",
        23: "Leitura integral",
        24: "Interpretação literária",
        30: "Expressão e projeto de leitura",
        33: "Descrição",
        34: "Planificação, redação e revisão",
        38: "Narrativa e argumentação",
        41: "Classes e flexão de palavras",
        46: "Sintaxe e conexão de frases",
        50: "Estrutura e formação de palavras",
        52: "Pontuação e formas de tratamento",
    },
    1: {
        12: "Géneros e modalidades de leitura",
        14: "Interpretação e organização da informação",
        20: "Géneros e publicidade",
        23: "Leitura integral",
        24: "Interpretação literária",
        32: "Expressão e projeto de leitura",
        35: "Escrita narrativa",
        36: "Processo de escrita e meios digitais",
        39: "Exposição, resumo e opinião",
        42: "Classes de palavras e flexão verbal",
        47: "Sintaxe e transformação de frases",
        53: "Formação de palavras",
        54: "Pontuação e formas de tratamento",
    },
    6: {
        1: "Orientação e representação cartográfica",
        4: "Relevo, clima, hidrografia e paisagem",
        8: "Conceitos geográficos",
    },
    8: {
        1: "Terra e ambientes de vida",
        4: "Rochas, minerais e formação do solo",
        7: "Água e gestão dos recursos hídricos",
        12: "Ar e qualidade do ar",
        16: "Animais, habitat e alimentação",
        18: "Reprodução e desenvolvimento dos animais",
        22: "Fatores do meio e adaptações",
        24: "Biodiversidade e conservação",
        29: "Células e microscopia",
    },
    9: {
        1: "Alimentos, nutrientes e saúde",
        6: "Digestão e saúde oral",
        11: "Alimentação e digestão noutros animais",
        13: "Respiração e trocas gasosas",
        22: "Circulação e saúde cardiovascular",
        27: "Ausência de sinais vitais e pedido de ajuda",
        28: "Pele e sistema urinário",
        31: "Fotossíntese e importância das plantas",
        34: "Puberdade e reprodução humana",
        38: "Reprodução das plantas com flor",
        41: "Microrganismos",
        44: "Prevenção de doenças e defesas do organismo",
    },
}
# Parágrafos que continuam na página seguinte.
joins = [
    [10, 47],
    [8, 30, 43, 52],
    [94, 144, 188],
    [57],
    [8, 15, 28],
    [31],
    [53],
    [],
    [14],
    [],
]


def clean(s):
    for a, b in {
        "MATERAIS": "MATERIAIS",
        "rosadosventos": "rosa dos ventos",
        "populaçãoportuguesa": "população portuguesa",
        "proporcionalida de": "proporcionalidade",
        "(a/b) n": "(a/b)ⁿ",
        "dados-classe modal": "dados – classe modal",
        "mais- que": "mais-que",
        "auto- selecionadas": "autosselecionadas",
        "TEMÁTICAS/ SITUACIONAIS": "TEMÁTICAS / SITUACIONAIS",
        "Novo,nomeadamente": "Novo, nomeadamente",
        "despovoamento,etc.": "despovoamento, etc.",
        "( online": "(online",
    }.items():
        s = s.replace(a, b)
    return re.sub(r" +([,.;:)])", r"\1", s)


def cap(s):
    return s[:1].upper() + s[1:]


def domain_title(s):
    s = cap(s.lower())
    return (
        s.replace("península", "Península")
        .replace("ibérica", "Ibérica")
        .replace("portugal", "Portugal")
        .replace("xviii", "XVIII")
        .replace("xvii", "XVII")
        .replace("xiii", "XIII")
        .replace("xix", "XIX")
        .replace("xx", "XX")
    )


sources = {}
items = []
for n, rows in enumerate(raw):
    sid = ("pt", "mat", "ing", "hgp", "cn")[n // 2] + str(5 + n % 2)
    sources[sid] = {k: v for k, v in manifest[sid].items() if k != "entradas"}
    domain = topic = leaf = ""

    def add(body, p, end, kind):
        item = dict(
            id=sid
            + "-"
            + hashlib.sha256(f"{domain}|{topic}|{leaf}|{body}".encode()).hexdigest()[
                :9
            ],
            fonte=sid,
            dominio=domain,
            tema=topic,
            subtema=leaf,
            tipo=kind,
            texto=body,
            pagina=p,
            paginaFinal=end,
        )
        items.append(item)

    order = list(range(len(rows)))
    for a, b in {2: [(5, 6), (20, 21), (24, 25)], 3: [(13, 14), (162, 163)]}.get(n, []):
        order[a], order[b] = order[b], order[a]
    for i in order:
        p, y, r, f, s = rows[i]
        s = clean(s)
        last = p
        if i in joins[n]:
            continue
        if i + 1 in joins[n]:
            last = rows[i + 1][0]
            s += " " + clean(rows[i + 1][4])
        if r == "label":
            if n in [2, 3]:
                if s.isupper():
                    domain = domain_title(s)
                    topic = leaf = ""
                elif f in ["2", "35"]:
                    topic = s
                    leaf = ""
                else:
                    leaf = s
            else:
                domain = domain_title(s)
                topic = leaf = ""
            continue
        if (n in [0, 1, 4, 5] and f == "1") or (n in [6, 7] and f in ["23", "21"]):
            topic = s
            continue
        if i in sub.get(n, {}):
            topic = sub[n][i]
        if n == 2 and i == 31:
            leaf = "Discussão de ideias"
        if n == 2 and i == 84:
            s = "Relacionar a multiplicação de um número natural por 0,1, 0,01 e 0,001 com a sua multiplicação por 1/10, 1/100 e 1/1000, respetivamente."
        if n == 2 and i == 89:
            s = "Relacionar a divisão de um número natural por 0,1, 0,01 e 0,001 com a sua multiplicação por 10, 100 e 1000, respetivamente."
        kind = "aprendizagem"
        if n in [4, 5] and i == 1:
            kind = "área temática"
            topic = "Contextos de comunicação"
        if n in [4, 5] and topic.startswith("Sugestão"):
            kind = "sugestão"
        chunks = s.split("; ") if n in [4, 5] and kind == "aprendizagem" else [s]
        offset = 0
        for ch in chunks:
            text = cap(ch.rstrip("; .")) + "."
            startpage, endpage = p, last
            if p != last:
                boundary = len(clean(rows[i][4]))
                if offset >= boundary:
                    startpage = last
                if offset + len(ch) <= boundary:
                    endpage = p
            add(text, startpage, endpage, kind)
            offset += len(ch) + 2
    if n in (6, 7, 8, 9):
        domain = "Competências transversais"
        topic = (
            "Pensamento histórico e geográfico"
            if n in [6, 7]
            else "Investigação e conhecimento científico"
        )
        leaf = ""
        for p in {6: [2, 3], 7: [2, 3], 8: [5], 9: [4, 5]}[n]:
            page = Path(f"{n}.txt").read_text().split("\f")[p - 1]
            for block in re.split(r"[•]", page)[1:]:
                block = re.split(
                    r"\n\s*\n\s*(?:Os documentos|No final|ÁREAS DE|PÁG\.)", block
                )[0]
                s = " ".join(block.split())
                s = re.sub(r";?\s*\([A-J,; ]+\)\s*$", "", s).rstrip(" ;.")
                add(s + ".", p, p, "aprendizagem transversal")
sid = "pt6"
domain = "Educação literária"
leaf = ""
literature = {
    "Narrativa de autores portugueses": [
        (14, "Alice Vieira — Rosa, minha Irmã Rosa ou Chocolate à Chuva."),
        (14, "António Mota — Pedro Alecrim."),
        (14, "António Sérgio — Contos Gregos."),
        (14, "Maria Alberta Menéres — Ulisses."),
    ],
    "Texto dramático": [(14, "Manuel António Pina — Os Piratas – Teatro.")],
    "Poesia": [
        (14, "Manuel António Pina — O Pássaro na Cabeça."),
        (14, "Sophia de M. Breyner Andresen (seleção) — Primeiro Livro de Poesia."),
    ],
    "Autores estrangeiros": [
        (
            15,
            "Irmãos Grimm — Contos de Grimm (tradução de Graça Vilhena, Maria José Costa ou Teresa Aica Bairos).",
        ),
        (15, "Daniel Defoe — Robinson Crusoé (adaptação de John Lang)."),
        (15, "Ali Babá e os Quarenta Ladrões (adaptação de António Pescada)."),
    ],
    "Articulação com HGP no 5.º ano": [
        (
            15,
            "O anexo do 6.º recomenda trabalhar no 5.º ano «A Nau Catrineta» e «A Bela Infanta», do Romanceiro de Almeida Garrett, e As Naus de Verde Pinho, de Manuel Alegre.",
        )
    ],
}
for label, entries in literature.items():
    topic = "Obras e textos do anexo"
    leaf = label
    for p, t in entries:
        add(t, p, p, "referência de leitura")
relations = json.loads((ROOT / "dados/progressoes.json").read_text())
data = dict(
    titulo="Atlas curricular do 5.º ao 9.º ano",
    ambito="Objetivos das tabelas das Aprendizagens Essenciais do 5.º ao 9.º ano. Inclui ainda competências transversais de HGP e Ciências Naturais do 2.º ciclo e o anexo literário do 6.º ano. No 3.º ciclo, os documentos comuns a vários anos aparecem uma única vez.",
    indiceDGE="https://www.dge.mec.pt/aprendizagens-essenciais-ensino-basico",
    criterio="Redação dos documentos da DGE com normalização tipográfica e separação de enumerações. Os agrupamentos de consulta e as ligações entre anos incluem escolhas editoriais. As sugestões e referências de leitura estão identificadas por tipo.",
    fontes=sources,
    entradas=items,
    progressoes=relations,
)
Path("curriculo.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
