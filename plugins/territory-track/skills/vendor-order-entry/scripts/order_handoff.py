#!/usr/bin/env python3
"""Turn a Territory Track draft order into what a vendor's ordering portal takes from a rep.

    python order_handoff.py order.json repspark   # UPC + quantity, to paste into "Add By Product UPCs"
    python order_handoff.py order.json nuorder    # a workbook for the order's Import button
    python order_handoff.py order.json list       # every line as SKU, UPC, size, color, quantity (any other portal)

order.json is the draft order exactly as the Territory Track connector returned it.

The rules are Territory Track's own (Order Writer's hand-off): a portal finds a product by its UPC
alone, so a UPC goes in only when it can name that line's size and color and nothing else. Every
other line is listed to enter by hand, with the reason. A line is never dropped and never guessed.
"""
import csv
import json
import os
import re
import sys

# What each run writes, so an earlier run's file never passes for this one's.
OUTPUTS = {'repspark': ['repspark-paste.txt'], 'nuorder': ['nuorder-order.xlsx', 'nuorder-order.csv'],
           'list': ['order-lines.xlsx', 'order-lines.csv']}

REASONS = {
    'no-upc': 'no UPC',
    'style-upc': "the UPC is the style's, not this size's",
    'shared-upc': 'the same UPC is on another size or color',
    'no-style': 'no style number',
    'no-size': 'no size, and no UPC of its own',
    'no-color': 'no color, and no UPC of its own',
}


def text(value):
    return '' if value is None else str(value).strip()


def upc_of(value):
    digits = re.sub(r'\D', '', text(value))
    return digits if len(digits) in (8, 12, 13, 14) else ''


def us_date(value):
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', text(value)[:10])
    return f'{m.group(2)}/{m.group(3)}/{m.group(1)}' if m else text(value)


def ordered_lines(items):
    out = []
    for item in items:
        try:
            quantity = float(item.get('quantity'))
        except (TypeError, ValueError, AttributeError):
            continue
        if quantity > 0:
            out.append((item, int(quantity) if quantity == int(quantity) else quantity))
    return out


def size_level_upcs(items):
    """Each line's UPC when it can only be that size and color, else '' and why not."""
    first = []
    for item in items:
        upc = upc_of(item.get('upc'))
        if not upc:
            first.append(('', 'no-upc'))
        elif text(item.get('parentSku')) and text(item.get('sku')) and item.get('sku') != item.get('parentSku'):
            first.append(('', 'style-upc'))
        else:
            first.append((upc, None))
    variants = {}
    for item, (upc, doubt) in zip(items, first):
        if not doubt:
            variants.setdefault(upc, set()).add(f"{text(item.get('size'))}|{text(item.get('color'))}".lower())
    return [(u, d) if d or len(variants[u]) == 1 else ('', 'shared-upc') for u, d in first]


def by_hand(item, quantity, reason):
    return {'sku': text(item.get('sku')), 'name': text(item.get('name')), 'size': text(item.get('size')),
            'color': text(item.get('color')), 'quantity': quantity, 'reason': reason}


def repspark(lines):
    trust = size_level_upcs([i for i, _ in lines])
    totals, hand = {}, []
    for (item, quantity), (upc, doubt) in zip(lines, trust):
        if doubt:
            hand.append(by_hand(item, quantity, doubt))
        else:
            totals[upc] = totals.get(upc, 0) + quantity
    return list(totals.items()), hand


def nuorder(lines):
    trust = size_level_upcs([i for i, _ in lines])
    rows, hand = {}, []
    for (item, quantity), (upc, _doubt) in zip(lines, trust):
        style = text(item.get('parentSku')) or text(item.get('sku'))
        size, color = text(item.get('size')), text(item.get('color'))
        reason = None if upc else 'no-style' if not style else 'no-size' if not size else 'no-color' if not color else None
        if reason:
            hand.append(by_hand(item, quantity, reason))
            continue
        key = '|'.join([style, color, size, upc]).lower()
        if key in rows:
            rows[key]['quantity'] += quantity
        else:
            rows[key] = {'style': style, 'color': color, 'size': size, 'upc': upc, 'quantity': quantity}
    return list(rows.values()), hand


