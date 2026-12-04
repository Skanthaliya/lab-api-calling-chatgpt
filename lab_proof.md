# Lab proof

## Part 1 — preparation

### Step 1 — API access

The client reads `CODEX_API_KEY` from `.env`. The key is not included in the repository.

### Step 2 — dataset

[`products.json`](products.json) contains three products with names, prices, categories, extra information, and image URLs.

### Step 3 — image encoding

`encode_image_to_base64` reads an image and converts it to base64. The request adds the image type so ChatGPT can read it.

### Step 4 — prompt

`create_product_listing_prompt` follows the supplied template and asks for a title, description, features, keywords, and JSON output.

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

## Part 2 — API and batch processing

### Step 5 — one API request

`create_listing` sends the prompt and image to the vision-capable model and parses the JSON response.

### Step 6 — multiple products

`process_products` loops through all three products. Successful listings go to [`output/listings.json`](output/listings.json); failures go to [`output/errors.json`](output/errors.json).

### Step 7 — error handling

Each product is handled inside `try/except`, so one failed image or API response does not stop the remaining products.

The API run needs `CODEX_API_KEY` in `.env`. No key is included in this repository.

Observed limitation: the live request was not run here because this project has no API key. The dry run confirms the input and request preparation; a keyed run produces the final listing files.

## Bonus challenges

These were optional and were not attempted. Yes, marking them this way is correct.

1. Multi-Image Analysis — **Not attempted**
2. Style Customization — **Not attempted**
3. Cost Tracking — **Not attempted**
4. Quality Scoring — **Not attempted**
5. Integration with an E-commerce Platform — **Not attempted**

Reusable rule: prove one request and its output before increasing the batch size.
