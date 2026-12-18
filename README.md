# Territory Track for Claude

The Territory Track plugin for Claude: the connector to your Territory Track account, plus
skills that get your files into it cleanly.

## What is in it

- **The Territory Track connector.** Sign in once and Claude can read your account and make
  the changes you allow.
- **Commission statement.** Give Claude a vendor's commission statement (PDF, Excel, CSV or
  a photo). It sends the file as the vendor made it, and only if Territory Track cannot read it lays the lines out as a clean table, checked against the
  vendor's printed total. Nothing is saved until you
  approve it in Territory Track, and it is saved as drafts.
- **Vendor order entry.** Take an order you wrote in Territory Track and get it into the
  vendor's own portal: a UPC list to paste into RepSpark, a workbook to import into NuORDER,
  or a clean line list for Elastic, EMUN1 and the rest. It tells you which lines to enter
  by hand and why, and it never submits an order for you.
- **Catalog upload.** A vendor's price list into your catalog: the workbook as it is, or a
  PDF read row by row and checked. It adds new products and never changes a price you
  already have.
- **Trade show leads.** A badge-scan file or a stack of business cards into clients and
  prospects, with nobody added twice and a follow-up set.
- **Weekly territory review.** A short, ranked plan for the week: who to contact and why,
  with the number behind each one.
- **Call prep.** What to know about one client before you walk in: the buyer, the last
  order, what is due and what to pitch.

AI does this work, and AI can make mistakes. Check what it reads and suggests in Territory
Track before you rely on it.

## Add it to Claude

In the Claude app on the web or on your computer:

1. Open **Customize**, then **Plugins**.
2. Choose **Add**, then **Add marketplace**, and enter `ninefingerwoodshop-ops/territory-track-claude`.
3. Choose **territory-track**, then **Add**.
4. Open the plugin, and under **Connectors** connect Territory Track and sign in. Turn on
   "Allow changes" and "Allow sensitive actions with confirmation" on the Territory Track page.

Once it is added on the web or your computer, it is there in the Claude app on your phone too.

In Claude Code: `/plugin install territory-track --marketplace ninefingerwoodshop-ops/territory-track-claude`

## For developers

`python3 -m unittest discover tests` runs the tests for the scripts the skills use.

You need a Territory Track account: https://www.territorytrack.com
