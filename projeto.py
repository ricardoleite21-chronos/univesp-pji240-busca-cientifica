"""Catálogo educacional de metadados bibliográficos."""
import json
import re
import sqlite3
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent
CATALOGO = BASE / "data/catalogo.json"


def normal(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto.casefold())
                   if not unicodedata.combining(c))


def doi_normalizado(raw):
    value = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", (raw or "").strip(), flags=re.I).lower()
    if not re.fullmatch(r"10\.\d{4,}(?:\.\d+)*/[^\s<>?#]+", value):
        return None
    return value


def banco(db):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def carregar(db, dados):
    conn = banco(db)
    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS artigo(
          doi TEXT PRIMARY KEY NOT NULL, titulo TEXT NOT NULL, ano INTEGER NOT NULL CHECK(ano>=2010),
          autores TEXT NOT NULL, tema TEXT NOT NULL, proveniencia TEXT NOT NULL,
          ntitulo TEXT NOT NULL, nautores TEXT NOT NULL, ntema TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_ano ON artigo(ano DESC,doi);
        """)
        with conn:
            conn.execute("DELETE FROM artigo")
            for r in dados:
                if (not isinstance(r["ano"],int) or r["ano"]<2010 or not r["titulo"].strip()
                        or not r["tema"].strip() or doi_normalizado(r["doi"])!=r["doi"]):
                    raise ValueError("Registro fora do contrato")
                autores = "; ".join(r["autores"])
                conn.execute("INSERT INTO artigo VALUES (?,?,?,?,?,?,?,?,?)",
                             (r["doi"],r["titulo"],r["ano"],autores,r["tema"],json.dumps(r["proveniencia"]),
                              normal(r["titulo"]),normal(autores),normal(r["tema"])))
    finally:
        conn.close()


def buscar(db, termo="", autor="", tema="", inicio="", fim="", pagina="1"):
    nums = {}
    for k,v in dict(inicio=inicio,fim=fim,pagina=pagina).items():
        if not v and k!="pagina":
            continue
        if not re.fullmatch(r"[0-9]{1,4}",v):
            raise ValueError("Informe anos numéricos e página válida.")
        nums[k]=int(v)
        if (k!="pagina" and not 2010<=nums[k]<=2100) or (k=="pagina" and not 1<=nums[k]<=9999):
            raise ValueError("Ano fora de 2010 a 2100 ou página inválida.")
    if nums.get("inicio",2010)>nums.get("fim",2100):
        raise ValueError("Ano inicial não pode ser posterior ao final.")
    filtros=[]; val=[]
    for v,col in ((termo,"ntitulo || ' ' || ntema"),(autor,"nautores"),(tema,"ntema")):
        if len(v)>150:
            raise ValueError("Limite de 150 caracteres por campo.")
        if v.strip():
            filtros.append(f"instr({col}, ?) > 0")
            val.append(normal(v.strip()))
    for k,op in (("inicio",">="),("fim","<=")):
        if k in nums:
            filtros.append(f"ano {op} ?")
            val.append(nums[k])
    where=(" WHERE "+" AND ".join(filtros)) if filtros else ""
    conn=banco(db)
    try:
        total=conn.execute("SELECT COUNT(*) FROM artigo"+where,val).fetchone()[0]
        page=nums["pagina"]; page_size=12
        rows=conn.execute("SELECT doi,titulo,ano,autores,tema,proveniencia FROM artigo"+where+
                          " ORDER BY ano DESC,doi LIMIT ? OFFSET ?",
                          [*val,page_size,(page-1)*page_size]).fetchall()
        return [dict(r,proveniencia=json.loads(r["proveniencia"])) for r in rows],total,page,page_size
    finally:
        conn.close()
