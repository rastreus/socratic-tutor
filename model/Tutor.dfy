// Tutor.dfy — the Dafny core of the Socratic tutor system (skill v2.2).
//
// The laws are stated in ../LAWS.md. This file models the tutor's event
// log as a fold: Apply processes one event with rejection semantics (an
// event that would break L1-L4, L10 or L11 leaves the state unchanged,
// except always-safe bookkeeping), and Replay folds a whole log. The
// theorems prove that for ANY log, the resulting state satisfies
// invariants I1-I6: levels are paid for with qualifying attempts,
// cleared mistakes carry a qualifying-retest witness, hint ladders are
// respected, levels stay in bounds, the first-try content is never
// mutated, and no visualization is granted before the second failure.
//
// Verify:  dafny verify Tutor.dfy
// Run the scenario checks:  dafny run Tutor.dfy

datatype Outcome = Caught | Hinted | Missed

datatype Ev =
  | Attempt(skill: string, session: nat, correct: bool, unprompted: bool,
            edge: bool, benchmark: bool, isFresh: bool)
  | Teach(skill: string, session: nat)
  | HintEv(skill: string, session: nat, rung: nat)
  | Visualize(skill: string, session: nat)
  | Raise(skill: string, session: nat)
  | Lower(skill: string, session: nat)
  | MistakeOpen(id: string, skill: string, session: nat, setting: string,
                confidentWrong: bool, hasConf: bool, confHigh: bool)
  | Retest(id: string, session: nat, setting: string, outcome: Outcome)
  | MistakeClear(id: string, session: nat)
  | Benchmark(session: nat, valid: bool)

datatype MInfo = MInfo(
  skill: string,
  openSession: nat,
  setting: string,
  cleared: bool,
  hasWitness: bool,
  witSession: nat,
  witSetting: string
)

datatype State = State(
  level: map<string, nat>,
  qual: map<string, nat>,            // qualifying attempts since last raise
  unpromptedQual: map<string, nat>,  // unprompted qualifying, same window
  edgeQual: map<string, bool>,       // edge qualifying attempt, same window
  totalQual: map<string, nat>,       // qualifying attempts, all time
  taught: set<(string, nat)>,        // (skill, session) directly taught
  benchSeen: set<nat>,
  benchValid: map<nat, bool>,
  attempts: map<(string, nat), nat>,
  lastRung: map<(string, nat), nat>,
  mistakes: map<string, MInfo>,
  failed: map<(string, nat), nat>,   // incorrect attempts per (skill, session)
  visualized: set<(string, nat)>,    // (skill, session) shown a visualization
  firstTry: string
)

function Level(s: State, sk: string): nat
  { if sk in s.level then s.level[sk] else 0 }

function Qual(s: State, sk: string): nat
  { if sk in s.qual then s.qual[sk] else 0 }

function UQual(s: State, sk: string): nat
  { if sk in s.unpromptedQual then s.unpromptedQual[sk] else 0 }

function TQual(s: State, sk: string): nat
  { if sk in s.totalQual then s.totalQual[sk] else 0 }

function EdgeQ(s: State, sk: string): bool
  { if sk in s.edgeQual then s.edgeQual[sk] else false }

function Att(s: State, k: (string, nat)): nat
  { if k in s.attempts then s.attempts[k] else 0 }

function Rung(s: State, k: (string, nat)): nat
  { if k in s.lastRung then s.lastRung[k] else 0 }

function Failed(s: State, k: (string, nat)): nat
  { if k in s.failed then s.failed[k] else 0 }

function BenchOK(s: State, ss: nat): bool
  { ss in s.benchSeen && ss in s.benchValid && s.benchValid[ss] }

// An attempt qualifies when it is correct, the skill was not directly
// taught earlier in the same session, and — for benchmark attempts —
// the session's benchmark was valid (L7). After a visualization, only
// a fresh attempt (one from the new question set) qualifies (L11).
predicate Qualifying(s: State, e: Ev)
  requires e.Attempt?
{
  e.correct &&
  (e.skill, e.session) !in s.taught &&
  (!e.benchmark || BenchOK(s, e.session)) &&
  ((e.skill, e.session) !in s.visualized || e.isFresh)
}

function Init(firstTry: string): State {
  State(map[], map[], map[], map[], map[], {}, {}, map[], map[], map[],
        map[], map[], {}, firstTry)
}

