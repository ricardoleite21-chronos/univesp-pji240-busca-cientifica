# Evidências de reprodução

- Coleta real, 21/12/2026 UTC: 15 candidatos OpenAlex; 14 artigos persistidos com confirmação Crossref por DOI; 1 descarte por contrato, sem duplicata ou falha Crossref nesse lote.
- Onze testes automatizados de filtro, ano, acentuação, paginação, erro, deduplicação, resposta parcial, preservação do snapshot e transação, passando com fixtures isoladas.
- Gunicorn iniciado em loopback: HTTP da página inicial, API com filtros e paginação, HTTP 400 para intervalo incompatível e entrega de CSS/JavaScript verificados. Sintaxe JavaScript conferida pelo Node.
- O Dockerfile foi entregue, mas não executado. Não houve publicação, teste em navegador visual ou auditoria formal de acessibilidade.
