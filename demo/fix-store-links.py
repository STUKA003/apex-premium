#!/usr/bin/env python3
"""Redirect /collections/all, templates de coleção e menu do rodapé."""
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("setup", Path(__file__).parent / "setup-loja.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

REDIRECT_CREATE = """
mutation urlRedirectCreate($urlRedirect: UrlRedirectInput!) {
  urlRedirectCreate(urlRedirect: $urlRedirect) {
    urlRedirect { id path target }
    userErrors { field message }
  }
}
"""

COLLECTION_UPDATE = """
mutation collectionUpdate($input: CollectionInput!) {
  collectionUpdate(input: $input) {
    collection { handle templateSuffix }
    userErrors { field message }
  }
}
"""

COLLECTION_BY_HANDLE = """
query($handle: String!) {
  collectionByHandle(handle: $handle) { id handle }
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

MENUS_QUERY = """
query { menus(first: 20) { nodes { id handle title } } }
"""

TEMPLATE_SUFFIX = {
    "bestsellers": "bestsellers",
    "essenciais": "essenciais",
    "acessorios": "acessorios",
    "novidades": "novidades",
}


def create_redirect(path: str, target: str) -> None:
    inp = {"urlRedirect": {"path": path, "target": target}}
    data = setup.run_graphql(REDIRECT_CREATE, inp, mutate=True)
    errs = data.get("urlRedirectCreate", {}).get("userErrors") or []
    if errs:
        print(f"  redirect {path}: {errs}")
    else:
        print(f"  redirect {path} -> {target} OK")


def assign_templates() -> None:
    print("Atribuir templates de coleção...")
    for handle, suffix in TEMPLATE_SUFFIX.items():
        data = setup.run_graphql(COLLECTION_BY_HANDLE, {"handle": handle})
        col = data.get("collectionByHandle")
        if not col:
            print(f"  {handle}: não encontrada")
            continue
        res = setup.run_graphql(
            COLLECTION_UPDATE,
            {"input": {"id": col["id"], "templateSuffix": suffix}},
            mutate=True,
        )
        errs = res.get("collectionUpdate", {}).get("userErrors") or []
        if errs:
            print(f"  {handle}: {errs}")
        else:
            print(f"  {handle} -> collection.{suffix} OK")


def update_footer_menu() -> None:
    print("Atualizar menu do rodapé...")
    data = setup.run_graphql(MENUS_QUERY)
    menus = data.get("menus", {}).get("nodes", [])
    footer = next((m for m in menus if m["handle"] == "footer"), None)
    if not footer:
        print("  Menu footer não encontrado.")
        return
    items = [
        {"title": "Catálogo", "type": "HTTP", "url": "/pages/catalogo"},
        {"title": "Novidades", "type": "HTTP", "url": "/collections/novidades"},
        {"title": "Sobre", "type": "HTTP", "url": "/pages/sobre-nos"},
        {"title": "Contacto", "type": "HTTP", "url": "/pages/contacto"},
    ]
    payload = {"id": footer["id"], "title": footer.get("title") or "Menu do rodapé", "items": items}
    res = setup.run_graphql(MENU_UPDATE, payload, mutate=True)
    errs = res.get("menuUpdate", {}).get("userErrors") or []
    if errs:
        print(f"  ERRO: {errs}")
    else:
        print("  Menu rodapé OK")


def main() -> None:
    print("Redirect /collections/all...")
    create_redirect("/collections/all", "/pages/catalogo")
    assign_templates()
    update_footer_menu()
    print("Concluído.")


if __name__ == "__main__":
    main()
