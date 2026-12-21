# Coleta, curadoria e proveniência

1. Consultar works do [OpenAlex](https://docs.openalex.org/api-entities/works/get-lists-of-works) por expressões exploratórias de tecnologia, com data inicial de 2010 e tipo article. É a primeira página de cada busca, não uma revisão sistemática.
2. Normalizar DOI (URL e prefixo removidos, caixa baixa) e verificar no [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/). Admitir Crossref journal-article, título preenchido, ano a partir de 2010 e DOI correspondente. Entradas sem DOI e tipos diferentes ficam de fora.
3. Manter um artigo por DOI, atribuir a primeira consulta que o admitiu e registrar a URL de metadados e a data para cada fonte presente. Crossref fornece dados bibliográficos; OpenAlex fornece a descoberta. O título e o ano podem divergir de outras bases ou mudar com correções dos depositantes.
4. Carregar snapshot por transação no SQLite. A descoberta externa nunca ocorre durante uma pesquisa feita pelo usuário.

A amostra não representa o volume de pesquisa nem garante revisão por pares, acesso aberto ao texto ou atualidade permanente. Nenhum PDF, resumo, e-mail, afiliação ou credencial é armazenado. Os testes usam fixtures sintéticas isoladas; elas não fazem parte do catálogo apresentado.

O snapshot foi coletado em 21/12/2026 (UTC) com 5 candidatos por consulta. Foram aceitos 14 DOIs únicos com proveniência em ambas as fontes, 1 retorno ficou fora do contrato. Não extrapole esses resultados.
