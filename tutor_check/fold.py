"""The event fold — a line-for-line mirror of model/Tutor.dfy's Apply.

The Dafny fold uses rejection semantics: an event that would break
L1-L4, L10 or L11 leaves the state unchanged (except always-safe
bookkeeping, e.g. an attempt always increments the attempt counter).
This module applies the same transitions and additionally *reports*
every rejection as a Violation tagged with the law it breaks, which is
what a validator is for. The proved invariants I1-I6 (LAWS.md) hold of
the state this fold produces, by the Dafny proof, as long as the two
implementations agree — and that agreement is no longer asserted by
hand: tutor_check/dafny_fold.py runs the fold as compiled from the
Dafny model itself, and tests/test_differential.py requires identical
final states from both folds over named per-law logs and a seeded
randomized corpus, on every verify.sh run.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Violation:
    law: str  # "L1".."L10", or "L0" for a malformed event line
    line: int  # 1-based line number in events.jsonl; 0 for file-level laws
    message: str

    def __str__(self) -> str:
        where = f"events.jsonl:{self.line}" if self.line else "workspace"
        return f"[{self.law}] {where}: {self.message}"


@dataclass
class Mistake:
    skill: str
    open_session: int
    setting: str
    cleared: bool = False
    has_witness: bool = False
    wit_session: int = 0
    wit_setting: str = ""


@dataclass
class State:
    level: dict[str, int] = field(default_factory=dict)
    qual: dict[str, int] = field(default_factory=dict)  # since last raise
    unprompted_qual: dict[str, int] = field(default_factory=dict)
    edge_qual: dict[str, bool] = field(default_factory=dict)
    total_qual: dict[str, int] = field(default_factory=dict)
    taught: set[tuple[str, int]] = field(default_factory=set)
    bench_seen: set[int] = field(default_factory=set)
    bench_valid: dict[int, bool] = field(default_factory=dict)
    attempts: dict[tuple[str, int], int] = field(default_factory=dict)
    last_rung: dict[tuple[str, int], int] = field(default_factory=dict)
    mistakes: dict[str, Mistake] = field(default_factory=dict)
    failed: dict[tuple[str, int], int] = field(default_factory=dict)
    visualized: set[tuple[str, int]] = field(default_factory=set)

    def level_of(self, skill: str) -> int:
        return self.level.get(skill, 0)

    def bench_ok(self, session: int) -> bool:
        return session in self.bench_seen and self.bench_valid.get(session, False)


def _is_int(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _session(ev: dict, line: int, out: list[Violation]) -> int | None:
    ss = ev.get("session")
    if not _is_int(ss) or ss < 1:
        out.append(Violation("L0", line, "event has no valid 'session' (positive integer)"))
        return None
    return ss


def _skill(ev: dict, line: int, out: list[Violation]) -> str | None:
    sk = ev.get("skill")
    if not isinstance(sk, str) or not sk:
        out.append(Violation("L0", line, "event has no valid 'skill' (non-empty string)"))
        return None
    return sk


def apply_event(st: State, ev: object, line: int, out: list[Violation]) -> None:
    """Apply one parsed JSON event to the state, mirroring Tutor.dfy."""
    if not isinstance(ev, dict):
        out.append(Violation("L0", line, "event is not a JSON object"))
        return
    kind = ev.get("type")
    if not isinstance(kind, str):
        out.append(Violation("L0", line, "event has no 'type'"))
        return

    if kind == "attempt":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        if ss is None or sk is None:
            return
        if not isinstance(ev.get("correct"), bool):
            out.append(Violation("L0", line, "attempt has no valid 'correct' (bool)"))
            return
        for flag in ("unprompted", "edge", "benchmark", "fresh"):
            if flag in ev and not isinstance(ev[flag], bool):
                out.append(Violation("L0", line, f"attempt field '{flag}' is not a bool"))
                return
        conf = ev.get("confidence")
        if conf is not None and not (isinstance(conf, (int, float)) and 0.0 <= conf <= 1.0):
            out.append(Violation("L0", line, "attempt 'confidence' is not within 0.0-1.0"))
            return
        key = (sk, ss)
        st.attempts[key] = st.attempts.get(key, 0) + 1
        if not ev["correct"]:
            st.failed[key] = st.failed.get(key, 0) + 1
        qualifying = (
            ev["correct"]
            and key not in st.taught
            and (not ev.get("benchmark", False) or st.bench_ok(ss))
            and (key not in st.visualized or ev.get("fresh", False))
        )
        if qualifying:
            st.qual[sk] = st.qual.get(sk, 0) + 1
            st.total_qual[sk] = st.total_qual.get(sk, 0) + 1
            if ev.get("unprompted", False):
                st.unprompted_qual[sk] = st.unprompted_qual.get(sk, 0) + 1
            if ev.get("edge", False):
                st.edge_qual[sk] = True

    elif kind == "visualize":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        if ss is None or sk is None:
            return
        form = ev.get("form")
        if form is not None and not isinstance(form, str):
            out.append(Violation("L0", line, "visualize 'form' is not a string"))
            return
        key = (sk, ss)
        if st.failed.get(key, 0) < 2:
            out.append(
                Violation(
                    "L11",
                    line,
                    f"visualization of '{sk}' in session {ss} after "
                    f"{st.failed.get(key, 0)} failed attempt(s); L11 "
                    "requires 2 (the second-failure rule)",
                )
            )
            return
        st.visualized.add(key)
        st.last_rung[key] = 0

    elif kind == "teach":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        if ss is None or sk is None:
            return
        st.taught.add((sk, ss))

    elif kind == "benchmark":
        ss = _session(ev, line, out)
        if ss is None:
            return
        for flag in ("conditions_ok", "held_out"):
            if not isinstance(ev.get(flag), bool):
                out.append(Violation("L0", line, f"benchmark has no valid '{flag}' (bool)"))
                return
        st.bench_seen.add(ss)
        st.bench_valid[ss] = ev["conditions_ok"] and ev["held_out"]

    elif kind == "hint":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        if ss is None or sk is None:
            return
        rung = ev.get("rung")
        if not _is_int(rung):
            out.append(Violation("L0", line, "hint has no valid 'rung' (integer)"))
            return
        key = (sk, ss)
        cur = st.last_rung.get(key, 0)
        if not (1 <= rung <= 3) or rung < cur or rung > cur + 1:
            out.append(
                Violation(
                    "L4",
                    line,
                    f"hint rung {rung} for skill '{sk}' in session {ss} breaks the "
                    f"ladder (previous rung {cur}); rungs start at 1, never "
                    "decrease, and rise by at most 1",
                )
            )
            return
        if rung == 3 and st.attempts.get(key, 0) < 2:
            out.append(
                Violation(
                    "L4",
                    line,
                    f"rung-3 hint (walkthrough) for skill '{sk}' in session {ss} "
                    "before 2 attempts in that session",
                )
            )
            return
        st.last_rung[key] = rung

    elif kind == "raise":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        if ss is None or sk is None:
            return
        lvl = st.level_of(sk)
        if lvl >= 5:
            out.append(Violation("L2", line, f"raise of '{sk}' at level 5 (maximum)"))
            return
        if st.qual.get(sk, 0) < 2 or st.unprompted_qual.get(sk, 0) < 1:
            out.append(
                Violation(
                    "L1",
                    line,
                    f"raise of '{sk}' to level {lvl + 1} without evidence: "
                    f"{st.qual.get(sk, 0)} qualifying attempts "
                    f"({st.unprompted_qual.get(sk, 0)} unprompted) since the "
                    "previous raise; L1 requires 2 qualifying, 1 unprompted",
                )
            )
            return
        if lvl + 1 == 5 and not st.edge_qual.get(sk, False):
            out.append(
                Violation(
                    "L2",
                    line,
                    f"raise of '{sk}' to level 5 without an edge-case "
                    "qualifying attempt among the evidence for this step",
                )
            )
            return
        st.level[sk] = lvl + 1
        st.qual[sk] = 0
        st.unprompted_qual[sk] = 0
        st.edge_qual[sk] = False

    elif kind == "lower":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        if ss is None or sk is None:
            return
        if st.level_of(sk) <= 0:
            out.append(
                Violation("L2", line, f"lower of '{sk}' recorded at level 0 (never below 0)")
            )
            return
        st.level[sk] = st.level_of(sk) - 1

    elif kind == "mistake_open":
        ss = _session(ev, line, out)
        sk = _skill(ev, line, out)
        mid = ev.get("id")
        setting = ev.get("setting")
        if ss is None or sk is None:
            return
        if not isinstance(mid, str) or not mid or not isinstance(setting, str):
            out.append(Violation("L0", line, "mistake_open needs 'id' and 'setting' (strings)"))
            return
        if mid in st.mistakes:
            out.append(Violation("L8", line, f"mistake_open reuses id '{mid}'"))
            return
        cw = ev.get("confident_wrong", False)
        if not isinstance(cw, bool):
            out.append(Violation("L0", line, "mistake_open 'confident_wrong' is not a bool"))
            return
        conf = ev.get("confidence")
        if cw and not (isinstance(conf, (int, float)) and conf >= 0.7):
            out.append(
                Violation(
                    "L10",
                    line,
                    f"mistake '{mid}' is marked confident_wrong but records "
                    f"confidence {conf!r}; L10 requires a recorded confidence >= 0.7",
                )
            )
            return
        st.mistakes[mid] = Mistake(skill=sk, open_session=ss, setting=setting)

    elif kind == "retest":
        ss = _session(ev, line, out)
        if ss is None:
            return
        mid = ev.get("id")
        setting = ev.get("setting")
        outcome = ev.get("outcome")
        if not isinstance(mid, str) or not isinstance(setting, str) or outcome not in (
            "caught",
            "hint",
            "missed",
        ):
            out.append(
                Violation("L0", line, "retest needs 'id', 'setting', and 'outcome' in caught|hint|missed")
            )
            return
        m = st.mistakes.get(mid)
        if m is None:
            out.append(Violation("L3", line, f"retest of unknown mistake '{mid}'"))
            return
        if m.cleared:
            out.append(Violation("L3", line, f"retest of already-cleared mistake '{mid}'"))
            return
        if outcome == "caught" and ss > m.open_session and setting != m.setting:
            m.has_witness = True
            m.wit_session = ss
            m.wit_setting = setting

    elif kind == "mistake_clear":
        ss = _session(ev, line, out)
        if ss is None:
            return
        mid = ev.get("id")
        if not isinstance(mid, str):
            out.append(Violation("L0", line, "mistake_clear needs 'id' (string)"))
            return
        m = st.mistakes.get(mid)
        if m is None:
            out.append(Violation("L3", line, f"mistake_clear of unknown mistake '{mid}'"))
            return
        if m.cleared:
            out.append(Violation("L3", line, f"mistake '{mid}' cleared twice"))
            return
        if not m.has_witness:
            out.append(
                Violation(
                    "L3",
                    line,
                    f"mistake '{mid}' cleared without a qualifying retest: L3 "
                    "requires an earlier 'caught' retest in a later session "
                    "and a different setting than the original miss",
                )
            )
            return
        m.cleared = True

    else:
        out.append(Violation("L0", line, f"unknown event type '{kind}'"))


def fold_events(events: list[tuple[int, object]]) -> tuple[State, list[Violation]]:
    """Fold (line_number, parsed_json) pairs into a final state + violations."""
    st = State()
    out: list[Violation] = []
    for line, ev in events:
        apply_event(st, ev, line, out)
    return st, out
