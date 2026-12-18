#!/usr/bin/env python3
"""Check a cleaned commission statement CSV before it goes to Territory Track.

Exit 0 when the file can be sent; exit 1 with the reasons when it cannot.
"""
import csv
import sys
from decimal import Decimal, InvalidOperation

HEADINGS = ['Client number', 'Client', 'City', 'State', 'Invoice #', 'Invoice date', 'Order #', 'PO #',
            'SKU', 'Description', 'Qty', 'Sales', 'Commission rate', 'Commission', 'Rep code']
IDENTITY = ['Client number', 'Client', 'Invoice #', 'Order #']
MEASURES = ['Sales', 'Commission']


def amount(text):
    try:
        return Decimal(text.strip())
    except InvalidOperation:
        return None


def check(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = [r for r in csv.reader(f)]
    if len(rows) < 3:
        return ['The file needs a heading row, at least one line and a total row.']
    head = [h.strip() for h in rows[0]]
    problems = [f'Unknown heading "{h}".' for h in head if h not in HEADINGS]
    problems += [f'Heading "{h}" appears twice.' for h in set(head) if head.count(h) > 1]
    measures = [m for m in MEASURES if m in head]
    if not measures:
        problems.append('The file needs a Commission column (or Sales, for a report that prints no commission).')
    if not any(h in head for h in IDENTITY):
        problems.append('The file needs at least one of: ' + ', '.join(IDENTITY) + '.')
    if problems:
        return problems

    def cell(row, name):
        i = head.index(name)
        return row[i].strip() if i < len(row) else ''

    *lines, total = rows[1:]
    if total[0].strip().lower() != 'total':
        return ['The last row must be the vendor\'s printed total, with "Total" in the first column.']
    sums = {m: Decimal(0) for m in measures}
    for n, row in enumerate(lines, start=2):
        if not any(c.strip() for c in row):
            problems.append(f'Row {n} is blank.')
            continue
        if not any(h in head and cell(row, h) for h in IDENTITY):
            problems.append(f'Row {n} names no client, invoice or order.')
        for m in measures:
            text = cell(row, m)
            if text == '' and m != measures[-1]:
                continue
            value = amount(text)
            if value is None:
                problems.append(f'Row {n}: {m} "{text}" is not a plain number.')
            else:
                sums[m] += value
    for m in measures:
        text = cell(total, m)
        if text == '':
            if m == measures[-1]:
                problems.append(f'The total row has no {m} figure.')
            continue
        printed = amount(text)
        if printed is None:
            problems.append(f'The total row\'s {m} "{text}" is not a plain number.')
        elif abs(printed - sums[m]) > Decimal('0.01'):
            problems.append(f'{m} does not tie out: the lines come to {sums[m]:.2f}, the vendor printed {printed:.2f} '
                            f'(a difference of {sums[m] - printed:.2f}).')
    if not problems:
        print(f'OK: {len(lines)} lines. ' + ', '.join(f'{m} {sums[m]:.2f}' for m in measures) + '. Ties to the printed total.')
    return problems


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: check_statement.py statement.csv')
    found = check(sys.argv[1])
    for p in found:
        print('PROBLEM: ' + p)
    sys.exit(1 if found else 0)
