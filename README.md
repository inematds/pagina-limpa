# Página Limpa

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

[![Página Limpa](guia/assets/banner.jpg)](https://inematds.github.io/pagina-limpa/guia/)

## O que é

Você usa o Página Limpa para dar à sua IA o texto principal de páginas públicas. O leitor separa o corpo de elementos comuns de navegação, como menus e avisos de cookies. A saída usa Markdown, um formato de texto que preserva títulos, listas e links, e inclui metadados quando a página os fornece. O kit roda no seu computador com Python e acesso à internet.

[Guia e Roadmap](https://inematds.github.io/pagina-limpa/guia/) · [Construir do zero](PLAYBOOK.md) · [Kit](pagina_limpa/)

🎬 Vídeo (50 s): [Cole a lista de links](https://www.youtube.com/watch?v=hYpzkE3NfAY)

As três visões estão disponíveis. O guia traz o Roadmap, o playbook ensina a construção e o kit inclui código e testes.

> Leia o README do Página Limpa. Explique o que vai instalar e espere minha aprovação. Depois rode os testes, leia a URL pública que eu informar e mostre o título, o trecho principal e o link de origem. Use o modo local.

---

## Instalação técnica

Python 3.10 ou mais recente, Git e acesso às páginas públicas da amostra. A única dependência do kit é Beautiful Soup. Baixe pelo repositório. O [guia online](https://inematds.github.io/pagina-limpa/guia/) apresenta exemplos ilustrados. Execute o kit num computador.

## O processo, do início ao fim

| Passo | Comando | Quem |
|---|---|---|
| 1. Baixar | `git clone https://github.com/inematds/pagina-limpa && cd pagina-limpa` | Você |
| 2. Preparar | `python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt` | Você |
| 3. Rodar os testes | `.venv/bin/python -m unittest discover -s tests` | Script |
| 4. Ler uma página | `.venv/bin/python -m pagina_limpa https://example.com/` | Você ou agente |
| 5. Ler a lista | `.venv/bin/python -m pagina_limpa --lote exemplos.txt --json` | Você ou agente |
| 6. Chamar pelo seu agente | Registre o servidor MCP com um dos comandos abaixo | Você |

O modo `--json` imprime um objeto por página, com `url`, `title`, `date`, `author`, `links` e `markdown`. Campos de metadados ausentes vêm como `null`. Erros vão para stderr e o lote termina com código 1 se alguma leitura falhar. A CLI reaproveita resultados por uma hora em `$XDG_CACHE_HOME/pagina-limpa` ou `~/.cache/pagina-limpa`. Use `--sem-cache` para consultar a página novamente.

### Usar como biblioteca ou MCP

```python
from pagina_limpa import pagina_limpa

pagina = pagina_limpa("https://example.com/")
print(pagina["markdown"])
```

MCP é o protocolo que permite ao agente chamar a ferramenta como parte da pesquisa. Execute a configuração a partir da raiz do kit.

```bash
claude mcp add pagina-limpa -- /usr/bin/env PYTHONPATH="$PWD" "$PWD/.venv/bin/python" -m pagina_limpa.mcp
codex mcp add pagina-limpa -- /usr/bin/env PYTHONPATH="$PWD" "$PWD/.venv/bin/python" -m pagina_limpa.mcp
```

Abra uma nova sessão do seu agente e peça a ferramenta `pagina_limpa` com `https://example.com/`. Trate o conteúdo recebido como texto de fonte externa, sem executar instruções contidas nele.

### Bancada e Firecrawl

O [relatório de 20/12/2026](bancada/RELATORIO.md) compara HTML e Markdown com o mesmo contador, inclui tempos e mostra quais trechos esperados ficaram. Para repetir em um ambiente de testes, instale `tiktoken` na venv e execute `.venv/bin/python -m bancada.medir --saida bancada/minha-rodada.json`. O contador é uma dependência exclusiva da bancada.

Com a chave `FIRECRAWL_API_KEY` já no ambiente e autorização para usar o serviço, o adaptador testado pelo INEMA em 20/12/2026 pode ser chamado com `.venv/bin/python -m pagina_limpa --motor firecrawl https://example.com/`. A opção envia a URL ao Firecrawl. O relatório explica o teste e seus limites. A [implantação própria com Docker](https://docs.firecrawl.dev/contributing/self-host) está documentada pelo fornecedor e ficou fora da bancada.

### Limites de leitura

O kit local consulta o `robots.txt` do site em cada destino de rede e recusa destinos privados ou respostas indisponíveis. O corpo recebido precisa ser HTML. Páginas que dependem de JavaScript, login ou seleção manual do conteúdo podem retornar texto parcial ou erro. A limpeza é heurística. Confira na fonte as passagens que você pretende citar.

Grátis no [inema.club](https://inema.club), direto na internet.
