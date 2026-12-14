"""Executar após gerar.py. Os testes usam apenas a cache local e o atlas gerado."""

import json
import re
import subprocess
import unittest
from collections import Counter

from gerar import CACHE, DATA, OUTPUT, ROOT, digest, read_json, validate


class AtlasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = read_json(OUTPUT / "curriculo.json")
        cls.sources = read_json(DATA / "fontes.json")
        cls.entries = cls.catalog["entradas"]

    def test_existing_and_new_years(self):
        validate(self.catalog)
        self.assertEqual(
            Counter(s["ano"] for s in self.sources.values()),
            {5: 5, 6: 5, 7: 14, 8: 14, 9: 14, None: 4},
        )
        subjects = {k[:-1] for k in self.sources if k.endswith("7")}
        for y in (8, 9):
            self.assertEqual(
                subjects, {k[:-1] for k in self.sources if k.endswith(str(y))}
            )
        self.assertNotIn("hgp", subjects)
        self.assertTrue({"hist", "geo", "fq"} <= subjects)
        self.assertEqual(sum(r["fonte"][-1] in "56" for r in self.entries), 640)

    def test_common_documents_are_unique(self):
        self.assertEqual(
            {k for k, s in self.sources.items() if s["ano"] is None},
            {"cdC", "evC", "etC", "emC"},
        )
        self.assertEqual(
            {r["pagina"] for r in self.entries if r["fonte"] == "cdC"},
            {6, 10, 14, 18, 21, 24, 27, 30},
        )
        self.assertEqual(
            len({s["url"] for s in self.sources.values()}), len(self.sources)
        )

    def test_pages_and_verified_sources(self):
        pages = {}
        for key, source in self.sources.items():
            pdf = CACHE / (key + ".pdf")
            self.assertEqual(digest(pdf), source["sha256"])
            text = subprocess.check_output(
                ["pdftotext", "-layout", str(pdf), "-"]
            ).decode()
            pages[key] = text.split("\f")
            if not pages[key][-1].strip():
                pages[key].pop()
            if "anexo" in source:
                section = pages[key][source["anexo"]["pagina"] - 1]
                self.assertRegex(section, r"ANEXO 1|CONCEITOS")
        for r in self.entries:
            self.assertTrue(
                1 <= r["pagina"] <= r["paginaFinal"] <= len(pages[r["fonte"]]), r["id"]
            )
            self.assertTrue(r["dominio"] and r["texto"].strip())
            self.assertNotRegex(
                r["texto"], r"ORGANIZADOR|PÁG\.|AE: CONHECIMENTOS|\ufffd"
            )

    def test_multi_column_and_page_breaks(self):
        def match(src, phrase):
            return next(
                r for r in self.entries if r["fonte"] == src and phrase in r["texto"]
            )

        geo = match("geo7", "rosa dos ventos")
        self.assertEqual((geo["pagina"], geo["paginaFinal"]), (7, 8))
        self.assertEqual(
            len({r["tema"] for r in self.entries if r["fonte"] == "geo8"}), 3
        )
        self.assertEqual(
            match("pt7", "feedback dos interlocutores")["tema"], "Expressão"
        )
        self.assertEqual(match("pt7", "Destacar o essencial")["tema"], "Compreensão")
        self.assertEqual(match("mat8", "Pitágoras")["dominio"], "Geometria")
        self.assertEqual(match("mat9", "𝑎𝑥²")["dominio"], "Álgebra")
        self.assertIn("Volume", match("mat8", "volume de sólidos")["subtema"])
        self.assertIn(
            "Casos notáveis", match("mat9", "Generalizar casos notáveis")["subtema"]
        )
        self.assertEqual(match("hist8", "revolução francesa")["pagina"], 11)
        self.assertEqual(match("pt9", "arcaísmos")["dominio"], "Gramática")

    def test_offline_data_and_index(self):
        html = (OUTPUT / "index.html").read_text(encoding="utf-8")
        payload = re.search(
            r'<script id="dataset" type="application/json">(.*?)</script>', html, re.DOTALL
        )
        self.assertEqual(json.loads(payload[1]), self.catalog)
        index = (ROOT / "CURRICULO.md").read_text(encoding="utf-8")
        for s in self.sources.values():
            self.assertIn(s["url"] + "#page=", index)
