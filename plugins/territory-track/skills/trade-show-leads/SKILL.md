---
name: trade-show-leads
description: Turn the contacts from a trade show, market or event into clients and prospects in Territory Track. Use when a rep has a badge-scan export, a lead list, a spreadsheet of contacts, a stack of business card photos or handwritten booth notes and wants them added, imported, saved or followed up.
---

# Show contacts into Territory Track

A rep comes home from a show with a badge-scan file, a pile of cards and some notes. Get
every real contact onto their book once, as a client or a prospect, with a follow-up, and
without making a second copy of anyone already there.

This needs the Territory Track connector with "Allow changes" turned on. Call the accounts
"clients" when you talk to the rep. Adding accounts costs nothing.

## 1. Ask three things first

Ask once, together, unless the rep already said:

- Which show, and which vendor's brand these contacts are for (or every brand).
- Are these prospects, or do some already buy? If mixed, which column or which cards.
- When they want to follow up (a date, or "next week").

Find the brand in the brand list. If the rep has the show set up in Territory Track, find
it so you can name it in the notes.

## 2. A file of contacts

Look at the headings and a few rows. Work out which column is the business, the person,
the email, the phone, the address and the website. A badge export often has the person's
own name and their company in separate columns: the **business** is the account, the
person is its contact. If no column names the business, ask the rep. A row whose business
is blank is left out by the script: list those people for the rep and ask which business
each belongs to.

Then build the batches with the script in this skill's `scripts` folder (use `python` if
there is no `python3`), naming each column by its exact heading:

```
python3 <this skill's folder>/scripts/lead_batches.py contacts.csv --business "Company" --person "First" "Last" --title "Title" --email "Email" --phone "Mobile" --address "Street" "City" "State" --website "Web" --kind prospect --brand-slug the_brand
```

Run it on the rep's file as it is; do not rewrite the file first. `--person` and
`--address` take as many columns as the file spreads them over. Leave out any option the
file has no column for, and `--brand-slug` when the contacts are for every brand.

It writes `batch-01.json`, `batch-02.json` and so on, 25 businesses in each, and prints:
how many businesses it found, how many rows it folded into a business already seen in the
file, how many have no street address, and every row it left out with the reason. Read that out. It copies each value as
it stands; it does not correct or guess anything. The first person's email and phone go on
the account as well as on the person, since for most stores the buyer's is the store's.

Look the values over yourself. An email with no ending ("lou@ridgeoutfitters") or a phone
with too few digits is saved as printed, never repaired: name each one to the rep.

A workbook: save the sheet as CSV first, or read the rows yourself and write the CSV.

## 3. Check who is already on the book

For each business, look it up by name before adding it. A business already there is not
added again: tell the rep it is already on their book, and offer to add the person as a
contact there instead.

A near match ("Pine Golf" and "Pine Golf Shop", or the same name where the town may
differ) is the rep's call. Read the account on file for its town when the name alone does
not settle it, show both, and ask.

## 4. Add them

Add the businesses that are new, a batch at a time. Read each batch's answer: every row is
either saved or comes back with a reason. Do not send a failed row again unchanged; say
what the reason was.

`people.json` holds the person named on each row, by business. After a business is saved,
add its people as contacts on that account, with the email and phone exactly as the file
has them.

For an address you have, the account lands on the map. Without one it does not, and you
should say how many have no address.

## 5. Business cards

One card at a time. Read the card, say back the business, the person and the email (letter
by letter where it is hard to read), and save it as a client or a prospect. Copy the email,
website and phone exactly as printed. Leave out anything you cannot read; never guess a
letter of an email address. If the business is already on file, the save answers with the
match: ask whether to add the person there or save a separate account.

## 6. Notes and follow-ups

For each new account, log a note on the account saying where it came from (the show's
name as the rep gave it, and its date only if they gave one) and anything the rep wrote
about them, and set the follow-up for the date they chose. Notes and follow-ups on an
account are saved through the connector's assistant action, the same one that logs a
call; check what the connection offers before saying it cannot be done. Use the rep's own words for what was discussed; do not make up interest that
was not noted.

## 7. Tell the rep

Short and exact: how many were added as prospects and as clients, how many were already on
the book, how many were left out and why, how many have no address, and when the
follow-ups are set. Then say that AI read these contacts and can misread a name or an
email, so they should look over the new accounts, emails especially, before emailing them.

If a batch was added by mistake, it can be taken back within 30 minutes, one account at a
time; offer that only if the rep says it was wrong.
