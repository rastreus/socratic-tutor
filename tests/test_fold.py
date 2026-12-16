"""Unit tests for the event fold — one named case per law behaviour.

These pin the same behaviours as the scenario checks in
model/Tutor.dfy's Main; both suites must pass for the two
implementations to be called in agreement (LAWS.md).
"""

from tutor_check.fold import fold_events


def att(skill="A", session=1, correct=True, unprompted=True, **kw):
    return {"type": "attempt", "skill": skill, "session": session,
            "correct": correct, "unprompted": unprompted, **kw}


def fold(evs):
    return fold_events([(i + 1, e) for i, e in enumerate(evs)])


def laws(violations):
    return [v.law for v in violations]


def earn(evs, skill="A", session=1, edge=False):
    """Append two qualifying attempts (one unprompted) for a skill."""
    evs.append(att(skill, session, unprompted=True, edge=edge))
    evs.append(att(skill, session, unprompted=False))
    return evs


# --- L1: earned raises -------------------------------------------------

def test_valid_raise():
    st, v = fold(earn([], session=1) + [{"type": "raise", "skill": "A", "session": 1}])
    assert v == []
    assert st.level_of("A") == 1


def test_raise_with_one_qualifying_attempt_rejected():
    st, v = fold([att(), {"type": "raise", "skill": "A", "session": 1}])
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 0


def test_raise_without_unprompted_attempt_rejected():
    evs = [att(unprompted=False), att(unprompted=False),
           {"type": "raise", "skill": "A", "session": 1}]
    st, v = fold(evs)
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 0


def test_attempt_after_same_session_teach_does_not_qualify():
    evs = [{"type": "teach", "skill": "A", "session": 1},
           att(session=1), att(session=1),
           {"type": "raise", "skill": "A", "session": 1}]
    st, v = fold(evs)
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 0
    # The same attempts in a later, untaught session do qualify.
    evs2 = [{"type": "teach", "skill": "A", "session": 1},
            att(session=2), att(session=2, unprompted=False),
            {"type": "raise", "skill": "A", "session": 2}]
    st2, v2 = fold(evs2)
    assert v2 == []
    assert st2.level_of("A") == 1


def test_evidence_resets_per_level_step():
    evs = earn([], session=1)
    evs.append({"type": "raise", "skill": "A", "session": 1})
    evs.append(att(session=2))  # only one fresh qualifying attempt
    evs.append({"type": "raise", "skill": "A", "session": 2})
    st, v = fold(evs)
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 1


def test_incorrect_attempts_do_not_qualify():
    evs = [att(correct=False), att(correct=False),
           {"type": "raise", "skill": "A", "session": 1}]
    st, v = fold(evs)
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 0


# --- L2: bounds and the level-5 bar -------------------------------------

def climb_to(evs, level, skill="A"):
    session = 1
    for step in range(level):
        earn(evs, skill, session, edge=(step == 4))
        evs.append({"type": "raise", "skill": skill, "session": session})
        session += 1
    return evs


def test_raise_to_five_needs_edge_attempt():
    evs = climb_to([], 4)
    earn(evs, session=5)  # qualifying, but no edge attempt
    evs.append({"type": "raise", "skill": "A", "session": 5})
    st, v = fold(evs)
    assert laws(v) == ["L2"]
    assert st.level_of("A") == 4
    # An edge qualifying attempt in the same evidence window cures it:
    # refolding the whole log still shows the first (rejected) raise,
    # but the second raise now lands.
    evs.append(att(session=5, edge=True))
    evs.append({"type": "raise", "skill": "A", "session": 5})
    st2, v2 = fold(evs)
    assert laws(v2) == ["L2"]
    assert st2.level_of("A") == 5


def test_raise_at_level_five_rejected():
    evs = climb_to([], 5)
    earn(evs, session=9, edge=True)
    evs.append({"type": "raise", "skill": "A", "session": 9})
    st, v = fold(evs)
    assert laws(v) == ["L2"]
    assert st.level_of("A") == 5


def test_lower_at_zero_rejected_and_lower_works():
    st, v = fold([{"type": "lower", "skill": "A", "session": 1}])
    assert laws(v) == ["L2"]
    evs = earn([], session=1)
    evs.append({"type": "raise", "skill": "A", "session": 1})
    evs.append({"type": "lower", "skill": "A", "session": 2})
    st2, v2 = fold(evs)
    assert v2 == []
    assert st2.level_of("A") == 0


# --- L3: mistake clearing ------------------------------------------------

OPEN = {"type": "mistake_open", "id": "m1", "skill": "A", "session": 1,
        "setting": "kitchen", "confident_wrong": False}


