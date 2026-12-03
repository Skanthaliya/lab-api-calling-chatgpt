# Lab proof

## Part 1

`product_listing.py` loads three products from [`products.json`](products.json), downloads each image when needed, encodes it as a base64 data URL, and builds the JSON listing prompt.

Run:

```text
python product_listing.py --dry-run
```

Result:

```text
Loaded 3 products
Prepared prompt for Wireless Headphones
Image source: https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800
```

## Part 2

`create_listing` sends the prompt and image to the vision-capable ChatGPT model. `process_products` handles products one at a time, saves successful listings to [`output/listings.json`](output/listings.json), and records failures in [`output/errors.json`](output/errors.json).

The API run needs `CODEX_API_KEY` in `.env`. No key is included in this repository.

Observed limitation: the live request was not run here because this project has no API key. The dry run confirms the input and request preparation; a keyed run produces the final listing files.

Reusable rule: prove one request and its output before increasing the batch size.