function Apply(s: State, e: Ev): State {
  match e
  case Attempt(sk, ss, correct, unprompted, edge, bench, fr) =>
    var s1 := s.(attempts := s.attempts[(sk, ss) := Att(s, (sk, ss)) + 1],
                 failed := if correct then s.failed
                           else s.failed[(sk, ss) := Failed(s, (sk, ss)) + 1]);
    if Qualifying(s, e) then
      s1.(qual := s1.qual[sk := Qual(s1, sk) + 1],
          totalQual := s1.totalQual[sk := TQual(s1, sk) + 1],
          unpromptedQual := if unprompted
                            then s1.unpromptedQual[sk := UQual(s1, sk) + 1]
                            else s1.unpromptedQual,
          edgeQual := if edge then s1.edgeQual[sk := true]
                      else s1.edgeQual)
    else
      s1
  case Visualize(sk, ss) =>
    // L11: lawful only after the second failure in this session. A
    // lawful visualization restarts the (skill, session) hint ladder;
    // the fresh-questions gate lives in Qualifying.
    if Failed(s, (sk, ss)) >= 2
    then s.(visualized := s.visualized + {(sk, ss)},
            lastRung := s.lastRung[(sk, ss) := 0])
    else s
  case Teach(sk, ss) =>
    s.(taught := s.taught + {(sk, ss)})
  case Benchmark(ss, valid) =>
    s.(benchSeen := s.benchSeen + {ss},
       benchValid := s.benchValid[ss := valid])
  case HintEv(sk, ss, r) =>
    var cur := Rung(s, (sk, ss));
    if 1 <= r <= 3 && (r == cur || r == cur + 1) &&
       (r < 3 || Att(s, (sk, ss)) >= 2)
    then s.(lastRung := s.lastRung[(sk, ss) := r])
    else s
  case Raise(sk, ss) =>
    if Qual(s, sk) >= 2 && UQual(s, sk) >= 1 && Level(s, sk) < 5 &&
       (Level(s, sk) + 1 < 5 || EdgeQ(s, sk))
    then s.(level := s.level[sk := Level(s, sk) + 1],
            qual := s.qual[sk := 0],
            unpromptedQual := s.unpromptedQual[sk := 0],
            edgeQual := s.edgeQual[sk := false])
    else s
  case Lower(sk, ss) =>
    if Level(s, sk) > 0
    then s.(level := s.level[sk := Level(s, sk) - 1])
    else s
  case MistakeOpen(id, sk, ss, setting, cw, hasConf, confHigh) =>
    if id !in s.mistakes && (!cw || (hasConf && confHigh))
    then s.(mistakes := s.mistakes[id := MInfo(sk, ss, setting, false,
                                               false, 0, "")])
    else s
  case Retest(id, ss, setting, outcome) =>
    if id in s.mistakes && !s.mistakes[id].cleared &&
       outcome == Caught && ss > s.mistakes[id].openSession &&
       setting != s.mistakes[id].setting
    then var m := s.mistakes[id];
         s.(mistakes := s.mistakes[id := m.(hasWitness := true,
                                            witSession := ss,
                                            witSetting := setting)])
    else s
  case MistakeClear(id, ss) =>
    if id in s.mistakes && s.mistakes[id].hasWitness &&
       !s.mistakes[id].cleared
    then var m := s.mistakes[id];
         s.(mistakes := s.mistakes[id := m.(cleared := true)])
    else s
}

function Replay(log: seq<Ev>, s: State): State
  decreases |log|
{
  if log == [] then s
  else Replay(log[1..], Apply(s, log[0]))
}

// The state invariant: I1 (in its inductive, strengthened form), I2, I3,
// I5. I4 (first-try immutability) is stated against the initial state
// and proved alongside.
ghost predicate Inv(s: State) {
  (forall sk :: Level(s, sk) <= 5) &&
  (forall sk :: 2 * Level(s, sk) + Qual(s, sk) <= TQual(s, sk)) &&
  (forall k :: Rung(s, k) <= 3 && (Rung(s, k) == 3 ==> Att(s, k) >= 2)) &&
  (forall id :: id in s.mistakes ==>
      (s.mistakes[id].hasWitness ==>
         s.mistakes[id].witSession > s.mistakes[id].openSession &&
         s.mistakes[id].witSetting != s.mistakes[id].setting) &&
      (s.mistakes[id].cleared ==> s.mistakes[id].hasWitness)) &&
  (forall k :: k in s.visualized ==> Failed(s, k) >= 2)
}

lemma InitInv(ft: string)
  ensures Inv(Init(ft))
{
}

lemma ApplyFirstTry(s: State, e: Ev)
  ensures Apply(s, e).firstTry == s.firstTry
{
}

