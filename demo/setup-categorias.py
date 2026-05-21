#!/usr/bin/env python3
"""Cria coleções automáticas por tag (tecnologia, informática, cozinha, casa, novidades)."""
from __future__ import annotations

import json
import subprocess

STORE = "7finh9-nq.myshopify.com"

COLLECTION_CREATE = """
mutation collectionCreate($input: CollectionInput!) {
  collectionCreate(input: $input) {
    collection { id handle title }
    userErrors { field message }
  }
}
"""

SPECS = [
    ("Tecnologia", "tecnologia", "tecnologia", "<p>Gadgets, áudio, wearables e acessórios tech.</p>"),
    ("Informática", "informatica", "informatica", "<p>Periféricos, cabos, armazenamento e acessórios para PC.</p>"),
    ("Cozinha", "cozinha", "cozinha", "<p>Utensílios e gadgets para cozinhar e organizar.</p>"),
    ("Casa & utilidades", "casa", "casa", "<p>Organização, limpeza e produtos para o lar.</p>"),
    ("Novidades", "novidades", "novidades", "<p>Lançamentos recentes no catálogo.</p>"),
]


def run_graphql(query: str, variables: dict | None = None) -> dict:
    cmd = [
        "shopify",
        "store",
        "execute",
        "--store",
        STORE,
        "-j",
        "--query",
        query.strip(),
        "--allow-mutations",
    ]
    if variables:
        cmd.extend(["--variables", json.dumps(variables)])
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    out = result.stdout.strip()
    try:
        parsed = json.loads(out)
        if isinstance(parsed, dict) and "data" in parsed:
            return parsed["data"]
        return parsed
    except json.JSONDecodeError:
        return {}


def main() -> None:
    print("Criar coleções do catálogo...")
    for title, handle, tag, body in SPECS:
        inp = {
            "title": title,
            "handle": handle,
            "descriptionHtml": body,
            "ruleSet": {
                "appliedDisjunctively": False,
                "rules": [{"column": "TAG", "relation": "EQUALS", "condition": tag}],
            },
        }
        data = run_graphql(COLLECTION_CREATE, {"input": inp})
        errs = (data.get("collectionCreate") or {}).get("userErrors") or []
        col = (data.get("collectionCreate") or {}).get("collection")
        if errs:
            print(f"  {handle}: {errs}")
        elif col:
            print(f"  {handle} OK")
        else:
            print(f"  {handle}: resposta inesperada {data}")


if __name__ == "__main__":
    main()
