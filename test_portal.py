import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app import criar_app
from coleta import OPEN,CROSS,coletar,main
from projeto import doi_normalizado,carregar
A={"doi":"10.9999/exemplo","titulo":"Árvore de dados","ano":2021,"autores":["João Lima"],"tema":"banco", "proveniencia":[]}
B=dict(A,doi="10.9999/segundo",titulo="Redes",ano=2024,tema="infraestrutura")
D={"DOI":"10.9999/exemplo","type":"journal-article","title":["Árvore de dados"],"published":{"date-parts":[[2021]]}}
class Portal(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.db=Path(t.name)/"catalogo.sqlite3"; self.snap=Path(t.name)/"snapshot.json"
        self.snap.write_text(json.dumps({"natureza":"Fixture sintética de teste","artigos":[A,B]}))
        self.api=criar_app(self.db,self.snap).test_client()
    def test_pagina_e_atalho(self):
        r=self.api.get("/"); self.assertEqual(r.status_code,200)
        self.assertIn(b'href="#resultados"',r.data); self.assertIn(b'name="autor"',r.data)
    def test_filtros_combinados_e_acentos(self):
        j=self.api.get("/api/artigos?termo=arvore&autor=joao&tema=banco&inicio=2021&fim=2021").json
        self.assertEqual([x["doi"] for x in j["artigos"]],[A["doi"]])
    def test_ano_e_ordem(self):
        self.assertEqual(self.api.get("/api/artigos").json["artigos"][0]["ano"],2024)
        self.assertEqual(self.api.get("/api/artigos?fim=2022").json["total"],1)
    def test_intervalo_invalido(self):
        self.assertEqual(self.api.get("/api/artigos?inicio=2024&fim=2021").status_code,400)
        self.assertEqual(self.api.get("/?inicio=1980").status_code,400)
    def test_literal_e_vazio(self):
        self.assertEqual(self.api.get("/api/artigos?termo=%25").json["total"],0)
        self.assertEqual(self.api.get("/api/artigos?autor=ninguem").json["total"],0)
    def test_paginacao(self):
        carregar(self.db,[dict(A,doi=f"10.9999/lote{i}") for i in range(13)])
        self.assertEqual(len(self.api.get("/api/artigos").json["artigos"]),12)
        self.assertEqual(len(self.api.get("/api/artigos?pagina=2").json["artigos"]),1)
    def test_rollback_snapshot_invalido(self):
        with self.assertRaises(ValueError): carregar(self.db,[A,dict(B,ano=2009)])
        self.assertEqual(self.api.get("/api/artigos").json["total"],2)
    def test_doi(self):
        self.assertEqual(doi_normalizado(" HTTPS://doi.org/10.9999/EXEMPLO "),A["doi"])
        self.assertIsNone(doi_normalizado("javascript:alert(1)"))
    def test_coleta_dedupe(self):
        def fake(url):
            return {"results":[{"id":"https://openalex.org/W123","doi":"https://doi.org/"+A["doi"]}]} if url.startswith(OPEN) else {"message":D}
        out=coletar(fetch=fake)
        self.assertEqual((len(out["artigos"]),out["duplicatas"]),(1,2))
        self.assertEqual(len(out["artigos"][0]["proveniencia"]),2)
    def test_crossref_parcial(self):
        def fake(url):
            if url.startswith(OPEN):
                return {"results":[{"doi":A["doi"]},{"doi":B["doi"]}]}
            if url==CROSS+"10.9999%2Fexemplo": return {"message":D}
            raise TimeoutError
        out=coletar(fetch=fake)
        self.assertEqual((len(out["artigos"]),out["erros_crossref"]),(1,3))
    def test_falha_fonte_preserva_snapshot(self):
        old=self.snap.read_bytes()
        with patch("coleta.coletar",side_effect=TimeoutError), patch("sys.argv",["coleta.py","--saida",str(self.snap)]):
            with self.assertRaises(SystemExit) as error: main()
        self.assertEqual(error.exception.code,1)
        self.assertEqual(self.snap.read_bytes(),old)
        self.assertEqual(self.api.get("/api/artigos").json["total"],2)
if __name__=="__main__": unittest.main()
