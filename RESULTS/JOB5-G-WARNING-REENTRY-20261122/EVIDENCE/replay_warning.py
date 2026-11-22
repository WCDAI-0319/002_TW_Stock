"""Run the fixed warning overlay and matched static control through the native account."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import mean
import sys
from unittest.mock import patch

from warning_signal import END, ROOT, RULE, SPLIT, digest, load_archived, signals

sys.path.insert(0, str(ROOT))

from CODE.job5 import exit_recovery_bound as recovery
from CODE.job5 import win_drawdown_entry_exposure as parent
from CODE.job5.balanced_strategy_frontier import read
from CODE.job5.balanced_winrate_loss_attribution import zipped
from CODE.job5.replay_v5_preopen_35bps import calendars, write
from CODE.research.job4_rotation_replay import G_PATH

OUTPUT = Path(__file__).resolve().parent
LOCAL = ROOT / "DATA/local/job5-g-warning-reentry"
ORIGINAL = ROOT / parent.TASK / "EVIDENCE"
LOCK = OUTPUT / "frozen.json"
CANDIDATE = "warning_staged"
STATIC = "exposure_static"
INPUT = "2fbd4997b421ccd1efadc2e2fe75ed5061d9d738"
PINNED_G = "c4cb9616df463bb9dc7e019e6d6ca66259571dfa"
BASE = ("fixed_on_check", "risk_cap_only", "matched_fixed_cap")


def text_digest(path):
    from hashlib import sha256
    return sha256(path.read_text(encoding="utf-8").encode()).hexdigest()


def original_inputs():
    index = read(ORIGINAL / "artifact-index.json")["files"]
    paths = [ORIGINAL / f"{arm}-ledger.json.gz" for arm in BASE]
    observed = {path.name: digest(path) for path in paths}
    if any(sha != index[path.relative_to(ROOT).as_posix()]["sha256"]
           for path, sha in ((path, observed[path.name]) for path in paths)):
        raise ValueError("archived account digest mismatch")
    return paths, observed


def freeze():
    from hashlib import sha1
    raw = (ROOT / G_PATH).read_bytes().replace(b"\r\n", b"\n")
    if sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != PINNED_G:
        raise ValueError("original G archive changed")
    rows = list(signals(load_archived(ROOT, SPLIT)))
    paths, hashes = original_inputs()
    write(LOCK, dict(input_blob=INPUT, cutoff=SPLIT, period_end=END,
                     rules=RULE, signal_sha256=text_digest(OUTPUT / "warning_signal.py"),
                     replay_sha256=text_digest(Path(__file__)), archived_g_git_blob=PINNED_G,
                     archived_account_sha256=hashes, design_rows=len(rows),
                     design_phases=dict(Counter(row["phase"] for row in rows)),
                     design_additional_early_warning_closes=sum(
                         row["phase"] == "EARLY_WARNING" and row["candidate_factor"] == 0.9
                         for row in rows),
                     execution="Use original prior-day pool and G dates; cap only after native mandatory exits.",
                     confirmation="Original G independently confirms a fall/hard-zero; no extra confirmed extension before the pool overlay has usable data.",
                     stability="Known no-warning and nondecreasing positive G cap. After two quiet closes raise one ladder rung per subsequent quiet close; interruptions reset the streak. UNKNOWN never grants a refill.",
                     static_calibration="Linearly interpolate effective exposure against the two previously replayed pre-2022 native fixed-scale points; use pre-2022 realized candidate exposure only."))
    write(LOCAL / "frozen-rules.json",
          dict(parameters=parent.RULE, source_sha256=parent.digest()))
    print("FROZEN", digest(LOCK), flush=True)


class Overlay(recovery.ProfitFadePolicy):
    def __init__(self, label, offsets, ca, risk, fixed, schedule, static_factor):
        super().__init__(offsets, ca)
        self.variant = label
        self.schedule = schedule
        self.static_factor = static_factor
        self.records = []

    def execute(self, chain, ranks, native, funding, wallet, targets, prices, **parameters):
        day = parameters["execution_date"].date().isoformat()
        signal = self.schedule[day]
        original_cap = parameters["cap"]
        if signal["native_cap"] is not None and abs(original_cap - signal["native_cap"]) > 1e-9:
            raise ValueError(f"G cap mismatch {day}")
        factor = signal["candidate_factor"] if self.variant == CANDIDATE else self.static_factor
        observation = {}

        def enforce(w, target, quotes, **execution):
            adjusted, limit, locked = parent.cap_vector(target, original_cap, factor)
            result = native(w, adjusted, quotes, **{**execution, "cap": limit})
            actual = result["stock_after"] / result["nav_after"]
            if not 0 <= actual <= limit + 1e-9:
                raise ValueError(f"G cap violation {day}")
            parsed = adjusted.loc[(target.target_weight - adjusted.target_weight > 1e-9)
                                  & (adjusted.target_weight < adjusted.current_weight - 1e-9)]
            observation.update(effective_cap=limit, open_exposure=actual, locked_weight=locked,
                               reduced_codes=sorted(str(code) for code in parsed.code))
            return result

        result, receipt = super().execute(chain, ranks, enforce, funding, wallet, targets,
                                          prices, **parameters)
        return result, (receipt, {**signal, **observation, "date": day,
                                  "original_cap": original_cap, "requested_cap": original_cap * factor,
                                  "factor": factor})

    def commit(self, day, receipt, actions):
        inherited, record = receipt
        super().commit(day, inherited, actions)
        sell_targets = set(record.pop("reduced_codes"))
        record["extra_sell_gross"] = sum(a["notional"] for a in actions
            if a.get("direction") == "SELL" and a["reason"] == "G_REDUCTION" and a["code"] in sell_targets)
        record["buy_gross"] = sum(a["notional"] for a in actions if a.get("direction") == "BUY")
        self.records.append(record)
        self.counts["smaller_cap_days"] += record["effective_cap"] < record["original_cap"] - 1e-9


def replay(label):
    lock = read(LOCK)
    if (lock["rules"] != RULE or lock["signal_sha256"] != text_digest(OUTPUT / "warning_signal.py")
            or lock["replay_sha256"] != text_digest(Path(__file__))):
        raise ValueError("replay or schedule changed since freeze")
    dates, _ = calendars(ROOT)
    g = {row["decision"]: row for row in signals(load_archived(ROOT, END))}
    schedule = {day: g[previous] for previous, day in zip(dates, dates[1:])}
    fixed = read(OUTPUT / "static-calibration.json")["factor"] if label == STATIC else None

    def policy(*args):
        return Overlay(*args, schedule, fixed)

    with patch.object(parent, "LOCAL", LOCAL), patch.object(parent, "Policy", policy):
        parent.replay(ROOT, LOCAL, [label])


def calibration():
    paths, _ = original_inputs()
    baseline, _, matched = paths
    candidate = LOCAL / CANDIDATE / "ledger.json.gz"

    def dev_mean(path):
        return mean(parent.exposure(row) for row in zipped(path)["ledger"] if row["date"] <= SPLIT)

    ref, fixed_ref, observed = map(dev_mean, (baseline, matched, candidate))
    old = read(ORIGINAL / "fixed-cap-calibration.json")["factor"]
    factor = 1 + (old - 1) * (observed - ref) / (fixed_ref - ref)
    if not 0 < factor <= 1:
        raise ValueError("fixed exposure outside calibration support")
    write(OUTPUT / "static-calibration.json", dict(
        factor=factor, target_prefix_mean=observed, old_fixed_factor=old,
        baseline_prefix_mean=ref, archived_fixed_prefix_mean=fixed_ref,
        development_last_close=SPLIT, archived_inputs=[digest(baseline), digest(matched)],
        candidate_replay_sha256=digest(candidate)))
    print("FIXED", factor, "TARGET", observed, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("freeze", CANDIDATE, "calibrate", STATIC))
    step = parser.parse_args().step
    if step == "freeze":
        freeze()
    elif step == "calibrate":
        calibration()
    else:
        replay(step)
