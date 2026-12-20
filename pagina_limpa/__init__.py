"""API Python para leitura de páginas públicas e extração local."""
import hashlib
import json
import re
import tempfile
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, Comment, Doctype, NavigableString, Tag

from .rede import destino, ler, verificar_robots

RUIDO = re.compile(r"(?:^|[\W_])(?:cookie[s]?|consent|cookiebanner|advert(?:isement|ising)?|adserver|newsletter|sidebar|site-footer|site-header)(?:$|[\W_])", re.I)
ESPACOS = re.compile(r"\s+")


def texto(value):
    return ESPACOS.sub(" ", value).strip()


def literal(value):
    return re.sub(r"([\\`*_\[\]<>])", r"\\\1", value)


def link_publico(base, href):
    url = urljoin(base, href)
    parts = urlsplit(url)
    return url if parts.scheme in {"http", "https"} and not parts.username else None


def render(node, base):
    if isinstance(node, (Comment, Doctype)):
        return ""
    if isinstance(node, NavigableString):
        return literal(ESPACOS.sub(" ", str(node)))
    if not isinstance(node, Tag):
        return ""
    if node.name == "pre":
        content = node.get_text().strip("\n")
        fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", content)), default=0))
        return f"\n\n{fence}\n{content}\n{fence}\n\n"
    body = "".join(render(child, base) for child in node.children)
    name = node.name
    if name == "a" and node.get("href") and body.strip():
        url = link_publico(base, node["href"])
        if url:
            return f"[{body.strip()}](<{url.replace('>', '%3E').replace('<', '%3C')}>)"
    if name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
        return f"\n\n{'#' * int(name[1])} {body.strip()}\n\n"
    if name == "li":
        prefix = "1." if node.parent.name == "ol" else "-"
        return f"\n{prefix} {body.strip()}"
    if name in {"p", "div", "section", "article", "blockquote", "ul", "ol", "table"}:
        return f"\n\n{body.strip()}\n\n"
    if name in {"td", "th"}:
        return f"{body.strip()} | "
    if name in {"br", "tr"}:
        return body + "\n"
    return body


def extrair(html, url):
    soup = BeautifulSoup(html, "html.parser")

    def meta(*names):
        for name in names:
            for attr in ("name", "property", "itemprop"):
                node = soup.find("meta", attrs={attr: name})
                if node and node.get("content"):
                    return texto(node["content"])
        return None

    title = meta("og:title", "twitter:title")
    if not title and soup.title:
        title = texto(soup.title.get_text())
    date = meta("article:published_time", "datePublished", "date", "pubdate")
    author = meta("author", "article:author")
    for node in reversed(soup.find_all(True)):
        kind = node.get("role", "")
        markers = " ".join([node.get("id", ""), *node.get("class", [])])
        if (node.name in {"script", "style", "noscript", "template", "nav", "aside",
                          "footer", "dialog", "svg", "iframe", "button", "form"}
                or kind in {"navigation", "complementary", "contentinfo", "banner"}
                or node.has_attr("hidden") or node.get("aria-hidden") == "true"
                or RUIDO.search(markers)):
            node.decompose()
    content = soup.select_one("main, [role=main]") or soup.find("article") or soup.body or soup
    if content is soup and soup.head:
        soup.head.decompose()
    time_node = content.find("time", datetime=True)
    date = date or (time_node["datetime"] if time_node else None)
    heading = content.find("h1")
    title = title or (texto(heading.get_text(" ")) if heading else None)
    links = {}
    for node in content.find_all("a", href=True):
        url_link = link_publico(url, node["href"])
        label = texto(node.get_text(" "))
        if url_link and label:
            links.setdefault(url_link, label)
    markdown = re.sub(r"\n[ \t]*(?:\n[ \t]*){2,}", "\n\n", render(content, url)).strip()
    if not markdown:
        raise ValueError("A página não forneceu texto principal no HTML recebido.")
    return {"url": url, "title": title, "date": date, "author": author,
            "links": [{"url": key, "text": value} for key, value in links.items()],
            "markdown": markdown}


def coletar(url):
    final, status, raw, headers = ler(url, verificar=verificar_robots)
    if status != 200:
        raise ValueError(f"Página retornou HTTP {status}.")
    if headers.get_content_type() not in {"text/html", "application/xhtml+xml"}:
        raise ValueError("O conteúdo recebido não é HTML.")
    encoding = headers.get_content_charset()
    if encoding:
        try:
            raw = raw.decode(encoding, errors="replace")
        except LookupError:
            pass
    return raw, final


def pagina_limpa(url, *, cache=None, ttl=3600):
    if cache is None or ttl <= 0:
        raw, final = coletar(url)
        return extrair(raw, final)
    destino(url)
    folder = Path(cache)
    key = hashlib.sha256(url.encode()).hexdigest()
    path = folder / f"{key}.json"
    try:
        if time.time() - path.stat().st_mtime < ttl:
            record = json.loads(path.read_text())
            if isinstance(record.get("markdown"), str) and record.get("url"):
                return record
    except (OSError, ValueError, AttributeError):
        pass
    raw, final = coletar(url)
    record = extrair(raw, final)
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder, delete=False) as fp:
        temp = Path(fp.name)
        try:
            json.dump(record, fp, ensure_ascii=False)
            fp.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    return record
