"""Reconstrói o atlas offline com as edições da DGE identificadas no manifesto."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from scripts.terceiro import extract

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dados"
CACHE = ROOT / ".cache"
OUTPUT = ROOT / "dist"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare_pdf(key, source, work):
    cached = CACHE / f"{key}.pdf"
    if not cached.exists() or digest(cached) != source["sha256"]:
        download = work / f"{key}.download"
        subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--retry",
                "2",
                "--silent",
                "--show-error",
                "--max-time",
                "90",
                "--output",
                str(download),
                source["url"],
            ],
            check=True,
        )
        if digest(download) != source["sha256"]:
            raise ValueError(
                f"A edição de {key} mudou. Conferir o PDF antes de atualizar o manifesto."
            )
        download.replace(cached)
    return cached


def validate(catalog):
    # Conferir a identidade, a classificação e a paginação de cada entrada pública.
    reference = read_json(DATA / "indice.json")
    actual = [
        {k: v for k, v in row.items() if k != "texto"} for row in catalog["entradas"]
    ]
    if actual != reference:
        raise ValueError(
            "A extração diverge do índice revisto. Conferir as fontes e a versão do Poppler."
        )
    counts = Counter(row["fonte"] for row in actual)
    manifest = read_json(DATA / "fontes.json")
    if set(catalog["fontes"]) != set(manifest) or any(
        counts[key] != source["entradas"] for key, source in manifest.items()
    ):
        raise ValueError("Número de entradas incorreto por documento.")
    by_id = {row["id"]: row for row in actual}
    if len(by_id) != len(actual):
        raise ValueError("Identificadores duplicados no catálogo.")
    for pair in catalog["progressoes"]:
        first = catalog["fontes"][by_id[pair["origem"]]["fonte"]]
        second = catalog["fontes"][by_id[pair["destino"]]["fonte"]]
        if (first["ano"], second["ano"]) != (5, 6) or first["disciplina"] != second[
            "disciplina"
        ]:
            raise ValueError(f"Progressão inválida: {pair['titulo']}")


def build():
    for tool in ("curl", "pdftotext", "pdftohtml"):
        if not shutil.which(tool):
            raise ValueError(f"Falta {tool}. Consulta os requisitos no README.")
    CACHE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as temp:
        work = Path(temp)
        # Os índices numéricos dos ajustes editoriais seguem esta ordem fixa.
        keys = [
            f"{subject}{year}"
            for subject in ("pt", "mat", "ing", "hgp", "cn")
            for year in (5, 6)
        ]
        sources = read_json(DATA / "fontes.json")
        for i, key in enumerate(keys):
            pdf = prepare_pdf(key, sources[key], work)
            subprocess.run(
                ["pdftotext", "-layout", str(pdf), f"{i}.txt"], cwd=work, check=True
            )
            subprocess.run(
                ["pdftohtml", "-q", "-xml", "-i", "-hidden", str(pdf), f"{i}.xml"],
                cwd=work,
                check=True,
            )
        for script in ("extrair.py", "organizar.py"):
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / script)], cwd=work, check=True
            )
        catalog = read_json(work / "curriculo.json")
        for key, source in sources.items():
            if key in keys:
                continue
            pdf = prepare_pdf(key, source, work)
            xml = work / f"{key}.xml"
            subprocess.run(
                ["pdftohtml", "-q", "-xml", "-i", "-hidden", str(pdf), str(xml)],
                check=True,
            )
            catalog["fontes"][key] = {
                k: v for k, v in source.items() if k != "entradas"
            }
            catalog["entradas"].extend(extract(key, xml))
        validate(catalog)
        catalog["enquadramento"] = read_json(DATA / "enquadramento.json")
        app = ROOT / "app"
        html = (app / "template.html").read_text(encoding="utf-8")
        for marker, filename in [
            ("/* ATLAS_CSS */", "atlas.css"),
            ("/* ATLAS_JS */", "atlas.js"),
        ]:
            html = html.replace(marker, (app / filename).read_text(encoding="utf-8"))
        embedded = json.dumps(
            catalog, ensure_ascii=False, separators=(",", ":")
        ).replace("<", r"\u003c")
        (work / "index.html").write_text(
            html.replace("ATLAS_DATA", embedded), encoding="utf-8"
        )
        (work / "curriculo.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        OUTPUT.mkdir(exist_ok=True)
        for name in ("index.html", "curriculo.json"):
            (work / name).replace(OUTPUT / name)
        print(
            f"{len(catalog['entradas'])} entradas verificadas. Abre dist/index.html no navegador."
        )


if __name__ == "__main__":
    try:
        build()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
