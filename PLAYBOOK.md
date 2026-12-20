# Construa o Página Limpa do zero

Você vai montar um leitor de páginas públicas que devolve o texto principal com a origem para sua IA. O modo local trabalha no computador com rede e sem conta paga. Em 20/12/2026 o kit foi conferido no Linux com Python 3.12.

```text
URL pública → regras do site → HTML → seleção e limpeza → Markdown e metadados
                                                ↓
                                          CLI, cache ou MCP
```

## Estrutura

- `pagina_limpa/rede.py` valida endereços, consulta as regras do site e lê HTML com limite.
- `pagina_limpa/__init__.py` converte o conteúdo e mantém o cache opcional.
- `pagina_limpa/__main__.py` opera uma página ou uma lista.
- `pagina_limpa/mcp.py` expõe a leitura local para o agente.
- `pagina_limpa/firecrawl.py` oferece um motor externo explícito.
- `tests/test_kit.py` verifica o contrato com HTML e respostas controladas.
- `bancada/` reúne páginas, medidor e resultados reais.

## Da pasta vazia ao teste real

1. 🧠 Abra uma pasta vazia. Rode `python3 -m venv .venv` e confira com `.venv/bin/python -V`. É preciso Python 3.10 ou superior.
2. 🤖 Cole este pedido no Codex ou Claude Code.

   > Implemente um leitor local de páginas públicas em Python. Use a biblioteca padrão para HTTP e Beautiful Soup para HTML. Separe a consulta de robots.txt do leitor e recuse URLs fora da rede pública. Use o endereço final ao resolver os links. Extraia título, data, autor e links em JSON, com um campo Markdown. Faça testes com HTML inventado que tenha menu, banner de cookies, corpo e rodapé. Acrescente uma CLI que aceite lista de URLs e mantenha o erro associado a cada endereço.

   Compare os arquivos da estrutura acima com os do kit. Para reproduzir a versão publicada, copie `pagina_limpa/`, `tests/`, `exemplos.txt` e `requirements.txt` do repositório para sua pasta vazia.
3. ⚙️ Rode `.venv/bin/python -m pip install -r requirements.txt` e `.venv/bin/python -m unittest discover -s tests`. A suíte deve terminar com `OK`.
4. ⚙️ Rode `.venv/bin/python -m pagina_limpa https://example.com/ --sem-cache --json`. Confira o título e o corpo em Markdown. Depois rode `.venv/bin/python -m pagina_limpa --lote exemplos.txt --json` e confira um objeto por URL.
5. 🤖 Acrescente um servidor MCP pelo arquivo `pagina_limpa/mcp.py`. Peça ao agente que implemente mensagens JSON-RPC por stdin/stdout, negocie a versão e exponha uma única ferramenta que recebe `url`. Aplique a configuração do README. Confira a lista de ferramentas do agente e chame a leitura de example.com. A suíte exercita o protocolo sem exigir um cliente conectado.
6. ⚙️ Compare com sua lista: instale `tiktoken` na venv, edite a cópia de `bancada/paginas.json` e rode `.venv/bin/python -m bancada.medir --saida bancada/minha-rodada.json`. Cada resultado salta à vista pela URL, tempo, tokens e presença do trecho. Use uma frase do corpo que você checou na fonte antes de medir.
7. 🧠 Se houver autorização do Firecrawl, prepare a chave apenas no ambiente. Execute o modo explícito do README ou acrescente `--firecrawl` à bancada. Confira o saldo e a saída, incluindo os erros. O kit local continua disponível se o limite de chamadas impedir a comparação.

## Operação e monitoramento

O kit roda sob demanda. Redirecione a saída JSON e stderr para arquivos diferentes se precisar guardar resultados de um lote. Para interromper uma coleta iniciada no terminal, use Ctrl+C. No cache padrão, a leitura mais recente permanece disponível até o prazo de uma hora.

## Quando der errado

- `robots.txt` recusa uma página: registre a recusa e escolha outra fonte permitida.
- O site retorna só o esqueleto visual: confirme a diferença no original e marque a resposta como parcial.
- Firecrawl responde 429: interrompa o lote externo e consulte seu limite. Na bancada uma janela posterior permitiu retomar só os endereços pendentes.
- A frase esperada faltou nos dois motores: abra a fonte para distinguir mudança na página de perda na extração.

Adapte a seleção do corpo a um tipo de página por vez e preserve exemplos de regressão antes de ligar o leitor ao agente.
