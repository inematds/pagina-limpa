import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pagina_limpa import extrair, pagina_limpa
from pagina_limpa.firecrawl import raspar
from pagina_limpa.mcp import main
from pagina_limpa.rede import destino, robots_permite, verificar_robots

HTML = """<title>Relatório</title><meta name=author content="Ana">
<nav>Menu</nav><main><h1>Exemplo</h1><div class=cookie-banner>Cookies</div>
<p>Texto de interesse, <a href=/detalhe>com fonte</a>.</p><!-- comentário invisível -->
<time datetime=2026-12-20>20 de dezembro</time><aside>Barra</aside>
<pre>x = 1</pre><a href=javascript:alert(1)>texto apenas</a></main><footer>Rodapé</footer>"""


class KitTests(unittest.TestCase):
    def test_extrai_corpo_metadados_e_links(self):
        result = extrair(HTML, "https://example.com/base")
        for text in ("Menu", "Cookies", "Barra", "Rodapé", "javascript:", "comentário"):
            self.assertNotIn(text, result["markdown"])
        self.assertIn("# Exemplo", result["markdown"])
        self.assertIn("x = 1", result["markdown"])
        self.assertEqual(result["title"], "Relatório")
        self.assertEqual(result["author"], "Ana")
        self.assertEqual(result["date"], "2026-12-20")
        self.assertEqual(result["links"], [{"url": "https://example.com/detalhe", "text": "com fonte"}])

    def test_recusa_documento_sem_texto(self):
        with self.assertRaisesRegex(ValueError, "texto principal"):
            extrair("<main><script>var x=1</script></main>", "https://example.com/")

    def test_recusa_dominio_interno(self):
        with self.assertRaisesRegex(ValueError, "rede pública"):
            destino("http://127.0.0.1/")

    @patch("pagina_limpa.rede.ler")
    def test_robots(self, fetch):
        fetch.return_value = ("", 200, b"User-agent: *\nDisallow: /restrito\n", {})
        with self.assertRaisesRegex(ValueError, "recusada"):
            verificar_robots("https://example.com/restrito")
        verificar_robots("https://example.com/publico")
        fetch.return_value = ("", 503, b"", {})
        with self.assertRaisesRegex(ValueError, "503"):
            verificar_robots("https://example.com/")

    def test_robots_especificidade_e_curinga(self):
        rules = "User-agent: *\nDisallow: /\nUser-agent: PaginaLimpa\nDisallow: /*.pdf$\nAllow: /publico.pdf$"
        self.assertTrue(robots_permite(rules, "https://example.com/publico.pdf"))
        self.assertFalse(robots_permite(rules, "https://example.com/restrito.pdf"))
        self.assertTrue(robots_permite(rules, "https://example.com/restrito.pdf?edit=1"))

    @patch("pagina_limpa.destino")
    @patch("pagina_limpa.coletar", return_value=(HTML, "https://example.com/"))
    def test_cache_e_bypass(self, fetch, _):
        with tempfile.TemporaryDirectory() as cache:
            first = pagina_limpa("https://example.com/", cache=cache)
            self.assertEqual(first, pagina_limpa("https://example.com/", cache=cache))
            fetch.assert_called_once()
            pagina_limpa("https://example.com/", cache=cache, ttl=0)
            self.assertEqual(fetch.call_count, 2)
            self.assertEqual(len(list(Path(cache).glob("*.json"))), 1)

    @patch("pagina_limpa.firecrawl._api", return_value={"markdown": "Exemplo"})
    @patch("pagina_limpa.firecrawl.verificar_robots")
    @patch("pagina_limpa.firecrawl.destino")
    def test_firecrawl_explicito(self, _, robots, api):
        self.assertEqual(raspar("https://example.com/")["markdown"], "Exemplo")
        robots.assert_called_once()
        path, payload = api.call_args.args
        self.assertEqual(path, "/scrape")
        self.assertEqual(payload["formats"], ["markdown"])
        self.assertEqual(payload["proxy"], "basic")

    @patch("pagina_limpa.mcp.pagina_limpa", return_value={"markdown": "Exemplo"})
    def test_mcp_stdio(self, collect):
        source = io.StringIO('\n'.join(json.dumps(x) for x in (
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "pagina_limpa", "arguments": {"url": "https://example.com/"}}},
        )))
        output = io.StringIO()
        with patch("sys.stdin", source), patch("sys.stdout", output):
            main()
        init, listing, answer = map(json.loads, output.getvalue().splitlines())
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(listing["result"]["tools"][0]["name"], "pagina_limpa")
        self.assertIn("Exemplo", answer["result"]["content"][0]["text"])
        collect.assert_called_once_with("https://example.com/")


if __name__ == "__main__":
    unittest.main()
