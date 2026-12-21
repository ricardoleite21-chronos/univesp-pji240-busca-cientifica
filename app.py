import argparse
import json
import os
from flask import Flask, jsonify, render_template, request
from projeto import BASE, CATALOGO, buscar, carregar

FILTROS = ("termo","autor","tema","inicio","fim","pagina")


def criar_app(db=None, snapshot=CATALOGO):
    app=Flask(__name__)
    db=db or os.environ.get("CATALOGO_DB",str(BASE/"catalogo.sqlite3"))
    data=json.loads(snapshot.read_text(encoding="utf-8"))
    carregar(db,data["artigos"])

    @app.route("/")
    @app.route("/api/artigos")
    def index():
        f={k:request.args.get(k,"1" if k=="pagina" else "") for k in FILTROS}
        try:
            rows,total,page,size=buscar(db,**f)
            erro=None
        except ValueError as e:
            rows,total,page,size,erro=[],0,1,12,str(e)
        if request.path.startswith("/api/"):
            return jsonify(artigos=rows,total=total,pagina=page,tamanho_pagina=size,erro=erro), 400 if erro else 200
        return render_template("index.html", artigos=rows,total=total,pagina=page,tamanho=size,erro=erro,
                               filtros=f,fonte=data["natureza"],coletado=data.get("data")), 400 if erro else 200
    return app


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--porta",type=int,default=8000)
    args=parser.parse_args()
    criar_app().run(host="127.0.0.1",port=args.porta)
