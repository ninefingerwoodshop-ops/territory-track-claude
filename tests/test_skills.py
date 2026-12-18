"""Tests for the scripts the skills run. `python3 -m unittest discover tests`.

The expectations here are Territory Track's own rules. The order rules mirror Order Writer's
hand-off (order-handoff.ts, repspark-export.ts, nuorder-export.ts) and the statement headings are
the ones the app's statement reader maps by name: change either side and the other with it.
"""
import csv
import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / 'plugins' / 'territory-track' / 'skills'


def load(skill, script):
    spec = importlib.util.spec_from_file_location(script, SKILLS / skill / 'scripts' / f'{script}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


handoff = load('vendor-order-entry', 'order_handoff')
checker = load('commission-statement', 'check_statement')

ORDER = [
    {'sku': 'POLO-BLU-M', 'parentSku': 'POLO', 'upc': '012345678905', 'name': 'Polo', 'size': 'M', 'color': 'Blue', 'quantity': 6},
    {'sku': 'POLO-BLU-L', 'parentSku': 'POLO', 'upc': '012345678905', 'name': 'Polo', 'size': 'L', 'color': 'Blue', 'quantity': 4},
    {'sku': 'CAP-1', 'upc': '0 12345 67891 2', 'name': 'Cap', 'size': 'OS', 'color': 'Navy', 'quantity': 12},
    {'sku': 'CAP-1', 'upc': '012345678912', 'name': 'Cap', 'size': 'OS', 'color': 'Navy', 'quantity': '12'},
    {'sku': 'GLV-1', 'upc': '099999000011', 'name': 'Glove', 'size': 'M', 'color': 'White', 'quantity': 3},
    {'sku': 'GLV-2', 'upc': '099999000011', 'name': 'Glove', 'size': 'L', 'color': 'White', 'quantity': 3},
    {'sku': 'TEE', 'upc': None, 'name': 'Tees', 'quantity': 10},
    {'sku': 'ZERO', 'upc': '012345678929', 'name': 'None ordered', 'quantity': 0},
    {'sku': 'BAD', 'upc': '012345678936', 'name': 'No quantity', 'quantity': 'lots'},
]


class OrderHandoff(unittest.TestCase):
    def setUp(self):
        self.lines = handoff.ordered_lines(ORDER)

    def test_only_lines_with_a_quantity_are_ordered(self):
        self.assertEqual([i['sku'] for i, _ in self.lines], ['POLO-BLU-M', 'POLO-BLU-L', 'CAP-1', 'CAP-1', 'GLV-1', 'GLV-2', 'TEE'])
        self.assertEqual(sum(q for _, q in self.lines), 50)

    def test_a_upc_is_digits_of_a_real_length_and_keeps_its_leading_zero(self):
        self.assertEqual(handoff.upc_of('0 12345-67891 2'), '012345678912')
        for bad in ('', None, '12345', '1234567890123456', 'JF-101'):
            self.assertEqual(handoff.upc_of(bad), '')

    def test_a_upc_is_trusted_only_when_it_can_be_one_size_and_color(self):
        self.assertEqual(handoff.size_level_upcs([i for i, _ in self.lines]), [
            ('', 'style-upc'), ('', 'style-upc'), ('012345678912', None), ('012345678912', None),
            ('', 'shared-upc'), ('', 'shared-upc'), ('', 'no-upc')])

    def test_repspark_takes_trusted_upcs_added_up_and_lists_the_rest_by_hand(self):
        rows, hand = handoff.repspark(self.lines)
        self.assertEqual(rows, [('012345678912', 24)])
        self.assertEqual([(h['sku'], h['quantity'], h['reason']) for h in hand], [
            ('POLO-BLU-M', 6, 'style-upc'), ('POLO-BLU-L', 4, 'style-upc'), ('GLV-1', 3, 'shared-upc'), ('GLV-2', 3, 'shared-upc'), ('TEE', 10, 'no-upc')])
        self.assertEqual(sum(q for _, q in rows) + sum(h['quantity'] for h in hand), 50)

    def test_nuorder_takes_a_line_by_style_size_and_color_or_by_its_own_upc(self):
        rows, hand = handoff.nuorder(self.lines)
        self.assertEqual([(r['style'], r['color'], r['size'], r['upc'], r['quantity']) for r in rows], [
            ('POLO', 'Blue', 'M', '', 6), ('POLO', 'Blue', 'L', '', 4), ('CAP-1', 'Navy', 'OS', '012345678912', 24),
            ('GLV-1', 'White', 'M', '', 3), ('GLV-2', 'White', 'L', '', 3)])
        self.assertEqual([(h['sku'], h['reason']) for h in hand], [('TEE', 'no-size')])
        self.assertEqual(sum(r['quantity'] for r in rows) + sum(h['quantity'] for h in hand), 50)

    def test_nuorder_names_what_a_line_is_missing(self):
        reason = lambda item: handoff.nuorder([(item, 1)])[1][0]['reason']
        self.assertEqual(reason({'name': 'x'}), 'no-style')
        self.assertEqual(reason({'sku': 'A'}), 'no-size')
        self.assertEqual(reason({'sku': 'A', 'size': 'M'}), 'no-color')

    def test_dates_are_month_day_year_without_shifting_a_day(self):
        self.assertEqual(handoff.us_date('2027-01-15'), '01/15/2027')
        self.assertEqual(handoff.us_date('2027-02-15T00:00:00.000Z'), '02/15/2027')
        self.assertEqual(handoff.us_date(None), '')

    def test_every_reason_has_words_for_the_rep(self):
        for reason in ('no-upc', 'style-upc', 'shared-upc', 'no-style', 'no-size', 'no-color'):
            self.assertTrue(handoff.REASONS[reason])


HEAD = 'Client number,Client,Invoice #,Invoice date,Sales,Commission rate,Commission'
GOOD = [HEAD, '1001,Pine Golf,INV-1,2026-11-03,1000.00,10,100.00', '1002,Lake Pro Shop,CM-2,2026-11-09,-200.00,10,-20.00', 'Total,,,,800.00,,80.00']


class CheckStatement(unittest.TestCase):
    def check(self, rows):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'statement.csv')
            Path(path).write_text('\n'.join(rows) + '\n', encoding='utf-8')
            with redirect_stdout(io.StringIO()):
                return checker.check(path)

    def test_a_statement_that_ties_to_its_printed_total_passes(self):
        self.assertEqual(self.check(GOOD), [])

    def test_a_statement_that_does_not_tie_out_says_the_difference(self):
        problems = self.check(GOOD[:-1] + ['Total,,,,800.00,,85.00'])
        self.assertEqual(len(problems), 1)
        self.assertIn('the lines come to 80.00, the vendor printed 85.00', problems[0])

    def test_it_refuses_what_the_reader_could_not_file(self):
        self.assertTrue(any('Unknown heading' in p for p in self.check([HEAD + ',Notes'] + GOOD[1:])))
        self.assertTrue(any('names no client, invoice or order' in p for p in self.check([HEAD, ',,,2026-11-03,10,10,1.00', 'Total,,,,10,,1.00'])))
        self.assertTrue(any('printed total' in p for p in self.check(GOOD[:-1])))
        self.assertTrue(any('not a plain number' in p for p in self.check([HEAD, '1,A,I-1,2026-11-03,100,10,$10.00', 'Total,,,,100,,10.00'])))

    def test_the_headings_are_the_ones_the_skill_lists(self):
        text = (SKILLS / 'commission-statement' / 'SKILL.md').read_text(encoding='utf-8')
        table = [l for l in text.splitlines() if l.startswith('| ') and not l.startswith('| ---') and not l.startswith('| Heading')]
        self.assertEqual([l.split('|')[1].strip() for l in table], checker.HEADINGS)


