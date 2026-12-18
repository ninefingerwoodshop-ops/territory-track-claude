---
name: commission-statement
description: Get a vendor's commission statement into Territory Track cleanly. Use when a rep shares a commission statement, commission report or sales-by-rep report (PDF, Excel, CSV, a photo or pasted email) and wants it formatted, checked, cleaned up, imported, uploaded or saved to Territory Track.
---

# Commission statement into Territory Track

Turn the vendor's statement into one plain table that Territory Track's own statement
reader takes without help, prove the table still adds up to what the vendor printed, then
send it. Never change a figure. If the file does not add up, stop and say so.

Call the accounts "clients", never "customers", when you talk to the rep.

## 1. Read the vendor's file

Find, and keep exactly as printed:

- every line: one per invoice or invoice item, credits included
- the total commission the vendor printed (and total sales, if printed)
- the vendor's name and the statement's month or date

Lines are signed. A credit memo or return is negative, even where the vendor prints it in
brackets or with a trailing minus. Do not round. Do not add up a line the vendor did not
print, and do not leave out a line because it looks odd: a bonus, deduction or adjustment
is a line too.

If you cannot read a figure for certain (a scan, a photo), do not guess. Ask the rep.

## 2. Write the clean file

Write `statement.csv`, with one heading row, then the lines, then one total row. Use these
headings, in this order, and leave out any column the vendor does not print:

| Heading | What goes in it |
| --- | --- |
| Client number | the vendor's account number for the client |
| Client | the client's name as the vendor prints it |
| City | |
| State | |
| Invoice # | invoice or credit memo number |
| Invoice date | `YYYY-MM-DD` |
| Order # | |
| PO # | |
| SKU | the item or product code |
| Description | |
| Qty | |
| Sales | the amount commission is paid on; plain number, no `$` or commas |
| Commission rate | a percent, e.g. `10` for 10% |
| Commission | the commission on the line; plain number, negative for a credit |
| Rep code | only when the statement covers more than one rep |

Every line needs Commission (or Sales, for a report that prints no commission), and at
least one of Client number, Client, Invoice # or Order #.

The last row is the vendor's printed total: `Total` in the first column, the printed
figures under Sales and Commission, every other cell empty. Copy the vendor's figure
there. Never put your own sum in that row.

No title rows, no blank rows, no subtotals, no page headings, no notes. One statement per
file: a file covering two months becomes two files.

## 3. Check it

Run:

```
python scripts/check_statement.py statement.csv
```

It checks the headings, that every line can be filed, and that the lines add up to the
total row. If it fails, re-read the vendor's file and fix what you misread. If the
vendor's own statement does not add up, do NOT adjust a line or the total to make it
pass. Tell the rep the difference to the cent and stop; they can import the original in
Territory Track under Vendor statements, then Import, where it can be reviewed.

## 4. Send it to Territory Track

This needs the Territory Track connector, with "Allow changes" and "Allow sensitive
actions with confirmation" turned on. If the connector is missing or a step is refused,
give the rep `statement.csv` and tell them to import it under Vendor statements, then
Import.

1. Find the vendor's brand with the brand list. If no brand clearly matches the vendor,
   ask the rep which it is. Never guess.
2. Ask for an upload link for a statement file, for that brand.
3. Send the file: run the command the link gives you, or, if you cannot run commands,
   give the rep the link's page to choose the file on, then check the upload.
4. Read back what Territory Track read: statements, lines, sales, commission. It should
   match your check. If it differs, say so and stop.
5. Save the held file. It is saved as drafts only after the rep approves it in Territory
   Track. Say it is waiting for their approval, never that it is saved.

## 5. Tell the rep

In two or three sentences: the vendor and month, how many lines, the commission total,
and that it tied out to the vendor's printed total. Then say that AI formatted this file
and AI can misread a statement, so they should check the lines in Territory Track before
they apply it. Name any client the vendor's file names that Territory Track could not
match.
