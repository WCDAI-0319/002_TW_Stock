"""Recover the sealed W2 v1 source bytes after the opt-in v2 semantic repair.

This does not edit the active engine. The asserted hash is the one embedded in
all fourteen complete v1 candidate fingerprints before the v2 repair.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


EXPECTED = "5f7b8cd35abc19721027d939ed013f8685f23dd4d477825292adf796b0397faf"
ROOT = Path("DATA/derived/job45_dsm_reopen_20260929/w2_v1_source_snapshot")
ENGINE = Path("CODE/research/run_job4_target_weight_portfolio.py")
HELPER = Path("CODE/research/job45_g_dsm_interaction.py")
RUNNER = Path("CODE/research/run_job45_g_dsm_interaction.py")


def substitute(data: bytes, old: str, new: str = "", *, count: int = 1) -> bytes:
    before, after = old.encode(), new.encode()
    found = data.count(before)
    if found != count:
        raise ValueError(f"source reconstruction mismatch: expected {count}, found {found}: {old[:60]!r}")
    return data.replace(before, after)


def recover_engine() -> bytes:
    data = ENGINE.read_bytes()
    data = substitute(data, "    contract_excess_slots: bool = False,\n")
    data = substitute(data,
        "    By default, desired slots constrain admissions, not existing holdings.\n"
        "    A W2 opt-in contracts excess non-STRONG holdings after a conditional K\n"
        "    trigger expires. STRONG protection and inherited G/RED reduction remain\n"
        "    independent; this is not an unconditional daily Top-K liquidation.\n",
        "    Desired slots constrain new admissions, not an unconditional daily Top-K\n"
        "    liquidation. Existing NORMAL/STRONG names persist outside entry rank until\n"
        "    a stock-specific proof/deterioration transition or an advantaged challenger\n"
        "    replaces a non-STRONG holding. This keeps the entry hurdle asymmetric with\n"
        "    the exit hurdle while allowing G to set exposure independently.\n")
    data = substitute(data,
        "    if contract_excess_slots and desired_slots > 0:\n"
        "        while len(selected) > desired_slots:\n"
        "            replaceable = [code for code in selected if not protect_strong or states.get(code) != \"STRONG\"]\n"
        "            if not replaceable:\n"
        "                break\n"
        "            weakest = min(replaceable, key=lambda code: (score.get(code, 0.0), code))\n"
        "            selected.remove(weakest)\n"
        "            transitions[weakest] = \"EXIT_G_CONDITIONED_SLOT_CONTRACTION\"\n\n")
    data = substitute(data, "    g_downgrade_age_sessions: int | None = None\n")
    data = substitute(data,
        "        if previous_g_cap is not None and cap_for_policy < previous_g_cap - 1e-9:\n"
        "            g_downgrade_age_sessions = 0\n"
        "        elif g_downgrade_age_sessions is not None:\n"
        "            g_downgrade_age_sessions += 1\n"
        "        recent_g_downgrade = g_downgrade_age_sessions is not None and g_downgrade_age_sessions < 5\n")
    data = substitute(data, "                recent_g_downgrade=recent_g_downgrade,\n")
    data = substitute(data, "            recent_g_downgrade=recent_g_downgrade,\n", count=2)
    data = substitute(data, "                contract_excess_slots=slot_policy.contract_excess_slots,\n")
    data = substitute(data, "                         \"g_recent_downgrade\": recent_g_downgrade,\n")
    data = substitute(data,
        "                         \"conditional_slot_contractions\": sum(\n"
        "                             value == \"EXIT_G_CONDITIONED_SLOT_CONTRACTION\"\n"
        "                             for value in selected_slot_transitions.values()\n"
        "                         ),\n")
    actual = hashlib.sha256(data).hexdigest()
    if actual != EXPECTED:
        raise ValueError(f"v1 source byte hash mismatch: expected {EXPECTED}, actual {actual}")
    return data


def recover_helper() -> bytes:
    data = HELPER.read_bytes()
    data = substitute(data,
        '    "K_ORANGE2_CONTRACT", "K_DOWN_WEAK2_CONTRACT",\n'
        '    "K_RECENTDOWN5_WEAK2_CONTRACT", "HOLD_RECENTDOWN5_05",\n'
        '    "INTEGRATED_RECENTDOWN5",\n')
    data = substitute(data,
        '\nCONTRACTING_PROFILES = {\n'
        '    "K_ORANGE2_CONTRACT", "K_DOWN_WEAK2_CONTRACT",\n'
        '    "K_RECENTDOWN5_WEAK2_CONTRACT", "INTEGRATED_RECENTDOWN5",\n'
        '}\n')
    data = substitute(data, '    recent_g_downgrade: bool\n    contract_excess_slots: bool\n')
    data = substitute(data, '    recent_g_downgrade: bool = False,\n')
    data = substitute(data,
        '    recent_stock_down = recent_g_downgrade and weak_stock_evidence and 0 < cap < 1 - 1e-9\n')
    data = substitute(data,
        '    if profile in {"K_ORANGE2", "K_ORANGE2_CONTRACT"} and 0 < cap <= 0.5 + 1e-9:\n',
        '    if profile == "K_ORANGE2" and 0 < cap <= 0.5 + 1e-9:\n')
    data = substitute(data,
        '    elif profile in {"K_DOWN_WEAK2", "INTEGRATED_K2_HOLD05", "K_DOWN_WEAK2_CONTRACT"} and stock_down:\n',
        '    elif profile in {"K_DOWN_WEAK2", "INTEGRATED_K2_HOLD05"} and stock_down:\n')
    data = substitute(data,
        '    elif profile in {"K_RECENTDOWN5_WEAK2_CONTRACT", "INTEGRATED_RECENTDOWN5"} and recent_stock_down:\n'
        '        slots = max(base_slots, 2)\n')
    data = substitute(data,
        '    if profile in {"HOLD_RECENTDOWN5_05", "INTEGRATED_RECENTDOWN5"} and recent_stock_down:\n'
        '        drop = min(base_score_drop_ratio, 0.05) if base_score_drop_ratio is not None else 0.05\n')
    data = substitute(data,
        '    return DailyPolicy(quantile, slots, utilization, drop, margin, protect, down,\n'
        '                       weak_stock_evidence, recent_g_downgrade,\n'
        '                       profile in CONTRACTING_PROFILES)\n',
        '    return DailyPolicy(quantile, slots, utilization, drop, margin, protect, down,\n'
        '                       weak_stock_evidence)\n')
    return data


def recover_runner() -> bytes:
    data = RUNNER.read_bytes()
    return substitute(data,
        '    repaired_profiles = [\n'
        '        ("K_ORANGE2_CONTRACT", "G_STATE_X_K_CONCENTRATION_WITH_CONTRACTION"),\n'
        '        ("K_DOWN_WEAK2_CONTRACT", "G_SAME_DAY_WEAK_X_K_WITH_CONTRACTION"),\n'
        '        ("K_RECENTDOWN5_WEAK2_CONTRACT", "G_RECENT5_WEAK_X_K_WITH_CONTRACTION"),\n'
        '        ("HOLD_RECENTDOWN5_05", "G_RECENT5_WEAK_X_HOLD_PROOF"),\n'
        '        ("INTEGRATED_RECENTDOWN5", "G_RECENT5_WEAK_X_K_HOLD_INTEGRATION"),\n'
        '    ]\n'
        '    for profile, family in repaired_profiles:\n'
        '        rows.append({**common, "candidate_id": f"W2_{profile}",\n'
        '                     "g_interaction_profile": profile, "interaction_family": family,\n'
        '                     "causal_support": "PRE_REGISTERED_BOUNDED_REPAIR_TEST", "ranking_eligible": True})\n')


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    engine = recover_engine()
    (ROOT / ENGINE.name).write_bytes(engine)
    helper = recover_helper()
    runner = recover_runner()
    (ROOT / HELPER.name).write_bytes(helper)
    (ROOT / RUNNER.name).write_bytes(runner)
    (ROOT / "snapshot_manifest.json").write_text(json.dumps({
        "schema_version": 1,
        "status": "EXACT_ENGINE_BYTES_RECOVERED_FROM_V2_OPT_IN_REVERSE_PATCH",
        "v1_engine_sha256": EXPECTED,
        "v1_helper_reconstructed_sha256": hashlib.sha256(helper).hexdigest(),
        "v1_runner_reconstructed_sha256": hashlib.sha256(runner).hexdigest(),
        "source_path": ENGINE.as_posix(),
        "snapshot_path": (ROOT / ENGINE.name).as_posix(),
        "v1_replay_count": 14,
        "note": "Post-v2 reconstruction, not a pre-mutation backup. Engine bytes are exact against the pre-v2 fingerprint; helper and catalog runner reverse the documented v2-only edits but had no pre-v2 file-hash pin."
    }, indent=2) + "\n", encoding="utf-8")
    print(EXPECTED)


if __name__ == "__main__":
    main()
