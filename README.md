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

AI formats these files, and AI can misread a statement. Check the lines in Territory Track
before you apply them.

## Add it to Claude

1. In Claude, open **Plugins**, choose **Add**, then **Add marketplace**.
2. Paste `ninefingerwoodshop-ops/territory-track-claude`.
3. Install **territory-track**, then connect Territory Track and sign in. Turn on
   "Allow changes" and "Allow sensitive actions with confirmation".

In Claude Code: `/plugin install territory-track --marketplace ninefingerwoodshop-ops/territory-track-claude`

You need a Territory Track account: https://www.territorytrack.com
