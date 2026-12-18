#!/usr/bin/env python3
"""Check a products CSV read from a vendor's price list before it goes into the catalog.

Exit 0 when it can be added; exit 1 with the reasons when it cannot. Warnings do not stop it.
"""
import csv
import re
import sys
from decimal import Decimal, InvalidOperation

HEADINGS = ['SKU', 'Name', 'Wholesale price', 'Retail price', 'Minimum', 'Case pack', 'Category', 'UPC', 'Size', 'Color', 'Image']
NUMBERS = ['Wholesale price', 'Retail price', 'Minimum', 'Case pack']


def number(text):
    try:
        return Decimal(text.strip())
    except InvalidOperation:
        return None


def check(path):
    """(problems, warnings) for the file at `path`."""
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    if len(rows) < 2:
        return ['The file needs a heading row and at least one product.'], []
    head = [h.strip() for h in rows[0]]
    problems = [f'Unknown heading "{h}".' for h in head if h not in HEADINGS]
    problems += [f'Heading "{h}" appears twice.' for h in sorted(set(head)) if head.count(h) > 1]
    if 'SKU' not in head:
        problems.append('The file needs a SKU column.')
    if problems:
        return problems, []
    warnings, seen = [], {}
    for n, row in enumerate(rows[1:], start=2):
        cell = lambda name: row[head.index(name)].strip() if name in head and head.index(name) < len(row) else ''
        if not any(c.strip() for c in row):
            problems.append(f'Row {n} is blank.')
            continue
        sku = cell('SKU')
        if not sku:
            problems.append(f'Row {n} has no SKU.')
        elif sku.lower() in seen:
            problems.append(f'Row {n}: SKU "{sku}" is also on row {seen[sku.lower()]}.')
        else:
            seen[sku.lower()] = n
        values = {}
        for name in NUMBERS:
            text = cell(name)
            if text == '':
                continue
            values[name] = number(text)
            if values[name] is None:
                problems.append(f'Row {n}: {name} "{text}" is not a plain number.')
            elif values[name] < 0:
                problems.append(f'Row {n}: {name} is below zero.')
        w, r = values.get('Wholesale price'), values.get('Retail price')
        if w is not None and r is not None and w > r:
            problems.append(f'Row {n} ({sku}): wholesale {w} is above retail {r}. They may be swapped.')
        if 'Name' in head and not cell('Name'):
            warnings.append(f'Row {n} ({sku}) has no name.')
        upc = cell('UPC')
        if upc and (not upc.isdigit() or len(upc) not in (8, 12, 13, 14)):
            warnings.append(f'Row {n} ({sku}): UPC "{upc}" is not 8, 12, 13 or 14 digits.')
        image = cell('Image')
        if image and not re.match(r'https://', image):
            warnings.append(f'Row {n} ({sku}): the picture is not an https web address and will not be kept.')
    return problems, warnings


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: check_products.py products.csv')
    found, warned = check(sys.argv[1])
    for w in warned:
        print('WARNING: ' + w)
    for p in found:
        print('PROBLEM: ' + p)
    if not found:
        with open(sys.argv[1], newline='', encoding='utf-8-sig') as f:
            print(f'OK: {sum(1 for _ in csv.reader(f)) - 1} products.')
    sys.exit(1 if found else 0)