def test_clear_without_retest_rejected():
    st, v = fold([OPEN, {"type": "mistake_clear", "id": "m1", "session": 2}])
    assert laws(v) == ["L3"]
    assert not st.mistakes["m1"].cleared


def test_clear_after_same_setting_retest_rejected():
    evs = [OPEN,
           {"type": "retest", "id": "m1", "session": 2, "setting": "kitchen", "outcome": "caught"},
           {"type": "mistake_clear", "id": "m1", "session": 2}]
    st, v = fold(evs)
    assert laws(v) == ["L3"]
    assert not st.mistakes["m1"].cleared


def test_clear_after_same_session_retest_rejected():
    evs = [OPEN,
           {"type": "retest", "id": "m1", "session": 1, "setting": "garden", "outcome": "caught"},
           {"type": "mistake_clear", "id": "m1", "session": 2}]
    st, v = fold(evs)
    assert laws(v) == ["L3"]


def test_clear_after_hinted_retest_rejected():
    evs = [OPEN,
           {"type": "retest", "id": "m1", "session": 2, "setting": "garden", "outcome": "hint"},
           {"type": "mistake_clear", "id": "m1", "session": 2}]
    st, v = fold(evs)
    assert laws(v) == ["L3"]


def test_lawful_clear():
    evs = [OPEN,
           {"type": "retest", "id": "m1", "session": 2, "setting": "garden", "outcome": "caught"},
           {"type": "mistake_clear", "id": "m1", "session": 2}]
    st, v = fold(evs)
    assert v == []
    assert st.mistakes["m1"].cleared
    assert st.mistakes["m1"].wit_session == 2
    assert st.mistakes["m1"].wit_setting == "garden"


def test_retest_and_clear_of_unknown_mistake():
    st, v = fold([{"type": "retest", "id": "zz", "session": 1, "setting": "x", "outcome": "caught"}])
    assert laws(v) == ["L3"]
    st, v = fold([{"type": "mistake_clear", "id": "zz", "session": 1}])
    assert laws(v) == ["L3"]


# --- L4: hint ladder ------------------------------------------------------

def hint(rung, session=1):
    return {"type": "hint", "skill": "A", "session": session, "rung": rung}


def test_hint_must_start_at_rung_one():
    st, v = fold([hint(2)])
    assert laws(v) == ["L4"]


def test_hint_cannot_jump_or_decrease():
    st, v = fold([att(correct=False), att(correct=False), hint(1), hint(3)])
    assert laws(v) == ["L4"]
    assert st.last_rung[("A", 1)] == 1
    st, v = fold([hint(1), hint(2), hint(1)])
    assert laws(v) == ["L4"]
    assert st.last_rung[("A", 1)] == 2


def test_rung_three_needs_two_attempts():
    st, v = fold([att(correct=False), hint(1), hint(2), hint(3)])
    assert laws(v) == ["L4"]
    assert st.last_rung[("A", 1)] == 2
    st, v = fold([att(correct=False), att(correct=False), hint(1), hint(2), hint(3)])
    assert v == []
    assert st.last_rung[("A", 1)] == 3


def test_hint_rung_out_of_range():
    st, v = fold([hint(4)])
    assert laws(v) == ["L4"]
    st, v = fold([hint(0)])
    assert laws(v) == ["L4"]


# --- L7: benchmark validity ----------------------------------------------

def bench_attempts(session=2):
    return [att(session=session, benchmark=True),
            att(session=session, unprompted=False, benchmark=True),
            {"type": "raise", "skill": "A", "session": session}]


def test_benchmark_attempts_without_benchmark_event_do_not_qualify():
    st, v = fold(bench_attempts())
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 0


def test_invalid_benchmark_attempts_do_not_qualify():
    evs = [{"type": "benchmark", "session": 2, "conditions_ok": False, "held_out": True}]
    st, v = fold(evs + bench_attempts())
    assert laws(v) == ["L1"]


def test_valid_benchmark_attempts_qualify():
    evs = [{"type": "benchmark", "session": 2, "conditions_ok": True, "held_out": True}]
    st, v = fold(evs + bench_attempts())
    assert v == []
    assert st.level_of("A") == 1


def test_benchmark_event_after_attempts_does_not_retroactively_qualify():
    evs = bench_attempts()[:-1]  # attempts only
    evs.append({"type": "benchmark", "session": 2, "conditions_ok": True, "held_out": True})
    evs.append({"type": "raise", "skill": "A", "session": 2})
    st, v = fold(evs)
    assert laws(v) == ["L1"]


# --- L10 / L8 / L0 --------------------------------------------------------

