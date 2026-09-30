import unittest

from tools.jev_checkpoints import CheckpointError, resolve_delegated_choice


class JevDelegationTests(unittest.TestCase):
    def test_bounded_selection_requires_class_guards_and_backup(self):
        record = {"state": "INVOKED", "result": {"choice": "ARCHIVE"}}
        args = dict(allowed_choices={"KEEP", "ARCHIVE"}, preauthorized=True,
                    deterministic_guards_passed=True)
        self.assertIsNone(resolve_delegated_choice(record, level="ADVISE_ONLY", **args))
        self.assertIsNone(resolve_delegated_choice(record, level="DECIDE_WITH_GUARDS", **args))
        self.assertEqual("ARCHIVE", resolve_delegated_choice(record, level="DECIDE_WITH_GUARDS",
                                                              backup_verified=True, **args))
        self.assertIsNone(resolve_delegated_choice(record, level="DECIDE_WITH_GUARDS",
                                                    backup_verified=True, **dict(args, preauthorized=False)))
        self.assertIsNone(resolve_delegated_choice(dict(record, result={"choice": "DELETE"}),
                                                    level="DECIDE_WITH_GUARDS", backup_verified=True, **args))
        self.assertIsNone(resolve_delegated_choice(dict(record, override_or_fallback="DETERMINISTIC_WINS"),
                                                    level="DECIDE", **args))

    def test_unknown_delegation_fails_closed(self):
        with self.assertRaises(CheckpointError):
            resolve_delegated_choice({}, level="UNBOUNDED", allowed_choices=set(),
                                     preauthorized=True, deterministic_guards_passed=True)


if __name__ == "__main__":
    unittest.main()
