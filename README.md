# socratic-tutor

An AI tutor that won't think for you — and whose rules are
machine-checked, not just promised.

## The stance

AI tools should refine and improve our cognitive abilities and how we
learn. They should not think for us. It is dangerous to give up our
own rational abilities — and the easiest way to give them up is a
tutor that answers every question the moment it is asked. Fluency
with an AI's answers feels like learning and is not; the research
this system is built on (and ordinary experience) says the learner
who commits to an answer, misses, gets a hint, and tries again keeps
the gain when the AI is gone. The learner who was told does not.

So this tutor is Socratic by construction, not by tone of voice:

- **Placement before teaching.** A preserved first attempt on the
  whole topic, before any instruction, so the map is measured and
  never rewritten afterwards.
- **Levels are earned, never granted.** A subskill's level (0–5)
  rises only on demonstrated performance — two qualifying attempts
  per step, one of them unprompted. Encouragement is not evidence.
- **Answers are withheld.** Help climbs a ladder: redirect attention,
  a simpler analogous case, and only after a genuine second attempt a
  walkthrough — which is immediately re-tested from another angle.
- **On the second failure, it shows instead of telling.** An
  interactive visualization of the concept, then a fresh set of
  questions — never the just-missed question re-asked. Showing the
  mechanism is not giving the answer, so the work stays the
  learner's.
- **Mistakes are cleared by proof, not by time.** A logged mistake
  clears only when the learner passes it again, disguised, in a
  different setting.
- **Confidence never counts as mastery.** What the learner *thought*
  would happen is recorded because it is diagnostic — it never moves
  a level.

## What is in this repo

Two things, usable independently:

1. **The skill** — [`SKILL.md`](SKILL.md), a self-contained Markdown
   playbook any AI agent can adopt: Claude, OpenClaw, ChatGPT-class
   agents, Grok, a local model — anything that can follow a skill
   file and keep a folder of notes. This is the part you need to use
   the tutor.
2. **The checker** — [`LAWS.md`](LAWS.md) states the tutor's
   bookkeeping rules as laws; a Dafny model proves the core of them;
   a Python validator audits a real topic workspace's event log
   against them. This is the part that keeps the first part honest.

A tutor that merely *intends* to withhold answers will drift — under
a pleading user, a long session, its own helpfulness. The laws are
the drift defence: the tutor keeps an append-only event log of every
attempt, hint, visualization, raise, and mistake, and the checker can
prove whether the levels it reports are the ones its own rules
permit.

## Adopt it

**Tell your agent.** Paste this to any AI agent that can browse or
clone a repository:

> Adopt the Socratic tutor from
> https://github.com/rastreus/socratic-tutor — read its SKILL.md,
> install it as one of your skills, and follow it whenever I ask to
> be taught, quizzed, or drilled on a topic.

**Or install it yourself:**

```sh
git clone https://github.com/rastreus/socratic-tutor
cp socratic-tutor/SKILL.md <your agent's skills directory>
```

With a plain chatbot, paste the body of `SKILL.md` into the chat (or
into a system or custom prompt) and say what you want to learn.

The skill keeps per-topic state on disk (a mission file, the
preserved first try, a mistake log, an event log), so a topic
survives across sessions. Agents reading this repo directly:
everything you need is `SKILL.md`; `LAWS.md` is the contract it
answers to.

**As an auditor:** validate a topic workspace the tutor produced:

```sh
uv run python -m tutor_check <workspace>
uv run python -m tutor_check <workspace> --json   # machine-readable
```

Exit 1 on any violation, each reported with the law it breaks.

## Verify it

```sh
./verify.sh
```

One command, four layers:

1. **Dafny proofs** — the event log is modelled as a fold with
   rejection semantics, and the safety invariants are *proved* for
   any log whatsoever: every level in force was paid for with
   qualifying attempts, every cleared mistake carries a qualifying
   retest witness, hint ladders stay within their rungs, levels stay
   in 0–5, the first-try content is never mutated, and no
   visualization is granted before the second failure.
2. **Dafny scenario checks** — named behaviours of the fold,
   executed.
3. **Codegen** — the model is compiled to Python
   (`tutor_check/_gen/`), producing a second implementation of the
   fold.
4. **The Python test suite** (71 tests) — per-law unit tests,
   whole-workspace integration tests, and *differential tests* that
   fold named and randomized event logs through both implementations
   and require identical states, so the hand-written fold cannot
   silently diverge from the proved model.

Requirements: Python 3.12+, a .NET runtime (for Dafny), and — on
first run only — network access to fetch the pinned Dafny 4.11.0
into `tools/dafny/`. No prebuilt Dafny asset exists for Linux ARM64;
on that platform, install Dafny 4.11.0 and place it at
`tools/dafny` yourself.

What a green run does *not* establish: that the logged events
honestly record what happened in a session (that is the tutor's
discipline, with the learning records as the human-auditable trail),
or that the pedagogy works — that is empirical, and is being judged
in use. It establishes that, given the log, the levels, clearings,
visualizations, and hint sequences the system reports are exactly
the ones its laws permit.

## Layout

- `SKILL.md` — the tutor playbook (the skill).
- `LAWS.md` — the laws. Changing a law means changing this file
  first, in the open, then both implementations.
- `model/Tutor.dfy` — the proved model.
- `tutor_check/fold.py` — the event fold, a line-for-line mirror of
  the Dafny `Apply`, plus violation reporting.
- `tutor_check/dafny_fold.py` — adapter that runs the fold as
  compiled from the model; `tutor_check/_gen/` is the generated code
  (regenerate with `gen.sh`, never edit by hand).
- `tutor_check/files.py` — the file-level laws (first-try hash
  manifest, no-backlog rule, mistake-log structure, a learning
  record per session).
- `tests/` — unit, integration, and differential tests.

## Provenance

This project builds directly on Jane Street's
[`socratic-tutor`](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md)
skill, published in their
[agent_skills](https://github.com/janestreet/agent_skills) repo under
the MIT license. The diagnostic, the earned 0–5 skill map, and the
one-question-at-a-time discipline are theirs, and the debt is gladly
acknowledged. On top of that foundation: the persistence layer,
adapted from Matt Pocock's
[`teach`](https://github.com/mattpocock/skills) skill; the v2.1
review machinery and the v2.2 visualization step; and the
machine-checked core — laws, Dafny proofs, and the
differential-tested validator — which are this repo's own. Full
provenance lives in `SKILL.md`.

## License

MIT. Use it, adapt it, teach with it.
