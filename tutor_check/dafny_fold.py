"""The event fold, as compiled from the proved Dafny model.

`gen.sh` compiles model/Tutor.dfy to Python (tutor_check/_gen/); this
module adapts the validator's parsed JSON events to the generated
code's datatypes, runs the generated Replay, and converts the result
back to fold.State. The fold that executes here is therefore the very
transition function the Dafny proof covers — not a second hand-written
reading of it.

The hand-written fold in fold.py remains the violation reporter: it
knows *why* an event was rejected. This module knows nothing about
violations; it only has to agree with fold.py on the resulting state.
tests/test_differential.py checks that agreement over named per-law
logs and a seeded randomized corpus, and verify.sh regenerates _gen
from the model before running the tests, so a model change that the
hand-written fold fails to mirror turns the gate red.

Conversion contract: an event JSON cannot express is skipped (returns
None), mirroring exactly the well-formedness gates fold.py applies
before touching state (its L0 checks). Law-level rejections (L1-L4,
L7, L10, L11) are *not* filtered here — they are the generated Apply's
own guards, which is the point.
"""

from __future__ import annotations

import sys
from pathlib import Path

from .fold import Mistake, State

_GEN_DIR = Path(__file__).parent / "_gen"
if _GEN_DIR.is_dir() and str(_GEN_DIR) not in sys.path:
    sys.path.insert(0, str(_GEN_DIR))

try:
    import _dafny  # noqa: F401  (generated runtime, imported for module_)
    import module_ as _gen
except ImportError:  # _gen not generated yet — run ./gen.sh
    _gen = None

AVAILABLE = _gen is not None


