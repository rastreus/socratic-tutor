"""Differential tests: the hand-written fold vs the generated fold.

tutor_check/dafny_fold.py runs the event fold *as compiled from the
proved Dafny model* (model/Tutor.dfy -> tutor_check/_gen/). These
tests fold the same logs through both implementations and require
identical final states — the mirror claim that fold.py's docstring
used to rest on scenario checks alone is now checked mechanically,
over named per-law logs and a seeded randomized corpus that mixes
lawful events, law-breaking events, and malformed ones (whose skip
decisions must also agree).

verify.sh regenerates _gen from the model before running the suite,
so a model change the hand-written fold fails to mirror fails here.
"""

import random

import pytest

from tutor_check import dafny_fold
from tutor_check.fold import fold_events

pytestmark = pytest.mark.skipif(
    not dafny_fold.AVAILABLE, reason="generated fold missing — run ./gen.sh"
)


def check(evs):
    pairs = [(i + 1, e) for i, e in enumerate(evs)]
    st_py, _violations = fold_events(pairs)
    st_gen = dafny_fold.fold_events_gen(pairs)
    assert st_gen == st_py


def att(skill="A", session=1, correct=True, unprompted=True, **kw):
    return {"type": "attempt", "skill": skill, "session": session,
            "correct": correct, "unprompted": unprompted, **kw}


def earn(evs, skill="A", session=1, edge=False):
    evs.append(att(skill, session, unprompted=True, edge=edge))
    evs.append(att(skill, session, unprompted=False))
    return evs


OPEN = {"type": "mistake_open", "id": "m1", "skill": "A", "session": 1,
        "setting": "kitchen", "confident_wrong": False}

# --- Named logs: one per behaviour the two folds must agree on ----------

NAMED = {
    "lawful_raise": earn([], session=1) + [
        {"type": "raise", "skill": "A", "session": 1}],
    "unearned_raise": [att(), {"type": "raise", "skill": "A", "session": 1}],
    "taught_attempts_do_not_qualify": [
        {"type": "teach", "skill": "A", "session": 1},
        att(session=1), att(session=1),
        {"type": "raise", "skill": "A", "session": 1}],
    "climb_to_five_with_edge": [
        ev for step in range(1, 6)
        for ev in earn([], session=step, edge=(step == 5))
        + [{"type": "raise", "skill": "A", "session": step}]],
    "raise_at_five_and_lower_at_zero": earn([], session=1) + [
        {"type": "lower", "skill": "B", "session": 1}],
    "mistake_lifecycle_lawful": [
        OPEN,
        {"type": "retest", "id": "m1", "session": 2, "setting": "garden",
         "outcome": "caught"},
        {"type": "mistake_clear", "id": "m1", "session": 2}],
    "mistake_clear_rejected_paths": [
        OPEN,
        {"type": "retest", "id": "m1", "session": 2, "setting": "kitchen",
         "outcome": "caught"},
        {"type": "mistake_clear", "id": "m1", "session": 2},
        {"type": "retest", "id": "zz", "session": 2, "setting": "garden",
         "outcome": "caught"},
        {"type": "mistake_clear", "id": "zz", "session": 2}],
    "hint_ladder": [
        att(correct=False), att(correct=False),
        {"type": "hint", "skill": "A", "session": 1, "rung": 1},
        {"type": "hint", "skill": "A", "session": 1, "rung": 3},
        {"type": "hint", "skill": "A", "session": 1, "rung": 2},
        {"type": "hint", "skill": "A", "session": 1, "rung": 3},
        {"type": "hint", "skill": "A", "session": 1, "rung": 1},
        {"type": "hint", "skill": "A", "session": 1, "rung": 4}],
    "benchmark_gating": [
        {"type": "benchmark", "session": 2, "conditions_ok": True,
         "held_out": False},
        att(session=2, benchmark=True), att(session=2, benchmark=True),
        {"type": "benchmark", "session": 3, "conditions_ok": True,
         "held_out": True},
        att(session=3, benchmark=True), att(session=3, benchmark=True),
        {"type": "raise", "skill": "A", "session": 3}],
    "confident_wrong_opens": [
        {"type": "mistake_open", "id": "m1", "skill": "A", "session": 1,
         "setting": "kitchen", "confident_wrong": True},
        {"type": "mistake_open", "id": "m2", "skill": "A", "session": 1,
         "setting": "kitchen", "confident_wrong": True, "confidence": 0.5},
        {"type": "mistake_open", "id": "m3", "skill": "A", "session": 1,
         "setting": "kitchen", "confident_wrong": True, "confidence": 0.9},
        OPEN],
    "malformed_events_skipped": [
        {"type": "attempt", "skill": "A", "correct": True},
        {"type": "teleport", "session": 1},
        {"type": "attempt", "skill": "A", "session": 1},
        "not an object",
        {"type": "attempt", "skill": "A", "session": True, "correct": True},
        {"type": "hint", "skill": "A", "session": 1, "rung": "two"},
        {"type": "benchmark", "session": 1, "conditions_ok": True},
        att(), att(unprompted=False),
        {"type": "raise", "skill": "A", "session": 1}],
    "visualize_rejected_before_second_failure": [
        att(correct=False), att(),
        {"type": "visualize", "skill": "A", "session": 1}],
    "visualize_ladder_reset_and_fresh_gate": [
        att(correct=False), att(correct=False),
        {"type": "hint", "skill": "A", "session": 1, "rung": 1},
        {"type": "hint", "skill": "A", "session": 1, "rung": 2},
        {"type": "visualize", "skill": "A", "session": 1, "form": "diagram"},
        {"type": "hint", "skill": "A", "session": 1, "rung": 1},
        att(), att(unprompted=False),
        att(fresh=True), att(unprompted=False, fresh=True),
        {"type": "raise", "skill": "A", "session": 1}],
    "visualize_bad_form_skipped": [
        att(correct=False), att(correct=False),
        {"type": "visualize", "skill": "A", "session": 1, "form": 3}],
    "empty_log": [],
}


