![Busca Científica — catálogo educacional de tecnologia](assets/banner.svg)

![Python](assets/python.svg) ![Flask](assets/flask.svg) ![SQLite](assets/sqlite.svg) ![Metadados](assets/metadata.svg) ![PI II](assets/pi.svg)

# Busca Científica | Projeto Integrador II

Portal autoral para consultar **metadados de artigos de periódicos de tecnologia desde 2010**. O catálogo é uma amostra demonstrativa, não cobre toda a produção científica e não disponibiliza PDFs. Não depende de acesso ao repositório, à base ou à implantação antiga.

**Amostra entregue:** 14 artigos reais de 2010–2025. Das 15 respostas iniciais do OpenAlex (5 por consulta), uma não atendeu ao contrato do catálogo. A amostra conserva 5 artigos de data engineering, 5 de database systems e 4 de machine learning. A coleta registrou zero duplicatas e zero falhas Crossref nesse lote.

## Rodar localmente

Crie um ambiente virtual Python 3.12. Ative-o e execute:

```text
python -m pip install -r requirements.txt
python -m unittest -v
python app.py
```

Acesse **http://127.0.0.1:8000**. O SQLite é criado a partir de [data/catalogo.json](data/catalogo.json); a busca não acessa os provedores externos. O formulário funciona sem JavaScript. O JavaScript acrescenta validação de intervalo e foco ao navegar para os resultados. Navegue por Tab, Enter e pelo atalho “Ir aos resultados”. Não foi realizada uma auditoria formal de acessibilidade.

Filtros combináveis: **termo** (título ou tema), **autor**, **tema** e **intervalo de anos**. Comparações ignoram maiúsculas e acentos; os resultados vêm por ano decrescente e DOI como desempate. Paginação de 12 itens, estado vazio e feedback de erro. O endpoint de leitura `/api/artigos` retorna o mesmo recorte em JSON.

## Atualizar os metadados

```text
python coleta.py --por-tema 5
```

O OpenAlex fornece candidatos por consulta; o Crossref confirma DOI, tipo, título, autores e ano. Preserva-se a primeira consulta que conseguiu admitir um DOI repetido; **tema é esse rótulo de consulta**, não classificação oficial. Consulte [o método de coleta e suas limitações](docs/metodo.md). A coleta não atualiza o banco em execução: revise o novo arquivo e reinicie o portal. Se o OpenAlex não responder ou não houver artigo admitido, o snapshot anterior permanece. Falhas pontuais do Crossref são contadas e podem produzir amostra parcial. A chave OpenAlex, quando necessária, entra somente na variável de ambiente `OPENALEX_API_KEY`.

## Implantação reproduzível

```text
docker build -t busca-cientifica .
docker run --rm -p 127.0.0.1:8000:8000 busca-cientifica
```

O Dockerfile inicia Gunicorn com usuário sem privilégios. As dependências Python estão fixadas. A imagem base pode receber atualizações e o ambiente requer internet na construção. A aplicação não foi publicada. Para uso público seria necessário revisar hospedagem, segurança, limites e curadoria.

[Mapeamento PJI240](docs/pji240.md) · [Método e proveniência](docs/metodo.md)

[Evidências de reprodução](docs/evidencias.md)
