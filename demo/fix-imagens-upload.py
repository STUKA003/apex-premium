#!/usr/bin/env python3
"""Upload local de imagens para produtos com media FAILED."""
from __future__ import annotations

import csv
import importlib.util
import mimetypes
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

spec = importlib.util.spec_from_file_location("setup", Path(__file__).parent / "setup-loja.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

CSV = Path(__file__).parent / "import-produtos.csv"
HANDLES = ["zip-hoodie-pro", "training-shorts", "gym-bag", "beanie-merino", "socks-pack"]

STAGED = """
mutation stagedUploadsCreate($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
"""

DELETE_MEDIA = """
mutation productDeleteMedia($productId: ID!, $mediaIds: [ID!]!) {
  productDeleteMedia(productId: $productId, mediaIds: $mediaIds) {
    deletedMediaIds
    mediaUserErrors { field message }
  }
}
"""

CREATE_MEDIA = """
mutation productCreateMedia($productId: ID!, $media: [CreateMediaInput!]!) {
  productCreateMedia(productId: $productId, media: $media) {
    media { ... on MediaImage { status } }
    mediaUserErrors { field message }
  }
}
"""

PRODUCTS = """
query {
  products(first: 50, query: "handle:zip-hoodie-pro OR handle:training-shorts OR handle:gym-bag OR handle:beanie-merino OR handle:socks-pack") {
    edges {
      node {
        id
        handle
        media(first: 5) {
          nodes { id ... on MediaImage { status } }
        }
      }
    }
  }
}
"""


def csv_url(handle: str) -> str | None:
    with CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("Handle", "").strip() == handle:
                return row.get("Image Src", "").strip() or None
    return None


def curl_upload(target: dict, filepath: Path) -> None:
    url = target["url"]
    params = {p["name"]: p["value"] for p in target["parameters"]}
    # multipart upload to GCS/S3 per Shopify staged target
    form = []
    for k, v in params.items():
        form.extend(["-F", f"{k}={v}"])
    form.extend(["-F", f"file=@{filepath};type={mimetypes.guess_type(filepath)[0] or 'image/jpeg'}"])
    cmd = ["curl", "-sS", "-X", "POST", url, *form]
    subprocess.run(cmd, check=True)


def main() -> None:
    urls = {h: csv_url(h) for h in HANDLES}
    data = setup.run_graphql(PRODUCTS)
    for edge in data["products"]["edges"]:
        node = edge["node"]
        handle = node["handle"]
        pid = node["id"]
        failed_ids = [
            m["id"]
            for m in node.get("media", {}).get("nodes", [])
            if m.get("status") == "FAILED"
        ]
        if failed_ids:
            setup.run_graphql(
                DELETE_MEDIA,
                {"productId": pid, "mediaIds": failed_ids},
                mutate=True,
            )

        src = urls.get(handle)
        if not src:
            print(f"{handle}: sem URL no CSV")
            continue

        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            path = Path(tmp.name)
        try:
            req = Request(src, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(req, timeout=60) as resp, path.open("wb") as out:
                out.write(resp.read())
            mime = mimetypes.guess_type(path)[0] or "image/jpeg"
            staged = setup.run_graphql(
                STAGED,
                {
                    "input": [
                        {
                            "filename": f"{handle}.jpg",
                            "mimeType": mime,
                            "resource": "PRODUCT_IMAGE",
                            "httpMethod": "POST",
                        }
                    ]
                },
                mutate=True,
            )
            targets = staged.get("stagedUploadsCreate", {}).get("stagedTargets") or []
            errs = staged.get("stagedUploadsCreate", {}).get("userErrors") or []
            if errs or not targets:
                print(f"{handle}: staged erro {errs}")
                continue
            curl_upload(targets[0], path)
            resource_url = targets[0]["resourceUrl"]
            result = setup.run_graphql(
                CREATE_MEDIA,
                {
                    "productId": pid,
                    "media": [
                        {
                            "originalSource": resource_url,
                            "mediaContentType": "IMAGE",
                            "alt": handle.replace("-", " ").title(),
                        }
                    ],
                },
                mutate=True,
            )
            merrs = result.get("productCreateMedia", {}).get("mediaUserErrors") or []
            print(f"{handle}: {'OK' if not merrs else merrs}")
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
