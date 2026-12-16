"""Unit tests for the file-level laws: L5, L6, L8, L9."""

import hashlib

from tutor_check import files

COMPLETE_ENTRY = """# Mistakes

## m1 — tone pair, 2026-12-13
- **date**: 2026-12-13
- **task**: produce the word for 'mother' in a sentence
- **quote**: "mā ma" said with a falling tone
- **missed**: tone 1 vs tone 4 contrast
- **confidence**: 0.9
- **hint**: redirect attention to the tone contour
- **retest**: disguised, in a directions dialogue, next week
"""


def _write(ws, name, text):
    (ws / name).write_text(text, encoding="utf-8")


# --- L5 -------------------------------------------------------------------

def test_first_try_hash_match(tmp_path):
    content = "my first attempt\n"
    _write(tmp_path, "first-try.md", content)
    _write(tmp_path, "first-try.sha256", hashlib.sha256(content.encode()).hexdigest() + "\n")
    v, w = files.check_first_try(tmp_path)
    assert v == []


def test_first_try_sha256sum_format_accepted(tmp_path):
    content = "attempt\n"
    digest = hashlib.sha256(content.encode()).hexdigest()
    _write(tmp_path, "first-try.md", content)
    _write(tmp_path, "first-try.sha256", f"{digest}  first-try.md\n")
    v, w = files.check_first_try(tmp_path)
    assert v == []


def test_first_try_tampered(tmp_path):
    _write(tmp_path, "first-try.md", "edited after the fact\n")
    _write(tmp_path, "first-try.sha256", hashlib.sha256(b"original\n").hexdigest() + "\n")
    v, w = files.check_first_try(tmp_path)
    assert [x.law for x in v] == ["L5"]


def test_first_try_missing_manifest(tmp_path):
    _write(tmp_path, "first-try.md", "attempt\n")
    v, w = files.check_first_try(tmp_path)
    assert [x.law for x in v] == ["L5"]


def test_first_try_multiline_manifest(tmp_path):
    content = "attempt\n"
    digest = hashlib.sha256(content.encode()).hexdigest()
    _write(tmp_path, "first-try.md", content)
    _write(tmp_path, "first-try.sha256", f"{digest}\n{digest}\n")
    v, w = files.check_first_try(tmp_path)
    assert [x.law for x in v] == ["L5"]


def test_first_try_absent_is_a_warning_not_a_violation(tmp_path):
    v, w = files.check_first_try(tmp_path)
    assert v == []
    assert w


# --- L6 -------------------------------------------------------------------

def test_next_md_backlog(tmp_path):
    _write(tmp_path, "next.md", "# Next\n\n## Exercise\none\n\n## Exercise\ntwo\n")
    assert [x.law for x in files.check_next(tmp_path)] == ["L6"]
    _write(tmp_path, "next.md", "# Next\n\n## Exercise\nonly one\n")
    assert files.check_next(tmp_path) == []


# --- L8 -------------------------------------------------------------------

def test_complete_mistake_entry(tmp_path):
    _write(tmp_path, "mistakes.md", COMPLETE_ENTRY)
    v, w = files.check_mistakes(tmp_path, {"m1"})
    assert v == []


def test_mistake_entry_missing_fields(tmp_path):
    _write(tmp_path, "mistakes.md", "## m1 — x\n- **date**: 2026-12-13\n- **task**: t\n")
    v, w = files.check_mistakes(tmp_path, None)
    assert [x.law for x in v] == ["L8"]
    assert "quote" in v[0].message and "retest" in v[0].message


def test_mistake_cross_check_both_directions(tmp_path):
    _write(tmp_path, "mistakes.md", COMPLETE_ENTRY)
    v, w = files.check_mistakes(tmp_path, {"m1", "m2"})
    assert [x.law for x in v] == ["L8"]
    assert "m2" in v[0].message
    v, w = files.check_mistakes(tmp_path, set())
    assert [x.law for x in v] == ["L8"]
    assert "m1" in v[0].message


def test_mistakes_file_missing_but_events_open_some(tmp_path):
    v, w = files.check_mistakes(tmp_path, {"m1"})
    assert [x.law for x in v] == ["L8"]


# --- L9 -------------------------------------------------------------------

def test_session_records(tmp_path):
    recdir = tmp_path / "learning-records"
    recdir.mkdir()
    (recdir / "0001-first.md").write_text("# session 1\n")
    v = files.check_records(tmp_path, {1, 2})
    assert [x.law for x in v] == ["L9"]
    assert "session 2" in v[0].message
    (recdir / "0002-second.md").write_text("# session 2\n")
    assert files.check_records(tmp_path, {1, 2}) == []