products = load('catalog-upload', 'check_products')
leads = load('trade-show-leads', 'lead_batches')


class CheckProducts(unittest.TestCase):
    HEAD = 'SKU,Name,Wholesale price,Retail price,Minimum,Case pack,UPC,Image'

    def check(self, rows):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'products.csv')
            Path(path).write_text('\n'.join(rows) + '\n', encoding='utf-8')
            return products.check(path)

    def test_a_clean_price_list_passes(self):
        self.assertEqual(self.check([self.HEAD, 'JF-101,Mug,12.00,24.00,6,6,012345678905,https://example.com/mug.jpg', 'JF-102,Bowl,18,36,4,4,,']), ([], []))

    def test_it_refuses_what_would_make_a_wrong_catalog(self):
        problems, _ = self.check([self.HEAD, 'JF-101,Mug,24.00,12.00,6,6,,', 'jf-101,Mug again,12,24,,,,', ',No sku,1,2,,,,', 'JF-103,Towel,$8.00,16,,,,'])
        text = ' '.join(problems)
        for want in ('wholesale 24.00 is above retail 12.00', 'is also on row 2', 'Row 4 has no SKU', 'is not a plain number'):
            self.assertIn(want, text)
        self.assertTrue(any('Unknown heading' in p for p in self.check([self.HEAD + ',Notes', 'A,B,1,2,,,,,x'])[0]))

    def test_it_warns_without_stopping(self):
        problems, warnings = self.check([self.HEAD, 'JF-101,,12,24,,,12345,http://example.com/a.jpg'])
        self.assertEqual(problems, [])
        self.assertEqual(len(warnings), 3)

    def test_the_headings_are_the_ones_the_skill_lists(self):
        text = (SKILLS / 'catalog-upload' / 'SKILL.md').read_text(encoding='utf-8')
        table = [l for l in text.splitlines() if l.startswith('| ') and not l.startswith('| ---') and not l.startswith('| Heading')]
        self.assertEqual([l.split('|')[1].strip() for l in table], products.HEADINGS)