def write_sheet(name, headers, rows, text_columns):
    """An .xlsx with the UPC kept as text; a .csv when this computer cannot write a workbook."""
    try:
        from openpyxl import Workbook
    except ImportError:
        path = name + '.csv'
        with open(path, 'w', newline='', encoding='utf-8') as f:
            csv.writer(f).writerows([headers, *rows])
        print(f'NOTE: wrote {path}, not a workbook. Do not open and re-save it in Excel: Excel drops a UPC\'s leading zeros.')
        return path
    book = Workbook()
    sheet = book.active
    sheet.title = 'Order'
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    for col in text_columns:
        for cell in list(sheet.columns)[col][1:]:
            cell.number_format = '@'
            cell.value = str(cell.value) if cell.value not in (None, '') else None
    path = name + '.xlsx'
    book.save(path)
    return path


def main(path, platform):
    with open(path, encoding='utf-8') as f:
        order = json.load(f)
    items = order if isinstance(order, list) else order.get('items') or []
    order = {} if isinstance(order, list) else order
    lines = ordered_lines(items)
    if not lines:
        sys.exit('This order has no lines with a quantity.')
    units = sum(q for _, q in lines)
    hand = []
    for stale in OUTPUTS.get(platform, []):
        if os.path.exists(stale):
            os.remove(stale)

    if platform == 'repspark':
        rows, hand = repspark(lines)
        if not rows:
            print('Nothing can be pasted into RepSpark: no line has a UPC of its own.')
        else:
          with open('repspark-paste.txt', 'w', encoding='utf-8') as f:
              f.write('\n'.join(f'{u}\t{q}' for u, q in rows))
          print(f'repspark-paste.txt: {len(rows)} UPC rows, {sum(q for _, q in rows)} units, to paste into "Add By Product UPCs".')
    elif platform == 'nuorder':
        rows, hand = nuorder(lines)
        season = text(order.get('season'))
        if not season and any(not r['upc'] for r in rows):
            sys.exit('This order has no season. NuORDER finds a product by its style number, season and color: '
                     'add the season to the order in Territory Track first.')
        ship = [(h, us_date(order.get(k))) for h, k in (('Ship Start', 'requestedShipDate'), ('Ship End', 'cancelDate')) if text(order.get(k))]
        if not rows:
            print('Nothing can be imported into NuORDER: no line says its style, size and color.')
        headers = ['Style Number', 'Season', 'Color', 'Size', 'UPC', 'Qty'] + [h for h, _ in ship]
        out = rows and write_sheet('nuorder-order', headers,
                          [[r['style'], season, r['color'], r['size'], r['upc'], r['quantity']] + [v for _, v in ship] for r in rows], [0, 4])
        if rows:
            print(f'{out}: {len(rows)} rows, {sum(r["quantity"] for r in rows)} units, for the order\'s Import button in NuORDER.')
    elif platform == 'list':
        rows = [[text(i.get('sku')), upc_of(i.get('upc')), text(i.get('name')), text(i.get('size')), text(i.get('color')), q] for i, q in lines]
        out = write_sheet('order-lines', ['SKU', 'UPC', 'Product', 'Size', 'Color', 'Quantity'], rows, [0, 1])
        print(f'{out}: {len(rows)} lines, {units} units.')
    else:
        sys.exit('Choose repspark, nuorder or list.')

    print(f'The order has {len(lines)} lines and {units} units in all.')
    if hand:
        print(f'ENTER BY HAND ({len(hand)} lines, {sum(h["quantity"] for h in hand)} units): these lines are in no file.')
        for h in hand:
            what = ' / '.join(p for p in (h['sku'], h['name'], h['size'], h['color']) if p)
            print(f'  {h["quantity"]} x {what}: {REASONS[h["reason"]]}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: order_handoff.py order.json repspark|nuorder|list')
    main(sys.argv[1], sys.argv[2])