lemma ApplyPreservesInv(s: State, e: Ev)
  requires Inv(s)
  ensures Inv(Apply(s, e))
{
  match e {
    case Attempt(sk, ss, correct, unprompted, edge, bench, fr) =>
      var s1 := s.(attempts := s.attempts[(sk, ss) := Att(s, (sk, ss)) + 1],
                   failed := if correct then s.failed
                             else s.failed[(sk, ss) := Failed(s, (sk, ss)) + 1]);
      if Qualifying(s, e) {
        var s2 := s1.(qual := s1.qual[sk := Qual(s1, sk) + 1],
                      totalQual := s1.totalQual[sk := TQual(s1, sk) + 1],
                      unpromptedQual := if unprompted
                                        then s1.unpromptedQual[sk := UQual(s1, sk) + 1]
                                        else s1.unpromptedQual,
                      edgeQual := if edge then s1.edgeQual[sk := true]
                                  else s1.edgeQual);
        assert Apply(s, e) == s2;
        assert forall sk' :: Level(s2, sk') == Level(s, sk');
        assert forall sk' :: sk' != sk ==>
          Qual(s2, sk') == Qual(s, sk') && TQual(s2, sk') == TQual(s, sk');
        assert Qual(s2, sk) == Qual(s, sk) + 1;
        assert TQual(s2, sk) == TQual(s, sk) + 1;
        assert forall k :: k != (sk, ss) ==> Att(s2, k) == Att(s, k);
        assert Att(s2, (sk, ss)) == Att(s, (sk, ss)) + 1;
        assert s2.mistakes == s.mistakes;
        assert s2.lastRung == s.lastRung;
        assert forall k :: Rung(s2, k) == Rung(s, k);
        assert forall id :: id in s2.mistakes ==>
          s2.mistakes[id] == s.mistakes[id];
        assert s2.visualized == s.visualized;
        assert forall k :: k != (sk, ss) ==> Failed(s2, k) == Failed(s, k);
        assert Failed(s2, (sk, ss)) >= Failed(s, (sk, ss));
        assert forall k :: Failed(s2, k) >= Failed(s, k);
        assert forall k :: k in s2.visualized ==> Failed(s2, k) >= 2;
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s1;
        assert forall sk' :: Level(s1, sk') == Level(s, sk') &&
                             Qual(s1, sk') == Qual(s, sk') &&
                             TQual(s1, sk') == TQual(s, sk');
        assert forall k :: k != (sk, ss) ==> Att(s1, k) == Att(s, k);
        assert Att(s1, (sk, ss)) == Att(s, (sk, ss)) + 1;
        assert s1.mistakes == s.mistakes;
        assert s1.lastRung == s.lastRung;
        assert forall k :: Rung(s1, k) == Rung(s, k);
        assert forall id :: id in s1.mistakes ==>
          s1.mistakes[id] == s.mistakes[id];
        assert s1.visualized == s.visualized;
        assert forall k :: k != (sk, ss) ==> Failed(s1, k) == Failed(s, k);
        assert Failed(s1, (sk, ss)) >= Failed(s, (sk, ss));
        assert forall k :: Failed(s1, k) >= Failed(s, k);
        assert forall k :: k in s1.visualized ==> Failed(s1, k) >= 2;
        assert Inv(s1);
      }
      assert Inv(Apply(s, e));
    case Teach(sk, ss) =>
      assert forall sk' :: Level(Apply(s, e), sk') == Level(s, sk') &&
                           Qual(Apply(s, e), sk') == Qual(s, sk') &&
                           TQual(Apply(s, e), sk') == TQual(s, sk');
      assert forall k :: Rung(Apply(s, e), k) == Rung(s, k) &&
                         Att(Apply(s, e), k) == Att(s, k);
      assert Apply(s, e).mistakes == s.mistakes;
      assert Apply(s, e).failed == s.failed &&
             Apply(s, e).visualized == s.visualized;
      assert Inv(Apply(s, e));
    case Visualize(sk, ss) =>
      if Failed(s, (sk, ss)) >= 2 {
        var s2 := s.(visualized := s.visualized + {(sk, ss)},
                     lastRung := s.lastRung[(sk, ss) := 0]);
        assert Apply(s, e) == s2;
        assert s2.failed == s.failed;
        assert forall k :: k in s2.visualized ==> Failed(s2, k) >= 2;
        assert forall sk' :: Level(s2, sk') == Level(s, sk') &&
                             Qual(s2, sk') == Qual(s, sk') &&
                             TQual(s2, sk') == TQual(s, sk');
        assert forall k :: k != (sk, ss) ==> Rung(s2, k) == Rung(s, k) &&
                                             Att(s2, k) == Att(s, k);
        assert Rung(s2, (sk, ss)) == 0;
        assert Att(s2, (sk, ss)) == Att(s, (sk, ss));
        assert s2.mistakes == s.mistakes;
        assert forall id :: id in s2.mistakes ==>
          s2.mistakes[id] == s.mistakes[id];
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
      assert Inv(Apply(s, e));
    case Benchmark(ss, valid) =>
      assert forall sk' :: Level(Apply(s, e), sk') == Level(s, sk') &&
                           Qual(Apply(s, e), sk') == Qual(s, sk') &&
                           TQual(Apply(s, e), sk') == TQual(s, sk');
      assert forall k :: Rung(Apply(s, e), k) == Rung(s, k) &&
                         Att(Apply(s, e), k) == Att(s, k);
      assert Apply(s, e).mistakes == s.mistakes;
      assert Apply(s, e).failed == s.failed &&
             Apply(s, e).visualized == s.visualized;
      assert Inv(Apply(s, e));
    case HintEv(sk, ss, r) =>
      var cur := Rung(s, (sk, ss));
      if 1 <= r <= 3 && (r == cur || r == cur + 1) &&
         (r < 3 || Att(s, (sk, ss)) >= 2) {
        var s2 := s.(lastRung := s.lastRung[(sk, ss) := r]);
        assert Apply(s, e) == s2;
        assert forall k :: k != (sk, ss) ==> Rung(s2, k) == Rung(s, k) &&
                                             Att(s2, k) == Att(s, k);
        assert Rung(s2, (sk, ss)) == r;
        assert Att(s2, (sk, ss)) == Att(s, (sk, ss));
        assert s2.level == s.level && s2.qual == s.qual &&
               s2.totalQual == s.totalQual && s2.mistakes == s.mistakes;
        assert forall sk' :: Level(s2, sk') == Level(s, sk') &&
                             Qual(s2, sk') == Qual(s, sk') &&
                             TQual(s2, sk') == TQual(s, sk');
        assert forall id :: id in s2.mistakes ==>
          s2.mistakes[id] == s.mistakes[id];
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
    case Raise(sk, ss) =>
      if Qual(s, sk) >= 2 && UQual(s, sk) >= 1 && Level(s, sk) < 5 &&
         (Level(s, sk) + 1 < 5 || EdgeQ(s, sk)) {
        var s2 := s.(level := s.level[sk := Level(s, sk) + 1],
                     qual := s.qual[sk := 0],
                     unpromptedQual := s.unpromptedQual[sk := 0],
                     edgeQual := s.edgeQual[sk := false]);
        assert Apply(s, e) == s2;
        assert forall sk' :: sk' != sk ==>
          Level(s2, sk') == Level(s, sk') && Qual(s2, sk') == Qual(s, sk') &&
          TQual(s2, sk') == TQual(s, sk');
        assert Level(s2, sk) == Level(s, sk) + 1;
        assert Qual(s2, sk) == 0;
        assert TQual(s2, sk) == TQual(s, sk);
        assert s2.attempts == s.attempts && s2.lastRung == s.lastRung &&
               s2.mistakes == s.mistakes;
        assert forall k :: Rung(s2, k) == Rung(s, k) &&
                           Att(s2, k) == Att(s, k);
        assert forall id :: id in s2.mistakes ==>
          s2.mistakes[id] == s.mistakes[id];
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
    case Lower(sk, ss) =>
      if Level(s, sk) > 0 {
        var s2 := s.(level := s.level[sk := Level(s, sk) - 1]);
        assert Apply(s, e) == s2;
        assert forall sk' :: sk' != sk ==>
          Level(s2, sk') == Level(s, sk');
        assert Level(s2, sk) == Level(s, sk) - 1;
        assert s2.qual == s.qual && s2.totalQual == s.totalQual &&
               s2.attempts == s.attempts && s2.lastRung == s.lastRung &&
               s2.mistakes == s.mistakes;
        assert forall sk' :: Qual(s2, sk') == Qual(s, sk') &&
                             TQual(s2, sk') == TQual(s, sk');
        assert forall k :: Rung(s2, k) == Rung(s, k) &&
                           Att(s2, k) == Att(s, k);
        assert forall id :: id in s2.mistakes ==>
          s2.mistakes[id] == s.mistakes[id];
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
    case MistakeOpen(id, sk, ss, setting, cw, hasConf, confHigh) =>
      if id !in s.mistakes && (!cw || (hasConf && confHigh)) {
        var s2 := s.(mistakes := s.mistakes[id := MInfo(sk, ss, setting,
                                                        false, false, 0, "")]);
        assert Apply(s, e) == s2;
        assert forall id' :: id' != id && id' in s2.mistakes ==>
          s2.mistakes[id'] == s.mistakes[id'];
        assert s2.mistakes[id].cleared == false;
        assert s2.level == s.level && s2.qual == s.qual &&
               s2.totalQual == s.totalQual && s2.attempts == s.attempts &&
               s2.lastRung == s.lastRung;
        assert forall sk' :: Level(s2, sk') == Level(s, sk') &&
                             Qual(s2, sk') == Qual(s, sk') &&
                             TQual(s2, sk') == TQual(s, sk');
        assert forall k :: Rung(s2, k) == Rung(s, k) &&
                           Att(s2, k) == Att(s, k);
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
    case Retest(id, ss, setting, outcome) =>
      if id in s.mistakes && !s.mistakes[id].cleared &&
         outcome == Caught && ss > s.mistakes[id].openSession &&
         setting != s.mistakes[id].setting {
        var m := s.mistakes[id];
        var s2 := s.(mistakes := s.mistakes[id := m.(hasWitness := true,
                                                     witSession := ss,
                                                     witSetting := setting)]);
        assert Apply(s, e) == s2;
        assert forall id' :: id' != id && id' in s2.mistakes ==>
          s2.mistakes[id'] == s.mistakes[id'];
        assert s2.mistakes[id].cleared == s.mistakes[id].cleared;
        assert s2.level == s.level && s2.qual == s.qual &&
               s2.totalQual == s.totalQual && s2.attempts == s.attempts &&
               s2.lastRung == s.lastRung;
        assert forall sk' :: Level(s2, sk') == Level(s, sk') &&
                             Qual(s2, sk') == Qual(s, sk') &&
                             TQual(s2, sk') == TQual(s, sk');
        assert forall k :: Rung(s2, k) == Rung(s, k) &&
                           Att(s2, k) == Att(s, k);
        assert s2.mistakes[id].hasWitness;
        assert s2.mistakes[id].witSession == ss;
        assert s2.mistakes[id].witSetting == setting;
        assert s2.mistakes[id].openSession == s.mistakes[id].openSession;
        assert s2.mistakes[id].setting == s.mistakes[id].setting;
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
    case MistakeClear(id, ss) =>
      if id in s.mistakes && s.mistakes[id].hasWitness &&
         !s.mistakes[id].cleared {
        var m := s.mistakes[id];
        var s2 := s.(mistakes := s.mistakes[id := m.(cleared := true)]);
        assert Apply(s, e) == s2;
        assert forall id' :: id' != id && id' in s2.mistakes ==>
          s2.mistakes[id'] == s.mistakes[id'];
        assert s2.mistakes[id].hasWitness == s.mistakes[id].hasWitness;
        assert s2.mistakes[id].witSession == s.mistakes[id].witSession;
        assert s2.mistakes[id].witSetting == s.mistakes[id].witSetting;
        assert s2.mistakes[id].openSession == s.mistakes[id].openSession;
        assert s2.mistakes[id].setting == s.mistakes[id].setting;
        assert s2.level == s.level && s2.qual == s.qual &&
               s2.totalQual == s.totalQual && s2.attempts == s.attempts &&
               s2.lastRung == s.lastRung;
        assert forall sk' :: Level(s2, sk') == Level(s, sk') &&
                             Qual(s2, sk') == Qual(s, sk') &&
                             TQual(s2, sk') == TQual(s, sk');
        assert forall k :: Rung(s2, k) == Rung(s, k) &&
                           Att(s2, k) == Att(s, k);
        assert Inv(s2);
      } else {
        assert Apply(s, e) == s;
      }
      assert Inv(Apply(s, e));
  }
}

// The main theorem: any log, folded from a fresh state, lands in a
// state satisfying I1-I3 and I5, with the first-try content intact (I4).
lemma ReplaySound(log: seq<Ev>, ft: string)
  ensures Inv(Replay(log, Init(ft)))
  ensures Replay(log, Init(ft)).firstTry == ft
{
  ReplayInv(log, Init(ft));
}

lemma ReplayInv(log: seq<Ev>, s: State)
  requires Inv(s)
  ensures Inv(Replay(log, s))
  ensures Replay(log, s).firstTry == s.firstTry
  decreases |log|
{
  if log == [] {
  } else {
    ApplyPreservesInv(s, log[0]);
    ApplyFirstTry(s, log[0]);
    ReplayInv(log[1..], Apply(s, log[0]));
  }
}

// Scenario checks — executed by `dafny run`. Each assert is a named
// behaviour of the fold; if a law's semantics ever change in the model,
// these fail loudly alongside the proofs.
method Main() {
  var ft := "first-try-content";
  // A lawful raise: two qualifying attempts, one unprompted.
  var s := Replay([
      Attempt("A", 1, true, true, false, false, false),
      Attempt("A", 1, true, false, false, false, false),
      Raise("A", 1)
    ], Init(ft));
  assert Level(s, "A") == 1;

  // An unearned raise is rejected: only one qualifying attempt.
  var s2 := Replay([
      Attempt("A", 1, true, true, false, false, false),
      Raise("A", 1)
    ], Init(ft));
  assert Level(s2, "A") == 0;

  // An attempt after same-session teaching does not qualify.
  var s3 := Replay([
      Teach("A", 1),
      Attempt("A", 1, true, true, false, false, false),
      Attempt("A", 1, true, true, false, false, false),
      Raise("A", 1)
    ], Init(ft));
  assert Level(s3, "A") == 0;

  // Mistake clearing needs a caught retest in a different setting.
  var s4 := Replay([
      MistakeOpen("m1", "A", 1, "kitchen", false, false, false),
      Retest("m1", 2, "kitchen", Caught),
      MistakeClear("m1", 2)
    ], Init(ft));
  assert "m1" in s4.mistakes && !s4.mistakes["m1"].cleared;
  var s5 := Replay([
      MistakeOpen("m1", "A", 1, "kitchen", false, false, false),
      Retest("m1", 2, "garden", Caught),
      MistakeClear("m1", 2)
    ], Init(ft));
  assert "m1" in s5.mistakes && s5.mistakes["m1"].cleared;

  // The hint ladder cannot jump from rung 1 to rung 3.
  var s6 := Replay([
      Attempt("A", 1, false, false, false, false, false),
      Attempt("A", 1, false, false, false, false, false),
      HintEv("A", 1, 1),
      HintEv("A", 1, 3)
    ], Init(ft));
  assert Rung(s6, ("A", 1)) == 1;

  // A confident-wrong mistake without a recorded confidence is rejected.
  var s7 := Replay([
      MistakeOpen("m2", "A", 1, "kitchen", true, false, false)
    ], Init(ft));
  assert "m2" !in s7.mistakes;

  // A visualization before the second failure is rejected (L11).
  var s8 := Replay([
      Attempt("A", 1, false, false, false, false, false),
      Attempt("A", 1, true, true, false, false, false),
      Visualize("A", 1)
    ], Init(ft));
  assert ("A", 1) !in s8.visualized;

  // After two failures the visualization lands, and it restarts the
  // hint ladder: rung 1 is lawful again after the reset.
  var s9 := Replay([
      Attempt("A", 1, false, false, false, false, false),
      Attempt("A", 1, false, false, false, false, false),
      HintEv("A", 1, 1),
      HintEv("A", 1, 2),
      Visualize("A", 1),
      HintEv("A", 1, 1)
    ], Init(ft));
  assert ("A", 1) in s9.visualized;
  assert Rung(s9, ("A", 1)) == 1;

  // After a visualization, only fresh attempts qualify: re-asks of
  // the shown question earn nothing toward a raise.
  var s10 := Replay([
      Attempt("A", 1, false, false, false, false, false),
      Attempt("A", 1, false, false, false, false, false),
      Visualize("A", 1),
      Attempt("A", 1, true, true, false, false, false),
      Attempt("A", 1, true, false, false, false, false),
      Raise("A", 1)
    ], Init(ft));
  assert Level(s10, "A") == 0;

  // The fresh set earns the raise — which also shows a visualization
  // is not a teach: fresh attempts qualify in the same session.
  var s11 := Replay([
      Attempt("A", 1, false, false, false, false, false),
      Attempt("A", 1, false, false, false, false, false),
      Visualize("A", 1),
      Attempt("A", 1, true, true, false, false, true),
      Attempt("A", 1, true, false, false, false, true),
      Raise("A", 1)
    ], Init(ft));
  assert Level(s11, "A") == 1;

  print "all scenario checks passed\n";
}
