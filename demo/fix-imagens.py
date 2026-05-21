#!/usr/bin/env python3
"""Adiciona imagens em falta aos produtos via productCreateMedia."""
import csv
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("setup", Path(__file__).parent / "setup-loja.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

STORE = setup.STORE
CSV = Path(__file__).parent / "import-produtos.csv"

PRODUCTS_QUERY = """
query {
  products(first: 50) {
    edges {
      node {
        id
        handle
        featuredImage { url }
      }
    }
  }
}
"""

CREATE_MEDIA = """
mutation productCreateMedia($productId: ID!, $media: [CreateMediaInput!]!) {
  productCreateMedia(productId: $productId, media: $media) {
    media { alt }
    mediaUserErrors { field message }
  }
}
"""

# URLs alternativas (cdn shopify-friendly) se Unsplash falhar
ALT_URLS = {
    "zip-hoodie-pro": "https://cdn.shopify.com/s/files/1/0533/2089/files/placeholder-images-image_large.png",
    "training-shorts": "https://images.unsplash.com/photo-1591195853828-11db59a44b6b?auto=format&fit=crop&w=1200&q=80",
    "gym-bag": "https://images.unsplash.com/photo-1547949006-49cc5937a35f?auto=format&fit=crop&w=1200&q=80",
    "beanie-merino": "https://images.unsplash.com/photo-1576871337632-b9aef4c17abba?auto=format&fit=crop&w=1200&q=80",
    "socks-pack": "https://images.unsplash.com/photo-1586350977771-b3b0a50c4b84?auto=format&fit=crop&w=1200&q=80",
}


def csv_images() -> dict[str, str]:
    out = {}
    with CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            h = row.get("Handle", "").strip()
            src = row.get("Image Src", "").strip()
            if h and src and h not in out:
                # normalizar URL Unsplash
                if "unsplash.com" in src and "auto=format" not in src:
                    src = src.replace("?w=1200&q=80", "?auto=format&fit=crop&w=1200&q=80")
                out[h] = src
    return out


def main() -> None:
    images = csv_images()
    data = setup.run_graphql(PRODUCTS_QUERY)
    missing = []
    for edge in data["products"]["edges"]:
        node = edge["node"]
        if not node.get("featuredImage"):
            missing.append(node)

    print(f"Produtos sem imagem: {len(missing)}")
    for node in missing:
        handle = node["handle"]
        pid = node["id"]
        url = images.get(handle) or ALT_URLS.get(handle)
        if not url:
            print(f"  {handle}: sem URL")
            continue
        media = [{"originalSource": url, "mediaContentType": "IMAGE", "alt": handle}]
        result = setup.run_graphql(
            CREATE_MEDIA,
            {"productId": pid, "media": media},
            mutate=True,
        )
        errs = result.get("productCreateMedia", {}).get("mediaUserErrors") or []
        if errs:
            # tentar URL alternativa
            alt = ALT_URLS.get(handle)
            if alt and alt != url:
                media[0]["originalSource"] = alt
                result = setup.run_graphql(
                    CREATE_MEDIA,
                    {"productId": pid, "media": media},
                    mutate=True,
                )
                errs = result.get("productCreateMedia", {}).get("mediaUserErrors") or []
        print(f"  {handle}: {'OK' if not errs else errs}")


if __name__ == "__main__":
    main()
