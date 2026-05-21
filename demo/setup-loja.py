#!/usr/bin/env python3
"""Configura loja APEX via Shopify CLI (store execute)."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

STORE = "7finh9-nq.myshopify.com"
CSV_PATH = Path(__file__).parent / "import-produtos.csv"

PRODUCT_SET = """
mutation productSet($input: ProductSetInput!, $synchronous: Boolean!) {
  productSet(synchronous: $synchronous, input: $input) {
    product { id handle title }
    userErrors { field message }
  }
}
"""

COLLECTION_CREATE = """
mutation collectionCreate($input: CollectionInput!) {
  collectionCreate(input: $input) {
    collection { id handle title }
    userErrors { field message }
  }
}
"""

PAGE_CREATE = """
mutation pageCreate($page: PageCreateInput!) {
  pageCreate(page: $page) {
    page { id handle title }
    userErrors { field message }
  }
}
"""

MENUS_QUERY = """
query {
  menus(first: 20) {
    nodes { id handle title }
  }
}
"""

MENU_UPDATE = """
mutation menuUpdate($id: ID!, $title: String!, $items: [MenuItemUpdateInput!]!) {
  menuUpdate(id: $id, title: $title, items: $items) {
    menu { id handle }
    userErrors { field message }
  }
}
"""


def run_graphql(query: str, variables: dict | None = None, *, mutate: bool = False) -> dict:
    cmd = [
        "shopify",
        "store",
        "execute",
        "--store",
        STORE,
        "-j",
        "--query",
        query.strip(),
    ]
    if mutate:
        cmd.append("--allow-mutations")
    if variables:
        cmd.extend(["--variables", json.dumps(variables)])
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    # CLI wraps JSON; extract data object
    out = result.stdout.strip()
    try:
        payload = json.loads(out)
    except json.JSONDecodeError:
        # Sometimes only the inner data is printed
        start = out.find("{")
        payload = json.loads(out[start:]) if start >= 0 else {"raw": out}
    if isinstance(payload, dict) and "data" in payload:
        return payload["data"]
    return payload


def parse_products() -> list[dict]:
    rows_by_handle: dict[str, list[dict]] = defaultdict(list)
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            handle = row.get("Handle", "").strip()
            if handle:
                rows_by_handle[handle].append(row)

    products = []
    for handle, rows in rows_by_handle.items():
        main = rows[0]
        tags = [t.strip() for t in main.get("Tags", "").split(",") if t.strip()]
        option_name = main.get("Option1 Name", "").strip() or "Title"

        option_values: list[str] = []
        variants = []
        image_url = main.get("Image Src", "").strip()

        for row in rows:
            val = row.get("Option1 Value", "").strip()
            if val and val not in option_values:
                option_values.append(val)
            price = row.get("Variant Price", "").strip()
            compare = row.get("Variant Compare At Price", "").strip() or None
            sku = row.get("Variant SKU", "").strip()
            if not price:
                continue
            variant = {
                "price": price,
                "sku": sku or None,
                "optionValues": [{"optionName": option_name, "name": val or "Default Title"}],
            }
            if compare:
                variant["compareAtPrice"] = compare
            variants.append(variant)

        product_input: dict = {
            "title": main["Title"].strip(),
            "handle": handle,
            "descriptionHtml": main.get("Body (HTML)", "").strip(),
            "vendor": main.get("Vendor", "APEX").strip() or "APEX",
            "productType": main.get("Type", "").strip() or None,
            "tags": tags,
            "status": "ACTIVE",
        }
        if option_values:
            product_input["productOptions"] = [
                {"name": option_name, "values": [{"name": v} for v in option_values]}
            ]
        if variants:
            product_input["variants"] = variants
        if image_url:
            product_input["files"] = [{"originalSource": image_url}]
        products.append(product_input)
    return products


def import_products() -> None:
    products = parse_products()
    print(f"Importar {len(products)} produtos...")
    for i, product in enumerate(products, 1):
        payload = dict(product)
        data = run_graphql(
            PRODUCT_SET,
            {"input": payload, "synchronous": True},
            mutate=True,
        )
        errs = data.get("productSet", {}).get("userErrors") or []
        created = data.get("productSet", {}).get("product")
        if errs and payload.get("files"):
            payload.pop("files", None)
            data = run_graphql(
                PRODUCT_SET,
                {"input": payload, "synchronous": True},
                mutate=True,
            )
            errs = data.get("productSet", {}).get("userErrors") or []
            created = data.get("productSet", {}).get("product")
            note = " (sem imagem remota)"
        else:
            note = ""
        if errs:
            print(f"  [{i}] {product['handle']}: ERRO {errs}")
        elif created:
            print(f"  [{i}] {created['handle']} OK{note}")
        else:
            print(f"  [{i}] {product['handle']}: resposta inesperada {data}")


def create_collections() -> None:
    specs = [
        ("Mais Vendidos", "bestsellers", "bestseller"),
        ("Novidades", "novidades", "novidades"),
        ("Essenciais", "essenciais", "essentials"),
        ("Acessórios", "acessorios", "acessorios"),
    ]
    print("Criar coleções automáticas...")
    for title, handle, tag in specs:
        inp = {
            "title": title,
            "handle": handle,
            "ruleSet": {
                "appliedDisjunctively": False,
                "rules": [{"column": "TAG", "relation": "EQUALS", "condition": tag}],
            },
        }
        data = run_graphql(COLLECTION_CREATE, {"input": inp}, mutate=True)
        errs = data.get("collectionCreate", {}).get("userErrors") or []
        col = data.get("collectionCreate", {}).get("collection")
        if errs:
            print(f"  {handle}: {errs}")
        else:
            print(f"  {handle} OK")


def create_pages() -> None:
    pages = [
        {
            "title": "Sobre nós",
            "handle": "sobre-nos",
            "body": "<p>A APEX nasce da convicção de que o essencial pode ser extraordinário. Design minimal, materiais premium e performance no dia a dia.</p>",
            "templateSuffix": "sobre-nos",
            "isPublished": True,
        },
        {
            "title": "Contacto",
            "handle": "contacto",
            "body": "<p>Envia-nos um email para <strong>hello@apexwear.com</strong> ou usa o formulário abaixo. Respondemos em 24–48 horas úteis.</p>",
            "templateSuffix": "contacto",
            "isPublished": True,
        },
    ]
    print("Criar páginas...")
    for page in pages:
        data = run_graphql(PAGE_CREATE, {"page": page}, mutate=True)
        errs = data.get("pageCreate", {}).get("userErrors") or []
        p = data.get("pageCreate", {}).get("page")
        if errs:
            print(f"  {page['handle']}: {errs}")
        else:
            print(f"  {p['handle'] if p else page['handle']} OK")


def update_main_menu() -> None:
    print("Atualizar menu principal...")
    data = run_graphql(MENUS_QUERY)
    menus = data.get("menus", {}).get("nodes", [])
    main = next((m for m in menus if m["handle"] == "main-menu"), None)
    if not main:
        main = next((m for m in menus if "main" in m["handle"].lower()), menus[0] if menus else None)
    if not main:
        print("  Nenhum menu encontrado — cria main-menu no admin.")
        return

    items = [
        {"title": "Início", "type": "HTTP", "url": "/"},
        {"title": "Catálogo", "type": "HTTP", "url": "/pages/catalogo"},
        {"title": "Novidades", "type": "HTTP", "url": "/collections/novidades"},
        {"title": "Sobre", "type": "HTTP", "url": "/pages/sobre-nos"},
        {"title": "Contacto", "type": "HTTP", "url": "/pages/contacto"},
    ]
    payload = {"id": main["id"], "title": main.get("title") or "Menu principal", "items": items}
    data = run_graphql(MENU_UPDATE, payload, mutate=True)
    errs = data.get("menuUpdate", {}).get("userErrors") or []
    if errs:
        print(f"  ERRO menu: {errs}")
    else:
        print(f"  Menu {main['handle']} atualizado OK")


def main() -> int:
    steps = sys.argv[1:] or ["products", "collections", "pages", "menu"]
    if "products" in steps:
        import_products()
    if "collections" in steps:
        create_collections()
    if "pages" in steps:
        create_pages()
    if "menu" in steps:
        update_main_menu()
    print("\nConcluído.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
