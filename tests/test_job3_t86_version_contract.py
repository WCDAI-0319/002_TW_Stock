import unittest
from datetime import datetime, timezone
import copy
import json
import tempfile
from unittest.mock import patch
from urllib.error import URLError
from http.client import IncompleteRead
from pathlib import Path


def fixture():
    return {'stat': 'OK', 'date': '20250924', 'hints':'(Share)', 'selectType':'ALL', 'total':1,
            'fields': ['Security Code'] + ['Total Buy', 'Total Sell', 'Difference'] * 3 + ['Dealers Difference'] + ['Total Buy', 'Total Sell', 'Difference'] * 2 + ['Total Difference'],
            'groups': [{'start': 1, 'span': 3, 'title': 'Foreign Investors include Mainland Area Investors (Foreign Dealers excluded)'}, {'start': 4, 'span': 3, 'title': 'Foreign Dealers'}, {'start': 7, 'span': 3, 'title': 'Securities Investment Trust Companies'}, {'start': 10, 'span': 1, 'title': 'Dealers Difference'}, {'start': 11, 'span': 3, 'title': 'Dealers (Proprietary)'}, {'start': 14, 'span': 3, 'title': 'Dealers (Hedge)'}],
            'data': [['0012', '1,000', '900', '100', '5', '2', '3', '30', '10', '20', '4', '8', '3', '5', '2', '3', '-1', '124']]}


