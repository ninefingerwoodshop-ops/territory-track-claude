---
name: vendor-order-entry
description: Get an order written in Territory Track into the vendor's own ordering portal, such as RepSpark, NuORDER, Elastic, EMUN1, JOOR, Brandboom, Faire or a vendor's B2B site. Use when a rep wants to enter, key in, upload, import, paste, hand off or re-enter an order in a vendor portal, or asks for an order's UPC list or import file.
---

# An order into the vendor's portal

A rep writes the order in Territory Track, then has to enter it again in the vendor's own
portal. Take the retyping out of that: build what the portal takes from a rep, say exactly
which lines it does not cover, and walk the rep through the rest.

Two rules come first.

- **Never submit, place or send an order in a portal.** The rep reviews the cart there and
  submits it themselves. If you are working in the rep's browser, stop at the cart.
- **Never guess a product.** A portal finds a product by its UPC alone, so a UPC that names
  the wrong size orders the wrong goods without a word. A line goes in a file only when the
  script says it can. Every other line is entered by hand.

Call the accounts "clients" when you talk to the rep. A portal's own word ("Customer
Code") stays as the portal prints it, so the rep can find it on their screen.

## 1. Find the order

Use the Territory Track connector. Find the client by name, list their draft orders, and
read the one the rep means with its lines. If there is more than one, ask which, by
vendor, date and total.

Make a new, empty folder for this order and work in it. Save the order to `order.json`
there: the JSON the connector returned and nothing else, without the markers or notes
around it. Do not retype it by hand if you can copy it. After the script runs, check its
line and unit count against the order you read; if they differ, the copy is wrong.

Then get what the portal's order header asks for:

- the vendor's account number for this client. Find the vendor's brand in the brand list
  first, then read the client's account numbers with that vendor. If there is none, say so: the rep looks the client up in the portal by name.
- from the order: PO number, requested ship date, cancel date, season and order type.
  Leave out any the order does not have. Never make one up.

## 2. Which portal

Ask the rep which portal the vendor uses if they have not said. Then:

| Portal | What it takes from a rep | Run |
| --- | --- | --- |
| RepSpark | a pasted list, one UPC and a quantity per row | `repspark` |
| NuORDER | a workbook, through the order's Import button | `nuorder` |
| Elastic | a file or a paste of UPC or SKU and quantity | `list` |
| EMUN1, JOOR, Brandboom, Faire, any other | typed in on the portal's order screen | `list` |

Run the script that sits in this skill's `scripts` folder (use `python` if there is no
`python3`):

```
python3 <this skill's folder>/scripts/order_handoff.py order.json repspark
```

The script prints what it wrote, how many units are in it, and every line that is in no
file, with the reason. `list` writes `order-lines.xlsx`, or `order-lines.csv` on a computer
that cannot write a workbook; if it warns about a CSV, pass the warning on. Read all of that to the rep. Check the count: the units in the file
plus the units to enter by hand must equal the units on the order.

If the rep names a different portal, run the script again on the same `order.json` with
that portal; read the order again only if it may have changed.

If the script stops because a NuORDER order has no season, tell the rep to add the season
to the order in Territory Track, and start again from step 1.

## 3. Walk the rep through it

Give the header values first, as a short list, then the steps for their portal.

**RepSpark**
1. Start a new order for the client. Fill in the header: Customer Code, Start/Ship Date,
   Cancel Date, PO #.
2. Open "Add By Product UPCs" and paste the contents of `repspark-paste.txt`. If the
   script wrote no paste file, skip this: every line is entered by hand.
3. RepSpark stops on a UPC it does not know. If it does, tell me which, and that line
   moves to the by-hand list. RepSpark does not check stock or dating on a paste, so look
   over the cart.

**NuORDER**
1. Start a working order for the client and set its dates.
2. Choose Import and pick the workbook. A brand can ask for columns of its own; if NuORDER
   refuses the file, tell me exactly what it says and which columns it names.

**Elastic**
1. Create the order and choose its ship date.
2. Menu, then Import a File (or Paste from Clipboard), pick `order-lines`, and match the
   UPC or SKU column and the Quantity column.
3. Elastic lists what it could not find or cannot ship by that date. Read those out.

**Any other portal**
Open the order screen and enter the lines from the `order-lines` file, in order. Read each
line as SKU, product name, size, color, quantity.

Then the by-hand lines, one at a time, with the reason each needs the rep's eye.

If the rep can attach a file, give them the file. If they cannot, show the paste block in
a code block so it copies cleanly.

## 4. If you are working in the rep's browser

Only when the rep asks you to, and only in a portal they have already signed in to. Never
ask for, type or store their portal password. Fill in the header and the lines, stop at
the cart, and tell them it is ready to review. Do not press Submit, Place Order, Send or
anything that commits the order, even if asked: placing an order with a vendor is the
rep's own step.

## 5. Afterwards

Ask the rep for the portal's order number once they have submitted. Offer to save it as a
note on the client in Territory Track, with the date. Do not mark the order submitted in
Territory Track unless the rep asks.

Say plainly that AI prepared these lines and can make mistakes, so they should check the
cart against the order before they submit.
