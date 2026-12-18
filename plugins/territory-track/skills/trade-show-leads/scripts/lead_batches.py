#!/usr/bin/env python3
"""Turn a contact list (a badge-scan export, a lead list) into batches of accounts for Territory Track.

    python lead_batches.py contacts.csv --business "Company" [--person "First" "Last"] [--title "Title"]
        [--email "Email"] [--phone "Phone"] [--address "Street" "City" "State"] [--website "Web"]
        [--kind prospect|customer] [--brand-slug slug]

Each --option names a column by its exact heading. --person and --address take several columns,
joined in the order given (a name with spaces, an address with commas). Writes batch-01.json, batch-02.json ... with 25
businesses each, and people.json with the person named on each row, by business. Values are copied
as they stand: nothing is corrected, completed or guessed. A business named twice in the file is
kept once, the first time, and each later row's person is kept in people.json.
"""
import argparse
import csv
import glob
import json
import os
import re

BATCH = 25
LIMITS = {'name': 200, 'email': 200, 'phone': 50, 'address': 500, 'website': 500}


def key(name):
    return re.sub(r'[^a-z0-9]+', ' ', name.lower()).strip()


def build(rows, columns, kind, brand_slug=None):
    """(accounts, people, left_out, folded) from the file's rows."""
    accounts, people, left_out, seen, folded = [], {}, [], {}, 0
    for n, row in enumerate(rows, start=2):
        def get(field):
            cols = columns.get(field) or []
            parts = [(row.get(c) or '').strip() for c in ([cols] if isinstance(cols, str) else cols)]
            return (', ' if field == 'address' else ' ').join(p for p in parts if p)
        business = get('business')
        if not business:
            if any((v or '').strip() for v in row.values()):
                left_out.append((n, 'no business name'))
            continue
        if len(business) > LIMITS['name']:
            left_out.append((n, 'the business name is over 200 characters'))
            continue
        person = {k: v for k, v in (('name', get('person')), ('title', get('title')), ('email', get('email')), ('phone', get('phone'))) if v}
        k = key(business)
        if k in seen:
            folded += 1
            if person:
                people.setdefault(seen[k], []).append(person)
            continue
        seen[k] = business
        account = {'name': business, 'kind': kind}
        if brand_slug:
            account['brandSlug'] = brand_slug
        for field in ('email', 'phone', 'address', 'website'):
            value = get(field)
            if value and len(value) <= LIMITS[field]:
                account[field] = value
        accounts.append(account)
        if person:
            people.setdefault(business, []).append(person)
    return accounts, people, left_out, folded


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    for field in ('business', 'title', 'email', 'phone', 'website'):
        ap.add_argument('--' + field, required=field == 'business')
    ap.add_argument('--person', nargs='+')
    ap.add_argument('--address', nargs='+')
    ap.add_argument('--brand-slug')
    ap.add_argument('--kind', choices=['prospect', 'customer'], default='prospect')
    a = ap.parse_args()
    with open(a.file, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        heads = reader.fieldnames or []
        rows = list(reader)
    columns = {f: getattr(a, f) for f in ('business', 'person', 'title', 'email', 'phone', 'address', 'website')}
    named = [c for v in columns.values() if v for c in ([v] if isinstance(v, str) else v)]
    missing = [c for c in named if c not in heads]
    if missing:
        raise SystemExit(f'No column headed {", ".join(repr(m) for m in missing)}. The headings are: {", ".join(heads)}')
    accounts, people, left_out, folded = build(rows, columns, a.kind, a.brand_slug)
    for old in glob.glob('batch-[0-9][0-9].json') + ['people.json']:
        if os.path.exists(old):
            os.remove(old)
    for i in range(0, len(accounts), BATCH):
        with open(f'batch-{i // BATCH + 1:02d}.json', 'w', encoding='utf-8') as f:
            json.dump({'leads': accounts[i:i + BATCH]}, f, indent=1)
    with open('people.json', 'w', encoding='utf-8') as f:
        json.dump(people, f, indent=1)
    batches = (len(accounts) + BATCH - 1) // BATCH
    print(f'{len(rows)} rows: {len(accounts)} businesses in {batches} batch file(s), as {a.kind}s.')
    print(f'{folded} rows named a business already in the file; their people are in people.json.')
    none = sum(1 for x in accounts if 'address' not in x)
    town = sum(1 for x in accounts if 'address' in x and not any(ch.isdigit() for ch in x['address']))
    print(f'{none} businesses have no address and will not be on the map; {town} more have a town but no street.')
    for n, why in left_out:
        print(f'LEFT OUT row {n}: {why}')


if __name__ == '__main__':
    main()
