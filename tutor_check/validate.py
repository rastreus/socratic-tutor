"""Orchestrate a full workspace validation: fold events.jsonl (the
event laws L1-L4, L7, L10, L11 plus structural L0) and check the file
laws (L5, L6, L8, L9)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import files
from .fold import State, Violation, fold_events


@dataclass
class Report:
    workspace: Path
    violations: list[Violation] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    state: State | None = None
    has_event_log: bool = False

    @property
    def ok(self) -> bool:
        return not self.violations

    def summary(self) -> dict:
        """Final folded state, as plain data (levels and mistake states)."""
        if self.state is None:
            return {}
        st = self.state
        return {
            "levels": {k: st.level[k] for k in sorted(st.level)},
            "total_qualifying": {k: st.total_qual[k] for k in sorted(st.total_qual)},
            "mistakes": {
                mid: {
                    "skill": m.skill,
                    "opened_session": m.open_session,
                    "cleared": m.cleared,
                    "witness_session": m.wit_session if m.has_witness else None,
                    "witness_setting": m.wit_setting if m.has_witness else None,
                }
                for mid, m in sorted(st.mistakes.items())
            },
        }

    def render(self) -> str:
        lines = [f"tutor-check: {self.workspace}"]
        if not self.has_event_log:
            lines.append("events.jsonl: absent — event laws (L1-L4, L7, L10, L11) not checked")
        for v in self.violations:
            lines.append(f"  VIOLATION {v}")
        for w in self.warnings:
            lines.append(f"  warning: {w}")
        s = self.summary()
        if s.get("levels"):
            lines.append(f"  levels: {s['levels']}")
        if s.get("mistakes"):
            cleared = [m for m, v in s["mistakes"].items() if v["cleared"]]
            open_ = [m for m, v in s["mistakes"].items() if not v["cleared"]]
            lines.append(f"  mistakes: cleared={cleared} open={open_}")
        verdict = "OK — no violations" if self.ok else f"FAIL — {len(self.violations)} violation(s)"
        lines.append(verdict)
        return "\n".join(lines)


def validate_workspace(ws: Path) -> Report:
    ws = Path(ws)
    report = Report(workspace=ws)
    sessions: set[int] = set()
    opened_ids: set[str] | None = None

    events_path = ws / "events.jsonl"
    if events_path.exists():
        report.has_event_log = True
        parsed: list[tuple[int, object]] = []
        bench_sessions: set[int] = set()
        for lineno, raw in enumerate(
            events_path.read_text(encoding="utf-8").splitlines(), start=1
        ):
            if not raw.strip():
                continue
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError as exc:
                report.violations.append(Violation("L0", lineno, f"invalid JSON: {exc.msg}"))
                continue
            parsed.append((lineno, ev))
            if isinstance(ev, dict):
                if isinstance(ev.get("session"), int):
                    sessions.add(ev["session"])
                if ev.get("type") == "benchmark":
                    if ev.get("session") in bench_sessions:
                        report.warnings.append(
                            f"events.jsonl:{lineno}: second benchmark event for session "
                            f"{ev.get('session')} (LAWS.md allows one per session)"
                        )
                    bench_sessions.add(ev.get("session"))
        state, fold_violations = fold_events(parsed)
        report.state = state
        report.violations.extend(fold_violations)
        opened_ids = set(state.mistakes)
    else:
        report.warnings.append("no events.jsonl — workspace predates the v2.1 event log, or no sessions held yet")

    v, w = files.check_first_try(ws)
    report.violations.extend(v)
    report.warnings.extend(w)
    report.violations.extend(files.check_next(ws))
    v, w = files.check_mistakes(ws, opened_ids)
    report.violations.extend(v)
    report.warnings.extend(w)
    if report.has_event_log:
        report.violations.extend(files.check_records(ws, sessions))

    report.violations.sort(key=lambda x: (x.line, x.law))
    return report