@pytest.mark.parametrize("name", sorted(NAMED))
def test_named_log_agreement(name):
    check(NAMED[name])


# --- Randomized corpus ---------------------------------------------------

SKILLS = ["A", "B"]
SESSIONS = [1, 2, 3]
IDS = ["m1", "m2"]
SETTINGS = ["kitchen", "garden"]


def random_event(rng):
    kind = rng.choice(
        ["attempt"] * 5 + ["teach", "benchmark", "hint", "raise", "lower",
                           "mistake_open", "retest", "mistake_clear",
                           "visualize", "malformed"]
    )
    sk = rng.choice(SKILLS)
    ss = rng.choice(SESSIONS)
    if kind == "attempt":
        ev = att(sk, ss, correct=rng.random() < 0.7,
                 unprompted=rng.random() < 0.5)
        if rng.random() < 0.3:
            ev["edge"] = rng.random() < 0.5
        if rng.random() < 0.3:
            ev["benchmark"] = rng.random() < 0.5
        if rng.random() < 0.3:
            ev["fresh"] = rng.random() < 0.5
        return ev
    if kind == "teach":
        return {"type": "teach", "skill": sk, "session": ss}
    if kind == "visualize":
        ev = {"type": "visualize", "skill": sk, "session": ss}
        if rng.random() < 0.5:
            ev["form"] = rng.choice(["diagram", "simulation", 3])
        return ev
    if kind == "benchmark":
        return {"type": "benchmark", "session": ss,
                "conditions_ok": rng.random() < 0.7,
                "held_out": rng.random() < 0.7}
    if kind == "hint":
        return {"type": "hint", "skill": sk, "session": ss,
                "rung": rng.randint(0, 4)}
    if kind in ("raise", "lower"):
        return {"type": kind, "skill": sk, "session": ss}
    if kind == "mistake_open":
        ev = {"type": "mistake_open", "id": rng.choice(IDS), "skill": sk,
              "session": ss, "setting": rng.choice(SETTINGS),
              "confident_wrong": rng.random() < 0.4}
        if rng.random() < 0.5:
            ev["confidence"] = rng.choice([0.3, 0.7, 0.9])
        return ev
    if kind == "retest":
        return {"type": "retest", "id": rng.choice(IDS + ["zz"]),
                "session": ss, "setting": rng.choice(SETTINGS),
                "outcome": rng.choice(["caught", "hint", "missed"])}
    if kind == "mistake_clear":
        return {"type": "mistake_clear", "id": rng.choice(IDS + ["zz"]),
                "session": ss}
    # malformed: fold.py reports L0 and skips; the adapter must skip too
    return rng.choice([
        {"type": "attempt", "skill": sk, "correct": True},
        {"type": "attempt", "skill": sk, "session": ss},
        {"type": "nope", "session": ss},
        {"type": "hint", "skill": sk, "session": ss, "rung": "x"},
        {"type": "benchmark", "session": ss, "conditions_ok": True},
        {"skill": sk, "session": ss},
        42,
    ])


def test_randomized_corpus_agreement():
    rng = random.Random(20261214)
    for _ in range(300):
        log = [random_event(rng) for _ in range(rng.randint(0, 25))]
        check(log)