class T86VersionTests(unittest.TestCase):
    def test_source_scope_units_and_total_are_required(self):
        from CODE.research.job3_t86_version_contract import normalize
        for field, value in [('selectType','01'), ('hints','(Lot)'), ('total',2), ('total',None)]:
            doc = fixture()
            doc[field] = value
            with self.subTest(field=field,value=value), self.assertRaises(ValueError):
                normalize(doc, '2025-09-24')

    def test_incomplete_body_and_storage_failure_cannot_disappear(self):
        from CODE.research.job3_t86_version_contract import capture_version, select_from_store
        with tempfile.TemporaryDirectory() as tmp, patch('CODE.research.job3_t86_version_contract.urlopen', side_effect=IncompleteRead(b'partial')):
            receipt = capture_version('2025-09-24', tmp)
            self.assertEqual('QUARANTINED', receipt['state'])
        with tempfile.TemporaryDirectory() as tmp, patch('CODE.research.job3_t86_version_contract.urlopen', side_effect=RuntimeError('unexpected failure')):
            with self.assertRaises(RuntimeError): capture_version('2025-09-24', tmp)
            with self.assertRaises(ValueError): select_from_store(tmp, '2025-09-24', '2026-09-25T12:00:00+00:00')

    def test_legacy_normalization_preserves_unsplit_semantics_without_inventing_dealer_split(self):
        from CODE.research.job3_t86_version_contract import normalize_historical
        doc = fixture()
        doc['date'] = '20170103'
        doc['fields'] = ['Security Code', 'Foreign Dealers Total Buy', 'Foreign Dealers Total Sell', 'Foreign Dealers Difference', 'Securities Investment Trust Companies Total Buy', 'Securities Investment Trust Companies Total Sell', 'Securities Investment Trust Companies Difference', 'Dealers Difference'] + ['Total Buy', 'Total Sell', 'Difference'] * 2 + ['Total Difference']
        doc['groups'] = [{'start':10,'span':1,'title':'Dealers Difference'}, {'start':11,'span':3,'title':'Dealers (Proprietary)'}, {'start':14,'span':3,'title':'Dealers (Hedge)'}, {'start':17,'span':1,'title':''}]
        doc['data'][0] = doc['data'][0][:4] + doc['data'][0][7:]
        rows, basis = normalize_historical(doc, '2017-01-03')
        self.assertEqual('LEGACY_FOREIGN_UNSPLIT', basis)
        self.assertEqual({'security_code':'0012','foreign_net':None,'foreign_net_native':100,'trust_net':20,'dealer_net':4,'total_net':124}, rows[0])
        modern, basis = normalize_historical(fixture(), '2025-09-24')
        self.assertEqual('FOREIGN_EXCLUDING_FOREIGN_DEALERS', basis)
        self.assertEqual(100, modern[0]['foreign_net'])
        self.assertEqual(100, modern[0]['foreign_net_native'])
        with self.assertRaises(ValueError): normalize_historical(doc, '2026-01-03')

    def test_store_reads_complete_date_history_and_checks_receipt(self):
        from CODE.research.job3_t86_version_contract import retain, select_from_store, select_version
        with tempfile.TemporaryDirectory() as tmp:
            receipt = retain(json.dumps(fixture()).encode(), '2025-09-24', tmp, '2025-09-24T10:00:00+00:00', '2025-09-24T10:00:01+00:00', {}, clock=lambda: datetime.fromisoformat('2025-09-24T10:00:02+00:00'))
            self.assertIsNotNone(select_from_store(tmp, '2025-09-24', '2025-09-25T01:00:00+00:00'))
            self.assertIsNone(select_from_store(tmp, '2025-09-25', '2025-09-26T01:00:00+00:00'))
            orphan = Path(tmp) / '2025-09-24' / 'incomplete-capture'
            orphan.mkdir()
            with self.assertRaises(ValueError):
                select_from_store(tmp, '2025-09-24', '2025-09-25T01:00:00+00:00')
            for field, value in [('source_url', 'https://wrong.example/'), ('started_at', '2025-09-26T01:00:00+00:00'), ('row_count', 2)]:
                bad = dict(receipt, **{field:value})
                with self.subTest(field=field), self.assertRaises(ValueError):
                    select_version([bad], '2025-09-25T01:00:00+00:00')

    def test_network_failure_is_a_durable_quarantined_receipt(self):
        from CODE.research.job3_t86_version_contract import capture_version
        with tempfile.TemporaryDirectory() as tmp, patch('CODE.research.job3_t86_version_contract.urlopen', side_effect=URLError('offline')):
            receipt = capture_version('2025-09-24', tmp)
            self.assertEqual('QUARANTINED', receipt['state'])
            self.assertEqual('URLError', receipt['reason'])
            self.assertEqual(1, len(list(Path(tmp).glob('*/*/receipt.json'))))

    def test_malformed_or_conflicting_groups_are_quarantined(self):
        from CODE.research.job3_t86_version_contract import retain
        for groups in ([None], fixture()['groups'] + [{'start': 1, 'span': 3, 'title': 'Other'}]):
            doc = fixture()
            doc['groups'] = groups
            with tempfile.TemporaryDirectory() as tmp:
                result = retain(json.dumps(doc).encode(), '2025-09-24', tmp, '2025-09-25T00:00:00+00:00', '2025-09-25T00:00:01+00:00', {})
                self.assertEqual('QUARANTINED', result['state'])

    def test_prepublication_empty_can_recover_but_later_outage_fails_closed(self):
        from CODE.research.job3_t86_version_contract import retain, select_version
        with tempfile.TemporaryDirectory() as tmp:
            def save(payload, hour):
                t = f'2025-09-25T{hour:02}:00:00+00:00'
                return retain(payload, '2025-09-24', Path(tmp), t, t, {}, clock=lambda: datetime.fromisoformat(t))
            empty = save(b'{"stat":"empty"}', 0)
            valid = save(json.dumps(fixture()).encode(), 1)
            self.assertIsNotNone(select_version([empty, valid], '2025-09-25T02:00:00+00:00'))
            late = save(b'{"stat":"empty"}', 3)
            self.assertIsNone(select_version([empty, valid, late], '2025-09-25T04:00:00+00:00'))

    def test_versions_retain_changed_payload_and_fail_closed_selection(self):
        from CODE.research.job3_t86_version_contract import retain, select_version, replay
        doc = fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = retain(json.dumps(doc).encode(), '2025-09-24', root, '2025-09-24T10:00:00+00:00', '2025-09-24T10:00:01+00:00', {}, clock=lambda: datetime.fromisoformat('2025-09-24T10:00:02+00:00'))
            self.assertIsNone(select_version([a], '2025-09-24T12:00:00+00:00'))
            self.assertEqual(a['raw_sha256'], select_version([a], '2025-09-25T01:00:00+00:00')['raw_sha256'])
            doc['data'][0][1] = '1,001'
            doc['data'][0][3] = '101'
            doc['data'][0][-1] = '125'
            b = retain(json.dumps(doc).encode(), '2025-09-24', root, '2025-09-25T02:00:00+00:00', '2025-09-25T02:00:01+00:00', {}, clock=lambda: datetime.fromisoformat('2025-09-25T02:00:02+00:00'))
            self.assertNotEqual(a['raw_path'], b['raw_path'])
            self.assertEqual(a['raw_sha256'], select_version([a, b], '2025-09-25T01:00:00+00:00')['raw_sha256'])
            self.assertIsNone(select_version([a, b], '2025-09-25T03:00:00+00:00'))
            self.assertEqual(100, replay(a)[0]['foreign_net'])
            self.assertEqual(101, replay(b)[0]['foreign_net'])
            Path(a['raw_path']).write_bytes(b'corrupted')
            with self.assertRaises(ValueError): replay(a)

    def test_normalize_validates_identity_schema_units_and_arithmetic(self):
        from CODE.research.job3_t86_version_contract import normalize
        doc = fixture()
        self.assertEqual(normalize(doc, '2025-09-24'), [{'security_code': '0012', 'foreign_net': 100, 'trust_net': 20, 'dealer_net': 4, 'total_net': 124}])
        for mutation in ('date', 'fields', 'duplicate', 'integer', 'total', 'group', 'numeric_code'):
            bad = copy.deepcopy(doc)
            if mutation == 'date': bad['date'] = '20250923'
            if mutation == 'fields': bad['fields'][3] = 'Something else'
            if mutation == 'duplicate': bad['data'] *= 2
            if mutation == 'integer': bad['data'][0][3] = '100.5'
            if mutation == 'total': bad['data'][0][-1] = '125'
            if mutation == 'group': bad['groups'][0]['title'] = 'Unknown'
            if mutation == 'numeric_code': bad['data'][0][0] = 12
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                normalize(bad, '2025-09-24')

    def test_earliest_use_never_precedes_complete_capture_or_next_day(self):
        from CODE.research.job3_t86_version_contract import admissible_at
        self.assertFalse(admissible_at('2026-09-24', '2026-09-24T08:00:00+00:00', '2026-09-24T09:00:00+00:00'))
        self.assertFalse(admissible_at('2026-09-24', '2026-09-25T02:00:00+00:00', '2026-09-25T01:00:00+00:00'))
        self.assertTrue(admissible_at('2026-09-24', '2026-09-25T02:00:00+00:00', '2026-09-25T03:00:00+00:00'))
        with self.assertRaises(ValueError):
            admissible_at('2026-09-24', '2026-09-25T02:00:00', '2026-09-25T03:00:00+00:00')
