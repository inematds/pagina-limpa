"""Adaptador opcional para Firecrawl v2. A CLI local independe desta API."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler

from .rede import destino, verificar_robots

BASE = "https://api.firecrawl.dev/v2"


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _api(path, data=None):
    key = os.environ.get("FIRECRAWL_API_KEY")
    if not key:
        raise ValueError("Defina FIRECRAWL_API_KEY para usar Firecrawl.")
    request = Request(BASE + path, data=json.dumps(data).encode() if data else None,
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with build_opener(SemRedirecionamento()).open(request, timeout=35) as response:
            result = json.load(response)
    except HTTPError as error:
        raise ValueError(f"Firecrawl HTTP {error.code}") from None
    except URLError:
        raise ValueError("Firecrawl indisponível nesta conexão.") from None
    if not result.get("success") or not isinstance(result.get("data"), dict):
        raise ValueError("Firecrawl retornou uma resposta sem dados.")
    return result["data"]


def raspar(url):
    destino(url)
    verificar_robots(url)
    # Não usar agentes, ações, proxy avançado ou formatos que aumentem o custo.
    result = _api("/scrape", {"url": url, "formats": ["markdown"],
                            "onlyMainContent": True, "proxy": "basic", "timeout": 25000})
    if not result.get("markdown", "").strip():
        raise ValueError("Firecrawl retornou Markdown vazio.")
    return result


def creditos():
    data = _api("/team/credit-usage")
    return {key: data.get(key) for key in ("remainingCredits", "planCredits", "billingPeriodStart")}
