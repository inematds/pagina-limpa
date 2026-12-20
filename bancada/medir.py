"""Executar como python -m bancada.medir, a partir da raiz do repo."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
from time import perf_counter

from pagina_limpa import coletar, extrair
from pagina_limpa.firecrawl import creditos, raspar


def normal(text):
    return re.sub(r"\W+", " ", text.casefold()).strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--firecrawl", action="store_true")
    p.add_argument("--saida", type=Path, default=Path("bancada/minha-rodada.json"))
    args = p.parse_args()
    spec = json.loads(Path(__file__).with_name("paginas.json").read_text())
    if not 0 < len(spec) <= 15:
        p.error("A bancada aceita de 1 a 15 páginas.")
    # Apenas para a bancada. A biblioteca e o servidor não dependem de tiktoken.
    import tiktoken
    encoder = tiktoken.get_encoding("cl100k_base")

    def tokens(s):
        return len(encoder.encode_ordinary(s))

    ledger = {"date": datetime.now().astimezone().isoformat(), "encoding": "cl100k_base",
              "firecrawl": args.firecrawl, "rows": []}
    can_call = args.firecrawl
    if can_call:
        try:
            ledger["credits_before"] = creditos()
            remaining = ledger["credits_before"]["remainingCredits"]
            if not isinstance(remaining, int) or remaining < len(spec):
                ledger["credits_error"] = "Saldo confirmado insuficiente."
                can_call = False
        except (ValueError, OSError) as error:
            ledger["credits_error"] = str(error)
            can_call = False

    def gravar():
        args.saida.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")

    def match(s, phrase):
        needle = normal(phrase)
        return f" {needle} " in f" {normal(s)} "

    for url, phrase in spec:
        row = {"url": url, "phrase": phrase}
        start = perf_counter()
        try:
            html, final = coletar(url)
            result = extrair(html, final)
            row["local"] = {"ms": round((perf_counter() - start) * 1000, 2),
                            "raw_tokens": tokens(html.decode("utf-8", "replace") if isinstance(html, bytes) else html),
                            "tokens": tokens(result["markdown"]),
                            "marker": match(result["markdown"], phrase)}
        except (ValueError, OSError) as error:
            row["local"] = {"error": str(error)}
        if can_call:
            start = perf_counter()
            try:
                result = raspar(url)
                row["firecrawl"] = {"ms": round((perf_counter() - start) * 1000, 2),
                                    "tokens": tokens(result["markdown"]),
                                    "marker": match(result["markdown"], phrase)}
            except (ValueError, OSError) as error:
                row["firecrawl"] = {"error": str(error)}
                if str(error) in {"Firecrawl HTTP 401", "Firecrawl HTTP 402", "Firecrawl HTTP 429"}:
                    can_call = False
        ledger["rows"].append(row)
        gravar()
        print(len(ledger["rows"]), url, row["local"], row.get("firecrawl", ""), flush=True)
    if "credits_before" in ledger:
        try:
            ledger["credits_after"] = creditos()
        except (ValueError, OSError) as error:
            ledger["credits_after_error"] = str(error)
    gravar()


if __name__ == "__main__":
    main()
