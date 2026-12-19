---
name: kde-square-item-csv-import
description: Build a Square-compatible inventory CSV (jewelry/retail items) and walk the user through the Square Dashboard bulk Item Library import, including column mapping, price/SKU pitfalls, and regenerating the file with real product data.
triggers: ["import items into Square", "Square inventory CSV", "add jewelry items to Square website", "bulk upload products Square item library", "Square item import template"]
---

# Square Item Library CSV Import (Retail / Jewelry Inventory)

## Overview
Use this when a user wants to load a batch of products (jewelry SKUs, retail inventory) into their Square account / Square Online site instead of typing each item into the Item Library by hand.

The workflow has two halves:
1. **Local half** — generate a clean, Square-parseable CSV on the user's Desktop and open it for review.
2. **Web half** — upload it in the Square Dashboard, map the columns, and confirm the import.

Square has no public "create item" CLI for this; the CSV import is the only bulk path, and it fails silently on malformed prices, duplicate SKUs, or unquoted commas.

## Proven Procedure

### 1. Generate the CSV template
Write it with a quoted heredoc so nothing gets shell-expanded, and place it on the Desktop so the user can find it:

```bash
CSV="$HOME/Desktop/square_jewelry_import.csv"

cat > "$CSV" <<'EOF'
Item Name,SKU,Description,Price,Category,Track Inventory,Quantity
Silver Sterling Chain Necklace 18",NECK-18SIL,925 sterling silver cable chain,18 inch,45.00,Necklaces,TRUE,12
Gold Filled Hoop Earrings,EAR-HOOP-GF,14k gold filled hoop 20mm,lightweight,28.00,Earrings,TRUE,20
EOF
```

Column set that maps cleanly in Square's importer:

| CSV column | Square field | Notes |
|---|---|---|
| `Item Name` | Item name | Required |
| `SKU` | Variants → SKU | Must be **unique**; Square rejects duplicates |
| `Description` | Item description | Quote any value containing a comma |
| `Price` | Variant price | **Decimal dollars** (`45.00`), never cents |
| `Category` | Item category | Square creates it if new |
| `Track Inventory` | `TRUE` / `FALSE` | Must be enabled or Quantity is ignored |
| `Quantity` | On-hand count | Integer only |

### 2. Validate before uploading
```bash
# header + row count
head -1 "$CSV"; echo "rows: $(( $(wc -l < "$CSV") - 1 ))"

# every row must have the same number of fields (catches stray commas)
awk -F',' '{print NF}' "$CSV" | sort -u

# duplicate SKU check (column 2)
tail -n +2 "$CSV" | cut -d',' -f2 | sort | uniq -d
```
If `awk` prints more than one number, a description contains an unquoted comma — wrap that field in double quotes.

### 3. Open it for review
```bash
xdg-open "$CSV"          # or: dolphin "$HOME/Desktop"   (KDE) / nemo "$HOME/Desktop" (Cinnamon)
```

### 4. Import in Square (user-facing steps to give them)
1. Sign in at **squareup.com** → **Dashboard**.
2. Left nav → **Item Library**.
3. Click the **⋯ (three-dot / gear) menu** in the Item Library header → **Import** (on some layouts: **Import/Export → Import items**).
4. Upload `square_jewelry_import.csv`.
5. **Map the columns** on the preview screen — drag/match each CSV header to the Square field (Item Name → Item Name, Price → Price, etc.). Do not skip this; unmapped columns are dropped.
6. Review the preview list, then **Import / Confirm**.
7. Verify under **Item Library** that the items appear, then in **Square Online → Items** make sure they are **published/visible** to the website.

### 5. Regenerating with real data
When the user supplies their actual inventory, regenerate the same file rather than hand-editing:
```bash
python3 - <<'PY'
import csv
items = [
    # (name, sku, description, price, category, track, qty)
    ("Silver Chain 18\"", "NECK-18SIL", "925 sterling, 18 inch", "45.00", "Necklaces", "TRUE", 12),
]
with open("/home/etwan11/Desktop/square_jewelry_import.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    w.writerow(["Item Name","SKU","Description","Price","Category","Track Inventory","Quantity"])
    w.writerows(items)
PY
```
`csv.writer` handles the quoting automatically — prefer it over `echo`/heredoc once there are more than a handful of rows or any commas/apostrophes in descriptions.

## Pitfalls & Troubleshooting
- **Price shows as $0.45 instead of $45.00** → the price was entered in cents. Square's CSV importer expects decimal dollars (`45.00`).
- **"Duplicate SKU" / rows skipped** → SKU must be unique across the whole Item Library, not just the file. Check existing items before reusing a SKU.
- **Rows silently dropped** → almost always an unquoted comma or a stray newline inside a description. Re-run the `awk -F','` field-count check.
- **Quantity ignored / always 0** → `Track Inventory` was `FALSE` or blank; Square only accepts an on-hand count when tracking is on.
- **Item imported but not on the website** → the CSV import only creates the library item. Publishing to Square Online is a separate step (Square Online → Items → select → Publish).
- **Import is not undoable** → there is no "undo import". To reverse it, select the imported items in Item Library → **⋯ → Delete** (bulk). Always preview before confirming.
- **Product photos do not import via CSV** → images must be uploaded per-item in the Item Library (or via Square's image API); leave an `Image URL` column out unless you have hosted images.
- **Variations (ring sizes, metal colors)** → a flat row-per-item CSV creates separate items. For true variations, either use one row per variation with a shared item name plus a `Variation Name`/`Variation Attribute` column, or create the variations manually in the Dashboard.
- **Encoding** → save as UTF-8. A UTF-8 BOM from Excel can corrupt the first header (`Item Name`); re-save as "CSV UTF-8" or regenerate with Python.
- **File location confusion** → write to `$HOME/Desktop` (not `$HOME`), and confirm the Desktop path exists (`xdg-user-dir DESKTOP`) before saving, otherwise the user won't find the file.
