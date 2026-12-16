# LAWS — the tutor system's invariants

The laws of the Socratic tutor system (skill `socratic-tutor` v2.2), stated
precisely enough to be checked by machine. Two implementations of these laws
exist and must agree:

- `model/Tutor.dfy` — a Dafny model of the event fold, with the safety
  theorems proved (the fold, applied to *any* event log, can only produce
  states satisfying the state invariants I1–I6).
- `tutor_check/` — a Python validator that folds a real workspace's
  `events.jsonl` with the same semantics and reports every event that the
  fold would have to reject, plus the file-level laws (L5, L6, L8, L9).

An accepted law is never deleted or weakened. Changing a law means changing
this file first, in the open, then both implementations.

## The event model

A topic workspace carries `events.jsonl`: one JSON object per line, appended
by the tutor at the time the thing happens (never reconstructed later).
Fields common to all events: `type`, `session` (positive integer, the
learning-record number of the session). Event types:

| type           | extra fields |
|----------------|--------------|
| `attempt`      | `skill`, `correct` (bool), `unprompted` (bool), `edge` (bool, default false), `fresh` (bool, default false), `confidence` (0.0–1.0, optional) |
| `teach`        | `skill` — a direct explanation of the skill was given |
| `hint`         | `skill`, `rung` (1–3) |
| `visualize`    | `skill`, `form` (string, optional — the visualization's form, for the record; the fold ignores it) — an interactive visualization of the concept was shown |
| `raise`        | `skill` — a recorded decision to raise the skill's level by 1 |
| `lower`        | `skill` — a recorded decision to lower the skill's level by 1 |
| `mistake_open` | `id`, `skill`, `setting` (surface setting of the original miss), `confident_wrong` (bool), `confidence` (optional) |
| `retest`       | `id`, `setting`, `outcome` (`caught` \| `hint` \| `missed`) |
| `mistake_clear`| `id` |
| `benchmark`    | `conditions_ok` (bool), `held_out` (bool) — one per session, precedes that session's benchmark attempts |
| `attempt` (benchmark) | as `attempt`, plus `benchmark: true` |

Definitions that the prose skill left vague, fixed here:

- A **qualifying attempt** for skill S in session k is an `attempt` with
  `correct: true` such that no `teach` event for S occurs earlier in
  session k. (An attempt after being told the answer in the same session
  demonstrates following, not retrieval.) A qualifying attempt is
  **unprompted-qualifying** if additionally `unprompted: true`.
- Evidence is counted **per level step**: the qualifying attempts that
  justify a raise are those since the skill's previous `raise` event.
- A benchmark attempt qualifies only under a valid benchmark (L7).
- A **fresh attempt** is an `attempt` with `fresh: true`: it belongs to
  the new question set that follows a visualization (L11), as opposed
  to a re-ask of the question the learner was just shown.

## The laws

- **L1 (earned raises).** A `raise` of skill S is lawful only if, since
  S's previous `raise` (or the start of the log), the log contains at
  least 2 qualifying attempts for S, at least 1 of them
  unprompted-qualifying. A raise moves the level by exactly 1.
- **L2 (bounds and the level-5 bar).** Levels stay within 0–5. A raise
  to level 5 additionally requires a qualifying attempt with
  `edge: true` among the evidence counted for that step. `lower` is
  always lawful (it is the conservative direction) and moves by 1,
  never below 0.
- **L3 (mistake clearing).** A `mistake_clear` for mistake M is lawful
  only if the log contains an earlier `retest` of M with
  `outcome: caught`, in a session later than M's `mistake_open`, whose
  `setting` differs from the `setting` of M's `mistake_open` (the
  disguised-retest rule: same setting proves nothing about transfer).
- **L4 (hint ladder).** Within one (skill, session), `hint` rungs start
  at 1, never decrease, and rise by at most 1 per hint. A rung-3 hint
  (walkthrough) is lawful only after at least 2 `attempt` events for
  that skill in that session (the second-attempt rule).
- **L5 (first-try immutability).** `first-try.md` never changes after
  creation. Checked against `first-try.sha256`, a manifest holding the
  file's SHA-256 from creation, itself append-only (one line, written
  once).
- **L6 (no backlog).** `next.md` contains at most one exercise
  (at most one `## Exercise` heading).
- **L7 (benchmark validity).** A `benchmark` event with
  `conditions_ok: false` or `held_out: false` makes that session's
  benchmark attempts non-qualifying for L1, whatever their other
  fields. A session's benchmark attempts with no preceding `benchmark`
  event are likewise non-qualifying.
- **L8 (mistake log structure).** Every entry in `mistakes.md` carries
  the fields: date, task, quote, missed, confidence, hint, retest.
  When `events.jsonl` exists, every `mistake_open` has a corresponding
  entry (same `id`) and every entry has a `mistake_open`.
- **L9 (session records).** Every session number appearing in
  `events.jsonl` has a learning record
  `learning-records/NNNN-*.md` with the matching number.
- **L10 (confident-wrong needs confidence).** A `mistake_open` with
  `confident_wrong: true` is lawful only if it records
  `confidence >= 0.7` (the threshold for "confident" in this system).
- **L11 (the visualization step).** A `visualize` event for skill S in
  session k — the tutor shows an interactive visualization of the
  concept instead of telling — is lawful only after at least 2
  incorrect `attempt` events for S in session k (the second-failure
  rule: a visualization is earned by trying, never a first resort).
  A visualization is not a `teach`: it does not enter the taught set,
  so it does not by itself disqualify later attempts. Two consequences
  bind the rest of the session for (S, k):
  - *Fresh questions only.* After a `visualize` for (S, k), an
    `attempt` for S in session k counts as qualifying only if it is a
    fresh attempt (`fresh: true`) — it belongs to the new question set
    the visualization is followed by, not to a re-ask of the question
    that was just shown. Attempts recorded before the `visualize` are
    unaffected.
  - *The ladder restarts.* A lawful `visualize` resets the (S, k) hint
    ladder to rung 0: hints on the fresh questions climb from rung 1
    again.
  A repeat `visualize` for the same (S, k) is lawful whenever the
  trigger still holds — and it always does once it has held, because
  the fold's failure counts never decrease.

## The proved invariants (Dafny)

The Dafny fold applies events with rejection semantics: an event that
would break L1–L4, L10 or L11 leaves the state unchanged (except
always-safe bookkeeping). For any event log whatsoever, the folded
state satisfies:

- **I1.** For every skill S: `2 * level[S] <= totalQualifying[S]` —
  every level in force was paid for with at least two qualifying
  attempts per step.
- **I2.** Every cleared mistake carries a witness: a retest session
  later than the open session, in a different setting, recorded in the
  state at clearing time.
- **I3.** For every (skill, session): the last hint rung is at most 3,
  and if it is 3, at least 2 attempts for that skill in that session
  precede it.
- **I4.** The first-try content of the state equals the initial
  first-try content — no transition mutates it.
- **I5.** Every level is within 0–5.
- **I6.** For every (skill, session) in the state's visualized set,
  the recorded failed-attempt count for that pair is at least 2 — no
  visualization was ever granted before the second failure.

What the proofs do *not* cover: whether the events themselves honestly
record what happened in a session (that is the tutor's discipline, and
the learning records are the human-auditable trail), and whether the
pedagogy works (that is empirical — the trial). The proofs cover the
bookkeeping: given the log, the levels, clearings, and hint sequences
the system reports are exactly the ones its own laws permit.
