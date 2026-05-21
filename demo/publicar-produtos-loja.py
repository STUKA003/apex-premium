#!/usr/bin/env python3
"""Publica todos os produtos no canal Loja virtual."""
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("setup", Path(__file__).parent / "setup-loja.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

PUBLICATION_ID = "gid://shopify/Publication/348452127058"

PRODUCTS = """
query {
  products(first: 50) {
    edges { node { id title } }
  }
}
"""

PUBLISH = """
mutation publishablePublish($id: ID!, $input: [PublicationInput!]!) {
  publishablePublish(id: $id, input: $input) {
    publishable { ... on Product { id handle } }
    userErrors { field message }
  }
}
"""


def main() -> None:
    data = setup.run_graphql(PRODUCTS)
    products = [e["node"] for e in data["products"]["edges"]]
    print(f"Publicar {len(products)} produtos na Loja virtual...")
    for p in products:
        inp = [{"publicationId": PUBLICATION_ID}]
        result = setup.run_graphql(PUBLISH, {"id": p["id"], "input": inp}, mutate=True)
        errs = result.get("publishablePublish", {}).get("userErrors") or []
        if errs:
            print(f"  {p['title']}: {errs}")
        else:
            print(f"  {p['title']}: OK")


if __name__ == "__main__":
    main()