class LeadBatches(unittest.TestCase):
    COLUMNS = {'business': 'Company', 'person': ['Name'], 'email': 'Email', 'phone': 'Phone', 'address': ['Address'], 'website': None}
    ROWS = [
        {'Company': 'Pine Golf', 'Name': 'Dana Lee', 'Email': 'dana@pinegolf.example', 'Phone': '555-0101', 'Address': '1 Pine St, Austin, TX 78701'},
        {'Company': 'pine  golf.', 'Name': 'Sam Roe', 'Email': 'sam@pinegolf.example', 'Phone': '', 'Address': ''},
        {'Company': '', 'Name': 'No Company', 'Email': 'x@example.com', 'Phone': '', 'Address': ''},
        {'Company': 'Lakeside Pro Shop', 'Name': '', 'Email': '', 'Phone': '', 'Address': ''},
        {'Company': '', 'Name': '', 'Email': '', 'Phone': '', 'Address': ''},
    ]

    def test_one_account_per_business_with_its_people_kept(self):
        accounts, people, left_out, folded = leads.build(self.ROWS, self.COLUMNS, 'prospect')
        self.assertEqual(accounts, [
            {'name': 'Pine Golf', 'kind': 'prospect', 'email': 'dana@pinegolf.example', 'phone': '555-0101', 'address': '1 Pine St, Austin, TX 78701'},
            {'name': 'Lakeside Pro Shop', 'kind': 'prospect'}])
        self.assertEqual(people, {'Pine Golf': [{'name': 'Dana Lee', 'email': 'dana@pinegolf.example', 'phone': '555-0101'}, {'name': 'Sam Roe', 'email': 'sam@pinegolf.example'}]})
        self.assertEqual((left_out, folded), ([(4, 'no business name')], 1))

    def test_a_name_or_an_address_spread_over_columns_is_joined_and_the_brand_goes_on_each(self):
        cols = {'business': 'Org', 'person': ['First', 'Last'], 'title': 'Title', 'address': ['Street', 'City', 'State']}
        row = {'Org': 'Harbor Golf', 'First': 'Sam', 'Last': 'Roe', 'Title': 'Buyer', 'Street': '', 'City': 'Savannah', 'State': 'GA'}
        accounts, people, _, _ = leads.build([row], cols, 'prospect', 'jf')
        self.assertEqual(accounts, [{'name': 'Harbor Golf', 'kind': 'prospect', 'brandSlug': 'jf', 'address': 'Savannah, GA'}])
        self.assertEqual(people, {'Harbor Golf': [{'name': 'Sam Roe', 'title': 'Buyer'}]})

    def test_values_are_copied_never_corrected(self):
        row = {'Company': '  The  Shop ', 'Name': '', 'Email': 'BUYER@Shop.example ', 'Phone': '', 'Address': ''}
        self.assertEqual(leads.build([row], self.COLUMNS, 'customer')[0], [{'name': 'The  Shop', 'kind': 'customer', 'email': 'BUYER@Shop.example'}])


if __name__ == '__main__':
    unittest.main()