def test_confident_wrong_needs_recorded_confidence():
    base = {"type": "mistake_open", "id": "m1", "skill": "A", "session": 1,
            "setting": "kitchen", "confident_wrong": True}
    st, v = fold([base])
    assert laws(v) == ["L10"]
    assert "m1" not in st.mistakes
    st, v = fold([{**base, "confidence": 0.5}])
    assert laws(v) == ["L10"]
    st, v = fold([{**base, "confidence": 0.9}])
    assert v == []
    assert "m1" in st.mistakes


def test_duplicate_mistake_open_rejected():
    st, v = fold([OPEN, OPEN])
    assert laws(v) == ["L8"]


def test_malformed_events():
    st, v = fold([{"type": "attempt", "skill": "A", "correct": True}])  # no session
    assert laws(v) == ["L0"]
    st, v = fold([{"type": "teleport", "session": 1}])
    assert laws(v) == ["L0"]
    st, v = fold([{"type": "attempt", "skill": "A", "session": 1}])  # no 'correct'
    assert laws(v) == ["L0"]
    st, v = fold(["not an object"])
    assert laws(v) == ["L0"]


# --- L11: the visualization step -----------------------------------------

def viz(skill="A", session=1, **kw):
    return {"type": "visualize", "skill": skill, "session": session, **kw}


def test_visualize_before_second_failure_rejected():
    st, v = fold([att(correct=False), att(), viz()])
    assert laws(v) == ["L11"]
    assert ("A", 1) not in st.visualized


def test_visualize_with_no_failures_rejected():
    st, v = fold([viz()])
    assert laws(v) == ["L11"]
    assert st.visualized == set()


def test_visualize_after_two_failures_lands():
    st, v = fold([att(correct=False), att(correct=False), viz(form="diagram")])
    assert v == []
    assert ("A", 1) in st.visualized
    assert st.failed[("A", 1)] == 2


def test_visualize_trigger_is_per_skill_and_session():
    # Two failures on A in session 1 arm neither B in session 1 nor
    # A in session 2.
    evs = [att("A", 1, correct=False), att("A", 1, correct=False),
           viz("B", 1), viz("A", 2)]
    st, v = fold(evs)
    assert laws(v) == ["L11", "L11"]
    assert st.visualized == set()


def test_repeat_visualize_is_lawful():
    evs = [att(correct=False), att(correct=False), viz(), viz(form="simulation")]
    st, v = fold(evs)
    assert v == []
    assert st.visualized == {("A", 1)}


def test_visualize_resets_the_hint_ladder():
    evs = [att(correct=False), att(correct=False),
           {"type": "hint", "skill": "A", "session": 1, "rung": 1},
           {"type": "hint", "skill": "A", "session": 1, "rung": 2},
           viz(),
           {"type": "hint", "skill": "A", "session": 1, "rung": 1}]
    st, v = fold(evs)
    assert v == []
    assert st.last_rung[("A", 1)] == 1


def test_post_visualize_attempts_qualify_only_when_fresh():
    base = [att(correct=False), att(correct=False), viz()]
    # Re-asks of the shown question: correct, but not fresh — no
    # evidence, so the raise is rejected.
    evs = base + [att(), att(unprompted=False),
                  {"type": "raise", "skill": "A", "session": 1}]
    st, v = fold(evs)
    assert laws(v) == ["L1"]
    assert st.level_of("A") == 0
    # The fresh set earns it.
    evs2 = base + [att(fresh=True), att(unprompted=False, fresh=True),
                   {"type": "raise", "skill": "A", "session": 1}]
    st2, v2 = fold(evs2)
    assert v2 == []
    assert st2.level_of("A") == 1


def test_visualize_is_not_a_teach_and_keeps_prior_evidence():
    # A correct attempt before the visualization still counts, and a
    # fresh attempt after it qualifies in the same session — a teach
    # would have disqualified the whole session.
    evs = [att(), att(correct=False), att(correct=False), viz(),
           att(unprompted=False, fresh=True),
           {"type": "raise", "skill": "A", "session": 1}]
    st, v = fold(evs)
    assert v == []
    assert st.level_of("A") == 1


def test_fresh_attempts_before_any_visualize_qualify_normally():
    evs = earn([], session=1)
    evs[0]["fresh"] = True
    evs.append({"type": "raise", "skill": "A", "session": 1})
    st, v = fold(evs)
    assert v == []
    assert st.level_of("A") == 1


def test_visualize_form_must_be_a_string():
    st, v = fold([att(correct=False), att(correct=False), viz(form=3)])
    assert laws(v) == ["L0"]
    assert ("A", 1) not in st.visualized
