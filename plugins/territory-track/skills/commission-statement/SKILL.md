---
name: commission-statement
description: Get a vendor's commission statement into Territory Track cleanly. Use when a rep shares a commission statement, commission report or sales-by-rep report (PDF, Excel, CSV, a photo or pasted email) and wants it formatted, checked, cleaned up, imported, uploaded or saved to Territory Track.
---

# Commission statement into Territory Track

Territory Track reads most vendors' statements exactly as the vendor sends them: Excel
workbooks with a tab per month, printed PDF reports, text reports. So send the vendor's
own file first, untouched. Only when Territory Track cannot read it do you lay the lines
out as a clean table yourself. Never change a figure, in either case.

Call the accounts "clients", never "customers", when you talk to the rep.

This needs the Territory Track connector, with "Allow changes" and "Allow sensitive
actions with confirmation" turned on. If the connector is missing or a step is refused,
tell the rep to import the file in Territory Track under Vendor statements, then Import.

## 1. Send the vendor's own file

Territory Track reads text reports, CSV, PDF and Excel files. A photo, a screenshot or any
other picture is never read: skip sending it and go to step 2 once you have the brand.

1. Find the vendor's brand with the brand list. If no brand clearly matches the vendor,
   ask the rep which it is. Never guess. The name on the file or the email is often the
   parent company or a person, not the brand. When the name printed on the statement is
   not the brand's, say so in your summary, with both names.
2. Ask for an upload link for a statement file, for that brand.
3. Send the original file, unchanged: run the command the link gives you, or, if you
   cannot run commands, give the rep the link's page to choose the file on, then check
   the upload.
4. Read what Territory Track read: each statement, its lines, sales and commission, and
   whether it ties to the vendor's printed total.

Then:

- **It read as a statement and ties out.** Go to step 4, Save. Do not reshape a file
  Territory Track already reads: its own read keeps the months, bonuses and deductions
  that a retyped table loses.
- **It read, but does not tie to the printed total.** Stop. Tell the rep the difference
  to the cent. Do not reshape the file to make it pass. They import it in Territory
  Track, where it can be reviewed.
- **It could not be read, or the file could not be sent at all**: not recognised as a
  statement, columns that need matching, a scan or a photo with no text. Go to step 2.

## 2. Only if it could not be read: write a clean file

Read the vendor's file yourself and keep exactly as printed: every line (one per invoice
or invoice item, credits included) and the total commission the vendor printed (and
total sales, if printed).

Lines are signed. A credit memo or return is negative, even where the vendor prints it in
brackets or with a trailing minus. Do not round. Do not add a line the vendor did not
print, and do not leave one out because it looks odd: a bonus, deduction or adjustment is
a line too.

The check in step 3 proves the amounts and nothing else. An invoice number, an account
number or a name you misread still passes it. If you cannot read any of them for certain,
do not guess: ask the rep, or tell them exactly which ones to check.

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

- Two names on a line (a bill-to and a ship-to, or a buyer and a club): use the one beside
  the account number, and tell the rep the other name where they differ.
- A rate printed once for a group of lines ("Devon Holden - 10%") goes on each line of
  that group. Leave the column out when the vendor prints no rate at all.
- The statement's period is not a column. Territory Track works it out from the invoice
  dates, so say the period the vendor printed in your summary.

The last row is the vendor's printed total: `Total` in the first column, the printed
figures under Sales and Commission, every other cell empty. Copy the vendor's figure
there. Never put your own sum in that row.

No title rows, no blank rows, no subtotals, no page headings, no notes. One statement per
file: a file covering two months becomes two files.

## 3. Check the clean file, then get it in

Run the checker that sits beside this file, in this skill's `scripts` folder (use `python`
if there is no `python3`):

```
python3 <this skill's folder>/scripts/check_statement.py statement.csv
```

It checks the headings, that every line can be filed, and that the lines add up to the
total row. If it fails, re-read the vendor's file and fix what you misread. If the
vendor's own statement does not add up, do NOT adjust a line or the total to make it
pass. Tell the rep the difference to the cent and stop.

When it passes, get the lines into Territory Track one of two ways.

**Send the clean file (the better way).** Use it whenever a file can be sent: you can run
the upload command, or the rep is willing to choose the file on the link's page. Send
`statement.csv` with a new upload link for the same brand, and read back what Territory
Track read. It should match your check: the same number of lines and the same totals. If
it differs, say so and stop. Then go to step 4.

**Enter the lines directly (only when no file can be sent, and the statement has 25
lines or fewer).** Start a hand-entered statement for the vendor and enter every line:
its date, its invoice number, whether it is a sale or a credit, and its commission as a
positive amount, with the statement's first and last day and the vendor's printed
commission total. The rep approves the exact lines and total in Territory Track before
anything is saved. Tell the rep plainly what this way leaves out: the lines carry no
client and no sales figure, so nothing is filed on a client. Skip step 4; this is its own
save.

If no file can be sent and the statement has more than 25 lines, give the rep
`statement.csv` and tell them to import it under Vendor statements, then Import.

## 4. Save

Save the held file. It is saved as draft statements, and only after the rep approves it
in Territory Track: the first save answers with a review link. Give the rep that link,
say it is waiting for their approval, never that it is saved, and finish the save only
after they say they approved. A
statement that was imported before is left out; say so.

## 5. Tell the rep

Start with one or two sentences: the vendor and month, how many lines, the commission
total, and that it ties to the vendor's printed total.

Then lay out the detail the way this rep likes it. If the connector has a way to read how
the rep wants statements summarized, ask it for this vendor and follow the answer; if it
has none, use by client:

- **by client** (also the way to use when nothing is saved): a total per client, biggest
  first.
- **by invoice**: every line, in the vendor's order.
- **exceptions first**: credits, deductions, clients that could not be matched and
  anything that does not tie out, then the totals.

Use only figures Territory Track read or you checked. If the rep says how they want
statements shown ("exceptions first", "always by invoice for this vendor"), save it, for
that vendor or for all of them as they said, and say you will remember it; if the
connector cannot save it, follow it for this chat and say it will not be remembered. Never ask for
it unprompted, and never treat a saved layout as a reason to save a statement. A rep who
chose short answers gets the opening sentences and an offer of the detail, not the list.

Name the clients the statement names
that Territory Track could not match to a client, and offer to link each to its client
by the vendor's account number; each link is approved by the rep in Territory Track.

If you wrote the clean file or entered the lines yourself, say that AI retyped this statement and AI can
misread one, so they should check the lines against the vendor's file in Territory Track
before they apply it.
