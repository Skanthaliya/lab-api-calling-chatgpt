"""Create product listings from product images and metadata."""

import argparse
import base64
import json
import mimetypes
import os
import re
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).parent
PRODUCTS_FILE = ROOT / "products.json"
IMAGE_DIR = ROOT / "product_images"
OUTPUT_DIR = ROOT / "output"


# Part 1: input, image encoding, and prompt

def load_products():
    return json.loads(PRODUCTS_FILE.read_text())


def download_image(product):
    IMAGE_DIR.mkdir(exist_ok=True)
    image_path = IMAGE_DIR / f"product_{product['id']}.jpg"
    if not image_path.exists():
        urllib.request.urlretrieve(product["image_url"], image_path)
    return image_path


def encode_image(image_path):
    image_type = mimetypes.guess_type(image_path)[0] or "image/jpeg"
    encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:{image_type};base64,{encoded}"


def create_prompt(product):
    extra = product.get("additional_info", "")
    return f"""You are an e-commerce copywriter. Use the product image and metadata below.

Name: {product['name']}
Price: ${product['price']:.2f}
Category: {product['category']}
Additional information: {extra}

Return only valid JSON with these fields:
title (60 characters or fewer), description (150-200 words), features (5-7 items),
and keywords (10-15 comma-separated keywords). Only describe details visible in
the image or provided above."""


# Part 2: API request, batch processing, and errors

def parse_listing(text):
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    return json.loads(cleaned)


def create_listing(client, product, image_data):
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": create_prompt(product)},
                    {"type": "image_url", "image_url": {"url": image_data}},
                ],
            }
        ],
    )
    return parse_listing(response.choices[0].message.content)


def process_products(products, client):
    listings, errors = [], []
    for product in products:
        try:
            image_data = encode_image(download_image(product))
            listing = create_listing(client, product, image_data)
            listings.append({"id": product["id"], "name": product["name"], **listing})
        except Exception as error:
            errors.append({"id": product["id"], "name": product["name"], "error": str(error)})
    return listings, errors


def main(dry_run=False):
    load_dotenv()
    products = load_products()
    print(f"Loaded {len(products)} products")

    if dry_run:
        sample = products[0]
        print(f"Prepared prompt for {sample['name']}")
        print(f"Image source: {sample['image_url']}")
        return

    if not os.getenv("CODEX_API_KEY"):
        raise RuntimeError("CODEX_API_KEY is not set")

    client = OpenAI(api_key=os.environ["CODEX_API_KEY"])
    listings, errors = process_products(products, client)
    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "listings.json").write_text(json.dumps(listings, indent=2))
    (OUTPUT_DIR / "errors.json").write_text(json.dumps(errors, indent=2))
    print(f"Saved {len(listings)} listings and {len(errors)} errors")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    main(dry_run=args.dry_run)
