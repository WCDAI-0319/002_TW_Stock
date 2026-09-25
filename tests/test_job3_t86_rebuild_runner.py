import subprocess
import sys
import unittest
import json
import tempfile
import contextlib
import io
import gzip
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError


class RebuildRunnerTests(unittest.TestCase):
    def test_historical_receipt_source_and_clocks_fail_closed(self):
        from CODE.research.job3_t86_version_contract import retain
        from tests.test_job3_t86_version_contract import fixture
        import CODE.research.run_job3_t86_rebuild as runner
        for field, value in [('source_url','https://invalid.example/'), ('started_at','2099-01-01T00:00:00+00:00')]:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                receipt = retain(json.dumps(fixture()).encode(), '2025-09-24', root/'raw', '2025-09-25T00:00:00+00:00', '2025-09-25T00:00:01+00:00', {})
                receipt[field] = value
                with patch.object(runner,'OUT',root/'out'), patch.object(runner,'CLEANED',root/'cleaned'), contextlib.redirect_stdout(io.StringIO()):
                    runner.validate_history([receipt], ['2025-09-24'])
                result = json.loads((root/'out'/'historical_validation.json').read_text())
                self.assertEqual(0,result['replay_valid_dates'])

    def test_approved_reconstruction_separates_assumed_timing_from_observation(self):
        from CODE.research.job3_t86_version_contract import retain
        from tests.test_job3_t86_version_contract import fixture
        import CODE.research.run_job3_t86_rebuild as runner
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root/'out'
            out.mkdir()
            doc = fixture()
            doc['date'] = '20251231'
            receipt = retain(json.dumps(doc).encode(), '2025-12-31', root/'raw', '2026-01-02T00:00:00+00:00', '2026-01-02T00:00:01+00:00', {})
            (out/'historical_semantics_assessment.json').write_text(json.dumps({'task_id':runner.TASK,'historical_timing_and_semantics_verified':True}))
            with patch.object(runner,'OUT',out), patch.object(runner,'CLEANED',root/'cleaned'), contextlib.redirect_stdout(io.StringIO()):
                runner.validate_history([receipt], ['2025-12-31'])
            result = json.loads((out/'historical_validation.json').read_text())
            self.assertEqual('HISTORICAL_VERIFIED_RECONSTRUCTION',result['historical_status'])
            record = json.loads((out/'historical_normalization_manifest.json').read_text())['assessments'][0]
            self.assertIsNone(record['historical_available_at'])
            self.assertEqual('2026-01-02T09:00:00+08:00',record['reconstructed_earliest_use'])
            self.assertEqual(receipt['validated_at'],record['acquired_validated_at'])
            self.assertIn(b'LOW_REVISION_NEXT_SESSION_RECONSTRUCTION_ASSUMPTION',gzip.decompress(Path(record['normalized_path']).read_bytes()))

    def test_inventory_quarantines_conflicting_or_incomplete_attempts(self):
        from CODE.research.job3_t86_version_contract import retain
        from tests.test_job3_t86_version_contract import fixture
        import CODE.research.run_job3_t86_rebuild as runner
        for scenario in ('conflict', 'orphan_with_valid', 'orphan_only'):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                raw, out = root/'raw', root/'out'
                out.mkdir()
                (out/'historical_semantics_assessment.json').write_text(json.dumps({'task_id':runner.TASK,'historical_timing_and_semantics_verified':True}))
                if scenario != 'orphan_only':
                    retain(json.dumps(fixture()).encode(), '2025-09-24', raw/'historical', '2025-09-25T00:00:00+00:00', '2025-09-25T00:00:01+00:00', {})
                if scenario == 'conflict':
                    doc = fixture()
                    doc['data'][0][0] = '0013'
                    retain(json.dumps(doc).encode(), '2025-09-24', raw/'historical', '2025-09-25T00:00:02+00:00', '2025-09-25T00:00:03+00:00', {})
                else:
                    (raw/'historical'/'2025-09-24'/'unfinished').mkdir(parents=True)
                with patch.object(runner,'OUT',out), patch.object(runner,'RAW',raw), patch.object(runner,'CLEANED',root/'cleaned'), patch.object(runner,'calendar_dates',return_value=['2025-09-24']), contextlib.redirect_stdout(io.StringIO()):
                    runner.inventory_after_outage()
                result = json.loads((out/'historical_validation.json').read_text())
                self.assertEqual('HISTORICAL_FAIL',result['historical_status'])
                self.assertEqual(1,result['attempted_dates'])
                self.assertEqual(0,result['not_attempted_dates'])
                self.assertEqual(0,result['replay_valid_dates'])

    def test_reconstructed_timing_uses_next_observed_session_not_next_calendar_day(self):
        from CODE.research.run_job3_t86_rebuild import reconstructed_earliest_use
        dates = ['2025-09-26', '2025-09-30', '2025-12-31']
        self.assertEqual('2025-09-30T09:00:00+08:00', reconstructed_earliest_use('2025-09-26', dates))
        self.assertEqual('2026-01-02T09:00:00+08:00', reconstructed_earliest_use('2025-12-31', dates))
        with self.assertRaises(ValueError): reconstructed_earliest_use('2025-09-29', dates)
        with self.assertRaises(ValueError): reconstructed_earliest_use('2025-09-30', dates[:2])

    def test_malformed_semantics_approval_cannot_pass_and_export_replays(self):
        from CODE.research.job3_t86_version_contract import retain
        from tests.test_job3_t86_version_contract import fixture
        import CODE.research.run_job3_t86_rebuild as runner
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root/'out'
            out.mkdir()
            receipt = retain(json.dumps(fixture()).encode(), '2025-09-24', root/'raw', '2025-09-25T00:00:00+00:00', '2025-09-25T00:00:01+00:00', {})
            (out/'historical_semantics_assessment.json').write_text(json.dumps({'task_id':runner.TASK, 'historical_timing_and_semantics_verified':'yes'}))
            with patch.object(runner,'OUT',out), patch.object(runner,'CLEANED',root/'cleaned',create=True), contextlib.redirect_stdout(io.StringIO()):
                runner.validate_history([receipt], ['2025-09-24'])
            summary = json.loads((out/'historical_validation.json').read_text())
            self.assertEqual('HISTORICAL_FAIL', summary['historical_status'])
            assessment = json.loads((out/'historical_normalization_manifest.json').read_text())['assessments'][0]
            exported = gzip.decompress(Path(assessment['normalized_path']).read_bytes())
            self.assertEqual(assessment['normalized_csv_sha256'], runner.digest(exported))
            self.assertIn(b'0012,100,100,20,4,124', exported)

    def test_circuit_breaker_preserves_attempted_vs_unattempted_date_counts(self):
        import CODE.research.run_job3_t86_rebuild as runner
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out, raw = root/'out', root/'raw'
            out.mkdir()
            (out/'forward_gate.json').write_text(json.dumps({'task_id':runner.TASK, 'forward_status':'FORWARD_PIT_CERTIFIABLE'}))
            calendar = root/'dates.csv'
            calendar.write_text('date,returned_date,source_url\n' + ''.join(f'2017-01-0{i},2017-01-0{i},https://www.twse.com.tw/example\n' for i in (3,4,5,6)))
            with patch.object(runner,'OUT',out), patch.object(runner,'RAW',raw), patch.object(runner,'CALENDAR',calendar), patch.object(runner,'CALENDAR_HASH',runner.digest(calendar.read_bytes())), patch('CODE.research.job3_t86_version_contract.urlopen',side_effect=URLError('offline')) as network, contextlib.redirect_stdout(io.StringIO()):
                runner.historical(workers=1)
            summary = json.loads((out/'historical_validation.json').read_text())
            self.assertEqual(3, network.call_count)
            self.assertEqual(2, summary['attempted_dates'])
            self.assertEqual(2, summary['not_attempted_dates'])

    def test_optimized_python_cannot_certify_failed_captures(self):
        script = '''
import tempfile
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError
import CODE.research.run_job3_t86_rebuild as runner
with tempfile.TemporaryDirectory() as tmp:
    runner.RAW = Path(tmp) / 'raw'
    runner.OUT = Path(tmp) / 'out'
    with patch('CODE.research.job3_t86_version_contract.urlopen', side_effect=URLError('offline')):
        runner.forward()
'''
        result = subprocess.run([sys.executable, '-O', '-c', script], capture_output=True, text=True)
        self.assertNotEqual(0, result.returncode, result.stdout)
