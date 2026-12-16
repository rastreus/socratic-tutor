"""File-level laws: L5 (first-try immutability), L6 (no backlog),
L8 (mistake log structure), L9 (session records).

Conventions (from the socratic-tutor v2.1 workspace layout):
- first-try.md / first-try.sha256 sit at the workspace root. The
  manifest holds exactly one line: the SHA-256 of first-try.md as
  created (a bare hex digest, or sha256sum format "<hex>  <name>").
- next.md entries are '## Exercise' sections; at most one may exist.
- mistakes.md entries are '## ' sections whose heading's first token
  is the mistake id (e.g. '## m1 — tones, 2026-12-13'). Each entry
  carries labelled fields: date, task, quote, missed, confidence,
  hint, retest — written as 'label:' lines, optionally bulleted or
  bolded ('- **date**: ...').
- learning-records/NNNN-*.md, NNNN the zero-padded session number.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .fold import Violation

REQUIRED_MISTAKE_FIELDS = ("date", "task", "quote", "missed", "confidence", "hint", "retest")

_FIELD_RE = {
    name: re.compile(rf"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?{name}(?:\*\*)?\s*:")
    for name in REQUIRED_MISTAKE_FIELDS
}
_EXERCISE_RE = re.compile(r"(?im)^##\s+Exercise\b")
_SECTION_RE = re.compile(r"(?m)^##\s+.*$")


def check_first_try(ws: Path) -> tuple[list[Violation], list[str]]:
    violations: list[Violation] = []
    warnings: list[str] = []
    ft = ws / "first-try.md"
    manifest = ws / "first-try.sha256"
    if not ft.exists():
        warnings.append("no first-try.md — diagnostic first attempt not recorded (or workspace predates v2.1)")
        return violations, warnings
    if not manifest.exists():
        violations.append(
            Violation("L5", 0, "first-try.md exists but first-try.sha256 manifest is missing")
        )
        return violations, warnings
    lines = [ln for ln in manifest.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != 1:
        violations.append(
            Violation("L5", 0, f"first-try.sha256 must hold exactly one line; found {len(lines)}")
        )
        return violations, warnings
    recorded = lines[0].split()[0].lower() if lines[0].split() else ""
    actual = hashlib.sha256(ft.read_bytes()).hexdigest()
    if recorded != actual:
        violations.append(
            Violation(
                "L5",
                0,
                "first-try.md has changed since creation: sha256 "
                f"{actual} != manifest {recorded}",
            )
        )
    return violations, warnings


def check_next(ws: Path) -> list[Violation]:
    nxt = ws / "next.md"
    if not nxt.exists():
        return []
    count = len(_EXERCISE_RE.findall(nxt.read_text(encoding="utf-8")))
    if count > 1:
        return [
            Violation("L6", 0, f"next.md holds {count} exercises; the no-backlog rule allows at most 1")
        ]
    return []


def parse_mistakes(text: str) -> dict[str, set[str]]:
    """Map mistake id -> set of field labels present in its entry."""
    entries: dict[str, set[str]] = {}
    parts = _SECTION_RE.split(text)
    heads = _SECTION_RE.findall(text)
    for head, body in zip(heads, parts[1:]):
        heading = head.lstrip("#").strip()
        token = heading.split()[0] if heading.split() else ""
        mid = token.strip("[]()").rstrip("—–-:.,")
        present = {name for name, rx in _FIELD_RE.items() if rx.search(body)}
        if mid:
            entries[mid] = present
    return entries


def check_mistakes(
    ws: Path, opened_ids: set[str] | None
) -> tuple[list[Violation], list[str]]:
    """L8. opened_ids is None when the workspace has no events.jsonl."""
    violations: list[Violation] = []
    warnings: list[str] = []
    path = ws / "mistakes.md"
    if not path.exists():
        if opened_ids:
            violations.append(
                Violation(
                    "L8",
                    0,
                    f"events.jsonl opens mistakes {sorted(opened_ids)} but mistakes.md is missing",
                )
            )
        return violations, warnings
    entries = parse_mistakes(path.read_text(encoding="utf-8"))
    for mid, present in entries.items():
        missing = [f for f in REQUIRED_MISTAKE_FIELDS if f not in present]
        if missing:
            violations.append(
                Violation("L8", 0, f"mistakes.md entry '{mid}' is missing fields: {', '.join(missing)}")
            )
    if opened_ids is not None:
        for mid in sorted(opened_ids - set(entries)):
            violations.append(
                Violation("L8", 0, f"mistake '{mid}' opened in events.jsonl has no mistakes.md entry")
            )
        for mid in sorted(set(entries) - opened_ids):
            violations.append(
                Violation("L8", 0, f"mistakes.md entry '{mid}' has no mistake_open in events.jsonl")
            )
    return violations, warnings


def check_records(ws: Path, sessions: set[int]) -> list[Violation]:
    violations: list[Violation] = []
    recdir = ws / "learning-records"
    for n in sorted(sessions):
        found = recdir.is_dir() and (
            any(recdir.glob(f"{n:04d}-*.md")) or any(recdir.glob(f"{n}-*.md"))
        )
        if not found:
            violations.append(
                Violation("L9", 0, f"session {n} appears in events.jsonl but has no learning record learning-records/{n:04d}-*.md")
            )
    return violations
