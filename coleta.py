"""Coleta limitada; em falha estrutural não substitui o snapshot existente."""
import argparse
import datetime as dt
import json
import os
import urllib.parse as parse
import urllib.request as request
from pathlib import Path
from projeto import CATALOGO,doi_normalizado

OPEN = "https://api.openalex.org/works"
CROSS = "https://api.crossref.org/works/"
TERMOS = ("data engineering", "database systems", "machine learning")


def obter(url):
    req=request.Request(url,headers={"Accept":"application/json","User-Agent":"PJI240-Busca-Cientifica/1.0"})
    with request.urlopen(req,timeout=12) as response:
        return json.loads(response.read(12_000_000))


def crossref(doc, tema, doi, obtido):
    if doi_normalizado(doc.get("DOI")) != doi or doc.get("type")!="journal-article":
        return None
    ano=next((doc.get(k,{}).get("date-parts",[[0]])[0][0] for k in
              ("published","published-online","published-print","issued") if doc.get(k)),0)
    titulo=next(iter(doc.get("title") or []),"").strip()
    if not isinstance(ano,int) or ano<2010 or not titulo:
        return None
    autores=[" ".join(n.get(k,"") for k in ("given","family")).strip()
            for n in doc.get("author",[]) if isinstance(n,dict)]
    return dict(doi=doi,titulo=titulo,ano=ano,autores=list(filter(None,autores)),tema=tema,
                proveniencia=[dict(fonte="Crossref",url=CROSS+parse.quote(doi,safe=""),data=obtido)])


def coletar(limite=3, fetch=obter, chave=None):
    data=dt.datetime.now(dt.timezone.utc).date().isoformat()
    rows={}; erro=0; duplicatas=0; fora=0; consultas=[]
    for tema in TERMOS:
        params={"search":tema,"filter":"from_publication_date:2010-01-01,type:article",
                "per_page":str(limite),"select":"id,doi"}
        if chave:
            params["api_key"]=chave
        resposta=fetch(OPEN+"?"+parse.urlencode(params))["results"]
        if not isinstance(resposta,list):
            raise ValueError("Payload inesperado do OpenAlex")
        consultas.append(dict(termo=tema,resultados=len(resposta)))
        for source in resposta:
            doi=doi_normalizado(source.get("doi")); oa=source.get("id") or ""
            if not doi:
                fora+=1
                continue
            if doi in rows:
                duplicatas+=1
                continue
            try:
                artigo=crossref(fetch(CROSS+parse.quote(doi,safe=""))["message"],tema,doi,data)
            except (OSError,ValueError,KeyError,TypeError,IndexError):
                erro+=1
                continue
            if not artigo:
                fora+=1
                continue
            if isinstance(oa,str) and oa.startswith("https://openalex.org/W") and oa.split("/W")[-1].isdigit():
                artigo["proveniencia"].append(dict(fonte="OpenAlex",url=oa,data=data))
            rows[doi]=artigo
    if not rows:
        raise ValueError("Nenhum artigo compatível; snapshot anterior preservado.")
    return dict(natureza="Metadados reais • amostra não exaustiva",data=data,consultas=consultas,
                descartes=fora,duplicatas=duplicatas,erros_crossref=erro,artigos=list(rows.values()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida",type=Path,default=CATALOGO)
    parser.add_argument("--por-tema",type=int,choices=range(1,21),default=3)
    args=parser.parse_args()
    try:
        resultado=coletar(args.por_tema,chave=os.environ.get("OPENALEX_API_KEY"))
    except (OSError,ValueError,TypeError,KeyError):
        parser.exit(1,"Coleta indisponível; o catálogo anterior não foi alterado. Confira conectividade e autenticação do OpenAlex.\n")
    tmp=args.saida.with_suffix(".tmp")
    tmp.write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(args.saida)
    print(f'{len(resultado["artigos"])} artigos; {resultado["erros_crossref"]} falhas Crossref; {resultado["duplicatas"]} duplicatas descartadas.')


if __name__=="__main__":
    main()
