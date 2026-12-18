---
name: catalog-upload
description: Get a vendor's price list, price sheet, line sheet or catalog into the Territory Track catalog, or check a new price list against the products already there. Use when a rep shares a vendor's products as an Excel workbook, CSV, PDF or photo and wants them added, uploaded, imported, loaded or compared with their catalog.
---

# A vendor's price list into the catalog

Territory Track reads a vendor's workbook or CSV price sheet itself, pictures included. So
send a workbook or a CSV as the vendor made it. Anything else (a PDF, a photo, a text or
Word file, a pasted email) or a workbook Territory Track makes nothing of, you read row by
row yourself.

What this can and cannot do, so say it straight:

- It **adds new products**. A product whose SKU is already in the catalog is left exactly
  as it is.
- It **never changes a price** on a product already in the catalog. You can show the rep
  which prices differ; they update prices in Territory Track.
- The prices you add are what draft orders are priced from. A wrong price here becomes a
  wrong order. Never guess one.

This needs the Territory Track connector with "Allow changes" turned on. Call the accounts
"clients" when you talk to the rep.

## 1. Whose products

Find the vendor's brand in the brand list. If no brand clearly matches, ask the rep which
it is; do not guess. If the rep wants the products under every brand, leave the brand out.
Note the vendor's name as it should print on the products.

## 2. A workbook or CSV: send the file itself

1. Ask for an upload link for a catalog file, with the brand and the vendor's name.
2. Send the original file, unchanged: run the command the link gives you, or, if you
   cannot run commands, give the rep the link's page to choose the file on, then check
   the upload.
3. Read the answer: how many products were added, how many were already there, and any
   rows it could not use. Go to step 5.

If Territory Track could not read the file, or added nothing and found nothing already
there, go to step 3.

## 3. Anything else, or a file that could not be read: read the rows

Write `products.csv` with one heading row and one row per product, each size or color
that has its own SKU on its own row. Use these headings. Leave out a column the vendor
does not print at all, and leave a cell empty where one product has no value for it:

| Heading | What goes in it |
| --- | --- |
| SKU | the vendor's item number, exactly as printed |
| Name | the product's name |
| Wholesale price | what the store pays; plain number, no `$` |
| Retail price | suggested retail; plain number |
| Minimum | the least a store can order |
| Case pack | how many come in a case |
| Category | the vendor's own grouping |
| UPC | digits only; keep leading zeros |
| Size | only when the vendor prints a size of its own (S, M, 32); a weight or volume in the name stays in the name |
| Color | only when the vendor prints the color, in a column or after the name |
| Image | the web address of a picture, when the vendor gives one |

Rules for reading:

- A price sheet often prints one price for a group of products, or a price that depends
  on quantity. Use the price for the smallest quantity, and tell the rep there were
  quantity breaks you did not record.
- Wholesale and retail are easy to swap. If the sheet has one price column and does not
  say which it is, ask the rep.
- If you cannot read a SKU or a wholesale price for certain, leave that product out and
  list it for the rep. If only the retail price is unreadable, keep the product, leave
  retail empty and tell the rep. Never fill one in, and never turn "call for pricing" into
  a number.
- Terms printed on the sheet (an opening order minimum, payment terms, freight) are not
  products. Tell the rep what they are; they are set on the brand in Territory Track.

Then check the file with the script in this skill's `scripts` folder (use `python` if
there is no `python3`):

```
python3 <this skill's folder>/scripts/check_products.py products.csv
```

It refuses a file with a repeated SKU, a price that is not a number, or a wholesale price
above retail, and it warns about a UPC of the wrong length. Fix what you misread; if the
vendor's sheet really is that way, tell the rep and leave those rows out.

## 4. Add the rows

First compare your rows with the catalog (this changes nothing), so you can say which
products are new and which are already there. Then tell the rep how many are new, show the
first five with their prices, and ask them to confirm. Then add the rows to the catalog for that brand, up to
about 1,000 at a time. Sending the same rows again adds nothing, so a retry is safe.

## 5. Prices that differ

If the rep asked about prices, or products were already in the catalog, compare the
vendor's list with the catalog (this changes nothing) and report:

- each product whose price differs, with the catalog's price and the vendor's; if none
  differ, say no prices changed
- anything else that disagrees, such as a product's name
- SKUs on the list that are not in the catalog, and the other way round if they ask

Say that prices on existing products are changed in Territory Track, not here.

## 6. Tell the rep

In two or three sentences: how many products were added, how many were already there and
left alone, and how many you left out and why. If you read the rows yourself, say that AI
read this price list and can misread a price or an item number, so they should spot-check
a few products in the catalog before writing an order from them.

If something was added by mistake, it can be taken back within 30 minutes; offer that only
if the rep says it was wrong.
