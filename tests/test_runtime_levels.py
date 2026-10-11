"""Native runtime evidence comes from the indexed journal, never a profile label."""
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from tools.runtime_levels import native_runtime


class NativeRuntimeIndexTests(unittest.TestCase):
    thread = '12345678-1234-1234-1234-123456789abc'

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / 'sessions'
        self.home.mkdir()
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.database = self.root / 'state_5.sqlite'

    def journal(self, name, *, identity=None, turn='fresh', **overrides):
        path = self.home / name
        context = dict(cwd=str(self.repo), model='gpt-6.1-sol', effort='xhigh', turn_id=turn)
        context.update(overrides)
        path.write_text('\n'.join(json.dumps(row) for row in [
            {'type': 'session_meta', 'payload': {'id': identity or self.thread}},
            {'type': 'turn_context', 'payload': context},
        ]) + '\n', encoding='utf8')
        return path

    def index(self, paths):
        with closing(sqlite3.connect(self.database)) as db:
            with db:
                db.execute('CREATE TABLE threads (id TEXT, rollout_path TEXT)')
                db.executemany('INSERT INTO threads VALUES (?, ?)', [(self.thread, str(p)) for p in paths])

    def test_index_selects_current_pagination_instead_of_stale_matching_filename(self):
        self.journal('rollout-' + self.thread + '.jsonl', turn='stale')
        current = self.journal('rollout-' + self.thread + '_page2.jsonl')
        self.index([current])
        before = self.database.read_bytes()
        result = native_runtime(self.thread, self.repo, self.home)
        self.assertEqual('fresh', result['turn_id'])
        self.assertEqual(current.resolve(), Path(result['journal']).resolve())
        self.assertFalse(result['writer_ownership_certified'])
        self.assertEqual(before, self.database.read_bytes())

    def test_unique_legacy_journal_works_without_index(self):
        self.journal('rollout-' + self.thread + '.jsonl')
        self.assertEqual('fresh', native_runtime(self.thread, self.repo, self.home)['turn_id'])

    def test_invalid_index_never_falls_back_to_stale_legacy_journal(self):
        for mode in ('empty', 'missing', 'duplicate', 'outside', 'foreign', 'corrupt'):
            with self.subTest(mode=mode):
                if self.database.exists():
                    self.database.unlink()
                legacy = self.journal('rollout-' + self.thread + '.jsonl', turn='stale')
                current = self.journal('page.jsonl', identity='foreign' if mode == 'foreign' else None)
                outside = self.root / 'outside.jsonl'
                outside.write_bytes(legacy.read_bytes())
                paths = {'empty': [], 'missing': [self.home/'missing.jsonl'],
                         'duplicate': [current, current], 'outside': [outside],
                         'foreign': [current], 'corrupt': [current]}[mode]
                self.index(paths)
                if mode == 'corrupt':
                    self.database.write_bytes(b'not a sqlite database')
                with self.assertRaises(ValueError):
                    native_runtime(self.thread, self.repo, self.home)

    def test_incomplete_latest_turn_cannot_reuse_previous_valid_context(self):
        for field in ('cwd', 'turn_id', 'model', 'effort'):
            with self.subTest(field=field):
                current = self.journal('rollout-' + self.thread + '.jsonl')
                with current.open('a', encoding='utf8') as stream:
                    stream.write(json.dumps({'type': 'turn_context', 'payload': {
                        'cwd': str(self.repo), 'turn_id': 'latest', 'model': 'gpt-6.1-sol',
                        'effort': 'xhigh', field: ''}}) + '\n')
                with self.assertRaises(ValueError):
                    native_runtime(self.thread, self.repo, self.home)

    def test_malformed_latest_context_fails_closed(self):
        current = self.journal('rollout-' + self.thread + '.jsonl')
        with current.open('a', encoding='utf8') as stream:
            stream.write('{"type":"turn_context","payload": broken}\n')
        with self.assertRaises(ValueError):
            native_runtime(self.thread, self.repo, self.home)

    def test_ambiguous_legacy_journals_fail_closed(self):
        self.journal('a-' + self.thread + '.jsonl')
        self.journal('b-' + self.thread + '.jsonl')
        with self.assertRaises(ValueError):
            native_runtime(self.thread, self.repo, self.home)


if __name__ == '__main__':
    unittest.main()
