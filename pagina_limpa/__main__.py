import argparse
import json
import os
import sys
from pathlib import Path

from . import pagina_limpa
from .firecrawl import raspar


def main():
    parser = argparse.ArgumentParser(description="Extrai o texto principal de páginas públicas.")
    parser.add_argument("urls", nargs="*")
    parser.add_argument("--lote", type=Path, help="Arquivo de URLs, uma por linha.")
    parser.add_argument("--json", action="store_true", help="Um objeto JSON por página.")
    parser.add_argument("--motor", default="local", choices=("local", "firecrawl"))
    parser.add_argument("--sem-cache", action="store_true")
    args = parser.parse_args()
    urls = args.urls
    if args.lote:
        try:
            urls += [line.strip() for line in args.lote.read_text().splitlines()
                     if line.strip() and not line.lstrip().startswith("#")]
        except OSError as error:
            parser.error(str(error))
    if not urls:
        parser.error("Informe uma URL ou um arquivo com --lote.")
    cache = Path(os.getenv("XDG_CACHE_HOME", Path.home() / ".cache")) / "pagina-limpa"
    failed = False
    for url in urls:
        try:
            result = (pagina_limpa(url, cache=None if args.sem_cache else cache)
                      if args.motor == "local" else raspar(url))
            print(json.dumps(result, ensure_ascii=False) if args.json else result["markdown"] + "\n")
        except (OSError, ValueError) as error:
            print(f"{url}: {error}", file=sys.stderr)
            failed = True
            if args.motor == "firecrawl" and str(error) in {"Firecrawl HTTP 401", "Firecrawl HTTP 402"}:
                break
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
