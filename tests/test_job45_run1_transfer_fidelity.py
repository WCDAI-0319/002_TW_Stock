import unittest

import pandas as pd

from CODE.research.job45_run1_transfer import (
    EXACT_D72_TRANSFER_LIMITS,
    is_positive_repeat_confirmation,
)
from CODE.research.run_job4_target_weight_portfolio import (
    dynamic_slot_transition,
    replay_year_target_weight,
)


def _trade(
    trade_id: int,
    code: str,
    entry_date: str,
    score: float,
    state: str,
    *,
    repeat_pressure: bool = False,
    confirmed: bool = False,
    ignition_type: str = "NEW",
) -> dict[str, object]:
    return {
        "trade_id": trade_id,
        "code": code,
        "signal_date": pd.Timestamp(entry_date) - pd.Timedelta(days=1),
        "entry_date": pd.Timestamp(entry_date),
        "exit_date": pd.Timestamp("2025-01-10"),
        "exit_reason": "TERMINAL_40BD",
        "m_score": score,
        "run_one_state": state,
        "d69_block": False,
        "i_revenue_confirmed": confirmed,
        "ignition_type": ignition_type,
        "prior_same_code_state_10_sessions": int(repeat_pressure),
        "d72_weak_repeat_pressure": repeat_pressure,
    }


class Run1TransferFidelityTests(unittest.TestCase):
    def test_d72_weak_identity_can_enter_vacant_slot_before_proof(self):
        sessions = pd.DatetimeIndex([pd.Timestamp("2025-01-02")])
        trades = pd.DataFrame([
            _trade(1, "0001", "2025-01-02", 1.0, "WEAK_IGNITION")
        ])
        market = pd.DataFrame([
            {"date": sessions[0], "code": "0001", "open": 10.0, "close": 9.8, "volume": 1000.0}
        ])

        nav, events, _exposure, _stats = replay_year_target_weight(
            trades,
            market,
            {sessions[0]: 0.5},
            sessions,
            dynamic_base_slots=1,
            run1_weak_entry_first=True,
            strict_total_action_budget=10,
        )

        funded = events.loc[events.event_type.eq("TARGET_INCREASE")]
        self.assertEqual(["0001"], funded.code.tolist())
        self.assertEqual("WEAK", funded.holding_state.iloc[0])
        self.assertEqual("ENTER_DYNAMIC_SLOT", funded.slot_transition.iloc[0])
        self.assertEqual(1, int(nav.state_weak_count.iloc[0]))

    def test_weak_entry_does_not_replace_acceptable_holding(self):
        valid = pd.DataFrame({"code": ["HELD", "WEAK"], "score": [1.0, 2.0]})
        selected, transitions = dynamic_slot_transition(
            valid,
            current_codes={"HELD"},
            holding_states={"HELD": "NORMAL", "WEAK": "WEAK"},
            desired_slots=1,
            replacement_margin=0.25,
            weak_entry_allowed_codes={"WEAK"},
        )
        self.assertEqual({"HELD"}, set(selected.code))
        self.assertEqual("WAIT_OUTSIDE_DYNAMIC_SLOT", transitions["WEAK"])

    def test_weak_repeat_pressure_is_not_positive_repeat_strength(self):
        self.assertFalse(is_positive_repeat_confirmation(
            run_one_state="WEAK_IGNITION",
            ignition_type="REPEAT_SAME_LANE_IGNITION",
            revenue_confirmed=True,
            d72_weak_repeat_pressure=True,
        ))
        self.assertTrue(is_positive_repeat_confirmation(
            run_one_state="OTHER_UNMAPPED",
            ignition_type="REPEAT_SAME_LANE_IGNITION",
            revenue_confirmed=True,
            d72_weak_repeat_pressure=False,
        ))

    def test_strong_override_is_included_in_dynamic_replacement_counter(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02", "2025-01-03"]))
        trades = pd.DataFrame([
            _trade(1, "0001", "2025-01-02", 1.0, "OTHER_UNMAPPED"),
            _trade(2, "0002", "2025-01-03", 1.1, "STRONG_IGNITION"),
        ])
        market = pd.DataFrame([
            {"date": date, "code": code, "open": 10.0, "close": 10.0, "volume": 1000.0}
            for date in sessions
            for code in ("0001", "0002")
        ])

        _nav, events, _exposure, stats = replay_year_target_weight(
            trades,
            market,
            {date: 0.5 for date in sessions},
            sessions,
            dynamic_base_slots=1,
            dynamic_replacement_margin=0.25,
            strict_total_action_budget=10,
        )

        self.assertEqual(1, int(stats["dynamic_replacements"]))
        self.assertIn("REPLACE_BY_STRONG_IGNITION", set(events.slot_transition))

    def test_exact_d72_unavailable_pieces_fail_closed(self):
        self.assertEqual(
            "UNRESOLVED_DO_NOT_INFER",
            EXACT_D72_TRANSFER_LIMITS["base_weak_d5_failure_predicate"],
        )
        self.assertEqual(
            "UNAVAILABLE_ZERO_MAPPED_IDENTITIES",
            EXACT_D72_TRANSFER_LIMITS["balanced_addon_mapping"],
        )


if __name__ == "__main__":
    unittest.main()
