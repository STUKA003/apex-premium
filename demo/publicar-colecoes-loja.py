#!/usr/bin/env python3
"""Publica coleções automáticas no canal Loja virtual."""
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("setup", Path(__file__).parent / "setup-loja.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

PUBLICATION_ID = "gid://shopify/Publication/348452127058"
HANDLES = ["bestsellers", "novidades", "essenciais", "acessorios"]

QUERY = """
query($handle: String!) {
  collectionByHandle(handle: $handle) {
    id
    title
    handle
    productsCount { count }
  }
}
"""

PUBLISH = """
mutation publishablePublish($id: ID!, $input: [PublicationInput!]!) {
  publishablePublish(id: $id, input: $input) {
    publishable { ... on Collection { id handle title } }
    userErrors { field message }
  }
}
"""

UPDATE = """
mutation collectionUpdate($input: CollectionInput!) {
  collectionUpdate(input: $input) {
    collection { id handle }
    userErrors { field message }
  }
}
"""

DESCRIPTIONS = {
    "novidades": "<p>As últimas peças APEX — lançamentos da estação, cortes novos e edições limitadas.</p>",
    "bestsellers": "<p>As peças mais procuradas pelos nossos clientes. Essenciais que não saem de moda.</p>",
    "essenciais": "<p>O núcleo do guarda-roupa APEX. Básicos premium para combinar com tudo.</p>",
    "acessorios": "<p>Detalhes que completam o look — bonés, malas, gorros e mais.</p>",
}


def main() -> None:
    print("Publicar coleções na Loja virtual...")
    for handle in HANDLES:
        data = setup.run_graphql(QUERY, {"handle": handle})
        col = data.get("collectionByHandle")
        if not col:
            print(f"  {handle}: não encontrada")
            continue
        cid = col["id"]
        count = col.get("productsCount", {}).get("count", 0)
        if handle in DESCRIPTIONS:
            upd = {"id": cid, "descriptionHtml": DESCRIPTIONS[handle]}
            res = setup.run_graphql(UPDATE, {"input": upd}, mutate=True)
            errs = res.get("collectionUpdate", {}).get("userErrors") or []
            if errs:
                print(f"  {handle}: descrição ERRO {errs}")
        inp = [{"publicationId": PUBLICATION_ID}]
        result = setup.run_graphql(PUBLISH, {"id": cid, "input": inp}, mutate=True)
        errs = result.get("publishablePublish", {}).get("userErrors") or []
        if errs:
            print(f"  {handle} ({count} produtos): publicar ERRO {errs}")
        else:
            print(f"  {handle} ({count} produtos): publicada OK")


if __name__ == "__main__":
    main()
