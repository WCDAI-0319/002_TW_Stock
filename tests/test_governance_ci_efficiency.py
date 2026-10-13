"""Exercise the real workflow's exact-input fetch step without a network."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / '.github/workflows/governance.yml'


def input_step():
    lines = WORKFLOW.read_text(encoding='utf8').splitlines()
    start = lines.index('      - name: Fetch exact dispatch input authority')
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith('      - name:'))
    run = next(i for i in range(start, end) if lines[i].strip() == 'run: |')
    return '\n'.join(line[10:] for line in lines[run + 1:end])


class ExactInputFetchEfficiencyTests(unittest.TestCase):
    def run_step(self, *, input_present=False, lock_present=False, fail_fetch=False):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'CENTRAL').mkdir()
            task = {'input_blob': 'a' * 40, 'dispatch_lock_commit': 'b' * 40,
                    'execution_plan_dispatch_commit': 'c' * 40,
                    'intent_schema': 'EXECUTION_INTENT_V1'}
            (root / 'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(
                json.dumps({'current_task': task}), encoding='utf8')
            present = []
            if input_present:
                present.append('a' * 40 + '^{blob}')
            if lock_present:
                present.append('b' * 40 + '^{commit}')
            script = """
param([string]$Fixture)
Set-Location -LiteralPath $Fixture
$script:present = @PRESENT@
$script:fetches = @()
function git {
    $script:LASTEXITCODE = 0
    if ($args[0] -eq 'cat-file') {
        if ($script:present -notcontains $args[2]) { $script:LASTEXITCODE = 1 }
    } elseif ($args[0] -eq 'fetch') {
        if (@FAIL@) { $script:LASTEXITCODE = 17; return }
        $pin = $args[-1]
        $script:fetches += $pin
        $script:present += ($pin + '^{commit}')
        if ($pin -eq ('b' * 40)) { $script:present += ('a' * 40 + '^{blob}') }
    } else { throw 'Unexpected git operation in workflow fixture' }
}
@STEP@
@{fetches = @($script:fetches)} | ConvertTo-Json -Compress
"""
            script = script.replace('@PRESENT@', '@(' + ','.join("'" + p + "'" for p in present) + ')')
            script = script.replace('@FAIL@', '$true' if fail_fetch else '$false')
            script = script.replace('@STEP@', input_step())
            path = root / 'fixture.ps1'
            path.write_text(script, encoding='utf8')
            result = subprocess.run(['pwsh', '-NoProfile', '-File', str(path), str(root)],
                                    capture_output=True, text=True)
            return result

    def test_fetching_input_also_recovers_lock_exactly_once(self):
        result = self.run_step()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(['b' * 40, 'c' * 40], json.loads(result.stdout)['fetches'])

    def test_present_input_does_not_substitute_for_missing_lock(self):
        result = self.run_step(input_present=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(['b' * 40, 'c' * 40], json.loads(result.stdout)['fetches'])

    def test_present_exact_lock_avoids_network_but_plan_is_recovered(self):
        result = self.run_step(input_present=True, lock_present=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(['c' * 40], json.loads(result.stdout)['fetches'])

    def test_failed_fetch_remains_failed(self):
        result = self.run_step(fail_fetch=True)
        self.assertEqual(17, result.returncode)
        self.assertEqual('', result.stdout.strip())

    def test_missing_lock_fetch_failure_remains_failed_with_present_input(self):
        result = self.run_step(input_present=True, fail_fetch=True)
        self.assertEqual(17, result.returncode)
        self.assertEqual('', result.stdout.strip())


if __name__ == '__main__':
    unittest.main()
