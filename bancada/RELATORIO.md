# Bancada · 20 de dezembro de 2026

Medido nesta máquina com 15 páginas públicas. A contagem é de tokens `cl100k_base`, com o mesmo contador para o HTML e para os dois resultados em Markdown. O HTML contém marcação e elementos auxiliares. A queda de tokens mede a diferença de tamanho entre representações, sem estimar o custo de uma IA específica.

| Motor | Tokens no resultado | Trecho esperado encontrado | Mediana por página |
|---|---:|---:|---:|
| HTML local antes da limpeza | 477.914 | — | — |
| Página Limpa | 99.397 | 12/15 | 549 ms |
| Firecrawl v2 | 129.154 | 12/15 | 1.158 ms |

O modo local produziu cerca de 79% menos tokens que o HTML recebido. O tempo inclui rede, verificação de robots.txt e processamento. O local foi medido sem cache. O Firecrawl operou com o cache padrão do serviço e as rodadas ocorreram em janelas diferentes. Um trecho esperado escolhido previamente por URL sinaliza preservação pontual, sem avaliar o documento inteiro. Na conferência adicional do HTML original, faltavam as três frases escolhidas para Python, Git e SQLite. Essas sondas são inválidas para medir perda durante a extração. Nas 12 páginas com trechos utilizáveis, o trecho apareceu em ambas as saídas. O [JSON integral](resultado.json) contém o trecho de cada URL e os tempos observados.

A conta mostrou 1.498 → 1.482 créditos restantes no mesmo período, queda de 16 créditos. Foram 18 tentativas de `POST /v2/scrape`, duas delas com HTTP 429, e 10 consultas de saldo. Entre as coletas válidas está uma URL que devolveu HTTP 404 ao leitor local e retornou Markdown sem o trecho ao Firecrawl. Ela ficou fora da amostra final. Uma substituta devolveu 403 no robots.txt e não foi enviada ao Firecrawl. A página de licença da Creative Commons completou a amostra. Os créditos aparecem no saldo agregado da conta. O teste não conferiu cobrança em dinheiro.

[Firecrawl Scrape](https://docs.firecrawl.dev/api-reference/endpoint/scrape) · [Saldo da conta](https://docs.firecrawl.dev/api-reference/endpoint/credit-usage) · [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html)

| Página | HTML | Local Markdown | Local trecho | Local ms | Firecrawl Markdown | Firecrawl trecho | Firecrawl ms |
|---|---:|---:|:---:|---:|---:|:---:|---:|
| [example.com/](https://example.com/) | 151 | 28 | sim | 344.69 | 341 | sim | 1202.8 |
| [www.iana.org/domains/reserved](https://www.iana.org/domains/reserved) | 2700 | 657 | sim | 349.17 | 661 | sim | 791.48 |
| [docs.python.org/3/library/html.parser.html](https://docs.python.org/3/library/html.parser.html) | 15595 | 3333 | não | 523.15 | 3108 | não | 1038.85 |
| [peps.python.org/pep-0020/](https://peps.python.org/pep-0020/) | 3120 | 586 | sim | 399.39 | 586 | sim | 887.97 |
| [www.rfc-editor.org/rfc/rfc9309.html](https://www.rfc-editor.org/rfc/rfc9309.html) | 24992 | 9384 | sim | 743.91 | 7930 | sim | 1158.21 |
| [www.w3.org/TR/WCAG22/](https://www.w3.org/TR/WCAG22/) | 142814 | 44549 | sim | 631.06 | 74510 | sim | 1609.04 |
| [curl.se/docs/faq.html](https://curl.se/docs/faq.html) | 23836 | 16637 | sim | 1198.42 | 16713 | sim | 3439.55 |
| [git-scm.com/about](https://git-scm.com/about) | 1926 | 417 | não | 382.83 | 415 | não | 809.25 |
| [www.sqlite.org/about.html](https://www.sqlite.org/about.html) | 2341 | 1536 | não | 1709.38 | 1087 | não | 1541.7 |
| [creativecommons.org/licenses/by/4.0/](https://creativecommons.org/licenses/by/4.0/) | 8158 | 635 | sim | 367.69 | 652 | sim | 864.73 |
| [en.wikipedia.org/wiki/Markdown](https://en.wikipedia.org/wiki/Markdown) | 103618 | 14693 | sim | 708.14 | 13717 | sim | 1294.46 |
| [www.gutenberg.org/about/](https://www.gutenberg.org/about/) | 2201 | 302 | sim | 396.45 | 290 | sim | 1357.23 |
| [www.nasa.gov/mission/artemis-ii/](https://www.nasa.gov/mission/artemis-ii/) | 137415 | 791 | sim | 715.92 | 2987 | sim | 988.8 |
| [www.postgresql.org/about/](https://www.postgresql.org/about/) | 4223 | 1975 | sim | 1826.7 | 1959 | sim | 1454.73 |
| [www.w3.org/Provider/Style/URI](https://www.w3.org/Provider/Style/URI) | 4824 | 3874 | sim | 549.36 | 4198 | sim | 954.86 |