def _is_int(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _session(ev: dict) -> int | None:
    ss = ev.get("session")
    return ss if _is_int(ss) and ss >= 1 else None


def _skill(ev: dict) -> str | None:
    sk = ev.get("skill")
    return sk if isinstance(sk, str) and sk else None


def to_ev(ev: object):
    """Convert one parsed JSON event to a generated Ev, or None to skip.

    The skip decisions mirror fold.py's L0 gates one for one; anything
    that passes here is handed to the generated Apply whole, including
    events a law will reject.
    """
    if _gen is None:
        raise RuntimeError("generated fold unavailable — run ./gen.sh")
    if not isinstance(ev, dict):
        return None
    kind = ev.get("type")
    if not isinstance(kind, str):
        return None

    if kind == "attempt":
        ss, sk = _session(ev), _skill(ev)
        if ss is None or sk is None or not isinstance(ev.get("correct"), bool):
            return None
        for flag in ("unprompted", "edge", "benchmark", "fresh"):
            if flag in ev and not isinstance(ev[flag], bool):
                return None
        conf = ev.get("confidence")
        if conf is not None and not (
            isinstance(conf, (int, float)) and 0.0 <= conf <= 1.0
        ):
            return None
        return _gen.Ev_Attempt(
            sk,
            ss,
            ev["correct"],
            ev.get("unprompted", False),
            ev.get("edge", False),
            ev.get("benchmark", False),
            ev.get("fresh", False),
        )

    if kind == "visualize":
        ss, sk = _session(ev), _skill(ev)
        if ss is None or sk is None:
            return None
        form = ev.get("form")
        if form is not None and not isinstance(form, str):
            return None
        return _gen.Ev_Visualize(sk, ss)

    if kind == "teach":
        ss, sk = _session(ev), _skill(ev)
        if ss is None or sk is None:
            return None
        return _gen.Ev_Teach(sk, ss)

    if kind == "benchmark":
        ss = _session(ev)
        if ss is None:
            return None
        for flag in ("conditions_ok", "held_out"):
            if not isinstance(ev.get(flag), bool):
                return None
        return _gen.Ev_Benchmark(ss, ev["conditions_ok"] and ev["held_out"])

    if kind == "hint":
        ss, sk = _session(ev), _skill(ev)
        if ss is None or sk is None or not _is_int(ev.get("rung")):
            return None
        return _gen.Ev_HintEv(sk, ss, ev["rung"])

    if kind == "raise":
        ss, sk = _session(ev), _skill(ev)
        if ss is None or sk is None:
            return None
        return _gen.Ev_Raise(sk, ss)

    if kind == "lower":
        ss, sk = _session(ev), _skill(ev)
        if ss is None or sk is None:
            return None
        return _gen.Ev_Lower(sk, ss)

    if kind == "mistake_open":
        ss, sk = _session(ev), _skill(ev)
        mid, setting = ev.get("id"), ev.get("setting")
        if ss is None or sk is None:
            return None
        if not isinstance(mid, str) or not mid or not isinstance(setting, str):
            return None
        cw = ev.get("confident_wrong", False)
        if not isinstance(cw, bool):
            return None
        conf = ev.get("confidence")
        has_conf = isinstance(conf, (int, float))
        conf_high = has_conf and conf >= 0.7
        return _gen.Ev_MistakeOpen(mid, sk, ss, setting, cw, has_conf, conf_high)

    if kind == "retest":
        ss = _session(ev)
        mid, setting, outcome = ev.get("id"), ev.get("setting"), ev.get("outcome")
        if ss is None:
            return None
        if (
            not isinstance(mid, str)
            or not isinstance(setting, str)
            or outcome not in ("caught", "hint", "missed")
        ):
            return None
        oc = {
            "caught": _gen.Outcome_Caught,
            "hint": _gen.Outcome_Hinted,
            "missed": _gen.Outcome_Missed,
        }[outcome]()
        return _gen.Ev_Retest(mid, ss, setting, oc)

    if kind == "mistake_clear":
        ss = _session(ev)
        mid = ev.get("id")
        if ss is None or not isinstance(mid, str):
            return None
        return _gen.Ev_MistakeClear(mid, ss)

    return None


def _s(x):
    """Normalize a Dafny string value to a plain Python str.

    Strings the adapter passes in stay plain strs, but string literals
    inside the model (e.g. the "" initial witness setting in
    MistakeOpen) compile to _dafny.Seq, whose __eq__ assumes the other
    side is also a Seq. Joining its chars restores a plain str.
    """
    if _gen is not None and isinstance(x, _dafny.Seq):
        return "".join(x.Elements)
    return x


def _to_state(gs) -> State:
    return State(
        level={_s(k): v for k, v in dict(gs.level).items()},
        qual={_s(k): v for k, v in dict(gs.qual).items()},
        unprompted_qual={_s(k): v for k, v in dict(gs.unpromptedQual).items()},
        edge_qual={_s(k): v for k, v in dict(gs.edgeQual).items()},
        total_qual={_s(k): v for k, v in dict(gs.totalQual).items()},
        taught={(_s(sk), ss) for sk, ss in set(gs.taught)},
        bench_seen=set(gs.benchSeen),
        bench_valid=dict(gs.benchValid),
        attempts={(_s(sk), ss): n for (sk, ss), n in dict(gs.attempts).items()},
        last_rung={(_s(sk), ss): r for (sk, ss), r in dict(gs.lastRung).items()},
        mistakes={
            _s(mid): Mistake(
                skill=_s(m.skill),
                open_session=m.openSession,
                setting=_s(m.setting),
                cleared=m.cleared,
                has_witness=m.hasWitness,
                wit_session=m.witSession,
                wit_setting=_s(m.witSetting),
            )
            for mid, m in dict(gs.mistakes).items()
        },
        failed={(_s(sk), ss): n for (sk, ss), n in dict(gs.failed).items()},
        visualized={(_s(sk), ss) for sk, ss in set(gs.visualized)},
    )


def fold_events_gen(events: list[tuple[int, object]]) -> State:
    """Fold (line_number, parsed_json) pairs with the generated fold.

    Returns only the final state — violation reporting stays with
    fold.py. The generated State's firstTry is a fixed placeholder:
    the Python State does not track it (L5 is files.py's hash check).
    """
    if _gen is None:
        raise RuntimeError("generated fold unavailable — run ./gen.sh")
    evs = []
    for _line, ev in events:
        gev = to_ev(ev)
        if gev is not None:
            evs.append(gev)
    gs = _gen.default__.Replay(_dafny.Seq(evs), _gen.default__.Init(""))
    return _to_state(gs)
