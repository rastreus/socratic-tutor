"""Integration tests: whole workspaces on disk, through the CLI."""

import hashlib
import json

from tutor_check.__main__ import main
from tutor_check.validate import validate_workspace

FIRST_TRY = "Diagnostic first attempt, verbatim.\n"

MISTAKES = """# Mistakes

## m1 — tone pair, session 1
- **date**: 2026-12-13
- **task**: produce 'mother' in a sentence
- **quote**: said with a falling tone
- **missed**: tone 1 vs tone 4
- **confidence**: 0.9
- **hint**: redirect to the tone contour
- **retest**: disguised, in a directions dialogue
"""


def _ev(**kw):
    return json.dumps(kw)


def build_valid_workspace(ws):
    (ws / "learning-records").mkdir()
    for n in (1, 2, 3):
        (ws / "learning-records" / f"{n:04d}-session.md").write_text(f"# Session {n}\n")
    (ws / "first-try.md").write_text(FIRST_TRY)
    (ws / "first-try.sha256").write_text(
        hashlib.sha256(FIRST_TRY.encode()).hexdigest() + "\n"
    )
    (ws / "mistakes.md").write_text(MISTAKES)
    (ws / "next.md").write_text("# Next\n\n## Exercise\none exercise only\n")
    events = [
        # Session 1: earn a raise for 'tones'; open mistake m1.
        _ev(type="attempt", skill="tones", session=1, correct=True, unprompted=True),
        _ev(type="attempt", skill="tones", session=1, correct=True, unprompted=False),
        _ev(type="raise", skill="tones", session=1),
        _ev(type="mistake_open", id="m1", skill="tones", session=1,
            setting="vocabulary drill", confident_wrong=True, confidence=0.9),
        # Session 2: disguised retest, caught -> clear.
        _ev(type="retest", id="m1", session=2, setting="directions dialogue",
            outcome="caught"),
        _ev(type="mistake_clear", id="m1", session=2),
        # Session 3: valid benchmark; benchmark attempts earn a raise.
        _ev(type="benchmark", session=3, conditions_ok=True, held_out=True),
        _ev(type="attempt", skill="tones", session=3, correct=True,
            unprompted=True, benchmark=True),
        _ev(type="attempt", skill="tones", session=3, correct=True,
            unprompted=False, benchmark=True),
        _ev(type="raise", skill="tones", session=3),
    ]
    (ws / "events.jsonl").write_text("\n".join(events) + "\n")
    return ws


def test_valid_workspace_passes(tmp_path):
    build_valid_workspace(tmp_path)
    report = validate_workspace(tmp_path)
    assert report.ok, report.render()
    assert report.state.level_of("tones") == 2
    assert report.state.mistakes["m1"].cleared


def test_valid_workspace_cli_exit_zero(tmp_path, capsys):
    build_valid_workspace(tmp_path)
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "OK" in out


def test_seeded_violations_are_all_caught(tmp_path):
    build_valid_workspace(tmp_path)
    # L5: tamper with first-try.md after creation.
    (tmp_path / "first-try.md").write_text("rewritten history\n")
    # L6: a second queued exercise.
    (tmp_path / "next.md").write_text("# Next\n\n## Exercise\none\n\n## Exercise\ntwo\n")
    # L1 + L3 + L9: append an unearned raise, an unlawful clear of a
    # fresh mistake, in a session with no learning record.
    events = (tmp_path / "events.jsonl").read_text().splitlines()
    events.append(_ev(type="raise", skill="grammar", session=7))
    events.append(_ev(type="mistake_open", id="m9", skill="grammar", session=7,
                      setting="drill", confident_wrong=False))
    events.append(_ev(type="mistake_clear", id="m9", session=7))
    (tmp_path / "events.jsonl").write_text("\n".join(events) + "\n")
    report = validate_workspace(tmp_path)
    assert not report.ok
    laws_found = {v.law for v in report.violations}
    assert {"L1", "L3", "L5", "L6", "L9"} <= laws_found
    # m9 also has no mistakes.md entry (L8).
    assert "L8" in laws_found


def test_cli_exit_one_and_json_shape(tmp_path, capsys):
    build_valid_workspace(tmp_path)
    (tmp_path / "first-try.md").write_text("tampered\n")
    assert main([str(tmp_path), "--json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
    assert payload["violations"][0]["law"] == "L5"
    assert payload["state"]["levels"] == {"tones": 2}


def test_visualization_arc_workspace_passes(tmp_path):
    build_valid_workspace(tmp_path)
    # Session 4: two misses on 'grammar', a visualization, then the
    # fresh set earns a raise (L11 end to end, through the CLI path).
    (tmp_path / "learning-records" / "0004-session.md").write_text("# Session 4\n")
    events = (tmp_path / "events.jsonl").read_text().splitlines()
    events += [
        _ev(type="attempt", skill="grammar", session=4, correct=False,
            unprompted=True),
        _ev(type="attempt", skill="grammar", session=4, correct=False,
            unprompted=False),
        _ev(type="visualize", skill="grammar", session=4,
            form="tone-contour diagram"),
        _ev(type="attempt", skill="grammar", session=4, correct=True,
            unprompted=True, fresh=True),
        _ev(type="attempt", skill="grammar", session=4, correct=True,
            unprompted=False, fresh=True),
        _ev(type="raise", skill="grammar", session=4),
    ]
    (tmp_path / "events.jsonl").write_text("\n".join(events) + "\n")
    report = validate_workspace(tmp_path)
    assert report.ok, report.render()
    assert report.state.level_of("grammar") == 1
    assert ("grammar", 4) in report.state.visualized


def test_early_visualization_is_an_L11_violation(tmp_path):
    build_valid_workspace(tmp_path)
    (tmp_path / "learning-records" / "0004-session.md").write_text("# Session 4\n")
    events = (tmp_path / "events.jsonl").read_text().splitlines()
    events.append(_ev(type="attempt", skill="grammar", session=4,
                      correct=False, unprompted=True))
    events.append(_ev(type="visualize", skill="grammar", session=4))
    (tmp_path / "events.jsonl").write_text("\n".join(events) + "\n")
    report = validate_workspace(tmp_path)
    assert not report.ok
    assert "L11" in {v.law for v in report.violations}


def test_workspace_without_event_log_is_not_a_failure(tmp_path):
    (tmp_path / "MISSION.md").write_text("# Mission\n")
    report = validate_workspace(tmp_path)
    assert report.ok
    assert not report.has_event_log
    assert report.warnings
