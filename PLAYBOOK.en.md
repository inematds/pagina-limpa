# Build Página Limpa from Scratch

You'll build a reader that extracts the main text from public web pages and returns it to your AI along with its source. Local mode runs on your computer with an internet connection and requires no paid account. The kit was verified on Linux with Python 3.12 on December 20, 2026.

```text
Public URL → site rules → HTML → selection and cleanup → Markdown and metadata
                                                          ↓
                                                    CLI, cache, or MCP
```

## Structure

- `pagina_limpa/rede.py` validates URLs, checks site rules, and reads HTML up to a size limit.
- `pagina_limpa/__init__.py` converts the content and manages the optional cache.
- `pagina_limpa/__main__.py` processes a single page or a list of URLs.
- `pagina_limpa/mcp.py` gives the agent access to the local reader.
- `pagina_limpa/firecrawl.py` provides an opt-in external engine.
- `tests/test_kit.py` verifies the expected behavior using controlled HTML and responses.
- `bancada/` contains the test pages, the benchmark script, and actual results.

## From an Empty Folder to a Live Test

1. 🧠 Open an empty folder. Run `python3 -m venv .venv` and check the Python version with `.venv/bin/python -V`. You need Python 3.10 or later.
2. 🤖 Paste this prompt into Codex or Claude Code.

   > Implement a local reader for public web pages in Python. Use the standard library for HTTP and Beautiful Soup for HTML. Keep the `robots.txt` check separate from page fetching and reject URLs outside the public network. Use the final URL to resolve links. Return the title, date, author, and links in JSON, with a field for the Markdown content. Write tests using sample HTML with a navigation menu, a cookie banner, a main content area, and a footer. Add a CLI that accepts a list of URLs and reports each error alongside its URL.

   Compare your files with the kit structure above. To reproduce the published version, copy `pagina_limpa/`, `tests/`, `exemplos.txt`, and `requirements.txt` from the repository into your empty folder.
3. ⚙️ Run `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python -m unittest discover -s tests`. The test suite should finish with `OK`.
4. ⚙️ Run `.venv/bin/python -m pagina_limpa https://example.com/ --sem-cache --json`. Check the title and the Markdown body. Then run `.venv/bin/python -m pagina_limpa --lote exemplos.txt --json` and check that you get one object per URL.
5. 🤖 Add an MCP server in `pagina_limpa/mcp.py`. Ask the agent to implement JSON-RPC messaging over stdin/stdout, negotiate the protocol version, and expose a single tool that takes `url`. Apply the configuration from the README. Check the agent's tool list and use the tool to read example.com. The test suite exercises the protocol without requiring a connected client.
6. ⚙️ Run the benchmark with your own list. Install `tiktoken` in the virtual environment, edit your copy of `bancada/paginas.json`, and run `.venv/bin/python -m bancada.medir --saida bancada/minha-rodada.json`. Each result shows the URL, elapsed time, token count, and whether the expected passage was found. Before running the benchmark, verify the phrase you want to check in the body of the source page.
7. 🧠 If you're authorized to use Firecrawl, set the key as an environment variable. Run the opt-in mode described in the README or add `--firecrawl` to the benchmark command. Check your remaining balance and review the output for errors. You can still use the local kit if the request limit prevents the comparison.

## Operation and Monitoring

The kit runs on demand. To save batch results, redirect JSON output and stderr to separate files. Press Ctrl+C to stop a fetch running in the terminal. With the default cache settings, the most recent result remains available for one hour.

## Troubleshooting

- If `robots.txt` blocks a page, record the block and choose another permitted source.
- If the site returns only the page shell, compare it with the original page and mark the response as partial.
- If Firecrawl returns a 429, stop the external batch and check your request limit. During benchmarking, waiting for the next rate-limit window made it possible to retry just the remaining URLs.
- If both engines miss the expected phrase, open the source page to see whether the page changed or the extraction missed it.

Adapt main-content selection for one page type at a time and save regression examples before connecting the reader to the agent.