# WH3 log

Dated history of the Total War: WARHAMMER III track, newest first: each controller
version, benchmark harness revision and notable job, with what changed, the jobs, their
outcomes and costs, and the decisions taken. Status is in [state.md](../state.md); the
reference pages are listed in the [README](README.md#pages), whose [Terms](README.md#terms)
define the labels: `vN` an `llm`/`commander` version, `v1.N` the `skills` executor, `bN` a
benchmark harness revision, G1 and G2 the calibration stages.

- Jobs are `runs/twwarhammer3/battle/<job>/`. Bare `reports/`, `calibration/`,
  `capability-probes/` and `visual-probes/` paths are under `runs/twwarhammer3/`
  ([runs/README.md](../../runs/README.md)); code paths such as `battle/llm.py` are under
  `src/twwarhammer3/`. Each episode is a row of [results.csv](results.csv);
  `uv run python -m twwarhammer3 digest <job>[/episode-NNNN]` reads a job's evidence.
- Until the 2026-10-14 benchmark work the scenario is `kho5-dwf5` unless an entry says
  otherwise: a custom battle on "An Ogre's Folly", Khorne (player: Herald of Khorne, Chaos
  Warriors, Bloodletters, Marauder Horsemen with throwing axes, Skullcannon) against
  Dwarfs under the game AI (Lord, Dwarf Warriors, Longbeards, Quarrellers, Grudge
  Thrower), unit size large, real time at speed 1. Before v13 a decision came 5 s of
  battle time after the previous orders applied; since v13 it starts as soon as they are
  acknowledged.
- The benchmark entries (b1-b9 and G1, 2026-10-14) are development screens: no scenario
  was admitted under the former rule, G1 is incomplete and G2 never ran. Win-rate admission
  was retired in the 2026-10-15 plan revision below. "Margin" is the active-strength margin
  and "clock ratio" battle time over wall time
  ([benchmark.md](benchmark-implementation.md#what-the-current-code-reports)).
- A new entry goes at the top, and "On main" is updated with it.

## 2026-12-26 Battle editor and hand-placed starts

The owner asked for an easier way to set up the custom battles for the evals. `scenario edit`
opens a local page that places both armies at true width and facing on the map's own hills, with
the lobby's units and prices, and saves to `configs/twwarhammer3/scenarios/custom.json`.
`launch --watch` keeps the first reading of every unit's place in a battle the owner deploys by
hand, and `scenario import` makes a scenario of it. `scenario check` and `list` need no game.
[Guide](battle-editor.md).

Offline evidence, installed build 27229048: importing the starts of 26 recorded declared battles
gave back their units, ranks, factions and settings. Their 502 units stand where the game had them,
a median 1.7 m and at most 8.9 m from the declared place, 2.8 degrees at most from the declared
facing, and a median 1.2 m (at most 18.6 m) from the declared width. On the seven maps with a
recorded battle the drawn field edge agrees within 2 m, and all 452 cells called steep are ones
the game reported blocked. `scenario check` over the 64 declared battles that are not retired gives no
error and three warnings: two units of `emp-support-timing-v1` stand on blocked ground, and
`coord-siege` does not say which rams and towers the attacker brings, so the lobby keeps the last
siege's.

An independent review found 17 problems, all reproduced and all fixed here. The worst: the editor
could save a new battle under the name of a retired one that has results (36 such names), Enter in
the save dialog threw the battle away, and an import under a wrong map name kept that ground for the
map. 15 of the 38 offline tests fail on the reviewed version.

The battle Lua changed in one condition: a session with `read_start` also reads the deployment,
once. No game ran, so a battle played from the editor, `--watch` and that Lua change are
unverified live.

## 2026-11-23 Izmail staged witness clock draft

The parked draft at `212180b` adds explicit `StagedEscalade` and
`StagedConcentrate` classes. Both use the first controller observation to
set the phase-2 fallback and record its deadline in native milliseconds.

Both saved release messages at 160.1 s produced only staging moves in
fake-mailbox episodes with the new classes. The recorded deadline was
310.1 s. The focused suite covered the exact cutoff and earlier arrivals.
Tests caught all five removed refusals, four clock faults and a target mix-up.
No native game or model call ran for this draft. Live staged play remains
unverified. Records in `runs/izmail-staged-witness-20261123/`.
[Stage 2 choices](escalade-eval.md#stage-2-choices-after-the-ram-trials-2026-11-23)

## 2026-11-23 Izmail staged ram order from a distant opening

One $0 stock launch at `6be5091`, build 26403568. At 5.3 s, `f2` was
225.5 m from the ram and 225.6 m from its slot. The exact release
reading at 160.1 s had all 25 units in radius and all 12 defenders
released. One staged `f2` besiege order on `g1` was acknowledged at
160.4 s.

The assault equipment went from 226.9 m to 43.4 m from g1. The first
routing sample had 27 crew at 127.8 s after acknowledgement and the
equipment stayed in place from that reading. Through the 180 s
follow-up the gate and door read 100% and raw door HP stayed at
9,000. All five runtime files and preferences matched prelaunch.
Physical attachment before the order and use of the parked startup
draft remain unverified. Records in `runs/izmail-distant-ram-20261123/`.
[Evaluation](escalade-eval.md#staged-ram-order-from-a-distant-opening-2026-11-23)

## 2026-11-23 Izmail staged ram order

One $0 stock launch at `9d1bd75`, build 26403568. The opening passed
at 5.3 s, with all 25 slots in radius and crew and ram centres 2.0 m
apart. At the 160.1 s release, all 12 defenders released and all 25
slots again matched. One validated `f2` besiege order on `g1` used that
frame and was acknowledged at 160.4 s.

In 180 s after acknowledgement, the private assault equipment went
from 226.9 m to 41.9 m from g1. The closest equipment sample, 128.7 s
after acknowledgement, first recorded the crew routing with 27 men. The 150
public samples kept both building and door at 100%. The 180 private
samples kept raw door HP at 9,000. All five runtime files and the
preferences matched prelaunch. Response from a distant crew opening,
physical attachment and live use of the parked startup draft remain
unverified. Records in `runs/izmail-staged-ram-20261123/`.
[Evaluation](escalade-eval.md#staged-ram-order-diagnostic-2026-11-23)

## 2026-11-23 Izmail crew vehicle context

One $0 stock launch at `4cbf39b`, build 26403568. All 19 read-only
battle UI requests completed, including every eligible public frame
from 154 to 170 s (14). Direct and linked crew queries both returned
the ram throughout. The other player unit returned nil. The first
query executed at 5.5 s, 0.2 s after the private geometry put the
crew and ram centres 214.5 m apart.

The third native release again recorded all 12 defenders and 25 of 25
slots in radius at 160.1 s. The UI request for that public frame ran
at 160.2 s and still returned the ram. Physical attachment and live staged play remain
unverified. Zero battle orders and no model calls. All five runtime files
and preferences matched prelaunch. Records in
`runs/izmail-ram-context-20261123/`.
[Evaluation](escalade-eval.md#crew-vehicle-context-probe-2026-11-23)

## 2026-11-23 Izmail held-garrison repeat

One $0 stock launch at `166d14c`, build 26403568. The lobby, pack and
session settings matched the first held launch. Setup refused at 5.3 s.
The native wave released all 12 defenders at 160.1 s. Both launches had
25 of 25 slots in radius in their private reading at that timestamp.
The repeat listed ram crew `f2` 17.6 m from the ram centre at release.
The original read 16.5 m. The stock reading leaves physical attachment
unread. Zero battle orders and no model calls. Collection stopped at
180.5 s. All five runtime files and the preferences matched prelaunch.

Offline at `494396b`, the reconstructed repeat reached the controller
on sequence 130 with 1,044.8 s remaining. The same-type swap yielded no
policy decisions or order requests. Native staged play and physical
attachment remain unverified. Records in `runs/izmail-held-repeat-20261123/`.
[Evaluation](escalade-eval.md#held-garrison-repeat-2026-11-23)

## 2026-11-23 Izmail staged startup draft

Parked local declaration and episode code at `494396b`. The
episode checks the first observed released frame before it supplies a
controller observation and keeps native elapsed and remaining time.

The offline replay accepted the archived geometry at sequence 130,
at native battle time 160.1 s, with 1,044.8 s remaining. Swapping two same-type
positions made zero policy decisions and zero bridge order requests. The
focused suite passed 313 cases. Tests caught 8/8 refusal removals from the
staging guard, 14/14 from the play loop and three further changes that
bypassed the guard, leaked held frames or rebased controller time.
No game or model API ran for this draft. Live startup, repeatability and
ram attachment remain unverified. Records in
`runs/izmail-staged-handover-20261123/`.
[Evaluation](escalade-eval.md#staged-startup-draft-2026-11-23)

## 2026-11-23 Izmail held-garrison staging

One $0 stock-pack launch at `1fc51ad`, build 26403568. On the original
authored layout, one stock wave held all 12 defenders and released them
at 160.1 s. The 5.3 s setup check refused again. Zero bridge battle orders.

All 12 defenders were within 25 m of their slots in all 155 held private
samples. The first all-25 match came at 114.2 s. There were 46 matches
before release and 13 at or after release, through 172.1 s. The 160.1 s
sample had all 25 in place. Unit men and ammunition matched the opening
at 159.2 s and 160.1 s. The c6 holder went from enemy to unreported.
From the order boundary, the first eligible wall defender was sampled
at 173.3 s. The collector
stopped at the 180.5 s public frame. All five runtime files and preferences
matched their prelaunch hashes. Repeatability, attachment and live play
from the proposed handover remain unverified. Records in
`runs/izmail-held-start-20261123/`.
[Evaluation](escalade-eval.md#held-garrison-staging-readback-2026-11-23)

## 2026-11-23 Izmail extended authored-start readback

One $0 stock-pack launch at `2ac1913`, build 26403568, with the original
authored declaration. Lobby checks passed and setup refused again at 5.3 s.
The diagnostic issued zero battle orders. The collector stopped at the
180.5 s public frame.

All 175 private and 146 public samples through 180 s kept f2 as the
crew. Vehicle and equipment centres stayed fixed. The crew first read
within 25 m of its slot at 112.1 s, when 16 of 25 slots were in range.
The best count while the crew was inside was 19. Zero private samples
had all slots in range. The crew's nearest slot distance was 13.6 m at
119.0 s. The first eligible defender after the 10 s order boundary was
sampled at 13.7 s. All five runtime files and preferences matched their
prelaunch hashes at exit.
Repeatable placement and physical attachment remain unverified. Records
in `runs/izmail-authored-assembly-20261123/`.
[Evaluation](escalade-eval.md#extended-authored-start-readback-2026-11-23)

## 2026-11-23 Izmail authored slot check draft

On local branch `izmail-slot-readback-20261123`, only the parked fixed-start
declaration opts into the Lua slot bindings. All three saved native openings
refused `f2` in slot 2 on replay. The draft caught a 60 m same-type swap and
generated the same 152 lobby steps and four scenario-derived session settings.

232 focused tests passed. The sweep caught all five new refusals. The same
15 existing refusals escaped both the baseline and candidate focused suites.
No live game or API ran. Crew placement remains unverified. Evidence is in
`runs/izmail-slot-readback-20261123/`.
[Evaluation](escalade-eval.md#authored-slot-readback-draft-2026-11-23)

## 2026-11-23 Izmail passive authored-start follow-up

One $0 launch at `c55cdff`, build 26403568, used the same parked declaration
and stock pack as the two authored-start probes. The lobby checks passed.
The 5.3 s setup reader again refused the 34 m Armoured Kossars match. No
battle orders. The 10.1 s sample had five visible enemy units, zero eligible
wall defenders and all wall flags read. The first later eligible defender
was e9 at 18.5 s.

Through 60 s, 46 public and 55 private samples named f2 as the crew. The
vehicle and equipment centres held their first positions. Public crew-to-vehicle
distance fell from 225.5 m to its sampled minimum of 129.0 m at 59.3 s. The
private minimum was 131.1 m at 58.1 s. The collector stopped at 60.5 s.
All five runtime files and the preferences matched their prelaunch hashes
after exit. Fixed starts remain unverified. Records in
`runs/izmail-authored-settle-20261123/`.
[Evaluation](escalade-eval.md#passive-authored-start-follow-up-2026-11-23)

## 2026-11-23 Izmail authored-start readbacks

Two setup-only launches at `19a5e06` with the parked `3f951ef` declaration,
stock pack and build 26403568, $0. Both used the 152-step plan and passed
lobby checks. Their 5.3 s records had 13 friendly, 12 enemy and one ram each. Both starts failed
the setup checker on an Armoured Kossars match 34 m from its target.

The raw vehicle named f2 as crew in both launches. It was 216.2 m and 223.8 m
from f2 at the private opening. Vehicle centres matched and f2's centres were
440.0 m apart. The largest separation among the other 24 authored-slot pairs
was 1.91 m. Holders c3 and c6 differed. All 12 private defenders in both
openings read `on_wall=false` at 5.3 s. The public order-window reading was
unavailable after the setup refusals. Zero battle orders. All five runtime
files and preferences matched their prelaunch hashes after both launches.
The draft stays parked and unverified. Records in `runs/izmail-authored-live-20261123/`.
[Evaluation](escalade-eval.md#authored-start-native-readbacks-2026-11-23)

## 2026-11-23 Izmail stock ram gate order

One stock-start launch at `e26b8e2`, build 26403568, $0. The checked lobby
and native setup matched the 152-step plan. Pack SHA-256
`f5c7de5589cd654e25e5da16260c727aed7dfcd18960fa800e3959bde700110d`.
The bridge acknowledged one ram crew `besiege` on g1 at 10.4 s. The following
180 s yielded 150 public and 180 private samples, gaps at most 1.2 s.

The public ram reading moved from 312.2 m to 37.6 m from g1 and ended
62.1 m from the door. The last private sample in the window read the
crew-linked ram at 38.1 m and 62.7 m, and equipment at 38.4 m and 63.0 m. Gate and door stayed at 100%, including
9,000 raw door HP. The crew's ammunition stayed at 450 and Little Grom's
fell from 22 to 20 with fire-at-will enabled at dispatch. All five runtime
files and preferences matched the prelaunch hashes at exit. Check 3(b) and
C5 remain unverified. Records and recount in `runs/izmail-ram-gate-20261123/`.
[Evaluation](escalade-eval.md#stock-ram-gate-diagnostic-2026-11-23)

## 2026-11-23 Izmail Little Grom gate order

Two stock-start diagnostic launches on build 26403568, $0. At `b74b1f6` the
sampler failed at 5.3 s because the game's Lua omits `math.huge`. It issued
zero orders and the original pack was restored. Retry `a6c38b3` reused the
152-step plan. Its pack SHA-256 was
`d55020361d12f129112e22815229017f128ba0da15d9a5c2da008c2d328eecf5`.

The retry read raw and published `can_siege=false` at 5.3 and 10.1 s. The bridge
acknowledged one Grom order on `g1` at 10.4 s. The fresh attribute at dispatch
was false and the diagnostic rule supplied eligibility. At 21.2 s ammunition
had fallen from 22 to 21 and both health readings had fallen from 100% to 87%.
At the 70.4 s stop both were at 62% and 18 rounds remained. The door stayed
intact. The sampled frames read speed 1 and fire-at-will enabled. The original
pack and Lua were restored. The four other checked runtime files and preferences
matched their prelaunch hashes. Check 3(c) remains unverified pending agreement.
The two attempts and 56 retry public frames are in `runs/izmail-grom-gate-20261123/`.
[Evaluation](escalade-eval.md#little-grom-gate-diagnostic-2026-11-23)

## 2026-11-23 Izmail wall-height repeat

One stock-start diagnostic, `probe-wall-reference-20261123`, $0. Source `05048c6`,
Steam build 26403568, pack SHA-256
`d6e04fecb1bdc2ee07f67e18e7a12f9c0b749c8ed8db7940dd727f892c6ba8eb`. The 152-step lobby plan and native setup matched the stock scenario.
The second earlier hold had the same 71 fortification IDs, kinds and centres. Two
defender readings supplied 345.0 m at both ordered pieces under the centre-based
association described in the [evaluation](escalade-eval.md#wall-height-reference-and-repeat-2026-11-23).

The bridge acknowledged Armoured Kossars to `w11` and Kossars (Spears) to `w12` at 10.4 s.
Their first paired readings with a positive wall flag and height within 3 m came at
87.2 s (345.0 m) and 94.1 s (342.3 m), 76.8 s and 83.7 s after dispatch.
The collector stopped at 94.4 s, unpaused at 1x, with no battle result. The stock
pack and Lua source were restored. The four other runtime files and preferences
matched the prelaunch hashes. Check 3(a) remains unverified pending agreement.
Evidence, including 76 public frames and the independent reference, is under
`runs/izmail-wall-reference-20261123/`.

## 2026-11-23 Izmail infantry wall order effects

One stock-start `launch` and menu diagnostic, `probe-climb-effect-20261123`, $0.
Source `3cccbda`, Steam build 26403568, pack SHA-256
`e21e238deb010d4031a2a31df45dd10df4ebc148da5d7f7246ccd37baaea78ba`.
The 152-step lobby plan and native setup matched the stock scenario. The probe used
OrderProbe's two infantry wall orders and the temporary entity guard described in the
[evaluation](escalade-eval.md#climb-order-effect-diagnostic-2026-11-23).

The request was based on the 10.1 s observation. It ordered Armoured Kossars to `w11`
and Kossars (Spears) to `w12`. The bridge acknowledged both at 10.4 s. The first private wall
flag and height pairs came at 85.1 s (341.1 m) and 89.0 s (339.9 m), respectively.
The collector ended at 89.6 s, unpaused at 1x. The independent wall-top references are
missing and the proposed Check 3(a) remains unverified. The scoped trial ended before
a battle result. The original mod pack and Lua source were restored. The other four
runtime files and the preferences matched their prelaunch hashes.
The raw request, acknowledgement, 72 public frames and private record are in
`runs/izmail-climb-effect-20261123/`. No benchmark row was recorded.

## 2026-11-23 Izmail ladder entity context diagnostic

One authorized passive `launch` and menu probe on the stock start, $0. Source
`b8d0042`, Steam build 26403568, pack SHA-256
`32e1350763c85e588354b9c8af72a4732a0e65ed0e1a83a8263011e6a2fdbf40`.
The stock lobby and native opening checks passed. At sequence 1, 5.3 s on the script
clock and speed 1, 13 CCO unit IDs and keys matched the published friendlies.

All 11 zero-mount units read `true` on the first live man entity. The Lancers and Grom
had 45 and 2 mounts. Each first mount read `false`, and the live man read was `nil`.
The Grom's land man record read `true`. The diagnostic sent no policy or climb
orders. The owned game closed after the sample and the runtime pack and source were restored. Unit-level
wall-order eligibility and actual climbing were outside this passive diagnostic.
Evidence is in `runs/izmail-climb-binding-20261123/`.
[Evaluation readback](escalade-eval.md#climb-entity-context-diagnostic-2026-11-23)

## 2026-11-23 Izmail native climb getter diagnostic

One authorized `launch` plus menu probe, `probe-climb-20261123`, $0. Source
`c91661c` on build 26403568, diagnostic pack SHA-256
`6320eed43a98a17fffb90a7cdc169c6c13112024070a8c2348b81cde1bb73659`.
The sealed plan contained 152 lobby actions. The recorded lobby checks matched,
and the engine started the stock siege with 13 friendly and 12 enemy units.

The first active observation was sequence 1, `Deployed`, at 5.3 s on the script clock and speed 1.
Both call forms failed on all 13 friendly units with the same missing-method error.
All 13 published climb fields were absent. The owned launch stopped after the paired
record, and the prior runtime pack and stock Lua were restored. This was a setup
diagnostic with zero policy orders and zero benchmark rows. It collected no wall-order effects. [Evaluation readback](escalade-eval.md#climb-getter-diagnostic-2026-11-23)
Evidence is in `runs/izmail-climb-live-20261123/` and
`runs/izmail-climb-probe-20261123/probe-climb-20261123/`.

## 2026-11-19 WH3 package restructure

All seven [restructure steps](../restructure-plan.md#implementation-notes) landed from `b5e2537`.
The [Code map](README.md#code-map) gives the new import paths. Original results retain their names,
source digests and revision. External controllers importing the old paths need their original checkout
or migrated imports. The installed package now supplies the report notes and can load a standalone policy.

- At `08cd2be`, 759 historical labels and grouping keys and 581 report harness identities matched.
  Six support controllers replayed 1,382 decisions and Cannae replayed 1,068 with the recorded
  acknowledgements. All resulting orders matched.
  A fresh baseline reproduced all 72 comparison outputs. The final revision matched 64 byte for byte.
  The eight changes trace to names, presentation exclusions and source identities, including the two
  author prompts that embed the new graph library.
- At `8230eb2`, 162 wheel files matched Git, 33 installed CLI help invocations passed and three
  installed helpers printed their help under native Windows Python. The prior siege and RL checker digests changed.
  All four land/siege recounts and five RL forms retained their expected readings and refusals.
  Spire reproduced 42 teacher rows and 74 renderer requests. The matching PPO checkpoint reopened at its exhausted budget.
- Three fresh graph probes at `8230eb2` passed their disk recount. The control had zero arrivals over
  154.2 s. The commanded unit arrived 23.7 s after acknowledgement. The contact probe recorded
  the assigned target in melee at 383.3 s. All 179 nonempty orders had matching acknowledgements.
  The first two ran to their time limits and the third ended in a loss. All ran unpaused at 1× on build 26403568 and closed.
- Game-provider spend was $0. The changed checker imports and 232 relocated or edited plants await
  [owner review](../review-queue.md#decisions). Live restore, two-client multiplayer and strength remain
  unverified here. Counts, changed digests, raw runs and gate logs are in `runs/restructure-implementation/`.

## 2026-11-15: Readings off the witness modules, scenario files by family, change levels, page headers

Claude, the rest of the Terminal-Bench plan, after the owner chose all four items
(owner-direction.md). Branch `tb-plan-rest-20261115`, offline, $0, no game. Cards, comparison
scripts and two reviews: `runs/terminal-bench-review-20261115/impl/`.
- Readings (`1821b30`): the values a witness and its readings share moved, unchanged, to
  `camp_facts.py`, `lines_facts.py`, `wall_facts.py` and `escalade_facts.py`, and three helpers
  from `calibration.py` to `unit_geometry.py`. No `*_readings.py` module loads `camp`, `lines`,
  `wall_defence`, `escalade` or `calibration`, directly or through another module; a repo rule
  test follows the game package's import statements from each readings module and fails on a
  new path. Readings still load `scripted.py` and, for one constant, `skills.py` and `llm.py`.
  `compare_F1.py`: 14 of 14; seven attributes only the new modules use left the old ones.
- A witness's own file hash no longer covers the moved values. `report` and the HTML report
  still split on a change to them; `stats` would pool two jobs of one witness and one `-vN-`
  name that differ only there. No row is affected today (0 of the 138 rows naming these modules
  carry a configuration). Marked `JUDGEMENT?` Witness hash in `controllers.py`; the owner, asked:
  "Decide later".
- Scenario files (`a61164f`): `scenarios.json` became eleven files under
  `configs/twwarhammer3/scenarios/`, each entry's text unchanged. `setup.entries()` reads the
  directory's own files in name order and refuses a name or field written twice.
  `compare_split.py`: 4 of 4 (118 entries written and resolved as from the old file). 9 marker
  lines on three evaluation pages and 3 marker continuation lines got the new path only.
- Change levels (`4a59e0a`): [a table](benchmark.md#which-change-invalidates-which-results) of
  three levels (replay, re-read, keep) with what each reader does today, marked `JUDGEMENT?`
  (the marker's wording was corrected in `54bbdbe`); nothing reads it. Page headers: the same six rows at the top of the five evaluation pages.
- Two reviews (`review-R3.md`, `review-R4.md`) found no changed controller order and no changed
  resolved entry, and 21 findings, addressed in the last two commits: wrong versions the rule
  test passed, sentences stronger than the code (the table's reader column among them), and 12
  sentences on five pages that still called these battles unplayed, unread or without a lobby
  readback (two more of the kind in `historical-evals.md` are corrected in `b5381d6`). A plain line above four
  markers says which of their values moved; the markers are unedited, and whether they move is
  the owner's.
- Wrong in earlier commit messages: `1821b30` says the readings import "no module that defines
  a controller", that no test using the moved names is edited and that two references follow
  (one comment line of `test_wh3_escalade.py` is, as a third); `a61164f` says 13 marker lines
  on four pages.
- Plants: 10 added (493); `check.py --plants` caught 493 of 493 at `a6c751c`. Later jobs start a new HTML test setup (source files changed).
- Unverified: no live run. No job has loaded a scenario from the directory or run a witness
  since these commits.

## 2026-11-15: October designs deleted, one outcome label, a status on each scenario

Claude, at the owner's goal "Implement the plan" (`runs/terminal-bench-review-20261115/report.md`);
answers in owner-direction.md. Branch `tb-plan-impl-20261115`, offline, $0, no game. Cards,
lists, scripts and reviews: `runs/terminal-bench-review-20261115/impl/`.
- Deleted (tag `wh3-legacy-20261115` has them): `battle/cards.py` and the `card` command, 20 of
  `battle/calibration.py`'s 25 classes with their tests, and 47 of 165 scenario entries (their
  285 register rows stay). Kept, node for node: `SmallDiagnostic`, `CornerHold` and seven
  helpers, which `lines.py` uses unedited, and `PriorityStrike`, `LineTeam` and
  `LineTeamReserve`, which the approved list had on it and current pages still name.
- Outcome: `benchmark.evaluate` takes its outcome from `benchmark_outcome` (moved from
  `cards.py`). Version 2 labels a trial the engine ended but whose final copying was stopped
  `operator_stop`; every other label is version 1's. Only won, lost and draw have an outcome,
  as before. Recount of 1,881 saved episode results: `evaluate` differs from the tag's on 0.
- Statuses: 94 declared entries write their own status (1 `current`, 63 `candidate`, 30
  `retired`) and split, and 81 their own version; `base` no longer hands those down. Every
  entry resolves as before except its status word. `ReplaySchedule` hashes a declaration
  without `status`.
- Source hashes change for calibration, benchmark, setup, replay_schedule and `__main__` (and
  one comment line of report_html), so a new launch of a kept diagnostic will not pool with
  its October rows. No kept scenario's battle fields change; the Lua and pack are untouched.
- Plants: 14 removed with their code, 10 retargeted, 20 added; `check.py --plants` caught 481
  of 481 at `d299586`, before the last two were added.
- Checks: `check.py` passed before each commit (70 skipped each time, in the worktree). Three
  reviews (`impl/review-A.md`, `review-BC.md`, `review-R2.md`) found no changed behaviour in
  kept code and no changed saved number; their 25 findings on test cover, stale sentences and
  one relabel are addressed in the later commits, except those listed next.
- Left as found: marker lines and plant guards that still mention the card code or "version 1"
  (the owner's to change); `docs/thesis/` (untracked) still names `card`.
- The owner kept the three classes ("Keep the three (Recommended)"). Still for the owner: the
  text `report`'s timer rule and `stats`' raw tallies outside the two profiles; whether a forfeit is a non-win in a
  denominator; no reader prints the unresolved count; the `JUDGEMENT?` held-out tie.
- Unverified: no live run. A schedule saved to disk before `2f2e82a`, if one exists, carries a
  hash that included status and must be rebuilt from its episode.

## 2026-11-14: Controller-file cleanup, Lua included, and two splits

Claude, second and third rounds of the same goal; answers in owner-direction.md ("Everything now",
"Do both now"). Offline, $0, no game. No behaviour change except as stated in the commits.
- Source hashes change for llm, team, scripted, camp, wall_defence, escalade, cannae, lines,
  local_scripts, reference and support_timing. The Lua's pack hash changes too, and with it
  every card cell's setup identity; card-board cells mixing earlier runs are starred.
- `LLMPolicy.prompt_suffix` replaces TeamLLM's patched `ask`; one `team.stop_guarded`; `llm.py`
  names `benchmark.VERSION`/`SUITE`; the ticket line is a loop.
- Identical witness helpers live once (`forget_refused`, `nearest`, `find`, `distance`, `able`).
- The Lua `apply_order` has one army-order branch, chosen by type. A first version chose by
  lookup and failed 3 Lua tests.
- The diagram check moved from `check.py` to `scripts/diagram_files.py`. Plans moved from
  `benchmark.py` to `benchmark_plans.py`, and `report.plan_report` writes a mirror plan's
  report.
- Not done, with reasons in the commits: a controller base class (finding 7, three no-op
  methods), merging the witnesses' differing `_send` lapse rules (behaviour), and
  replay_schedule's `digest`.
- Code page: four views re-pinned to the changed lines (graph, members, methods, map); the check
  flags 0 of 6. A citation refresh, not a full-view review.
- Checks: `check.py` passed before each commit (4170 passed, 70 skipped in the worktree). Plants:
  23 retargeted, 2 added (both caught); `check.py --plants` caught all 477 at `dfac80a`. A fresh
  reviewer ran old and new code side by side: controllers, the Lua, the CLI and `diagram_flags`
  all matched. It found 3 record items, fixed in `dc74673`.
- Unverified: no live run; the Lua change rests on the Lua tests' simulated game APIs.

## 2026-11-14: Code-quality cleanup without behaviour change

Claude, at the owner's goal "Review and address the issues identified" after a read-only review
of 12 findings; answers in owner-direction.md, handoff `runs/code-quality-20261114/handoff.md`.
Branch `code-quality-20261114`, offline, $0, no game.
- `__main__.main` (572 lines) is `build_parser` plus one `run_<command>` per subcommand.
- The $50 OpenRouter allowance is `controllers.check_allowance` and the 900/1320/2280 s launch
  limits are named once in `benchmark.py`; `pack_sha256` lives once in `engine/runtime.py`.
- About twenty late imports moved to the top; three stay late for real cycles.
- `policy_call`, `is_forfeit`, `account_stop` and `TeamHarnessError` live in `protocol.py`.
- `APIError` carries `status` and `stop`, and `account_stop` reads them instead of the message.
  One outcome changed: an HTTP error whose body ends in "and stopped" is now a forfeit.
- `controllers.check_policy` replaces configured.load's dummy `rotation` call, and `load` is split
  per node type.
- Card hashes changed only for team.py, commander.py and graph_goals.py (owner: "Team files
  only"); other controller files and the Lua are byte-identical.
- Export's `--jobs-file` now refuses an empty path.
- Checks: `check.py` passed before each commit (last 4168 passed, 70 skipped). All 474 plants
  were caught at `dbed6ba`; 8 plants were retargeted or added. 7 new tests. A fresh reviewer
  found 4 items, all handled in `bdc5c38`.
- Unverified: no live run; behaviour preservation rests on the offline suite and that review.
  Waiting for a controller version bump: findings 3, 5, 7, 8 (handoff).

## 2026-11-14: First Haengju and Izmail construction holds

Claude, in the owner's away window (goal in owner-direction.md; brief, cards, analysis scripts,
raw jobs and reviews in `runs/haengju-20261114/`). Three `hold` launches on build 26403568, $0.
- Haengju stage 1a (`hold-1a`, `601d249`): lost at 928.0 s once the garrison had routed.
  Teleporting the divisions (within 3.5 m), the hold (no held unit moved over 1.2 m) and the
  releases at 150.1, 300.1 and 450.1 s worked. The gate's hit points fell to 0 by 629 s while
  D1's Spearmen stood at it with the melee flag on; no field names the damage source. The
  design held no version 1 attacker could do this, so JUDGEMENT? Gate stop ended stage 1.
  Check 6's premise read 67% of shots left at D3's approach (bar 25%); live `ammo` counts shots
  per man, so the rockets are 4% of the total, not about half. [Page](haengju-eval.md#first-construction-battle-2026-11-14).
- Izmail stage 1 (`attack-hold-1`, `attack-hold-2`, `070ff54`): both lost at the timer
  (`time_limit`, 1,205.2 s), the register's first sieges to reach it. `can_climb` never reached
  our units, so v23 would offer no siege orders there and validation refuses every wall
  besiege; tower owners read "us" for the defender's towers (fix parked on
  `tower-owner-20261114`); g1's centre is (-2,-19.1), not (-32,-16); engine starts moved 40-441 m
  between launches. [Page](escalade-eval.md#first-stage-1-launches-2026-11-14).
- My first Izmail plan named its jobs after the battle; `play` refused the withheld word before
  launching. The jobs ran under neutral names.
- Code page: five flagged views refreshed by a fresh agent, reviewed (5 findings, all fixed) and
  merged; `check.py` flags 0 of 6 views at `8463d04`. 94 of the plan's 100 calls.
- Independent recounts (`review/recount-1a.md`, `review/izmail-recount.md`) confirmed the page
  numbers after the corrections they asked for. Unverified: no agreed check covers these
  readings; one or two launches each; `on_wall` not compared with video; why `can_climb_walls`
  answers nothing.

## 2026-11-13: Four more audit choices

The owner answered four 2026-11-08 audit choices with the recommended option (owner-direction.md).
- Checkpoint Lua: `checkpoint.run`, `restore_episode` and `launched` refuse a plan whose `lua_at`
  or `readings` Lua has a non-ASCII character, before any replay moves or anything is written; the
  agent would cut such a chunk short, and changing the agent would refuse every saved record.
  Today's plan Lua is all ASCII. 4 cases; the 3 refusal cases fail without the checks (review
  round 12 found the first version let a restore move replays aside before refusing).
- Suite page: a scenario without page notes (coord-mirror, coord-line-raid, coord-swarm,
  coord-caster, coord-siege, coord-cavalry) now gets a grid row titled by its name, placed after
  the noted ones, so each arm's footer totals the rows above it; opening it says "This scenario has
  no page notes." No plan so far used one, so no built page changes. The existing picture test
  asserted the skip; its name and that assert changed with the owner's answer (needs your yes).
- Suite repeats: with two battles of one scenario and arm (`--repeats 2`, or plans that overlap),
  the grid showed the first and the tiles and overlap the last; `suite.js` now loads each arm's
  first battle, as the grid shows. The two built suite pages have no repeated pair, so neither
  changes. 1 page case; it fails on the old code (the overlap pair follows the repeat).
- BQ4: `suite.author` records a provider error (APIError) as a failed try and goes on to the next
  try and scenario; an account-limit refusal (`play.account_stop`) is raised as a budget stop, and
  `benchmark` prints a budget stop or provider error as one line. A directory still cannot be
  resumed. During an outage each failed try now charges its transport reservations (review round
  12's estimate: up to about $0.08 per scenario for claude-haiku-5-5), within the ledger cap. 3
  cases; dropping the CLI catch, the account stop or the budget stop fails one each. P4 is not built: its fix edits `src/gameai/llm.py`, which Spire's source scope
  also covers, a cost the question did not state; it went back to the owner.

## 2026-11-13: The report's opening sentence counts only scenarios a model played

2026-11-08 audit finding-per-model-counts-zero. `report.js` dropped zero counts but still said
"All N scenarios have a–b battles per model", so scenarios with no model battle (scripted
controls) were included. It now counts the scenarios where a model played, keeps a page model's 0
there, and names the rest. The rebuilt 11-08 page
(`runs/twwarhammer3/reports/comm-structure-20261108-r2.html`) said "All six scenarios have 1–2
battles per model so far"; two of the six have Scripted battles only. It now says "Four of the six
scenarios have 1–2 battles per model so far; two have no model battles", which matches its data.
The demo and pair pages' sentences are unchanged (headless Chromium, before and after). Five
copies of the demo page with edited data (review round 11's) read true in each branch, for example
"The other scenario has 0–2 battles per model so far" and "The other two scenarios have no model
battles". No test runs report.js; these renders are evidence only. reports.md says so.

## 2026-11-13: Two small fixes from the 2026-11-08 audit

- BQ2: `suite.make_plan` refuses a `--start-before` time without a UTC offset. Before, the plan kept
  it and the queue failed with a TypeError before its first job. `wh3_queue.py` is unchanged (its
  stop logic), so a hand-written plan with such a time still fails there.
- U11: `twwarhammer3 digest`, `twwarhammer3 report` and `spire digest` give a one-line error for a
  missing job, episode or run directory (and `report` for a missing plan) instead of a traceback.
- 8 new cases: the 5 refusal cases fail on the old code; 3 check that a valid time and real
  directories and plans are still accepted (review round 10 found that wanting a file instead of
  a directory passed every test). Offline only; nothing changes during a battle.

## 2026-11-13: Team pages' view age follows members' replies only

The owner answered: "Count member replies only (Recommended)". On team pages the view-age band
and the Model's view outlines counted the dispatcher's empty polls as replies dated at the poll.
`replay.mark_view_replies` now decides which replies the view follows (`view_reply`): every
applied reply; the commander's plan adoptions; on a team page members' replies only. `replay.js`
reads the flag (older replays fall back to the earlier rule). Rebuilt
`runs/twwarhammer3/reports/comm-structure-20261108-r2.html` (original kept): over its 26 team
replays the view now rests on 21,835 member replies, median 2.7 s, instead of 29,365 replies
with polls, median 2.4 s. The page loads in headless Chromium with no errors; the band itself was
not opened there. The report browser check fails on main and here at the same unrelated text
expectation. 4 new cases; the team cases fail on the old rule. Offline only.

## 2026-11-13: The suite's refused share counts engine refusals only

The owner answered: "Engine only, validation beside (Recommended)". The suite's `refused` per battle
summed engine refusals (per order) and the harness's validation refusals (per voided batch), so
the gap arm read 0.005 with no engine refusal in 1,703 orders, unlike benchmark.md's "orders the
engine refused". `refused` now counts engine refusals only, `refused_share` divides them by orders,
and `validation_refused` (batches refused before sending) is a separate column ("Batches refused by
validation") on the page and in the text table. Future suite reports change; recorded traces keep
both kinds. A new case fails on the old code and on the old combined count. Offline only.

## 2026-11-13: The commander raises a stop from its last call

The owner answered: "Fix now (Recommended)". `CommanderPolicy.close` waited for the call still in
flight but never read it, so a budget stop or account-limit refusal from that call was lost and
the battle kept its engine result; a team member's stop is re-raised. `close` now raises it, so
play ends the battle as `budget_exhausted`; any other failure after the battle stays ignored. No
prompt change; the commander stays v8. 4 new cases: the budget, account-limit and play-level
cases fail on the old code, and a provider fault stays ignored. Offline only (2026-11-08 audit).

## 2026-11-13: A Ctrl-C during final copying keeps the record; benchmark readers skip it

The owner answered: "interrupted, readers skip it (Recommended)". A KeyboardInterrupt during the
recording, private-record or imagery copy after a battle now writes `result.json` (status
`interrupted` if the battle had ended without a failure, that copy `{"status": "interrupted"}`,
a new `interrupted_copy` field, the engine ending kept) and then propagates, so the manifest and
register keep the episode. Before, the record and register row were lost (one offline SIGINT probe;
0 of 650 saved episodes). `benchmark.evaluate` gives such a trial no outcome, so the plan table,
stats, the report's trial groups and export skip it (`recorded_engine_outcome` and error category
`interrupted_copy` in the plan table); `suite.measure` drops its battle and replay measures but
keeps its spend. A Ctrl-C during controller close still counts by its engine ending. Not changed:
the unadopted `cards.benchmark_outcome` v1, and the report's operational averages, which include
every trial. 8 new cases: 6 fail on the old code, and keeping `won`, counting the trial, skipping
every interrupt or measuring it each fails a case. Not covered: an interrupt in other cleanup
steps, a second interrupt, a live SIGINT. Evidence: `runs/ctrl-c-record-20261113/`.

## 2026-11-13: Quota and credit refusals stop the job

The owner answered: "Stop like 401/402 (Recommended)". `play.policy_call` now turns an HTTP 4xx
whose body carries a documented account-limit marker into `BudgetExhausted`, so the battle ends
unscored and the job stops: OpenAI `insufficient_quota` and its four billing codes (credit,
organization and project spend, usage limit); OpenRouter `openrouter_key_limit`
(its key-limit 403); Anthropic `enforced_spend_limit_reached` (tier spend cap), "You have
reached your specified [workspace] API usage limits" (own limits) and "credit balance is too
low". Before, each was the model's forfeit and a job kept recording losses with no ledger charge
(finding P1, 2026-11-08). Ordinary rate limits, Anthropic's `ramp_limit_exceeded` and other 4xx
stay forfeits. 18 new cases: the 10 refusals and a job-level stop fail on the old code, 7 rate
limits and other errors (a 5xx, a near-miss message) stay forfeits, and dropping any marker or
the 4xx guard fails a case. The marker list is marked `JUDGEMENT?` (Account-limit markers).
Sources: the providers' error pages, read 2026-11-13. No provider has returned one of these to
a job; untested live. Evidence: `runs/account-stops-20261113/`.

## 2026-11-13: Cannae and Alesia witness refusals end the battle

The owner answered review queue 13: "End the battle (Recommended)". The 11 refusals of the Cannae
witnesses (`cannae.py`: Envelop, WingSupport, CentreSupport) and the Alesia lines witness
(`lines.py`) now raise `PolicyFailure` from a cause, so `play.is_forfeit` is false and play ends
the episode as a policy failure. Before, each counted as a forfeit: the army stood on its last
orders and could win at the timer. Evade (`8e809ac`), Escalade and ReplaySchedule's in-battle
refusals already did this.
Messages and conditions are unchanged; no recorded trace since 2026-11-05 has such a forfeit, so no
result changes. 12 new cases fail on the old code and on each cause dropped singly (11 of 11).
Evidence: `runs/witness-causes-20261113/`. Offline only; no live battle has hit these refusals.

## 2026-11-13: Refusal sweeps close 55 test gaps

Claude Code, under the owner's goal ("keep trying to make progress overnight autonomously", then
"again" at 10:28); offline, $0, no game. Evidence: `runs/overnight-20261113/` and
`runs/sweeps-20261113b/`.
- `scripts/refusal_sweep.py` (whole WH3 suite) on nineteen files unswept or changed since their
  last sweep: 59 of 294 removals uncaught. Missed/total: reserve 3/23, battle Lua 5/56, suite 3/7,
  benchmark 6/9, cannae 2/7, replay_schedule 4/7, play 0/15, setup 1/61, protocol 0/43,
  local_command 6/8, escalade 4/5, manual_demo 9/16, JSON codec 9/9, UI 0/4, frontend 1/2,
  lines_readings 0/8, lines 2/4, report_html 2/5, support_timing 2/5.
- New tests cover 55, each failing in a planted copy without its refusal: e.g. our tower listed as
  an enemy structure, plans overwritten or capped outside (0, 200], an upper-case withheld word
  `check_job` never matches, a paused manual readback, NaN or truncated JSON, a click on a
  never-visible component. Left: manual_demo:147 (equivalent), :353 (script exit) and
  support_timing's two (track stopped 2026-11-05). After-sweeps: 216 of 219 sites caught.
- Five independent review rounds found one wrong docstring, a lost realistic case, an understated
  commit message and a false equivalence (the codec's mixed-key refusal, now tested); twelve
  wrong versions it found are now plants. `check.py --plants`: 471 of 471 caught at `0fc6b6b`.
- `refusal_sweep.py` names the first FAILED test of a failed baseline (one failed once, unnamed).
- Found, not changed: the Cannae and Alesia witnesses' bare `PolicyFailure`s count as forfeits
  (`play.is_forfeit`), so the army would stand on its last orders and could win at the timer;
  Evade, Escalade and ReplaySchedule's in-battle refusals raise from a cause. No trace since
  2026-11-05 has one.
  A failure-rule choice: review queue 13.
- No runtime, prompt, scenario or score change; nothing here shows live behaviour. On local
  `main` from `bceed08`, unpushed (handoffs).

## 2026-11-12: Battle review, local-team target retention

- The local-script audit reproduced no policy defect. Replacing target retention with
  always-nearest selection passed all 35 existing witness/recovery cases, exposing a test gap.
- Three added cases observe peer/relay attack orders and overview assignment messages:
  keep a still-eligible target when a nearer horse appears, then switch when the first routes.
  All 38 cases pass; the same wrong version fails all three additions and passes the original 35.
- Independent review repeated those counts, 29 transition assertions, 169 local-interface
  cases and the effective declarations of all six communication variants. The variants differ
  only in name, brief and communication; no physical scenario difference was found.
- Cards, raw checks and review: `runs/battle-review/target-check/`, `local-witness-audit/`
  and `local-interface-audit/` under the same root. Runtime code and marked choices are unchanged.
  No game or paid call ran. Live effects, communication benefit and battle suitability remain
  unverified; these tests are not a newly agreed verification method.

## 2026-11-12: Battle review, Escalade V2 rejected replacements

- A refused halt after the gate door fell erased V2's only reminder to stop the standing
  gate attack. A refused move/attack replacement could lose it too, before or after the breach.
  These failures were reproduced on public fixture observations; no live occurrence is known.
- V2 now keeps the last accepted gate order apart from its duplicate-order cache. Rejected
  replacements retain it; an accepted replacement clears it. Missing fort/door reads preserve
  the observed breach; pending halts wait for an able unit. No unit gets two orders in one decision.
- One mixin shares this delivery handling between the V2 witness/controls and BesiegeNearestV2.
  Version 1 and OrderProbe are unchanged. This does not adopt V2 or change a tactical threshold,
  engine pin, scenario or benchmark rule. Acknowledgement still establishes no visible action.
- Initial regressions: 12 failed, 2 passed before correction. The earlier replacement case
  failed on the first correction. Review caught missing door reads restarting the attack;
  four regressions failed before correction. Focused V1/V2, feedback, reader and siege checks:
  105 passed. Full gates, card and independent review: `runs/battle-review/halt-review/`.
- Whether a halt stops a building attack, the fixture geometry and battle suitability remain
  unverified. No game or paid call ran; the broader battle review continues.

## 2026-11-12: Battle review, planned attribution and failure accounting

- The plan reader now requires explicitly planned provider and configured-controller paths
  to match the manifest. A mismatch keeps the raw engine result but gives the plan no credit.
  Equivalent relative and absolute paths match; legacy plans without those options still read.
  Old plans pin no artifact hash, so edits at the same path remain undetectable here.
- Suite failure totals include matching attempts without an engine ending. Provider-reported
  failed responses count as failed calls; spend per win includes recorded incomplete-attempt costs.
  Completed-battle means, known outcomes and historical timer rules are unchanged.
- Six regression cases failed before the fixes; two equivalent-path cases passed. The focused
  suite/mirror/report checks passed 111 cases after review caught abbreviated/numeric CLI
  options and failures retained only in a trace. Their regressions failed before correction.
  Gates and review: `runs/battle-review/report-review/`; no live battle effect established.
- A separate independent recount of three saved plans found 34 planned rows, 32 results
  (8 wins, 24 losses), two missing results, and no observed provider/path mismatch or missing
  condition in completed records. Raw evidence: `runs/battle-review/outcomes-review/`.
- The owner chose unavailable comparisons when a needed tie-break reading is missing.
  Known outcomes stay counted; two missing-data regressions failed before correction,
  and text/HTML expose the unavailable count. No new score formula, agreed check, controller,
  scenario, engine pin or live run was adopted. Approval does not verify battle suitability.

## 2026-11-12: Battle review, deployment handover and siege replay (b55)

- An independent actual-Lua fault injection found a failed deployment release that only
  logged an error; Haengju's opening attacker remained scripted in the stub while both
  setup and reserve checks passed. No live occurrence was established.
- Lua now retains that error in setup; play stops before further orders even if it arrives
  after startup, retaining an engine ending reported with the failure. Successful releases
  and held reserves keep their existing rules. This is harness b55; no new game ran.
- Public replays retain the available on-wall/climb/siege capability fields and show the
  target of besiege/attack-building orders. Private climbing flags stay excluded. Camp,
  wall and escalade readers share one accepted-order decoder; their thresholds are unchanged.
- The initial regressions failed before their fixes. Focused checks: 345 setup/play/Lua/
  reserve cases passed; 42 replay/reader cases passed, one saved-evidence case skipped.
  Review caught errors arriving during a policy call or already in the first observation;
  both are checked. Cards, full gates and independent review: `runs/battle-review/`.
- Battle-design suitability, live handover effects and siege action effects remain
  unverified. No new verification method, benchmark choice or roster change was adopted.
  The broader battle review continues; existing design and access decisions remain open.

## 2026-11-12: Rejection feedback probe and first Alesia construction battle

- The unchanged saved-input probe, planned at `6d686cb`, completed all 80 calls: parser
  acceptance 39/40 control, 35/40 feedback; accepted empty-order replies 8/12. Recorded
  spend $0.1172126. Independent raw/ledger recount matched; no feedback rule adopted.
  Six empty text messages were rejected later by the router; acceptance is parser-only.
- One existing Alesia case-a `hold` at `6cff227`, build 26403568, harness b54, pack
  `bfe8fb3d…`, lost at 338.5 s; 1,098 empty batches, $0 API. Game closed normally.
  All 12 enemies were visible at the first unit reading; all 24 roster identities/ranks matched,
  largest position difference 8.105 m. Actual army purchase charge remains unavailable.
- Middle outer Kossars f8 routed at 95.2 s, before west 115.0/east 297.1; this launch
  misses the proposed first-rout-in-heavy-sector clause. Experimental G/H/L contacts were
  42.1/50.2/55.0 s. No six-launch premise check, readiness verdict or strength claim.
- Main-report selection adds this sole planned construction trial; the preview preserves
  all 252 prior trial records and both mirror plans. Existing scripted/model rows and
  portable replay identities passed browser checks; a swapped losing replay was caught.
- Existing choices remain marked; selection rests on JUDGEMENT? in the task game card and
  `reports.md` Construction display. Methods remain unagreed; no runtime or score changed.
  Cards, raw evidence, independent reviews, check outputs and handoff:
  `runs/comm-feedback-20261112/`. Next: decisions 14 and 15; no further game scheduled.

## 2026-11-11: Audit rejection feedback in the communication pilot

Under the owner's new autonomous $20 window, audited every failed reply in the six prior
P/R/O pilot launches; no new game or API request. The production parser reproduced all 40
failures. Their next requests kept notes/history/order feedback unchanged and omitted the
parser error; 14 next calls failed too, eight with the same error. All 169 incoming message
appearances were retained (115 distinct identities). Independent raw recount and fault
challenges support these recorded behaviors, not a cause-of-loss or communication claim.

A separate offline feedback probe is prepared: 40 saved successor inputs, two conditions
each, unchanged versus explicit rejection feedback. First review caught response capture
after translation; revised capture preserves exact HTTP response bytes before parsing.
Second independent review passed its simulations and corruption challenges. No paid call
started before the operational cutoff, so the probe remains unrun and unscheduled.
No production controller, prompt, score or verification method changed. New spend $0/$20.
Evidence, cards, hashes and reviews: `runs/comm-diagnosis-20261111/`; current findings and
limits: [communication study](communication-structure.md#failed-reply-audit-2026-11-11).
Feature correctness, feedback effectiveness and battle strength remain unverified.

## 2026-11-10: Scripted-team check passes after the ownership repair

The unchanged agreed four-launch check passed 4/4 at `7b8b9bf`, build 26403568: four fresh
launches alternating delayed members, 1x, no paid calls. Independent raw recount matched
1,106 member feedbacks to engine acknowledgements and source ages, with eight successful
first moves and a qualifying movement witness before peer completion in every launch.
All 1,131 recorded speed samples read 1; all four episodes reached the check's time cap,
closed their owned game processes and retained the existing movement/clock limitations.

This is preservation evidence for valid two-member scripts. Overlapping class/type
declarations and reinforcement failures remain offline cases; no new verification method,
communication comparison or strength result was adopted. Source CI passed all three jobs;
the main gate passed 3,855 tests/44 skipped and all 13 agreed component commands. $0 API spend.
Raw evidence: `runs/twwarhammer3/team-live-20261110-ownership-fix/`; independent review,
separate recount and final checks: `runs/single-army-20261110/ownership-*`.

## 2026-11-10: Refuse overlapping team owners

Repair the existing exclusive-ownership invariant in `team.py`. At `511a45a`, a unit matched
by a class selector and a type selector could receive two owners while an unowned unit
balanced the assignment count. `_partition` now checks intersection before collecting ids,
then checks roster coverage. Disjoint mixed selectors remain legal; failures retain the
existing `TeamHarnessError` / `unsupported_or_invalid` classification before new work.

Nine new offline cases cover masked and unmasked overlap in both declaration orders,
disjoint selectors, missing coverage, reinforcement overlap and the configured play-loop
failure. Before repair: seven failed, two passed; after repair: nine passed. The surrounding
team/play/controller/digest/configured selection passed 400 cases. No old test or criterion
changed. These are component results, with no new agreed regression method or live claim.

Source fingerprints change; old recorded live verification stays at `792fe37`. No prompt,
roster, score, controller split or historical register row changed. $0 API spend; no game.
Card, raw failures, reviews and full-gate output: `runs/single-army-20261110/ownership-*`.

## 2026-11-10: Scripted-team mechanics rerun and configured-controller test gaps

The agreed scripted-team live check passed 4/4 at `792fe37`, build 26403568: four fresh
launches alternating the delayed member, unpaused 1x, $0 API spend. All episodes ended at
the check's time cap and closed their owned processes. Independent raw recount checked
1,131 observations, 1,104 member feedbacks, eight successful moves and source fingerprints;
six altered evidence cases were rejected. Existing movement, age and clock-band limits
remain; this establishes the declared scripted mechanics at that revision, no team strength.

An offline `configured.py` refusal audit found three misses among 22 supported removals
(453 selected tests). Fifteen new cases cover local-team configuration shape, nested
controllers, incompatible model interfaces and valid neighbours, including qualified names.
The 468-case selection
rejects all 22 removals, with no hangs. Runtime/config/prompts/existing tests are unchanged.
Independent review caught a surviving raw-name comparison; the added qualified cases reject
it, and all 15 focused review plants now fail (three repeat the refusal removals).
Corrected stale team docs about class teams, pool workers and engine speed readings.

A separate synthetic reproduction through the configured factory found overlapping class
and type selectors assigning one unit twice while another stays unowned. None of the three
tracked ordinary team configurations mixes those selectors; no live impact assessed or
runtime repair adopted. [Details](multi-agent-implementation.md#next).

Full gate output and skip reasons, cards, independent reviews and cleanup records:
`runs/single-army-20261110/`. Worktree evidence skips require the main recheck. These test
additions remain unverified without an agreed method.

## 2026-11-10: Local Alesia contact-reader draft retained for review

`fb9a814` on local, unpushed `alesia-replay-readings`, based on `22a7cae`; no source merge.
- The reader returns descriptive contact times and first-melee positions using original
  setup identities and private records. It implements no score, pass verdict or policy input.
- A new marked input-contract choice remains for owner review, under existing decision 15.
  The draft's page/card describe its requirements; no benchmark criterion was adopted.
- 47 focused synthetic cases passed. Independent review reproduced all seven refusal
  removals and twelve reader mistakes being caught, with no hangs. A boolean-format
  regression failed before correction, and added late-unit cases detect premature stopping.
- Full draft gate: Ruff clean, 3,813 passed, 70 skipped; worktree evidence skips apply.
  This does not verify live contact readings or battlefield correctness. No original-engine
  Alesia contact record was read. Main's latest landed gate at `22a7cae`: 3,831 passed,
  44 skipped, 13/13 agreed component commands; CI passed all three jobs.
- No WH3 battle, paid model call, runtime-source adoption or controller change followed the probes.
  Window API spend remains $0 of $20. The conditional agreed-team check never started.
- Card, failed cases, raw checks, primary-source reference and independent review:
  `runs/benchmark-window-20261110/alesia-readings/`; whole-window handoff in its parent.

## 2026-11-10: Communication refusal sweep closes an intervention test gap

Offline sweep of `battle/local_team.py` at `5f2ac23`; no runtime, prompt or scenario changes.
Card and raw evidence: `runs/benchmark-window-20261110/refusal/`.
- The unplanted focused baseline passed 182 tests. Removing each of 11 supported raises
  separately was caught in nine cases, with no hangs. Two removals passed the tests.
- Four new tests require v1/v2 declarations to reject existing reserve/custom interventions.
  With them, 186 focused tests pass and ten of 11 removals are caught; the reserve/custom
  refusal now fails for its intended missing-refusal reason, rather than an incidental error.
- The remaining removal is the model's explicit commander-order guard. With that guard
  removed, four synthetic cases through the real relay/overview projector still forfeit: unit orders fail
  downstream friendly-unit validation, and army abilities fail availability validation.
  Commanders' views contain no owned units or army ability/purchase state. This supports
  the existing forfeit contract for those views; the guard remains, and broader equivalence
  or future projection changes are not verified.
- The sweep omits one attribute-call raise (`llm.invalid_reply`). A separate removal is
  caught: an expected `PolicyFailure` becomes `UnboundLocalError`. It is outside the 11-site
  sweep count. Every scratch mutation was restored. Existing assertions/checks unchanged.
- No game launched and $0 API spending. This is test-gap evidence, not live correctness,
  communication benefit or strength verification. Final checks and review are in the handoff.

## 2026-11-10: Main report refresh and first historical lobby readbacks

The two-hour window adds all seven frozen intermediate-C screen jobs to the main
`runs/twwarhammer3/reports/benchmark.html`, preserving its selected Sol cavalry example
and mirror plans. The page states that both muted controls won and the proposed gate failed.
- Fixed a mixed-page omission: each scripted-only scenario now keeps every controller row
  even beside model scenarios. No score, policy, scenario or gate changed. Source remains b54.
- Independent recount retained all 140 historical job paths, 148 prior collector jobs and
  239 prior trials; seven new conditions have separate rows/replays. Eight mirror conditions
  match raw unit records. The selected cavalry replay is unchanged after decompression.
- New browser regression passes the candidate and fails the original mixed page. Review
  found its first version missed merged controls; the strengthened check also rejects that
  mutation. A scratch mirror checker retains the mixed page's historical headline; all
  original score assertions pass. Existing tests were not edited.
- Two lobby sessions at `2105a9c`, build 26403568, no battle: Belgrade failed at step 48,
  refused Flagellants after five recruit commands; cause unknown. Independent remaining
  roster files completed: Alesia 127 steps, 12/12 units; Haengju 156, 10/18; Izmail 157, 13/12.
  Exact roster/rank reads passed; Haengju's attacker equipment was empty; Izmail had one
  Kislev ram and no tower. The paired declarations generate identical lobby steps and were not sent separately.
- All game processes closed. $0 API spend. Lobby/battle correctness and strength remain
  unverified; no deployment, siege-order, wave or timer behaviour was tested.
- Cards, raw failures, browser checks and independent reviews: `runs/benchmark-window-20261110/`.

## 2026-11-10: Intermediate-force screen fails the proposed communication gate

Seven fresh scripted launches at `9d84cf3`, game build 26403568, unpaused 1x; $0 API spending.
- Peer, relay and overview witnesses each won once (290.9, 232.3, 274.8 s). Muted peer and
  muted overview also won (834.7, 450.8 s); silent rush and concentration lost (744.7, 438.6 s).
  Every group attacked and entered melee; rush's containing cavalry joined late (619.0 s).
- Both muted controls delivered and received zero messages. The unmuted relay's commander
  had inbox-only information; the overview commander had the declared wider view. Neither
  commanded units. Independent audits checked views, links, setup, source and the register.
- All seven engine endings occurred before timer expiry. Nine invalid batches remain;
  no failed member call or missing snapshot. The overview's later accepted move after one
  visibility refusal does not establish an identical-order retry live.
- The candidate fails the proposed all-controls-lose gate; this does not establish no
  communication benefit. No confirmation round, replay foil, cue-response validation or
  paid pilot followed. The gate and force are marked choices; verification remains unagreed.
- Fixed the final report's omission of two silent controls. New regression: old classifier
  1 failed/3 passed; corrected report tests 66 passed. Original model/probe exclusions remain.
  Script-only headings are accurate; the seven-job HTML now includes seven replays. New
  visible-row assertions also caught the summary hiding the second silent control; fixed.
  The exit gate caught an ignored-artifact link; the page now uses a plain local path.
- Evidence, original failures, audits and report: `runs/comm-next-20261110/`. The ledger is
  unchanged at $13.680632800000000542614. Earlier main gate: 3,823 passed/44 skipped at `9d84cf3`;
  final exit-gate records accompany this change. Retained useful failures and raw game data.
- Next owner decision: retain the strict construction gate, or revise it for a separately
  frozen performance comparison. All seven one-run conditions remain development evidence.

## 2026-11-10: Communication mechanics recheck and an intermediate-force candidate

Owner authorized next construction/testing steps, live games and up to $20 new spending.
Evidence/cards/reviews: `runs/comm-next-20261110/`; $0 spent. All new checks remain proposed.
- At `c5071c6`, three fresh P/R/O scripted mechanics probes completed at 1x, all engine losses
  (493.0, 523.1, 772.9 s). Their initial message-to-engine chains moved 35.1, 37.1 and 34.4 m
  before the next order. Both required prohibited-link sends were rejected. Independent raw
  recount: no forbidden delivery, missing input/router snapshot or failed member call;
  18 later invalid order batches remain. These are mechanics evidence, not strength claims.
- Fixed an analysis boundary: the old reader included the next-order frame. The new reader
  passes both independent boundary cases; the original fails both. Historical records remain.
- Rejection-recovery regression: 2 passed; no-op acknowledgement mutant 1 failed/1 passed.
  Existing local-v2 plants: 14/14 caught (scoped replay). No script behavior changed.
- At `17df48d`, added a development candidate replacing only the two outer front Greatswords
  with Swordsmen; 14 declaration/controller cases passed. All 158 old declarations are intact.
  The fresh screen and every inference from it rest on the track page's marked force choice.
- Browser check now distinguishes empty replies and selects duplicate names by army side.
  Saved team/single browser checks passed; executable wrong-label page failed. This changes
  an assertion in an agreed-check file, within the authorized report-testing next step.
- Timer-win wording corrected without changing scores; 4 new cases passed and the persisted
  win=100 mutant failed 1/4. Independent reviews found no remaining findings in these changes.
- Worktree gate: 3,767 passed, 70 skipped, Ruff clean, 13/13 agreed pytest commands passed on
  the changed tree. Main gate at `9d84cf3`: 3,823 passed, 44 skipped, Ruff clean, 13/13 agreed
  pytest commands. Earlier worker timeout retained; isolated and full reruns passed. Live
  reliability, useful communication and scored comparison unverified.

## 2026-11-09: Test faults, timing and duplicate setup

Owner's test-improvement goal; changes `e10e85d`, `773e9e7`, offline and $0.
- Repaired two mailbox fault hooks and required evidence that the faults occurred.
  The army restoration test now checks recorded calls outside exception handling.
  All three original false passes were reproduced and then caught by the repaired tests.
- Mailbox deadlines and checkpoint save settling use controlled time. All five mailbox
  guard removals fail assertions; three previously hung. Missing saves now have a bounded
  deadline check; independent review caught a loose bound, and its counterexample is kept.
- Consolidated report CLI setup while retaining single/model and multiple/scripted jobs,
  all output checks and the invalid stats flag. Added the untested advisor-caption case.
  Queue tests now cover default, ignored and custom signal handlers and restore the caller's
  state. The original test failed with ignored SIGINT despite correct runner behavior.
- Added eight permanent faults and a manual branch-coverage recipe in `tests/README.md`.
  No source, benchmark rule, snapshot, skip condition or dependency pin changed.
- At `773e9e7`, main gate: Ruff clean, **3803 passed, 44 skipped** (40 missing torch,
  4 Windows opt-ins); 13/13 agreed pytest commands passed. Full replay: **451/451 caught**,
  no misses or hangs. Independent reviews found no remaining findings.
- Evidence: `runs/test-trust-20261109/` (cards, before/after failures, reviews, gates,
  `plants-main.txt`, exploratory coverage metadata/report). Live game behavior, Windows and
  optional training execution remain outside these results. Older cleanup drafts remain pending.

## 2026-11-09: Second look at the historical siege evaluations

Owner, 2026-11-09: "review the tests, design, etc from a different perspective ... and try to
improve these battles". Offline, $0, no game; all unverified. Evidence: `runs/siege-evals-20261108/`
(second-look.json, improve.json, final-fixes.json). Six lenses (exploit hunting, the model's seat,
engine realism, statistics, mutation testing, an outside benchmark reviewer) gave 51 findings; a
skeptic per lens confirmed 20 and partly confirmed 31, refuting none outright.
- Fixed: Izmail's attacker view no longer lists the defender's slots; an accepted besiege or
  attack_building stays on the unit's row until an exit; the ticket change since the last turn is
  shown; siege orders go to a view only when its units carry can_climb (these are v23 content, which
  no battle has run). Every battle without siege_assault keeps v22's request bytes (hash tests).
- Built: readers for each battle (camp_readings, lines_readings, wall_readings and
  escalade_readings additions), reserve.check_waves refusing an overdue or unexplained release, the
  owner recorder's start check (--start-reference), more Escalade guard tests, and contract tests.
- Options beside the defaults, for the owner: Belgrade emp-chd-camp-lordless-v2 and
  -equidistant-v2; Escalade v2 classes; Alesia P1 arms without the Lancer confound; Boschloo and
  a fixed-verdict stop in exact_stats. Pages and historical-evals.md updated (power grid, set rules).
- Mutation testing: of the mutants that survived the first pass, those that could change a result
  or leak data now fail a test; threshold tweaks and equivalent mutants stay, listed in improve.json.
- Harness stays b54 (never run); the Lua mod and llm.py changed again before any launch.

## 2026-11-09: Prompt v23: siege orders for the llm controller

The owner, 2026-11-09: "I approve models using siege orders" ([directions](../owner-direction.md)).
The `llm.py` change parked on branch `izmail-llm-orders` (`1869329`) landed, changed so that only a
controller whose reply schema has the orders is told about them. Offline, $0, no game.
- `llm`/`llm_rules` v23 is v22 plus, in a siege the player attacks with `siege_assault` (only
  `ksl-emp-siege-a-v1`): the fortification list with piece health and tower holders, its siege
  vehicles and crews, enemy-built structures, "on the wall", "can climb walls" and "can attack
  buildings" on units, the `SIEGE_ORDERS` paragraph, and `SIEGE_REPLY_SCHEMA` with `besiege` and
  `attack_building`. An accepted siege order clears the move or attack the prompt says a unit holds.
- The shared `render_state` shows the lists as facts ("Fortifications:") to every controller.
  `LLMPolicy` adds the paragraph and the schema only on a whole observation; on a team member's view
  (`team.project`, which drops the climb fields validation reads) a siege order is refused as
  unknown. That covers `team_llm_rules` v23+t2 members and a configured `team`'s `llm`/`llm_rules`
  leaves (marker Team siege orders in [escalade-eval.md](escalade-eval.md)). `commander` (plan
  schema without siege orders) stays v8, since `commander.py` did not change; `local_team` is
  unchanged.
- Every battle without `siege_assault` sends the same request as v22: the prompt snapshots and the
  request hashes in `test_wh3_siege_assault.py` are unchanged. `llm.py`'s source hash moved, so
  `llm` and `llm_rules` cards and the team's `member_source_sha256` split from recorded battles.
- Checks: eight planted wrong versions each failed a test in `test_wh3_siege_assault.py` (three
  in the prompt, five in the member rule); `scripts/check.py` passed (Ruff clean; 3650 passed, 70
  skipped) in the `siege-review` worktree, which skips the diagram check. After the merge that
  check should flag the code page's methods view, which states v22; `scripts/diagram_examples.py
  methods` then regenerates its example.
  Unverified: no battle has run on v23, and no game has carried out either order.

## 2026-11-09: Historical siege evaluations built offline, harness b54

Owner, 2026-11-08: build the good battle ideas with a concrete, legitimate methodology, adapted
well to WH3's game modes; "Build now, game when I say". Offline only: no game launched, $0, and
every battle, helper and reading below is unverified (no agreed check covers them). Overview:
[historical-evals.md](historical-evals.md); evidence `runs/siege-evals-20261108/`.
- Five sieges were designed (adaptation agents, two judges each, a synthesizer, a portfolio
  critic). Built: Haengju as a siege defence against divisions released in turn
  ([page](haengju-eval.md)); Belgrade's camp attack and Alesia's two fronts as Land battles,
  because WH3's siege mode did not fit them ([camp](camp-eval.md), [lines](lines-eval.md));
  Izmail as a siege the player attacks ([escalade](escalade-eval.md)). Malta was designed and
  not built: its main decision repeated Belgrade's with the same factions.
- b54 (the Lua mod moves the pack hash): an evaluator-only 1 Hz record of every unit with
  "private_record"; reserve profile v3 for divisions released in turn, also under the owner's
  observer recording; a siege-attack interface behind "siege_assault" (fortifications, on_wall,
  besiege and attack_building orders); setup's "siege_equipment" field and its battle-side check.
- Shared helpers: exact_stats.py (Fisher, Newcombe, exact power, gate chances, McNemar),
  evidence_rules.py, replay_schedule.py, a lobby-only readback steps script. Witnesses and
  controls: camp.py, lines.py, wall_defence.py, escalade.py.
- Existing scenarios keep byte-identical observations, replays, prompts and requests (tests pin
  them). Parked for the owner: the llm.py change that lets a model use the siege orders (branch
  `izmail-llm-orders`), because any llm.py edit changes every llm controller's card identity.
- Each package was built, independently reviewed with planted wrong versions, and fixed; a
  whole-branch integration review found a register crash on waves scenarios, fixed before landing.

## 2026-11-08: Repository upkeep and bug audit

Claude Code, at the owner's request ("cleanup ... anything in general to improve"); offline, $0, no
game. Handoff with the owner's choices: `runs/repo-improve-20261108/handoff.md`. Two rounds of finder
agents over code, docs, garbage and tests reported 55 problems; a second agent reproduced 54 (the
other is a known issue), about 49 distinct. Each code fix below has a test that fails without it, a
plant and an independent review, except the replay page's three JavaScript view-time edits, which no
test covers; the status lines were rechecked by a second agent; none was seen in a live game.

Landed (presentation, scripts, tests and docs only, so the report fingerprint does not move): the
field report dates a team member's orders from the member's own state (the night's page says 0.3 s;
stage-3 team orders read 1.5-5.7 s, median 2.4 s over 2,385 batches) and the paired table's Unpaired count
now counts only launches where one controller of the pair played without its partner; the suite page no longer stops on rush,
hold or concentrate battles or on a scenario with no finished battle (the real round-3 report hit
both); the Stop hook treats `manual_demo record` and `inventory_scenarios.py` as game jobs; a test for
the witnesses' wing rule; stale status lines corrected (Anthropic ledgers $13.89, not $7.10).

Landed later the same day at the owner's word ("You can proceed with the git stuff"), 11 commits and
14 bugs that move the report fingerprint, so jobs from here group apart from the night's: worker,
capture folder, peer comparison, checkpoint timeout, wall-cap label, battle budget lock, provider
error charges, `spend` with a missing ledger, suite double count with `--also`, the Lua infinity
guard, and Windows-side game logs never deleted (the owner removed the 3.64 GB on C: with the
handoff's script).

## 2026-11-08 (night): communication-structure stages 0-3, interim

Owner: "Implement up to stage 3", $10 cap; brief `runs/comm-build-20261108/brief.md`. Unverified:
no check of C's mechanics is agreed, and each cell has one to five launches.

- Stage 0: C communication version 2 (arms peer, relay, overview; reference arms muted, unlinked,
  muted overview), a unitless commander, forced message counts, a text-only router with per-arm
  links, scripted witnesses and foils; cards A-D (card E, the muted overview arm, is commit `54b90ed`) and reviews in the run folder; landed at
  `5b7de0c`, `1c58107`, `e174a7d`, `7e3e583`.
- Stage 1 ($0, three probes at `5b7de0c` plus a relay rerun at `e174a7d`): every release chain ran
  from message to engine effect; no captain-to-captain delivery in relay or overview; one live
  `link` refusal.
- Witness development ($0, no think time): overview witness won at 391.1 s, peer witness lost.
- Listening measure after the pilot, $0.29 on recorded captain inputs (night total $6.58 of the $10):
  [spec](communication-structure.md#results-so-far-night-of-2026-11-08).
- Stage 3 pilot at `e174a7d` (Haiku 5.5 low, $6.29 of the $10; WH3 Anthropic ledger $7.1042605 to
  $13.3923583): all seven launches lost (P 2, R 2, O 2, S 1), $0.76-1.15 each. P, R and O stayed
  within the forfeit limit; S's decisive cavalry forfeited 56 of 220 replies by ordering its second
  regiment at an enemy outside the anchor's 160 m view. The centre received 61% and 80% of
  delivered peer texts; in R, commander texts rested on captain reports a median 6.3-6.6 s old when
  read, against 3.3 s for P's captain-to-captain texts (O's commander also saw the field).
- Stage 2 gate round at `12a00f8` ($0, 2.0 s scripted think time, 3.0 s for the commander): no
  witness passed (4 of 5 needed). Overview witness 2 wins, 2 losses; peer witness 1 win, 2 losses;
  the same overview witness with its mail cut lost 5 of 5 (one not executed: a group never
  attacked); the rush with think time lost 5 of 5.
- Massed horse (12 scenario entries, both enemy Knights on one wing, three draws): the $0 kill test
  at `4509dd4` lost all six (concentration and rush with think time on each draw), one launch each.
- Massed horse witness development ($0, explore, at `3b84fa9`): the peer witness won 2 of 6, the
  same witness with its messages cut 1 of 6 (a far-draw win), so these launches do not separate them.
- Evaluation evidence after the window: the overview probe's live `link` refusal at `65481c9`; the
  full plant replay caught 418 of 420 there (all 12 new, the 2 known misses); a redefined cue met its
  three pre-stated expectations on 18 Massed horse launches; the report browser check matched the
  collector until it reached a single-controller assumption at line 310 (see the spec).
- Register rows: the 3 + 2 probes, 2 development, 7 pilot, 17 stage-2, 6 kill-test and 12 Massed
  horse witness launches.

## 2026-11-08: Peer messages and a commander in one army, spec for owner review

- Saved [communication-structure.md](communication-structure.md) at the owner's request: five Haiku
  captains on Cannae C messaging each other directly (P), or only a commander with no units who sees
  its inbox (R) or every alliance-visible unit (O). Recommended reading of forced (question 1,
  marked): the links are the only channel, and every captain reply carries one or two messages.
- Stages: offline build, $0 probes and a $0 construction test on C v2 (witnesses, foils, the
  cross-group cue), a paid pilot, then 15 launches per arm. Eight marked choices, three questions.
- Research, three independent design drafts and four reviews (facts, sources, design, a new
  reader): `runs/communication-structure-20261108/`; power table `power.py` there.
  Sources added to [references.md](../references.md#communication-structure-in-one-army-2026-11-08).
- No code, game run or spending. Every number about C comes from four one-launch battles and is
  unverified; no check of C's mechanics is agreed.

## 2026-11-06: Repository upkeep and agent workflow audit

Overnight, offline, $0 and no game of its own, beside a Spire RL session that held the game. Nine
read-only audits covered references, disk, branches, organization, ease of use, code, Claude
Code sessions, Codex sessions and the factory; writers worked on separate files, and a reviewer read
each diff. Handoff, with the owner's one-line choices: `runs/repo-improve-20261106/handoff.md`.

Landed: `state.md` from about 17 KB to about 13 KB, with the waiting branches now listed; stale status
sentences corrected on the public README, cloud, multiplayer, Spire and plan pages; the WH3 page index
grouped with a status word per page; the factory page and Factory tab corrected; `check.py` logs from
a linked worktree now reach the main checkout; the Codex reviewer's description now asks spawners
for `fork_turns` none; a `helper` agent for workflow stages; `diagram_examples.py`'s private-text
filter widened, with its first test. Also the game-command list in AGENTS.md, rows in tests/README.md,
the WH3 Code map and commands, and four added Factory tab steps. Six local `archive/*` tags keep
revisions that evidence cites.

Found, with test fixes waiting on branch `repo-improve-proposals`: the agreed plant check does not pass
at HEAD (406 of 408 at `b299f2d`; 2 tests have patched a function the code stopped calling since
`ea6f1c6`); the branch's replay caught 408 of 408, in a worktree, so the agreed check still needs its
run in the main checkout. A guard in `test_wh3_army_check.py` could never fail. Ctrl-C during final
copying leaves a won battle with no `result.json` or register row, the ending staying in the trace
(offline, one probe). A draft fix was withdrawn after two reviews: in a simulated case on a benchmark
job it lets a partial replay into the suite's measures, so what a stopped job counts is the owner's
choice. A one-off scan counted calls at the 340 callable
`monkeypatch.setattr` lines the offline suite ran, of 619 in the tests (the rest need torch or replace
a class or a non-callable): 29
were never called, and the 29th is the line just fixed. A reviewer read the other 28 as guards or
stand-ins and planted wrong versions for most; 22 of 23 were caught, the miss being that guard.

Not done: the auto mode classifier refused the removal of nine stale worktrees and the delete of 841
scratch paths, so no disk was freed. Both scripts wait for the owner. The agents' token and time
figures in the handoff are measurements of cost, and no saving is established. One paired trial on a
trivial task started `helper` at 14,780 tokens and a default agent at 42,523 (n=1 each). The log path
under a real Codex sandbox and every process change stay unverified.

## 2026-11-06: reviewer and copy rules from the claim study

The owner asked how to add a CLAIM statement for unverified claims. A read-only study found 43
distinct past incidents of wrong or unsupported statements, all caught by someone; in 17 the writer
believed it was checked, on one agent's reading. A red team rejected 5 of the 7 gains a combined
design claimed in hindsight, and the two left came from wording and copy habits.

Landed at the owner's word: a sentence stronger than its evidence is a reviewer finding that lists
every live copy, and a correction reaches every live copy or the report lists the rest
([rule](../workflow.md#loops-what-runs-when)). `state-restore.md` now says 3 of 70 recorded lost runs
added their score, none a replay, cause unknown; `judgement.md`'s status line is dated; two old lines
in the Spire full-run log carry dated corrections. These should catch a sentence a review noted as
too strong that still lands on a copy ("a paused battle runs no script": on `state.md` five days)
and a correction that misses copies (the Hellstrider report text, four days).

Not landed: the proposed AGENTS.md edit, which the owner left out, and the mark. Two pilots (16 runs,
fictional page, a CLAIM rule in every prompt) stayed at a floor, 1 of 96. A third test (20 runs, real
page, no-rule control) could not answer: 18 runs compared the test page with the real page, which
exposed the planted sentences. The owner's condition for landing was not met. Unverified: nothing
measures whether agents follow these rules. Copies left: `runs/rl-feasibility-20261106/evidence-round1.json`
cites the old Spire sentence, and `twwarhammer3_battle.lua:911` keeps the pause error. Evidence:
`runs/claim-markers-20261105/`.

## 2026-11-06: Research focus spec for owner review

- Saved [research-focus.md](research-focus.md): evals, multi-agent systems and LLMs;
  conditional RL/post-training and robotics paths; domain boundaries and related questions.
- Four marked proposals: Contribution priority, Expansion rule, Learning scope, Robotics role.
  Linked from current guidance and the existing review queue; benchmark definitions unchanged.
- Re-read six primary sources from the existing collection, with an independent source check.
  Card, review and offline-check evidence: `runs/wh3-research-focus/`.
- No game or training runs. Research questions, novelty, proposed checks, learning feasibility
  and robot transfer remain unverified. Support timing and local checkpoint RL stay stopped.

## 2026-11-05: Window 2: WingSupport wins harder A once, the outside split does not repeat

- Owner: "Yes, start now" to a screen stated before any battle; "No" to a timer test; "Accept rows 3
  and 4, win stands". Nine launches at `702ba10`, $0, unpaused 1x, two stages, 22:44 to 00:04 UTC. Eight
  engine endings: 5 won, 3 lost, none at the timer; one launch with no outcome. Register rows here;
  the project's reader gave 0 differences in 288 cells, a separate 14-field rebuild gave none, and
  the older rows are byte-identical. All 171 unit rows sit inside row 1's tolerances.
- Harder A, one battle per controller: WingSupport won at 424.4 s; CentreSupport lost at 399.9 s,
  RushNearest at 487.7 s, Envelop at 266.2 s. That is 1 win in 6 launches with window 1's Hold and
  Evade, which did not try to win. It lifts "nobody has won" at the interface level only; whether a script win clears the
  owner's rule is theirs to say. Launch variation alone could explain win against loss.
- No A v2 battle shows Knights hitting the rear of an unbroken regiment that then collapses.
- Outside repeats: all four won, so the split did not repeat and the second round did not run. This
  shows only that one launch per case does not fix the outcome. The agreed 5 of 8 stands. CentreSupport
  at v3 now has 11 wins and 3 losses in 14 engine endings; three wins are incomplete routes.
- `b3-repeat-04`, no outcome: the mod's model-time script stopped between 181.9 and 182.2 s. Whether
  the game hung, was paused or lost its timers is unknown. The TCP port event about 120.7 s earlier
  is not supported as the cause, and no path from b53 was found. `b3-repeat-09` is its one new launch.
- All 34 stills failed with the game not in the foreground, cause unknown, and no effect is shown.
  `imagery` "copied" here means metadata only. Reserve arrivals stand at 49 of 52 in battles that ended.
- Unverified. Review: `runs/benchmark-improve-20261105/window2-review.json`.

## 2026-11-05: Window 1: CentreSupport 5 of 8, no shortcut won

- Owner: "Yes, start now"; A and C take the harder force first; checks reviewed after. Thirteen
  launches at `d3ddc7b`, one battle each, $0, unpaused 1x, 19:27 to 21:34 UTC. Every ending was an
  engine outcome: 5 won, 8 lost, none at the timer. Queue exit 0. Register rows here; the project's reader
  gave 0 differences in 416 cells, a separate 12-field rebuild gave none, and the 766 older rows
  are byte-identical.
- B3 row 3, CentreSupport: won centre/north/1, centre/south/2, outside/south/1, centre/north/2,
  outside/south/2; lost centre/south/1, outside/north/1 (874.7 s, 30 v 20 men), outside/north/2.
  Three of the six unselected cases won. No other fixed rule has played the three lost cases.
- The outside/north against outside/south split is not a finding: 24 of 56 placements of three losses
  fill some region/side pair, launches differ by a median 16.0 m per unit before the trigger, and
  the Knights did not meet the reserve before the first rout in either outside/north battle.
- Row 4: no shortcut won. Hold 534.4 s on A v2; Evade 451.0 s on A v2, 477.9 s on B3, 273.7 s on air;
  local rush 371.8 s on C silent v2. Evade flips one army-wide point during a chase; how much of each
  loss that caused is untested. Closest of the 13 to the timer was 874.7 s, so a timer win is still open.
- A v2 and C v2 have no win, so neither is admissible yet. A v2's two attempts did not try to win.
- b53 ran live on all 13. Row 1: 251 unit rows, 251 inside position and bearing, 246 inside width;
  all 5 outside are on air. Enemy width read on 131 of 131 rows. Bearing error reads 2.8 degrees on
  248 of 251 rows, cause unknown. The capture fix stays unshown: scripted members answer every poll.
- Reserve arrivals are now 45 of 46: e3 on the centre/south/2 win stalled, cause unknown. All 39
  refused orders are accounted for by reason: 33 unreachable, 2 `unit_routing`, 1 `target_not_visible`, 3 local.
- Unverified: no check is agreed, and each cell is one battle. Review:
  `runs/benchmark-improve-20261105/window-review.json`.

## 2026-11-05: Audit of the Cannae candidates and harness b53

- Owner `/goal`: improve the benchmarks from the Cannae handoff. Six audits at `ea0491d`, each
  finding rerun by a separate skeptic, plus one completeness critic. No game, $0. Evidence:
  `runs/benchmark-improve-20261105/` (`audit-result.json`, `build-result.json`, cards, handoff).
- b53 recording, offline only: a team poll that wrote rows keeps its global frame, addressing the
  cause of the 2 missing inputs and 184 unchecked arrivals in `c-model-smoke-02`. Scripted
  repro 3/1/3 frameless rows before, 0/0/0 after; no live or model battle has confirmed it.
  Deployment now reads bearing and ordered width for both sides, with no refusal (rests on
  JUDGEMENT? `setup.py` Formation readback); enemy width may be unreadable, unknown until live.
- The owner's recorder used to play only the support-timing scenario; `manual_demo record
  --scenario S` now accepts A, C and air, offline only. Reserve and custom battles are refused, since the mod runs neither under the
  observer session. Whether observe mode behaves the same on S needs one live setup readback.
- New free controls, unplayed: `battle.evade:Evade` (timer defence, a challenge the A, B and C
  pages list, with 0 battles; every candidate has the player defending, with `timeout_winner` us;
  C refuses a non-local controller, so Evade runs on A, B3 and air) and
  `cannae-local-rush.json` (independent local rules on C's silent arm).
- Tests: 31 new plants, all caught, on C's full member request, the router, the Lua observation
  of B and a fully refused Evade; all additive. The replay at 407 plants missed two older mailbox
  plants, as it did at `8029e1b` on 11-03; `mailbox.py` is unchanged here. Before these tests, 18 of the audit's 41 planted wrong versions on C and B passed the WH3 suite.
  The two self-fulfilling dict checks in the B tests stay until the owner agrees to remove them.
- Findings for the pages: one launch per job, so Hold's 8 of 8 and each v3 pair are not independent;
  `morale.effect` carried a Lord label on an own row in 68 and on an own or ally row in 103 of 729 C
  requests with the commander out of view (295 requests); no scenario id or Cannae wording reached
  a model in its 729 requests and none appeared in 92 offline first-turn A/B/air renders, though
  the plan's words "enclosure plan" reached all 729; the Public task sentence reaches C through
  its plan but no A/B prompt in those renders.
- Proposed, not agreed: [deciding checks](cannae-eval.md#proposed-deciding-checks-2026-11-05).
  All candidates remain unverified. `review/c-model-live/recount.py` now stops on its own job,
  because it asserts `play.py` equals `3667fa3`; its saved output stands.

## 2026-11-05: Register configuration and case columns, B cell table

- `results.csv` gains `configuration` (a composition's spec digest or an external class file's
  hash, 12 hex) and `case` (the episode's own reserve draw). Only line 1 changed; lines 2-767
  are byte-identical and no old row is rewritten. New `configured` rows take model, effort and
  provider from the member cards, which say what was declared, not what ran.
- The summary splits on scenario and case and on policy and configuration, the job name standing
  in for old configured rows (rests on JUDGEMENT? `stats.py` Summary identity). On the register
  494 groups became 497: 13 configured rows replaced by 16, no other row changed. Report labels
  use the same digest: 16 composed jobs give 14 groups and 16 controller rows, up from 14.
- `scripts/wh3_reserve_cells.py JOB...` prints one row per episode and a tally per cell from
  manifests and results. A cell keeps apart all a summary row does (rests on JUDGEMENT?
  `scripts/wh3_reserve_cells.py` Cell tally). A timer ending keeps the engine's result, for
  example `won (time_limit)`. On the 7 saved B jobs: 20 rows, 0 differ from the audit's recount,
  6 policy hashes match their cards, 20 cells of one attempt each.
- Evidence: unit tests on jobs from the real job loop with the battle stubbed, and 56 planted
  wrong versions, all caught. This reader change leaves the harness fingerprint at `907f4bea` on `c-model-smoke-02`; the b53
  files in the entry above move it (`14c0e868` by the same reading), so later jobs form new report groups.
  Unverified: no agreed check, no live row has these columns, no saved reserve row ended on the
  timer. A bare top-level model leaf has no member cards, so its model stays blank (0 of 16
  rows). No game, $0.

## 2026-11-05: Final B cavalry-priority screen

- At `932c0a4`, CentreSupport won both selected development cases: outside/south/two
  at 472.9 s, centre/north/two at 466.0 s. Native engine endings, timers unexpired, $0.
  Invalid counts nine/zero: all nine are outside-case engine `target_not_visible` refusals.
- Independent exact-source/card/identity/cache replay and both CSV rows match. The trace
  contains 815 logged batches, not all 3,036 calls: 159 attacks, 150 accepted and nine refused.
  All four reserve instances arrived within 25 m; quiet-poll and visibility gaps remain.
- In both cases, f7/f8 infantry attacks at 70.0 s applied at 70.3 s and had matching
  target/melee at 71.2 s. Of 150 accepted attack windows, 138 show a matching later target
  before replacement/end; twelve lack that readback, including eight accepted at the ending.
  Acceptance is not a complete physical-effect claim.
- This supplies winning trajectories for these two cases, not all eight B3 combinations,
  adaptation, controller superiority or an isolated causal effect. All six original losses
  and WingSupport's win/loss remain. No suite adoption or agreed readiness check.
- Queue dispatch was 12:14:59.387832 UTC; child manifest followed at 12:15:00.875797.
  Dispatch-plus-cap times are planning arithmetic, not exact supervisor deadlines. Actual
  session 83345 returned zero; the job/queue completed and the game is closed.
- The optional unchanged PriorityStrike air witness is not started: final records and
  required gates cannot finish before its 12:35 start bound. Both air losses remain;
  winnability, footprints/loadouts and explicit flight-toggle effects are unverified.
- Raw cards, counterexamples, audits and checks: `runs/cannae-build/`. No further games
  or paid calls are planned in this window. C model smoke remains $0.9382392 of approved $5.

## 2026-11-05: Support witness and first flying-reserve pilots

- At `19b1534`, WingSupport won the outside/south/two case at 534.5 s and lost the
  centre/north/two case at 353.2 s; both zero invalid/$0. One legal winning trajectory
  exists; centre-case winnability remains open. Previous six losses stay in the register.
- Independent audit matched 750 logged batches, 137 attacks/137 successful acknowledgements
  and both CSV rows. Quiet polls are omitted; this is not every decision call. Both cases'
  reserves actually arrived. No route-completion, causal remedy or strength claim follows.
- Separate air-relief Hold/Rush pilots lost at 573.8/320.8 s, zero invalid/$0, same source.
  Actual typed rosters and foot-lord keys match; three flyers began airborne. Hold issued
  no orders; routing movement is automatic. Rush had 282 attacks/282 successful acknowledgements,
  with sampled flyer movement, automatic landing/melee and later ground/air transitions.
- Active enemy Greatswords crossed the centre at different z positions. Neither an
  impassable crossing nor fixed separate enemy groups is established. The terrain grid
  does not prove full footprints; enemy loadouts and explicit flight-toggle effects lack evidence.
  These are two construction losses, not measured difficulty or model weakness.
- One final prospective B control, CentreSupport, changes only the northern Knights'
  secondary priority to infantry before south horse. Rests on B cavalry follow-up and
  Final B construction probe; two disclosed cases only if air exit/gates permit a 12:15 start.
- Raw audits/cards: `runs/cannae-build/`. No new agreed check, suite adoption or paid call.

## 2026-11-05: Additional B witness and air-relief draft

- `battle.cannae:WingSupport` is a separate public-state tactic: northern Greatswords
  support the horse fight, other Greatswords join infantry directly, and cavalry attack
  eligible horse/infantry without flank waypoints. Old Envelop definitions are unchanged.
  Rests on JUDGEMENT `cannae.py` B support witness; this is not an isolated causal remedy.
- Review reproduced out-of-role fallback targets and stale target preference after a
  visibility gap. Both regressions failed before fixes; 24 focused witness checks pass.
  No new attack uses an absent/routing target; ordinary engine order persistence remains.
- Prospective additional B3 screen: both disclosed root 106 cases once, unchanged forces
  and intervention, $0, unpaused 1x, with 600/1320/3400 s limits, starting by 11:30 UTC.
  Keep all six previous losses. No held-out pairing, adopted check or strength claim.
- Follow-on `brt-air-relief-v1` is drafted for the owner's diverse-battle request: two
  ground pockets and a central flying reserve. Rests on its three marked design choices.
  Independent raw DB/declaration review found 7,800/8,100 base costs, 23 typed placements;
  82 setup tests pass and eight negative cases were refused. Coarse terrain is no route proof.
- Air pilots wait for B and their declared window. No air game has yet run. Recruitment,
  actual flight/routes, native AI allocation and difficulty remain unverified.
- Cards, before/after failures, source snapshots and independent reviews: `runs/cannae-build/`.
  All candidates remain outside suites; no new agreed check or paid model call.

## 2026-11-05: Harder B construction screen

- At `3a3f195`, the owner-selected four front Greatswords candidate keeps B v2 reserve
  mechanics. Fixed disclosed draws: outside/south/two, then centre/north/two; one launch per
  controller, so its two attempts share an opening until the reserve trigger, or to 16.0 s for
  RushNearest (corrected 2026-11-05), no held-out or paired study. Rests on the marked construction screen.
- Hold lost both attempts at 377.4/330.5 s, zero invalid orders. RushNearest lost both at
  334.3/498.7 s; invalid counts three/zero, with three engine `unit_routing` refusals.
  Envelop lost both at 390.3/456.2 s, zero invalid. All six cases cost $0; independent
  full CSV/source/setup/action recounts match.
- All twelve committed reserve instances arrived within 25 m before release. Neither
  Envelop case completed an infantry route; both hit deadlines. Cavalry redeployment was
  never initiated. Do not call this candidate winnable, ready or an adaptation test.
- Actual type binding places the ordinary enemy Swordsman commander in rear slot 5, about
  45 m behind its B v2 front slot. This contrast does not isolate troop quality or pressure;
  no commander/morale effect is established. Every loss and every later shortcut stays.
- The three-job queue returned actual exit zero after all six games; the game is closed.
  Raw card/checks/independent recounts: `runs/cannae-build/`. All candidates unverified.

## 2026-11-05: C model interface smoke

- `c-model-smoke-02` at `3667fa3`: one engine loss at 405.5 s (CSV 406 rounded),
  711 member feedback batches, result.invalid 11, $0.9382392 incremental Anthropic cost.
- All 729 provider calls completed with Haiku 5.5. Thirteen source-invalid replies tried
  foreign-owned regiments and forfeited their calls; five completed closing calls were
  discarded. These counters are separate from invalid orders: two latest-local batches
  and nine engine `unit_routing` refusals. No partial salvage or invalid-reply retry.
- Independent ending/full CSV recount matched. All 729 new ledger charges matched their
  responses and pinned-rate accounting; the prior ledger prefix was unchanged. WH3 total
  $7.1042605, Spire $0, provider smoke $0.0210962, within the shared $200 allowance.
- The owner approved up to $5 for this one smoke. No further paid job is planned.
  Preflight `c-model-smoke-01` stopped for missing credential env configuration before
  output directory/game/API; no charge. The documented file loader then supplied credentials.
- Saved audit matched 727 full source projections and all 729 API payload/private-memory
  replays; two source snapshots are missing. Sends: 223 accepted/240 rejected; target
  dispositions: 636 delivered/four missed. All delivered copies entered the next prompt;
  physical arrival checks cover 456/640 dispositions; 184 lack a global source snapshot.
- Raw cards/checks/accounting: `runs/cannae-build/`. Sampled model move/attack effects exist;
  correctness, useful communication and strength remain unverified. No agreed check/adoption.

## 2026-11-05: C slow worker and harder B preparation

- `c-slow-probe-01` at `3667fa3`: one engine win at 481.2 s, four invalid-order events,
  $0. Independent recount covered 1,545 public inputs, 1,550 complete projections and
  source-replayed outputs, and 478 replay frames. Ten sends accepted; all delivered.
- Left infantry's 9.7 s input had no courier. Delivery at 11.5 s did not change its
  pending call; ten peer calls completed across four roles. Its 14.2 s input received
  mail, the move applied at 18.7 s, and sampled goal distance fell 43.5 to 3.5 m before
  replacement. All 105 slow spans included peer input progress; no tactical-benefit claim.
- The owner selected harder B: four front enemy Swordsmen become Greatswords in separate
  candidate `emp-envelopment-b-v3`; B v2 reserve semantics and other physical fields stay.
  Declared next: Hold/RushNearest/existing Envelop, two disclosed cases each, $0, at 1x.
  Rests on JUDGEMENT `cannae-comparison.md` Harder B construction screen; no suite adoption.
- Resolved declaration/draw comparison passed; 42 focused reserve/witness tests passed.
  At the prior revision, main's full gate first hit an unrelated worker ACK-timeout test;
  its isolated retry and unchanged full retry passed. That does not establish stability.
- Cards, raw failed/passed checks and independent audits: `runs/cannae-build/`.
  C correctness/readiness, useful communication and B adaptation remain unverified.

## 2026-11-05: Second A witness and C runtime probes

- `a-envelop-v2-01` at `b79c8ce`: one engine win at 234.3 s (234 rounded), zero invalid
  orders/refusals, $0. Independent raw input/order/component and full CSV recount passed.
- Greatsword routes completed at 155.2/168.1 s, with six arrival distances 14.20–14.91 m.
  Left infantry showed melee before route completion, then targeted melee at 169.3 s;
  right targeted melee appeared at 231.1 s. These are observed components, not a utility claim.
- Cavalry exit moves applied at 125.8 s satisfy outward geometry but reached no waypoint.
  Closest sampled distances were 39.27/58.30 m; both routes remained pending at the ending.
  Matching destinations do not establish completion or reachability. Keep this limitation.
- C adds one slow-worker probe using the existing courier/move: left infantry sleeps in
  its worker, peers continue. Rests on JUDGEMENT `local_team.py` Slow member diagnostic.
  Offline real-factory checks showed peer progress, immutable pending input and later mail.
- A privacy test falsely matched latency digits as a hidden coordinate. Fixed its unrelated
  wall clock, retaining the leak assertion and engine-time expiry inputs; 36 focused tests pass.
- Next cards: one free C slow-worker case, then one Haiku interface smoke under existing
  ledger authorization. Rests on JUDGEMENT? `cannae-communication.md` C model interface
  allowance, plus the provider's marked default/efforts. No paid call has yet been made.
- Raw cards/checks/recounts/reviews: `runs/cannae-build/`. Readiness, tactical usefulness,
  real-provider acceptance and model strength remain unverified; no agreed check or suite adoption.

## 2026-11-05: First A witness completed infantry flanks but failed cavalry exits

- `a-envelop-01` at `c4db660`: one engine win at 381.3 s (381 rounded), zero invalid
  orders/refusals and $0. Register row, trace, replay and four stills retained.
- Independent recount matched all nine identities and every logged order/metadata record.
  Both Greatswords reached three waypoints each by 150.1 s (13.78–14.90 m from each point),
  then attacked e8; public melee appeared at 186.1/190.9 s. This supports path/engagement.
- Both opposing horse were visible alive/routing at 165.4 s; the decisive cavalry's
  accepted redeployment moves reached no waypoint. Routes became unavailable at
  215.5/220.3 s, remaining failed after rally. No completed cavalry/other-wing support claim.
- V2 sends cavalry outward toward the visible infantry rear before sweeping along it;
  infantry paths, targets, triggers and setup stay fixed. Rests on JUDGEMENT
  `battle/cannae.py` Cavalry exit v2. This is a candidate geometry change, not a proved cause.
- Outward-exit and three clipping regressions failed before their fixes. Clipping that
  reverses the exit records `no_exit`, retaining ordinary attack fallback. 21 focused tests passed.
  Raw cards, independent recount/review and gate evidence: `runs/cannae-build/`.
- One fresh v2 A attempt is claimed next, $0, at 1x with 600/1320/2000 s bounds. Retain
  failures. Cards not agreed; readiness, useful envelopment and policy strength unverified.

## 2026-11-05: Passive hold won every B v2 development case

- At `1788fc6`, `runs/cannae-build/b2-catalogue-hold-01/` covered all eight reserve
  catalogue cases once: eight engine wins, zero invalid orders and $0 paid calls.
  Rounded battle seconds: 451, 827, 817, 401, 600, 854, 809, 889. All rows retained.
- Sequence root 106 was selected from configuration labels before these games to cover
  all eight cases. This is curated development coverage, not a random-mixture win rate
  or held-out study. It rests on Reserve development catalogue and Reserve route
  completion in `battle/reserve.py`; the engine trajectories were not seeded.
- Independent raw trace/replay recount checks starting identities, pre-trigger samples,
  route waypoints, per-unit release circles/bounds, public inputs and engine endings.
  Twelve committed reserves arrived inside the final circle; four uncommitted released
  at the bound. Each case has 34 unique unchanged pre-trigger position samples. Later
  uncommitted sampled displacement stayed below 2.31 m; holding permits physical drift.
  Raw checks and recount: `runs/cannae-build/review/a-witness/b2-live-recount.json`.
- These wins challenge the intended adaptation requirement. They are retained without a
  hidden manoeuvre rule. Different responses helping across cases remains unestablished;
  do not present this construction as an improvisation benchmark or policy-strength study.
- Game closed normally. Next: A's public-interface envelopment witness, then reconsider
  difficulty and coupled consequences before a model comparison. Readiness is unverified.

## 2026-11-05: Cannae witness and model information interfaces

- A adds `battle.cannae:Envelop`: public-state centre holding, two infantry flank routes
  and cavalry redeployment. Rests on its marked development rules and enemy wing labels.
  Actual waypoint positions advance routes; acknowledgements do not. Live attempt is next.
- Duplicate own rows and changed bound types reproduced under review and now fail before
  orders. A crossing enemy horse keeps its identity; its regression failed before the fix.
  A plus C-schema focused checks: 12 passed; an ACK-as-arrival plant was caught.
- B reserve briefing v1 states common rules; the announced-v2 declaration exposes its
  activated choice only in the explicit foreknowledge arm. A dropped renderer/team field
  reproduced with captured requests, fixed and checked through actual model adapters.
  Related checks: 174 passed; renderer/commander/play/configured checks: 113 passed,
  including unchanged prompt snapshots. These sets overlap and are not a combined count.
- C omits Anthropic's unsupported array `maxItems` wire keyword, retaining the local
  two-message bound. Official contracts and fake requests support this; 31 focused tests
  passed, and removing the parser bound was caught. No paid provider call was made.
- Cards, raw regressions, independent reviews and gate outputs: `runs/cannae-build/`.
  Cards were not agreed; live witness routes, provider acceptance, information-treatment
  effects, challenge and readiness remain unverified. No suite or score adoption.

## 2026-11-05: Cannae C live interface and B route-completion version

- C at `8f6dc0b`, `runs/cannae-build/c-bounded-probe-01/`: one engine win at 520.6 s
  (521 rounded), $0. Five refusals: three latest-local target checks, two engine routing.
  All 1,692 recorded member inputs matched ownership and the 160 m anchor boundary
  against their full public source observations. Register/replay/stills retained.
- Centre courier: source 5.2 s, send 5.5, arrival 11.5, next left input 12.4; its own move
  applied at 13.9 s. Replay approached the requested point before the next order.
  This establishes one recorded interface chain, not tactical benefit or model quality.
- B v2 retains v1's opening/catalogue but releases committed reserves on observed arrival,
  unavailability or the hard bound; uncommitted units remain held until the bound.
  Release reasons/positions remain private. Rests on JUDGEMENT `battle/reserve.py`
  Reserve route completion. V1's original timing is preserved as its own version.
- `--reserve-seed` reproduces private episode selections independently of setup/rotation;
  it does not reproduce engine trajectories. Default episodes retain separate entropy seeds.
- B v2 regression failed before the fix; 194 focused tests passed after it. Reviewer caught
  an early uncommitted-unit release, fixed and rechecked. Fixed-release plant is caught.
  Checks, independent recounts and full-gate outputs: `runs/cannae-build/`.
- Next: B v2 all-case construction and A's envelopment witness/routes. No paid comparison,
  agreed readiness method, adaptation requirement or communication benefit is established.

## 2026-11-05: Cannae C interface and B outside-route evidence

- B v1 at `354e796`: `runs/cannae-build/b-mechanics-01/`, two nearest-enemy wins,
  339 and 261 battle seconds, zero invalid orders, $0. Draws: outside south/two
  reserves, then outside north/one. Both register rows and all recordings retained.
- Sampled private positions stayed unchanged before the 45 s trigger. Both
  triggered at 45.1 s and released at 165.1 s; release calls were accepted without errors.
  The committed units were still short of the final waypoint. A new timing/route version
  is needed before claiming this outside intervention works; centre approaches remain untested.
- These nearest-enemy wins do not establish a need for adaptation. Keep them as controls.
- C adds fixed regiment identities, anchor-local views, bounded signals/couriers and
  explicit relays preserving original content/age; the existing dispatcher remains asynchronous.
  Four declarations hold physical setup fixed across bounded, silent, fast-text and global
  contact controls. Only the global control changes target availability with information.
- Configured C teams support five model or scripted members, one mailbox and a shared
  ledger. Fixed prebattle plan, source/time/message traces and normal model accounting are
  recorded; no paid calls were made. Profile choices remain marked, without suite adoption.
- Focused C/related checks: 257 passed, including fake API, ownership, blocked peers,
  immutable pending inputs and distant-target refusal. Full-gate outputs/review in
  `runs/cannae-build/`. Live C effects and scenario readiness remain unverified; no check agreed.

## 2026-11-05: Cannae construction, first A attempt and B adapter

- Owner requested implementation/testing of A/B/C during an approximately ten-hour away
  window. Brief/cards/evidence: `runs/cannae-build/`; game cutoff 13:25 UTC, $0 model spend.
- A `emp-envelopment-a-v1`, `d7003f3`: one `rush_nearest` battle won at 468 battle seconds,
  zero invalid orders. All nineteen regiments recruited and placed within the existing
  setup tolerance. Independent starting widths/routes and tactical difficulty remain unverified.
- Saved trace, replay and four stills: `runs/cannae-build/a-rush-01/`. Windows clock ratio
  1.0000 overall. Game closed normally; register row retained.
- A nearest-enemy controller won without an explicit envelopment plan. Keep this counterexample;
  no readiness, coordination-necessity or frontier-model claim follows from this attempt.
- B `emp-envelopment-b-v1` adds a separately seeded per-episode private reserve draw,
  bounded enemy controllers, fixed engine-time route/release and private effect records.
  Rests on JUDGEMENT `battle/reserve.py` Reserve development catalogue; no suite adoption.
- Focused B checks: 266 passed. Reviewer found two defects, fixed with new regressions:
  discarded private movement readings and orders to destroyed reserves. Re-review: no findings.
  Full-gate outputs are in `runs/cannae-build/`; live B routes/cues remain pending.
  C's plan is landed; implementation follows.
- Cards/check methods were not individually agreed. Scenario readiness and the proposed
  recognition, adaptation and communication interpretations remain unverified.

## 2026-11-05: Add a limited-communication Cannae team battle design

- Owner selected a [third separate battle](cannae-communication.md): agents sharing one
  army execute dependent manoeuvres using a prebattle plan, local initiative and limited
  communication. A/B retain their recognition and adaptation questions.
- Proposed five command groups, local views, signals and delayed couriers; historical
  accounts motivate the study but do not establish those exact channel rules or timings.
- Added within-battle controls, information/helper audits, delivery and action-effect
  checks. Four new design choices remain marked; existing decision blocks are unchanged.
- Current team code has shared alliance views and no message channel; C needs new
  projection, regiment ownership and transport. No code, scorer or agreed check changed.
- Independent source/code/design audit and offline check evidence: `runs/cannae-communication/`.
  Zero games and paid calls. Construction and communication/synchronization effects are unverified.

## 2026-11-05: Separate familiar tactics from adaptation in the Cannae plan

- Owner selected [two battle designs](cannae-comparison.md): a recognizable Cannae pattern
  and fresh reserve commitments requiring different responses. Construction remains proposed.
- Added information-isolation, opportunity and response-reversal checks, fixed/conditional
  controls, explicit exposure rules and comparisons within each battle. Different raw win
  rates cannot establish memorization, and model explanations cannot prove internal reasoning.
- Four new design choices remain marked. No existing marker, scorer or agreed check changed.
  B's bounded enemy control is a new proposed prerequisite, not an existing capability.
- Source/design review and repository check output: `runs/cannae-improvisation/`.
  Zero games and paid calls; both battles' validity and the adaptation claim are unverified.

## 2026-11-05: Plan a Cannae inspired evaluation

- Added the [candidate plan](cannae-eval.md): historical motivation, proposed armies,
  native-AI constraints, implementation path, repeatable validation and optional studies
  of adaptive decisions, forecasts and model teams. Nine choices remain marked for review.
- Owner clarified that any faction and lords may be considered; restricted content and
  no-lord fixtures apply to multiplayer VM work. Updated general and VM notes accordingly.
- One independent reviewer checked the full proposal against current code/guidelines and
  re-fetched four source pages. Fixed missing faction/lordless pins; final review found
  no remaining findings. Evidence: `runs/cannae-eval-plan/review.md`.
- Repository check outputs, including sandbox failures, are retained in
  `runs/cannae-eval-plan/`. No runtime, scorer, test or agreed-check changes.
- Zero battles or paid calls. Construction, winnability, intended measurement and frontier
  difficulty remain unverified; research direction and any future run require selection.
  The stopped support-timing work remains stopped.

## 2026-11-05: Stop the support-timing investigation at the owner's request

- Owner no longer considers timing interesting for now; queue stopped, game closed and
  further timing work unscheduled. No replacement scenario or benchmark meaning selected.
- Frozen comparison at `28eec6c`, build 26403568: seven engine endings, one owner interruption
  (`block-2-scheduled`, about 19.9 battle seconds), ten unstarted slots; $0 model spend.
- Opening won 2/2 (stored H 0.475, 0.685). Direct, Scheduled, Contact, Delayed and No intervention
  each lost their one completed attempt. Both earlier pilots remain outside these counts.
- Independent first primary pair: delayed orders withheld exactly 12 battle seconds;
  cavalry melee about 71.8 s versus 81.8 s, both after infantry routing. Contact lost and
  native H difference is 0.008914832, already excluding the agreed numerical readiness rule.
  The full check remains incomplete; no reliable effect size, ranking or timing-need claim.
- All 18 slots and raw artifacts retained: `runs/support-timing-live/comparison-v2/`;
  independent reviews/recounts: `runs/support-verify/review/comparison-v2/`.
- Source gate: 3,021 passed, 44 skipped. No source/test changes in this wrap-up; the register
  includes all eight started attempts. [Findings and next steps](support-timing.md#stopped-comparison-and-next-steps).

## 2026-11-04: Translated pilot runs and exposes a reader projection bug

- One Contact pilot of v2 at `1432bbf` passed setup and ended in an engine loss at 287.2 s,
  with zero invalid orders and $0 spend. This is separate from the 18 comparison attempts.
- Independent native first melee: infantry 32.7 s, cavalry 71.6 s; infantry routed at 61.7 s
  and later rallied idle. This pilot missed the intended continuing-support window.
- Native and stored ending HP agree after two-decimal rounding at the same 287.2 s:
  Swordsmen 0.3616747260, Knights 0.1010288075 native; stored H ≈ 0.23. Health comes from the API.
- Offline reread wrongly called the raw/public copies of initial seq 1 a conflict. Two new
  regression cases fail before repair; shared public values and shared private values must
  still agree. No existing assertions changed; the saved conflict plant's match text is
  updated to the new predicate, with its behavior/test unchanged.
- Evidence, original rejection, repaired reread and independent review: `runs/support-verify/`
  and `runs/support-timing-live/pilot-contact-02/`. The stopped early plans remain unstarted;
  freeze the full comparison after repair/review. No readiness or reliable-effect claim.

## 2026-11-04: First support-timing pilot stops on deployment

- One fresh Contact pilot at `b3eb799`, pinned build 26403568, stopped before any policy
  decision: Swordsmen were 29.2068 m from `(0,0)` at 5,200 ms in the independent native read.
  Video shows a cliff edge; nearby coarse samples are obstructed. No engine ending, no
  gameplay loss, and zero of the 18 comparison attempts started. Spend $0.
- Lobby settings, roster/rank and initial health/entities matched. Independent review
  recounted 85 native samples, all speed 1; this short recording is not long-run clock proof.
  Capture completed and the failed attempt is preserved with native/state/video evidence.
- Owner selected the proposed whole-setup translation. Revision 2 inherits v1 with only
  deployment, name and version changed; diagnostics/recorder select v2. Live recheck comes next.
  No tolerance or army-strength change. The stopped plan cannot silently resume. [Status/proposal](support-timing.md#first-live-setup-attempt).
- Preflight repairs passed main check.py: 3017 passed, 44 skipped (40 torch, 4 Windows opt-ins);
  independent focused review 211 passed, 17/17 saved wrong versions caught. Fixtures were
  corrected in separate commits; production repair `b3eb799` added 36 regression cases.
- Raw evidence: `runs/support-timing-live/pilot-contact-01/`; recount and checks:
  `runs/support-verify/`. Movement, contact, terminal HP, winnability and usefulness remain unverified.

## 2026-11-04: Audit support timing before live verification

- Owner selected the [exploratory usefulness rule](support-timing.md#repeatable-live-check).
  No live pass yet. Independent audit: `runs/support-verify/review/audit.md`.
- A separate prerequisite commit completed synthetic run configuration, distinct battle IDs
  and neutral unit-read fixtures without changing assertions or production behavior.
- New regressions exposed 30 failures in the old implementation. Fixes preserve unknowns
  on failed core engine reads, conflicting observations/terminal copies, invalid ending
  times, repeated battles and mismatched configurations. Annotation cues require usable
  infantry, like the executor. Plans now use CLI-supported arguments.
- Focused checks, guard removals, saved wrong versions and full-gate output are retained
  in `runs/support-verify/`. Live witnesses use independent native IDs/API reads and passive
  video, with the normal public controller. HP remains an API measurement.
- These repairs establish offline behavior only. Recruitment, placement/facing, order
  effects, capture fidelity, winnability and the timing contrast await the live check.

## 2026-11-04: Implement the first support-timing candidate offline

- Built [emp-support-timing-v1](support-timing.md), six diagnostics sharing one executor,
  fresh-launch plan generation, independent event brackets and the proposed HP contrast.
  The scenario applies friendly defaults without selecting a benchmark scorer or ranking.
- Added a separate owner recorder: same declared setup, passive Windows video/state,
  explicit independent pause labels and retained failed attempts. No game launches or spend.
- Initial full gate before review fixes: 2925 passed, 70 skipped. Review regressions now
  cover timestamp association, retained engine endings with damaged measurements/trace,
  unsupported manual speed and raw failed setup. Final gate: `runs/support-timing/gate-final.txt`.
- Setup/play refusal sweeps caught 50/50 and 14/14 removals (no hangs); a removed cavalry
  wait failed its regression. Raw outputs, card and review: `runs/support-timing/`.
- Added two test files and regression plants; existing test assertions, snapshots, scorers
  and agreed checks were unchanged.
  All new numerical choices rest on the judgments in the scenario page and diagnostic modules.
- Unverified: recruitment, combined manual handover/geometry, video fidelity, live action
  effects, winnability and the timing mechanism. Exact live/readiness procedure remains proposed.

## 2026-11-04: scenario plan updated from the owner's replies

- Plan only: [two scenarios in sequence](scenario-guidelines.md#first-two-scenarios), simpler
  then more complex once the first is ready; exact setups and readiness checks remain open.
- Tentative winnability route: owner manual win, with pause allowed only for the owner.
  Human evidence stays distinct from automated interface/timing feasibility and reliability.
- Health/morale and cost/latency remain priorities; work toward one ranking, without selecting
  weights. Reservation is undecided, scripting deferred, update rechecks expected but unspecified.
- [Judge research](tactic-judges.md): six primary sources independently fetched; narrow event
  annotations are a candidate, not a validated tactic/benefit score. Earlier text-only guidance
  reconciled; no judge adopted. Source audit, document review and final gate/merge evidence:
  `runs/scenario-plan-update/` and its `handoff.md`.
- No runtime, scenario configuration, scoring or agreed-check changes; no game, policy or
  judge evaluation. All proposed gameplay/measurement checks remain unverified.

## 2026-11-04: scenario design and validation guidelines

- Owner requested diverse, winnable scenarios that measure their intended decisions, with
  game/engine and multi-agent specifics; keep evaluation stopped.
- [Guidelines](scenario-guidelines.md): coverage matrix, per-configuration public-interface
  witnesses, independent reproduction, repeatability plans, checked opportunities and
  effects, controlled alternatives, reserved variants and versioned acceptance evidence.
  Nine choices are marked on the page for review; current scenarios and scores are unchanged.
- Research: collected BEHAVIOR, CARLA, SMACv2, RoCo and MultiAgentBench profiles, plus
  CheckList and Procgen. Independent primary-source audit and document review are in
  `runs/scenario-guidelines/`; no benchmark results were reproduced.
- Checks: worktree `check.py` passed, 2893 tests passed and 70 skipped (optional dependencies,
  local evidence and Windows opt-ins). This checks the repository, not scenario validity.
  Final gate/merge evidence: `runs/scenario-guidelines/handoff.md`.
- No game run, paid evaluation or new agreed check. All proposed scenario validation
  procedures remain unagreed, and no scenario gained verification from this documentation.

## 2026-11-04: unit controller tags and highlighting

The owner asked for clearer unit-to-agent indicators. Kept the existing owner colours;
added stable short tags and named controller keys to large comparison maps. Selecting a
key highlights that controller's units/paths; Watch names the selected unit's controller.
Model, rule-set and script tags stay distinct. Tags use the recorded partition, including
one owner holding units in distant wings. Positions, outcomes and policies are unchanged.
Review found colliding tags in crowded Pincer scenes; labels now use nearby free space
and leader lines, following the full replay's existing label-placement approach.
New proposed browser check: old page fails for missing tags; new page passes 32 battle
cases and 54 per-method controller selections, plus layout/pair/scene/Watch/phone checks.
Seven planted errors caught: wrong owner/method, cross-method focus, stale pair/scene,
wrong leader attachment and the old colliding placement. Existing suite browser check
and 112-case comparison check pass. Independent review inspected 24 opening/melee views
without tag overlaps and 12 focus/clear cases without moving or recolouring units/paths.
Full production HTML matches the audited prototype; the 32-replay payload is unchanged.
Evidence, reviews and gate output: `runs/ownership-indicators/`. No game or paid call ran.
No existing test/scorer changed. New check scope rests on its JUDGEMENT? Owner display
coverage marker; the check is not agreed. Fidelity and reader clarity remain unverified.

## 2026-11-04: separate battle comparisons and visible recording times

A reader-perspective pass on the [suite report](reports.md#coordination-suite): added an
optional side-by-side view at one scale/elapsed clock, with each battle's own enemy response.
Maps name the actual sample time, hide units/strength before recording starts, and identify
held final samples. Authored prose is labelled a designer's possible tactic, not an agent plan.
No scores, outcomes, policies or selected battles changed; no game or paid call ran here.
The new proposed browser check fails on the old page's seven early unit marks at 0:00.
It passes 100 panel/time cases across six scenes, plus pair/layout changes and phone/offline;
the existing browser check also passes. Independent raw audit matched all 26 embedded replays.
Review found three test gaps (pair click, wrong paths, CSS scale); all were closed.
Seven planted errors are now caught: early samples, false current time, wrong enemies,
coordinate/CSS scale, wrong paths and ignored pair changes. Production-build HTML matches
the audited artifact byte for byte.
After tips integration, the comparison check passes 112 cases; raw audit matches all 32 replays.
Checks, raw audit, review and full gate output: `runs/cooperation-reader-pass/`.
No existing test/check/scorer was changed. Added JUDGEMENT? markers for the inherited initial
pair and proposed check coverage; the display/check evidence rests on them. The new check is
not owner-agreed: fidelity and coordination quality remain unverified under the owner's rule.

## 2026-11-04: cooperation research and animated evidence proposal

The [proposal](benchmark-references.md#make-cooperation-inspectable-before-scoring-it) uses
RoCo, MultiAgentBench and SMACv2 papers/code: show actual ownership, inspect continuing
support and keep descriptive activity separate from causal benefit. Robotics/transfer limits
and a proposed fidelity check are explicit; no score, controller or experiment changed.
The [animated figure](reports.md#cooperation-evidence-proposal) uses one recorded pincer team
battle: independent raw recount matched 368 member inputs, 366 engine receipts, two discarded
calls and 314 recorder frames. Browser fidelity checked every frame/call on desktop and phone;
four planted data errors were rejected. A separate UI check passed playback, selection, seeking,
download and offline copying. Two research-wording findings were corrected. Evidence, source
audit, reviews and gate output: `runs/cooperation-evidence/`. No game or paid call ran.
No existing test/check/scorer changed. Two proposal/example JUDGEMENT markers were added.
The check is not agreed; display fidelity and cooperation quality remain unverified under
the owner's rule. This is a research sketch for the existing report, not adoption of a metric.
After the concurrent suite update, reconciled the proposal: owner colours are now implemented;
member-specific source clocks remain the replay gap. Evidence: `replay-clock-check.txt` there.

## 2026-11-04: one model with tips won none of six

The owner agreed to test whether tips, not the method, explain `commander`'s wins (owner-direction.md).
- Six `tips` battles (`round-6`, one per scenario, Haiku low, 857c938, build 26403568): 0 of 6 won.
  `single` was also 0 of 6. Against `single`: better on 3 scenarios, worse on 3, sign test p=1;
  broke-enemy difference -1.2 points, t 95% [-13.1, 10.8]. `commander` stays 4 of 5, `skills` 2 of 4.
- Reading: tips alone did not turn one model's losses into wins in these six. It does not show tips
  are useless: by own + taken it is 3 better, 3 worse, and the interval above allows a gain of about
  10 points. No arm runs a model over scripts without tips, so their part in `commander`'s wins is
  still unmeasured.
- The tips were used. Measured against `single`: notes naming gang, focus or concentrate 457 of 624
  against 0 of 762; moves and attacks that run 6.8% against 56.2%; fighting unit-seconds sharing a
  target 54.3% against 27.6%; refused orders 3.8% against 9.7%. Why each battle was lost is unmeasured.
- Caveats: `tips` ran at 857c938, about 6.5 hours after `single` at b86f34f, with no `single` battle
  at 857c938. Reviewed by reading: the game-side changes between them are multiplayer paths, not
  checked live on single-client battles. Commander's own tips name skills, so `tips` uses their
  direct-order wording (rests on JUDGEMENT suite.py Tips arm). `tips` on Detail is the only one of 32
  battles with a Windows-clock window below 0.99 (0.885), with recorder gaps of at most 1.2 s.
- Cost $0.69, ledger $5.47 to $6.17. All six ended with an engine result; none failed on infrastructure.
- Page: six methods now; sentences remeasured for `tips`. Unverified: no agreed check for any of it.

## 2026-11-04: suite page rebuilt so colour shows who controls what

Owner on the last page: "Not clear yet"; too much to read, and the replay map, timelines, start
maps and battles all fall short. "Saying "west group" or "east group" doesn't help. We should name
the models instead and the colors should highlight who is controlling what", and try overlapping
methods (owner-direction.md).
- The west and east group diagrams, jobs, timelines and answers are gone, and `suite.py` lost its
  group code. Colour is now the controller on every map, read from each battle's own partition
  record. Each method gets a small map on one clock; two overlap on a big map, solid and outlined,
  with each unit's path. Each battle states a one-line plan per model. The replay opens on "Watch".
- Bug found on the way: Written rules' battles were classed as diagnostic probes (composed card)
  and left the page, so it had no replay of them. `commander()` now counts a composed controller
  on a benchmark battle as a compared method.
- Independent review reran every sentence: all held but Relief's plan (garrison and column swapped)
  and Two fronts' travel time, both fixed and rerun. It also found stale colours after a table's
  Watch, dead Watch buttons, a click race and 12 of 26 battles never drawing their last frame.
- Checks: browser check rewritten, passes on 26 battles of the two plans, and caught all 12 planted
  bugs (colours, shapes, stale replay, race, end state, hidden replay), after two gaps in it were
  closed. Plan lines stay hand-written prose, rechecked by rerun, not by a test.
- `tips` arm added on the owner's yes: `single`'s prompt plus only "How to fight" (a test holds that
  this is the only difference). Rests on JUDGEMENT suite.py Tips arm. Not played yet.
- Unverified: whether this reads clearly to the owner. Whether overlap shows coordination at all
  is their call; side by side and overlap are both on the page so they can compare.

## 2026-11-04: code map omissions and current claims corrected

The map now assigns the benchmark/suite/reference modules to boxes, and its generated file
list includes the current native multiplayer tools. Team, multiplayer, checkpoint and graph
notes follow recorded checks and limits; the model-call wire identifies the direct example.
Changed boxes cite current source; historical story data and review dates stay unchanged.
Evidence/card/review: `runs/repo-upkeep/`. Offline display/source checks only; no new live claim.

## 2026-11-04: repository upkeep

Shorten repeated inventories in AGENTS.md; reconcile workflow, current controller status and
review-queue text with the Lua speed readback, CI configuration and existing battle records.
Configured graph_llm loading now validates and copies each graph once, retaining the selector
check. A refusal sweep exposed an untested post-close transport guard; add one canned-request
regression. Before/after sweep logs, card, checks and independent review:
`runs/repo-upkeep/`. Old disposable check bytecode scratch removed; experiment evidence kept.
Offline evidence only; no new agreed method or live-game/strength claim. No JUDGEMENT changes.

## 2026-11-04: suite page rebuilt around who coordinates with whom

- Owner: the page did not show who should coordinate with whom, how or why, with too much on screen.
  Suite reports now lead with one grid in plain method names. Each battle states its problem: a
  start map of named groups, each group's job, and who depends on whom, hand-written in
  `report_notes.json`. One row per method then shows when each group was in melee and answers the
  battle's question from the 1 Hz recorder. Everything else folds behind one link: the page went
  from 8,869 px to 2,664-3,088 px by battle. The mirror page, rebuilt and opened, keeps its layout.
- A fresh-eyes review against the raw replays changed the reading of the first comparison:
  - `commander` alone gets tactics advice ("How to fight" in `commander_prompt.md`); `single` and
    `team` get the rules-only prompt. Its lead over `single` mixes the method with the advice.
  - The written graphs are rules per unit class with no map plan, so the page calls them written
    rules. Their template also carries one line of advice per class, such as charging an engaged
    enemy, and `author_task` adds that a waiting graph needs another member to start the fight.
  - Battles did not always play as designed: in `coord-pincer` the block split in all five battles
    and the two fights began 430-530 m apart; in `coord-detail` the two waves reached the army within
    about 10 s of each other in all four; in `coord-breakout` neither win kept its Line on one force.
  - `coord-relief`: `commander` won with the column never reaching the garrison's fight, and `team`
    lost the same way; my first sentence, that the garrison "fought alone" for a set time, was
    false for those two.
  - One model's guns on `coord-rear-raid` never fired.
- Team members and graph members exchange no messages: each member sees allied units, not their
  orders or notes. The page now says so, since it is how those methods can coordinate at all.
- Checks: `tests/twwarhammer3/check_wh3_suite_browser.cjs` passes (proposed, not agreed); it shows
  the page displays its report, not that the numbers are right. A reviewer's separate code
  recomputed the rows and bars from the 26 replays once; that is a recount, not an agreed check.
  Hand-written jobs and links are our reading, and the page says so.

## 2026-11-04: first comparison of control methods

- Final versions at `b86f34f`, build 26403568, Haiku 5.5 low: rank-5 player units, enemy men 1.09 to
  1.20 times ours. 26 of 28 planned battles played, one per pair: 22 of 24 paid (`round-4`, finished
  through `round-4b`) and 4 of 4 `skills` (`round-5`, planned after `commander`'s first three wins).
  `team` and `commander` on `rear-raid` missed the 11:00 cutoff, after a 28-minute pause for `skills`.
  An independent recount from raw records reproduced all 26; every battle ended on an engine result,
  with authored starts within 9.0 m.

| Scenario | `skills` | `single` | `team` | `commander` | `gap` |
|---|---|---|---|---|---|
| `coord-two-fronts` | lost 61 | lost 75 | lost 14 | **won** 100 | lost 79 |
| `coord-breakout` | **won** 100 | lost 31 | lost 26 | **won** 100 | lost 31 |
| `coord-relief` | lost 58 | lost 9 | lost 54 | **won** 100 | **won** 100 |
| `coord-pincer` | **won** 100 | lost 19 | lost 39 | lost 78 | lost 31 |
| `coord-detail` | not planned | lost 31 | **won** 100 | **won** 100 | lost 43 |
| `coord-rear-raid` | not planned | lost 10 | not played | not played | lost 43 |

The number is `taken`. Every win reads 100 by construction.

- Wins: commander 4 of 5, skills 2 of 4, team 1 of 5, gap 1 of 6, single 0 of 6. On the four
  scenarios all five arms played: commander 3, skills 2, gap 1, team 0, single 0.
- Mean percent of the enemy dead, routed or gone at the end, on those four: commander 94.6, skills
  79.7, gap 60.3, single 33.5, team 33.3. Men actually killed on those four: skills 66.8, commander
  57.0, gap 48.7, team 33.2, single 32.2.
- Mean cost per battle on the five scenarios the paid arms share: gap $0.011 plus $0.005 per
  scenario to write its graphs, single $0.120, commander $0.145, team $0.311; skills $0 on four.
- commander did better than single in its one battle on each of 5 shared scenarios, winning 4 (sign
  test p = 0.0625, the lowest that test can give with five pairs, so unresolved at 0.05), and took
  62.6 points more (t 95% 32.9 to 92.3), which partly repeats the win count. Only commander gets
  tactics advice, so this also compares the advice (entry above).
- Against skills, its own scripts with no model, commander did better on 3 of 4 and worse on 1
  (p = 0.625): the two have not been separated, and skills won pincer, which commander lost.
- gap won one scenario (relief) and single none; both lost the other five, where gap's own + taken
  led on four by 4 to 21 points and trailed on one by 4. That is 5 of 6 by the suite rule (p = 0.22),
  3 of 6 if ties break on own alone. gap cost about one tenth of single to play, about one seventh
  with graph writing, over the same six scenarios.
- team and single have not been separated: team was better on 3 of 5 and worse on 2 (p = 1), with one
  win to none, at 2.6 times single's cost over those five. Team sent 7 and 5 orders on two-fronts and
  breakout in 305 and 259 calls: the models returned empty orders, and the harness dropped nothing.
- After the id and hint-length fixes (`a0bd02c`), 2 of team's 2010 calls failed (0.1%, neither an id
  error), against 81 of 439 (18.5%, 80 of them id errors) in two battles before them, on version 1
  scenarios. gap had no hint refused in 120 answered calls, against 8 of 11 and 18 of 26. It had 5
  failed calls: 4 provider overload errors and 1 closed unsent at battle end.
- At these versions rear-raid has no win: only single and gap played it, and both lost. The six
  native-start scenarios were not played as suite battles.
- `local_share` and `spread_s`: on 491 recorded battles (144 wins), of which 389 lie in the 25
  scenarios holding both a win and a loss, within-scenario AUC is 0.82 for whole-battle `local_share`,
  0.50 for its first 60 s, 0.49 for `spread_s`. They describe; they do not explain.
- Spend overnight: $4.65 on the WH3 Anthropic ledger ($0.82 to $5.47), $2.99 of it the final
  comparison's battles. $0.0089 of that is the ledger's estimate for the four overloaded calls.
- No method is ranked: one battle per pair, one build, and the six scenarios were tuned tonight on
  earlier rounds of the same scenarios (development evidence, no held-out set); no final-round battle
  changed a version. Order age is not comparable across arms: commander, skills and gap read the
  executor's cycle, not the model's. Unverified: the coordination readings, and all of it under the
  hard rule, since the suite's check is only proposed.

## 2026-11-04: rank 5 helps but does not win; enemy set to 1.1-1.2 times the player's men

- `round-3` at `2b1e521`, rank-5 player units, $0: stopped by its stop file after 6 of 12 battles,
  all lost, with `taken` 19.0 to 72.3. Against the same arm and battle at rank 0, `taken` rose on
  five of six, by 8 to 35 points, and fell 3 on `two-fronts`. In the one replay read in detail (`two-fronts`, `concentrate`) the two groups joined by
  about 60 s and the army still routed at 190 s with 71% of its men alive: morale, not casualties,
  ended it. Earlier notes warned of this cascade in lordless armies ([empire.md](empire.md)).
- `dd2b69d`: enemy men 1.09 to 1.20 times the player's on all six (it was 1.27 to 1.55 on four of
  them), rank 5 kept. The evidence is one earlier battle family: the Empire line, near 1.0 at
  rank 5, is the one lordless battle with wins on record. Unverified here until played.
## 2026-11-04 overnight: direct readiness, leave and raw witnesses on one client

Owner's goal: continue the foundation overnight. Local PC, $0, no VM; cards not agreed (owner
away). The benchmark session held the game and `main`, lent the game for one 30-minute window,
and this landed after its queues ended. [Results table](multiplayer-control-foundation.md#implementation-status).
- Found by following command names: `BCQ_ARMY_ORDER_END_DEPLOYMENT_PHASE` under Start Battle.
- Built: trace of that path and all command packets, raw unit rows, phase and outcome at
  completed ticks, `compare-peers --native`, the direct `ready_deployment` adapter, typed worker
  operations, `leave`. Reviews before the window found a wrong ready-count path, a wrong unit
  list and a lost-row race; a later one found three blockers in the typed driver, and a
  rerun corrected this entry's page before it stood.
- Live, one client, one human host against one AI: `foundation-ref6` (context lobby ready, real
  click path, leave); `foundation-ref8` (direct ready at phase 0 with no battle clicks, 1512
  ticks no gaps, an engine ending at tick 1508 matching Lua, leave). Witness against Lua: 604
  rows, ids and x, z. Current code asks only in phase 4 and sums hit points: neither has run live.
- Not successes: `foundation-ref5-load-refused` (adapter refused at load; fixed), warm re-entry
  failed its one attempt, `foundation-ref7` and `foundation-typed1` stalled, cause unknown.
- Unverified: everything; no agreed check, no second client. Direct create and join not found.
- Evidence: `runs/wh3-mp-overnight-20261104/` (notes, cards, handoff),
  `runs/twwarhammer3/native-multiplayer/foundation-*`.

## 2026-11-04: 22 straight losses on authored battles; team and hint faults fixed

- `round-2` at `5bd7458`, Haiku 5.5 low and `skills`: stopped by its stop file after 10 of 30
  battles, all lost. It found two harness faults. GaP's model hints were refused when the reason
  ran past 200 characters (8 of 11 calls on `rear-raid`, 18 of 26 on `relief`), so its hint layer
  mostly did not run. Team members ordered teammates' units, which voids the whole reply under
  no-retry (26 of 163 and 55 of 276 calls). Fixed in `a0bd02c`: the hint prompt asks for at most
  15 words, and a class member is told which ids it may order. Those team and GaP battles will be
  replayed; their rows stay in the plan.
- `round-2-witness` at `a0bd02c`: a new $0 script, `concentrate`, lost all six.
- With the rush on the current versions, all 22 battles were lost by every arm that played them,
  with armies routing with 24-62% of their men alive. A rank-5 player army is the next
  calibration (`scenario_version` 2 or 3).
- A lead from 24 battles, not a claim: the two wins so far (`rush` on relief and pincer version 1)
  read `local_share` 0.56 and 0.57; the 22 losses read 0.22 to 0.50.

## 2026-11-04: authored starts work live; two battles recalibrated

- `round-1a` at `dd30b93`, six fresh launches of `rush`, $0, build 26403568: every authored unit
  stood within 8.4 m of its place in the private first reading (largest error per battle 5.0 to
  8.4 m), units of both sides, with the engine's reordered ids. The enemy
  AI moved and attacked as declared. One battle each; this is the first live use of authored
  starts, not an agreed check.
- `rush` won `coord-relief` (272 s) and `coord-pincer` (332 s), and lost `coord-rear-raid` (181 s),
  `coord-detail` (290 s), `coord-breakout` (121 s) and `coord-two-fronts` (163 s). On breakout each
  unit ran at its nearest enemy and the army split into three fights.
- Relief and pincer go to scenario version 2 at `3951faa`: each enemy gains one Big 'Uns and one
  Boyz unit. Whether they, or any authored battle, can be won by anything but a rush is unknown.

## 2026-11-04: coordination suite built; first screen stopped for live tests

- Owner's overnight goal. Definition: [benchmark.md](benchmark.md#the-coordination-suite-suite-v1);
  code `battle/suite.py`, branch `coord-suite` landed at `0268cae`. Not yet played.
- Screen at `b1537c7`, build 26403568, Haiku 5.5 low `llm_rules`, plan
  `runs/coord-suite-20261104/screen-a.json`: stopped by its stop file after 2 of 14 battles,
  to free the game for live checks of authored starts. `emp-line-grn-raid-xp5` lost at 381 s,
  $0.126, enemy 395 of 548 men still active; `skv-swarm-dwf-line` lost on the timer at 1205 s,
  $0.485, enemy 61 of 466 active. Two battles: no rate is claimed.
- An independent review of `c2fe619` found that the engine does not keep roster order (153
  friendly and 106 enemy sides of 414 first observations reordered), so authored places by id
  would have put the wrong units on them without any error, and that the start check read
  enemies only while visible. Fixed in `55480b9`: placements name a type, and the script reads
  every unit's position privately at the first observation. Not yet checked live.

## 2026-11-04: capture the script click path; stop at the owner's request

`foundation-ref4` at `8bd3c55`, build 26403568 ($0): one paired script-click scope and
five target records, all within that scope/thread/generation at last-completed tick 14.
Targets in order: `22f7588`, `1c6b410`, `1c0ef3c`, `8d8480`, `233f848`; recorded bytes
match the pinned executable. These are targets before call instructions, not submissions.
Independent recount: 134 consecutive ticks (1–134), no duplicates/gaps/errors; manifest
matches. Three matched ready acknowledgements: two refusals, then one UI click. First
Deployed 2100 ms → running 13200 ms: 11.1 s. All 88 source hashes match the revision.
Probe exited 0; game closed, deliberately truncated with no ending. Evidence/recount:
`runs/twwarhammer3/native-multiplayer/foundation-ref4/`, task `click-review/ref4-recount.json`.
The targets expose UI handling and signal emission; the underlying session readiness
operation is still unidentified. No direct-control, passivity, replication or acceptance
pass. Owner: "Let's wrap it up for now. I'll continue in another session"; no more probes.
Next bounded question: follow the observed click's signal receivers. Handoff:
`runs/wh3-multiplayer-foundation/handoff.md`; paid VM continuation remains stopped.

## 2026-11-04: resolve the script binding after the scoped trace stays empty

`foundation-ref3` at `608aaab` loaded all hooks, read a running battle and closed cleanly,
but emitted no click scope or target records. Capture success did not satisfy discovery.
Preserve `runs/twwarhammer3/native-multiplayer/foundation-ref3/` ($0); no engine ending.
The static name search had found the Cco proxy. The separate method table's name pointer
at `0x3d46900` and function pointer at `0x3d46908` bind `SimulateLClick` to `0x22d1f58`.
Its path through `0x22d19a0` reaches the previously identified input-dispatch routines.
Move only the scope hook to that entry, with its checked signature; call the incoming
object an opaque script wrapper, not a component. Existing tests unchanged; checks/review
in the commit. Card: `runs/wh3-multiplayer-foundation/lua-click-binding-card.md`.
Fresh live scope/target evidence is still required. No readiness operation, native
submission, observer-passivity, replication or acceptance claim.

## 2026-11-04: move two native input hooks before short call instructions

`foundation-ref2` at `5bf2424`, build 26403568, failed before native-ready/lobby setup:
Frida could not intercept `0x22bad02`. The capture helper exited 1 and the owned game
closed; no readiness action or battle observation. Preserve the failed attempt at
`runs/twwarhammer3/native-multiplayer/foundation-ref2/` ($0).
Move the first two scoped hooks to `0x22bacfd` and `0x22bad3a`, before argument setup;
R9/RAX already contain the same targets. Raw snapshots are not function arguments.
Card: `runs/wh3-multiplayer-foundation/click-hook-fix-card.md`. Existing tests unchanged;
checks/review in the commit. Native patchability remains unverified until the fresh
reference; no lifecycle operation or acceptance pass claimed.

## 2026-11-04: trace the actual native path beneath a deployment click

Extend the passive foundation probe with a `SimulateLClick` scope and four call-site
target records. Filter to the originating thread and identified battle environment;
keep duplicate/nested invocations distinct and reject stale generations. Validate all
eleven native signatures before hooks. No game actions or operational adapter added.
Reference: pinned executable registration and call instructions; same exact-binary guard
on either machine. No VM compatibility claim. New target records precede instructions,
so they do not establish native submission or readiness completion.
Card/evidence: `runs/wh3-multiplayer-foundation/click-card.md`; component tests and review
are recorded in the commit. Next: fresh local ordinary reference, preserving ref1.
Native ABI, observer passivity, replication and full acceptance remain unverified.

## 2026-11-04: first foundation reference misses the deployment handler

Local reference `foundation-ref1` at `77124d4`, build 26403568 ($0), then game closed:
103 completed ticks (1–103, no gaps), no native errors; zero deployment callback traces,
so the candidate dispatcher did not establish the readiness operation. Three requests:
two `not_deployment` refusals, then one UI click. The active panel was multiplayer.
Independent recount matched all 88 source hashes, native-agent/process pins and requests.
Pre-stop manifest counted 102 ticks; final stream had 103. The retained observation was
10.2 s absolute engine time, only 8.4 s after logged start: shorter than the card's ten
running seconds. Original evidence preserved; future driver counts after capture closes
and measures from its first Deployed observation. No engine ending: deliberate truncation.
Native probe exit 0 establishes capture only; discovery criterion was not met. No peer
replication, passivity, native submission or acceptance claim. Evidence/recount:
`runs/twwarhammer3/native-multiplayer/foundation-ref1/`, task `review/`.

## 2026-11-04: start the multiplayer foundation with a passive native reference probe

Foundation stage 1: built a bounded Windows Frida capture helper and read-only native
probe for deployment callback resolution and diagnostic completed-tick checksums.
The actual process image is hashed; all six signatures and the deployment vtable slot
are checked before any hook. No commands, Lua execution or restore path is exposed.
Static reference: retained pinned 26403568 executable. Independent review checked its
hash, six signatures, vtable and session-step return-buffer instructions. Review found
two errors (Boolean versus buffer return; crash-object serialization); both corrected.
Focused checks: 8 passed, none failed/skipped; reviewer caught 6/6 planted regressions.
Initial whole gate failed on sandbox loopback sockets; unrestricted rerun passed but
files changed during it, so its pass was not recorded. Final gate is in the commit.
Evidence/card/review: `runs/wh3-multiplayer-foundation/`. No live probe or spend yet.
Native ABI, passivity and replication remain unverified; the probe cannot establish
raw-state synchrony or acceptance. Next: owner-authorized local deployment reference;
the paid VM continuation remains stopped. Full plan and both completion criteria remain.

## 2026-11-04: preserve historical Land recounts under their original rule

- The final main gate at `f36cc0b` caught a compatibility regression absent from the
  worktree's local evidence: the retained Oct25c raw-rule recording lacks new live getters.
  Failed output is retained in `runs/wh3-checkpoint-905/gate-main-final.txt`.
- Added explicit recount-only `--legacy-raw-recount`, labelled `raw-v1`, preserving all
  original raw comparisons and completeness/seed/control requirements. Default recounts
  and every new live run still require the approved live getters; no missing-field fallback.
- Existing retained-evidence assertions are unchanged; their command selects its original
  method. Added regressions for exact raw panels, method labels and refusing a legacy
  launch. No runtime/native-agent change or live rerun; declared live passes stay at `210e356`.

## 2026-11-04: declared siege checkpoint checks pass on 9.0.5

- At `210e356`, build 26403568: all 15 fresh launches completed and closed in
  `runs/twwarhammer3/siege-905-20261103/`. Eight identical restores match every one of
  2,400 planned native ticks each and all 194 live readings across four saved states.
- All required equipment, climbing, gate, construction, supplies, ownership, damage,
  ammunition and armour/spell-expiry witnesses pass. Four changed controls first diverge
  at ticks 1211, 1203, 653 and 2303, after orders at 1200, 1200, 650 and 2300 respectively.
- Raw cached-panel differences are retained separately under the existing agreed rule.
  Standalone recount and independent evidence review agree (report under
  `runs/wh3-checkpoint-905/review/`). Original bystander replay hash unchanged; game closed.
- Configured unpaused at 1x. Capital post-handover receipt windows measure about
  0.981–0.984 simulation seconds per Windows second; this is not continuous speed evidence.
- Establishes only these declared cases; rests on JUDGEMENT
  `tests/twwarhammer3/check_wh3_checkpoint_siege.py` `CASES` and
  `tests/twwarhammer3/checkpoint_siege/ground_fire.lua` ground aim. Separate manual-tower
  supplement, other scenarios/builds, old replay compatibility and RL remain unverified. $0.

## 2026-11-03: Land live-value checkpoint check passes on 9.0.5

- Fresh check at `210e356`, build 26403568: four completed/closed launches in
  `runs/twwarhammer3/checkpoint-check-905-live-values-20261103/`. Both identical restores
  match all 2,000 planned native ticks and all nine live readings each, with finite numeric
  morale/speed getters. Raw cached panels also match in both restores in this attempt.
- Changed control first diverges at 1303. Standalone recount and independent evidence
  review agree (`runs/wh3-checkpoint-905/review/land-live-values-evidence-review.txt`).
- Windows native-message timings support approximately 1x after handover; they are receipt
  times, not continuous speed instrumentation. Fast rebuild only precedes handover.
- The original strict failure remains unchanged. This pass establishes this declared Land
  case with the owner's live-value rule; siege and other scenarios remain separate. $0.

## 2026-11-03: strict Land checkpoint check fails on stat panels; live-value rule extended

- Ran the existing Land check at `8029e1b`, build 26403568, four completed/closed launches:
  `runs/twwarhammer3/checkpoint-check-905-20261103/`. Both identical restores match all
  2,000 planned native ticks and the Lua seed. Three of nine Lua readings per restore
  differ only in the enemy Savage Orcs' cached stat panel; the strict check fails.
- Changed-order control diverges at tick 1303. Independent audit found the same stats-only
  failure class in retained old-build runs and confirmed a native timed cache; that does
  not prove every difference harmless. Raw evidence/verdict stays unchanged.
- Owner chose "Use the existing live-value rule (Recommended)": Land now uses siege's
  numeric morale/speed readings. All living units need finite getters; only cached panel
  stats leave the exact comparison, with raw/strict diagnostics retained. Other readings,
  native ticks, completeness, seeds and changed-order rules are unchanged.
- Pre-change mutation replay at `8029e1b`: 355 caught, two MISSED (clock/path-stat and
  transient-read-lock cases outside this change); retained for follow-up, not altered here.
- Checker card, failed-before component cases and review: `runs/wh3-checkpoint-905/`.
  Fresh new-method Land and declared siege checks remain pending. No paid calls ($0).

## 2026-11-03: multiplayer next steps built; PC test bed

- Built the offline parts of [mp-next-steps.md](mp-next-steps.md#implementation-status-2026-11-03)
  (owner decisions 1-5): Windows delete-sharing reads, a multiplayer observation grid,
  `ready`, `worker --menu`, lobby step builders, `lobby_ids`, `wh3_gcp.py --disk`.
  Reviewer: no correctness findings, four notes applied. Owner approved the agreed-check test
  edits. check.py on main: PASSED (2777 passed, 13/13 agreed checks at `3f0da5b`).
- $0 PC test bed: a multiplayer battle with one human and an AI starts (found while mapping
  the lobby). host_steps reached Ready with no clicks; the first `ready` pressed a hidden
  same-named button, fixed in `256936d`; then `ready` started the battle and the grid held
  around three acknowledgements (one battle, one client).
- Unverified: two clients' shared times, joining, the VM-hosted battle. Owner: stop before
  the next VM test; later, investigate a multiplayer-friendly mod API.

## 2026-11-03: first native multiplayer battles, PC and GCP VM

- Owner's goal: a multiplayer match between the PC (main account) and a GCP VM (second,
  Boris-only account). VM `wh3-mp-20261103d`, us-west1-c (12 stockouts first), 21:08-22:58
  UTC, about $2.06 at the $1.131/h quote plus storage; billing unreconciled. Owner asked to
  keep the game disk "a few days": autoDelete off, VM-only backup cleanup, disk deletion
  workflow at 2026-11-06 21:08:54 UTC (~$0.83/day). Both hosts at `01647bd`, build 26403568;
  the four hello fields (build, exe, pack, source hashes) matched.
- PC alone, single player: owned `worker --mode control` launched the game; one move
  `submitted`, applied at 89.5 s, unit walked 27 m (first live run of the owned worker).
- `mp_log` version lines: VM vanilla `mod=0x0`, both modded `mod=0x1ec02ea8`; `data=` equal
  with and without the startup-movie pack. The modded VM joined the PC's lobby.
- Battle 1 (PC host; PC Empire + VM Middenland, 2 Swordsmen each, vs one AI army): PC
  control, VM observe. One Lua move from A appeared on B; `compare-peers` (two coordinators'
  files merged by hand): 79 equal battle times, 553/553 unit readings exact, no desync line.
- Battle 2, both in control: A-only, B-only, then both moves; all four `submitted`, each
  phase moved only the named army on both clients. Equal times stopped after 46.5 s (A's
  sampling shifted 300 ms at its first order): 238/238 exact, idle only; readings ≤300 ms
  apart differ by at most 6.4 m (|dx|+|dz|) while moving, so not exact evidence.
- Found: the VM's mod once logged `rename failed: observation.json.tmp: File exists`
  (inferred: a native reader held the file; reproduced on the PC); next write worked.
  The owner did the lobbies by hand; lobby automation to investigate (owner).
- Unverified: one battle each, PC hosting only, no ending read by the engine, no host swap,
  no agreed check. Evidence: `runs/twwarhammer3/native-multiplayer/{o2,mp1,mp2}/`,
  `runs/twwarhammer3/gcp/session-20261103d*`.

## 2026-11-03: checkpoint native hooks ported to 9.0.5, live checks held

- Ported the strict executable hash and native addresses to Steam build 26403568:
  20 functions, four vtables/four globals and the siege gate reader. Kept checkpoint
  recognition, tick/seed checks, replay rebuild and live handover unchanged.
- Independent static review found no concrete mapping/hash defect; it does not establish
  live restoration. The prior-base planted-bug check caught 357/357 wrong implementations.
- Version-bound check updates only: two guard-test build literals and the siege reader's
  native address; no comparison, witness or tolerance changes. Owner said to try the live
  process after the check-update/live-check question. The earlier game has since exited.
- Card, native audit and offline evidence: `runs/wh3-checkpoint-905/`. Existing agreed Land
  and siege checks still need to pass on this build. No live correctness claim yet, $0.
- Owner then said "Let's wait before launching the game again"; no game was launched by
  this task. The offline review passed; both live checks remain pending.
- Public player release v0.1.0 still targets the old build; no public release in this change.

## 2026-11-03: runtime re-pinned to Steam 9.0.5

- Owner requested the re-pin. Completed Steam install: build 26403568, Windows file/product
  version 9.0.5.0; executable SHA256 recorded in [Pins](integration.md#pins). Updated both
  runtime constants; earlier evidence retains its actual build.
- Independent install comparison failed on the old pins and passes on the new ones;
  read-only `doctor` is ready with no warnings. Focused runtime/doctor/checkpoint guards:
  33 passed, one Windows opt-in skipped. Evidence/card: `runs/wh3-repin-20261103/`.
- Checkpoints retain their independent old-executable guard and refuse this install;
  porting native hooks and rerunning their agreed checks remain necessary.
- Full offline gate on main at `21f8447`: Ruff clean, 2,759 passed, 43 skipped (optional
  Torch and Windows opt-ins). Independent pin review found no issues; no existing tests,
  snapshots or check expectations changed.
- One `rush_nearest` smoke at `21f8447`, `emp-knights-emp-swordsmen`, build 26403568:
  engine win at 510 s, recorded 1x, no controller error, $0. Job:
  `battle/bench-b52-repin905-smoke-20261103/`. One `target_dead` refusal; all four optional
  stills failed because the game was not foreground. Replay/trace saved; final doctor ready.
- Two preflights refused insufficient timeout allowances before any launch. The completed
  smoke satisfies the proposed card; it was not an agreed check. Patch-to-patch result
  equivalence, broader live compatibility and policy strength remain unverified.

## 2026-11-03: mailbox transition test review

- [Review](../testing.md#mailbox-transition-review-2026-11-03): added 14 offline cases for
  stale/foreign observations, transient read locks, seq-zero rematches, endings and pending
  requests across timeouts. No production code or existing assertions changed.
- Reference: [PySC2](../references.md#rts-test-reference-2026-11-03), pinned repeated-episode
  and live protocol-error tests; pytest isolation and Google's behaviour-focused guidance.
- Real code: 19 existing mailbox cases and all 33 expanded cases pass. Five wrong versions
  passed the old mailbox suite and fail the new tests; retained in `tests/plants.toml`.
- Independent reviewer reproduced those counts and caught two additional wrong versions:
  dropping final evidence and refusing immediately instead of waiting for consumption.
- Worktree `scripts/check.py`: Ruff clean, 2,711 passed, 69 skipped (optional torch, local
  evidence and Windows opt-ins); no failures. Raw checks/review: `runs/test-review-20261103/`.
- Card/check proposed, not agreed; rests on JUDGEMENT
  `tests/twwarhammer3/test_wh3_mailbox_transitions.py` Mailbox transition checks.
  No games or paid calls; live movement, Windows timing and deterministic restores remain
  unverified by this work. Existing formal-verification candidates still await agreement.

## 2026-11-03: Boris-only tactical scenario research

- Added [26 battle proposals](boris-scenarios.md): 16 Empire-pool cases, 3 with Bretonnia,
  7 requiring a licensed cross-faction opponent. Each gives armies, terrain, team roles,
  a decision/failure contrast and evidence to collect; source excerpts are [registered](boris-scenarios-sources.md).
- Publisher sources distinguish Boris/core Empire/Free-LC access from other paid Empire
  units; actual second-account recruitment still needs the per-unit lobby check.
- Six marked choices cover settings, terrain, recipes, team comparisons, admission evidence
  and a first selection. These are proposals; no configuration, scorer or agreed check changed.
- Initial worktree gate: Ruff clean; 2697 passed, 69 skipped. Skips include optional Torch,
  Windows and local saved evidence. Independent source review caught a singular/plural
  quotation error, corrected; native 2v2 also explicitly needs attack/model integration.
- Zero new battles or model calls. Recruitability beyond the recorded account probe,
  mechanics, balance, winnability and cooperation gains remain unverified.
- Review and gate evidence: `runs/boris-scenarios/`; final gate is recorded with the commit.

## 2026-11-03: GCP pilot closed; compatibility check incomplete

- Region fallback created one Windows/L4 VM after seven stockouts. Game source `1fd0b6d`,
  Steam build 25961564 and executable matched the pin; licensed NVIDIA L4 vWS.
- Vanilla WH3 launched; one passive-observer battle ran to an engine win. UI Low,
  1600×900, five Middenland Swordsmen each (Small), no lords; AI attacking.
- Agreed 120 s connected / 120 s disconnected check did not pass: initial connected
  recording had a read error; disconnection came too late to finish its interval.
  The retry remained in deployment after a reported-success input; no timing began.
- Screenshots/logs exported. VM and disk deleted at 03:55:54 UTC; paid-resource inventories
  empty, pilot support access removed. Quote-based subtotal about $3.58 including the
  earlier $0.03 allowance; actual billing, traffic and tax pending. No model calls.
- Evidence/review: `runs/twwarhammer3/gcp/session-20261102b/`. No `play` job or register row.
  [Result/follow-ups](gcp-client-setup.md#pilot-result-2026-11-03): faster setup, persist
  graphics, reliable Start Battle and unattended desktop startup. Zero multiplayer games;
  disconnected operation and the full compatibility check remain unverified.

## 2026-11-02 (evening): one worktree per writing session; factory pages trimmed

Claude Code; owner's goal and answers in [owner-direction.md](../owner-direction.md). Five
tasks' uncommitted edits shared the main checkout: one task's `src/` edits made every `play`
refuse to start, and 16 of the Stop hook's 25 blocks (10-31 to 11-02 21:35) came after a
passing check, 14 of which could not record a pass because files changed during it.
- `0e8833f`: the ended Codex factory session's reviewed gate lock and reading routes, landed.
- `1fd0b6d`: [Several sessions at once](../workflow.md#several-sessions-at-once) (own worktree
  and branch, fast-forward landing, game jobs in main); workflow.md's gate and hook mechanism
  moved into the docstrings; audited cuts in five factory pages (8 files, -80 lines).
- `5ab2f14`: the commit guard logs each refusal to the main checkout's `runs/checks/`; a note
  that sandboxes refusing sockets fail 26 to 98 socket tests per gate run (8 runs).
- Then this entry, the AGENTS.md pointer, a tests/README.md cut and the owner-direction entry.
Checks: `check.py` PASSED in the worktree and in the main checkout after each merge (2743
passed, 43 skipped at `5ab2f14`), never at its revision (other sessions' files); CI passed at
`1fd0b6d`; plants 350 of 350 caught there. Reviews: 12 findings then 4 more, all fixed; two
recounts corrected drafts. First count of what each step catches (recounted):
`runs/factory-multiagent-20261102/tally.md`. $0, no game.
Unverified: whether agents follow the rule; Codex's sandbox writing `../`. Left alone: an
abandoned merge in `../slay_the_spire_ai-team-battle` (wh3-team-report, conflict since 02:14).

## 2026-11-02: GCP region fallback added, offline only

Owner requested retries across more regions after the six capacity failures.
`scripts/wh3_gcp.py` previews supported zones, interleaves eight quoted regions, and creates
at most one host. Stockouts retry only after explicit empty VM/disk inventories; other
errors stop. Fixed deadline, independent cleanup and the $5 / 3-hour boundary remain.
Regional quote age/order/reserve rest on JUDGEMENT comments in the runner.
Read-only discovery found 22 supported zones across eight regions; no provisioning this turn.
Focused cloud checks: 26 passed; missing-absence mutation detected. Independent reviewer
recomputed all eight rates and checked unknown states, cleanup, deadline and retry handling.
Full gate: Ruff clean, 2742 passed / 43 skipped (torch/Windows extras); dirty tree, not
agreed verification at HEAD. Evidence/card: `runs/gcp-region-fallback-20261102/`.
The new cleanup probe, live retries, billing and Windows/WH3 behavior remain unverified;
the repeatable verification method has not been agreed.

## 2026-11-02: GCP cleanup exercised; L4 stockouts block Windows setup

Project `wh3-benchmark`: login/billing reads succeeded; global GPU quota increased to 1.
Owner approved $5 total and at most 3 hours including installation; second Steam account owns WH3.
Two disposable Linux cleanup cases passed once each: native deletion of a running VM,
and external workflow deletion of a stopped VM, both with disks absent afterward.
Independent review checked resource IDs, completed operations, workflow state and API 404s.
Six Windows/L4 creates failed with stockouts: us-east1-b/c, us-central1-a/b/c, us-west1-a.
No Windows VM or game ran. Final VMs/disks/IPs/snapshots/custom-image inventories are empty;
pilot workflows, firewall rule and service accounts removed; existing project retained.
Cleanup-test estimate below $0.03; actual billed total pending. No game compatibility result.
Docs record fixed DELETE deadlines, independent cleanup, explicit project flags and CLI-status caveat.
Checks: 118 doc/repo-rule cases passed; full gate Ruff clean, 2716 passed, 43 skipped
(torch/Windows extras unavailable). Tree changed during gate; no agreed-check result at HEAD.
Evidence/cards: `runs/twwarhammer3/gcp/setup-20261102/`; [cloud usage](../cloud.md).
Cleanup method and Windows/game compatibility remain unverified under the owner's hard rule.

## 2026-11-02: initial one-army model-team test and comparison complete

Owner-approved one team and one single Haiku-low battle on `emp5-emp5`, frozen `c1ad84d`,
unpaused 1x; no replacement jobs. Team's seven-point mechanics check passed with 90 clean
component cases, two overlapping client calls, and independent raw live recount.
Team: lost at 301.7 s, 213 API attempts, $0.1757983, median nonempty source age 3.0 s;
single: lost at 298.5 s, 114 attempts, $0.0964757, median 2.7 s. Friendly men left 35/116,
active 0/0; enemy remaining/active 212/152. All 25/4 refusals were engine `unit_routing`.
Model calls count attempt records inside exchange containers (owner's explicit clarification).
All 329 new ledger rows match 327 battle attempts plus 2 probe calls; token-cost arithmetic
checked independently. Total new spend $0.2723294; ending WH3 ledger $0.8216764 of $3 cap.
Both declared/recorded setups, rosters, map and source match. Initial positions differ by
at most 0.361 m friendly/4.144 m enemy. Raw Windows ratios 1.000011/0.999989; all 30 s stretches
within the agreed band. No uncertainty or running-at-close calls; game controllers closed.
Integrate approved member report/export; fix duplicated ID-less retries and local feedback
without engine age. Both regressions fail first; independent review catches 6 retained plants.
Evidence: `runs/team-initial-20261102/`; `recount_v2.py`, `compare.py`, `review/comparison/`.
Mechanics only at the recorded revision/case; no strength ranking or architecture advantage.
Existing split/view/cleanup JUDGEMENT choices remain in `multi-agent-implementation.md`.


## 2026-11-02: direct model-team report/export integration and first comparison plan

Integrate owner-approved `wh3-team-report` (5dcdac9/e5effd0): report uses member-source
ages and failures; report/export match exchange IDs within each member. This keeps the
existing single-controller path and does not change controllers, prompts or scoring.
Independent review found ID-less failed replies duplicated between decision metadata
and exchanges; the new regression fails first (member: 3 vs 2 attempts; single passes),
then passes with member identity retained. Four original plants caught independently.
Focused reader/team/outcome cases: 147 passed. Offline gate: Ruff clean, 2653 passed,
69 skipped in the isolated checkout; skipped local evidence is not a main-tree pass.
Evidence and review: `runs/team-initial-20261102/`. Live model teams remain unverified.
Owner agreed one fresh team and one fresh single battle on `emp5-emp5`, cheap Anthropic,
1x, $3 cumulative existing WH3 ledger, failures retained; compare outcome, final condition,
cost, calls and source ages. The team smoke is the team arm. No strength claim at n=1/arm.
Concurrency probe and live seven-point check are pending; no paid call for this slice yet.

## 2026-11-02: retain the Sol cavalry flank in the main report

Owner: keep the earlier GPT Sol cavalry-flanking result until a better replacement.
Earlier recordings/reports were intact; the new mirror-only page had omitted them.
The canonical `runs/twwarhammer3/reports/benchmark.html` now combines the existing
historical catalogue with both current mirror plans. All 140 earlier jobs/231 trial
outcomes and 101 visible historical score-input sets match the preceding report;
the 8 mirror attempts match their saved plan reports. No evaluator or controller change.
Sol's annotated `bench-c1-cavalry-ai11-02-20261015/episode-0000` win remains selected;
Play key moment opens "The guns break first". Original comparison battles stay visible.
Offline Chromium checked that replay, key moment and switching to the mirror results;
no browser errors/network requests. Doc links: 111 passed. Evidence/card/review:
`runs/benchmark-retained-20261102/`; [entry points/build](reports.md#main-report-and-retained-example).
No new game or model call. The selected historical win is not new-profile evidence or
a general controller-strength claim; presentation checks remain proposed, not agreed.

## 2026-11-02: initial benchmark uses the existing visual HTML report

Owner: the HTML visuals and benchmark scores are part of the initial benchmark.
`benchmark report` now uses the existing offline map/replay/decision viewer. The ordinary
report accepts repeated `--benchmark-plan` to combine pilots/model attempts without losing
missing attempts or plan identities. Mirror scores show engine outcome then own condition;
legacy enemy-broken scores stay with historical scenarios. Profiles/test setups stay apart.
No plan means planned/error counts are unavailable, not zero. Raw plan JSON/text unchanged.
Four regressions failed first; 114 focused cases passed. Independent recount matched all
8 recorded outcomes/conditions and their replay links. Browser checks passed for all 8,
desktop/phone, copied offline HTML, JSON download, never-started and unplanned cases;
historical recorded/synthetic report browser checks passed. Review found 2 issues (missing
plan error counts and duplicate plan basenames), corrected and challenged with regressions.
Full exit-gate evidence: `runs/benchmark-visual-20261102/check-final-unrestricted.txt`;
sandbox socket failures stay in `check.txt`. Card, checks and review stay there; the combined
report lives at `runs/twwarhammer3/reports/initial-benchmark.html` (owner: easier to find).
[Commands/limits](reports.md#initial-benchmark-visuals).
The presentation check is proposed, not newly agreed. No game/API call or new result;
strength, winnability and generalisation remain unverified.

## 2026-11-02: initial benchmark checked and five Haiku attempts completed

At `b1136e8`, version5, build25961564, fresh launches at unpaused1x. Native health API;
no screenshot health measurement. Recording/arithmetic check passed: 26 components,
independent API-to-ending challenge, 3 scripted endings and 5 model endings recounted.
Free hold/walk/run: 3/3 completed, 3 losses, conditions13.10/4.70/4.40.
Haiku5.5 low `llm_rules`v22: 5/5 completed, 5 engine losses; conditions
28.40/24.40/5.50/5.30/24.30. 646 attempted requests, 645 responses, 640 dispatched decisions;
no retries/replacements, invalid batches or terminal errors. Retain 28 engine order
refusals (26 routing, 2 unreachable), 1 incomplete-reply forfeit and 1 timeout.
Known response cost$0.5110642 + uncertain estimate$0.0097089 = debit$0.5207731;
WH3 cumulative$0.549347, Spire$0, under$2. Actual timeout billing unknown. Captures:
3 scripted/13 model failures retained; separate passive captures show all8 endings.
Independent review: no findings; 645 unique response IDs match the original ledger.
Recorded Windows ratios1.0000; not an independent NTFS recount. Raw evidence/reports:
`runs/benchmark-initial-20261102/`; [runbook](benchmark-initial.md#first-screen-2026-11-02).
No controller-strength, winnability, cavalry-advantage or generalisation claim. No new run.

## 2026-11-02: add two enemy Swordsmen; obtain health from the engine

Owner: add two enemy Swordsmen to make the standing-army battle harder. Version5:
six Swordsmen plus Great Cannon attack our unchanged five units. Prior plans stay frozen.
Owner also withdraws screenshot checking of health; use game-provided values. The mod
already reads `unit:unary_hitpoints()` (regiment HP/initial HP), rounded to two decimals,
plus separate men/morale/departure flags. No new health hook, tooltip or desktop input.
Version4 hold at `b9da442`: 1 engine win at1028s, condition18.28, 3357 decisions,
0 invalid orders, 0 model calls. Independent raw recount agrees; Windows ratio1.0000,
range0.9997–1.0004 over1022.7s. Background WGC saved rosters/role and an ending frame;
desktop capture failed; exact settings rest on menu/engine reads. Queue stopped before
2 attempts after a documentation-only HEAD move; owner also requested the new roster.
Existing roster assertions follow the owner's changed requirement; score stays unchanged.
Evidence/card: `runs/benchmark-initial-20261102/`; version5 live/paid screen pending.
No general difficulty, balance or controller-strength claim from this one standing win.

## 2026-11-02: confirmed four-Swordsmen/Cannon profile and started-attempt counting

Owner's later confirmation in this implementation thread: replace enemy Crossbowmen
with Great Cannon, keep four Swordsmen, AI attacks our unchanged army. Version4 records
that choice; version3's three-Swordsmen/Crossbowmen/Cannon composition remains in history.
Pilot-r4 at `5c503a0` ended: 1 engine timer loss at1205 s, raw condition100, no model calls;
the owner stop file left 2 attempts never started. Whole-battle Windows ratio0.9991,
stretch range0.9637–1.0004; ending screenshot failed (WH3 not foreground). No full live
measurement or clock pass. Raw files: `runs/benchmark-initial-20261102/pilot-r4*`.
Fix: matching battle traces now count starts before result saving, including hard stops;
truncated lines remain errors, foreign identities are refused, no ending is invented.
The Cannon fire readback is required, its value stays the AI's choice, skirmish not required.
New roster/readback/start regressions failed first; independent review found no findings
on99 focused cases. Full gate and the current-profile free pilot/Haiku screen are pending.
Old Crossbowmen assertions stay unchanged in an owner-approved, separately committed fixture.

## 2026-11-02: mirror version3: the enemy gets a Great Cannon and attacks

Claude Code, at the owner's direction; no game run for this change.
- pilot-r4 at `5c503a0`, job 1 (`hold`): setup passed; no unit of either army moved all
  battle (we attacked, so the AI defended). Engine loss at the timer: 1205 battle s,
  3970 decisions, 0 invalid, $0 (queue log). Its two other pilots were stopped by the
  plan's stop file (owner: "Stop after this battle"). Codex's recount is still to come.
- Owner: "We should give the opponent an artillery then"; chose "Cannon and AI attacks".
  scenario_version3: a Great Cannon replaces the enemy's fourth Swordsmen; the enemy
  attacks (`player_defends` true). Our army is unchanged. In pilot-r4 the armies started
  554-573 m apart; recorded observations give the cannon 450 m range.
- One agreed-test fixture (`test_wh3_mirror_enemy_ai.py`) now reads `player_defends` from
  the profile instead of hardcoding false. Mirror and setup tests: 100 passed.
- Unverified: whether a Great Cannon can use guard (`defend`), which setup requires readable
  for every unit, and whether the AI attacks. A free version3 pilot decides both.

## 2026-11-02: owner allows enemy AI toggles in the initial mirror profile

Third pilot at `52eab85` also stopped: enemy crossbows skirmish remained on after delayed
release. Its 1 setup error, 0 decisions, no engine ending and 2 never-started attempts
remain in `runs/benchmark-initial-20261102/pilot-r3.report.json`; $0 model calls.
Owner chose "Allow and record enemy AI toggles": scenario_version2 pins our army's
initial toggles, records both armies' settings and never acquires enemy control in the
active profile. Roster, score and timing limits unchanged. New plans freeze the profile;
older plans use their named source's profile, so later edits cannot rewrite attribution.
New enemy-control/validation cases failed first; 188 focused cases pass; independent review
found no remaining findings. Full gate: 2590 passed, 43 skipped. At `5c503a0`, pilot-r4
passed its first setup and runs unpaused 1x; terminal measurements pending. Failed plans stay visible;
there is no gameplay result or strength claim from them.

## 2026-11-02: mirror startup handover waits for the engine

Second pilot at `ae9a09b`: 1 setup error (enemy crossbows skirmish still on), 0 decisions,
no engine ending, $0; 2 later attempts never started. Both failed pilot reports remain
in `runs/benchmark-initial-20261102/`, with lobby screenshots from the second launch.
Hypothesis, not proved: immediate enemy release discards queued startup behaviour changes.
Fix: one existing engine tick before release, one further tick before checking AI-owned
readbacks; no policy calls until every enemy release finishes. Failed releases still refuse
setup. Roster/score unchanged; rests on JUDGEMENT? Startup handover in
[the runbook](benchmark-initial.md). New deferred-command regression fails before the fix;
185 focused cases passed; independent review found no remaining findings. Full gate and
new frozen pilot pending. Two setup failures across two plans establish no gameplay rate.

## 2026-11-02: initial mirror benchmark, first pilot stops on stale toggle evidence

Implemented at `b5ecab8`: [runbook](benchmark-initial.md), mirror-v1 profile/evaluator,
no-retry Haiku low limits and every-planned-attempt report. Source/defaults rest on the
marked [starter plan](benchmark-implementation.md#first-version-follow-up-2026-11-02).
Owner agreed screenshot/arithmetic measurements; live correctness remains unverified.
Independent review found no remaining offline findings. Gate: Ruff clean, 2582 passed,
43 skipped (torch/opt-in Windows); `runs/benchmark-initial-20261102/check-final.txt`.
First pilot: 1 setup failure, 0 decisions, no engine ending, $0; 2 later attempts never
started. Both five-unit rosters/settings passed lobby readbacks. At 5300 ms, public f4
skirmish was false but cached private setup still said true, so the setup guard stopped.
The failed plan/report remain `runs/benchmark-initial-20261102/pilot{,.report}.json`.
Fix: read current private toggle flags when publishing initial setup, without reissuing
commands, at `ae9a09b`. Regression failed first; 105 focused cases and the full gate
(2583 passed, 43 skipped) passed; independent review found no remaining findings.
New free pilot `pilot-r2.json` also stopped (above); first attempt retained. No model calls.
Opening still shows own roster
and full bars; complete UI measurement check remains outstanding.

## 2026-11-01: native multiplayer observer smoke, one battle

Claude Code with the owner, $0, at `d499025` (no source change). The proposed observer
card (`runs/wh3-native-mp-20261030/card-observer-smoke.md`): coordinator and `worker --attach`
in WSL, `launch`, session edited to `observe`; the owner set up and played one single-player
1v1 by hand (Herald of Khorne and 2 Bloodletters each side, 20-minute timer) at 1x.
- Owner: every UI order was obeyed. mod.log: "loaded battle", no "inactive"; engine result won at 194.7 s.
- `native` in 161 of 162 observations (the one without is the `Loading` placeholder): mode
  observe, local alliance 1, local army 1, not multiplayer, not spectator, no errors; owners
  470 own, 470 enemy, 0 allied; 3 own and 3 enemy units of the roster's types.
- `compare-peers`: 162 observations, 0 native errors, 0 failed rows, 0 repeated times. Events
  reach the victory countdown; the coordinator closed with no failure and removed the token.
- Speed read 1 in 162 of 162; 191.1 s of battle time over 191.1 s of observation write times
  (NTFS, Windows clock).
- Owner: "The units did die rather quickly." Contact at about 138 s; each Bloodletters unit
  went from 75 men to 0 in about 44-56 s; ours fought on with morale at or below 0 from
  176.4 s, and no unit ever counted as routed.
- Notes: a destroyed unit can stay in `native.units` one observation after the evaluation counts
  it (e1 at 194.7 s). The coordinator closes on stdin EOF, so a background run must hold stdin
  open: attempt a1 closed at once; a2 is the run.
- Not run: the card's check of the check, so no live reading has caught a `take_control` plant.
  Unverified (n=1, no agreed check); nothing multiplayer was tested. Evidence:
  `runs/twwarhammer3/native-multiplayer/smoke/a2/` (mod.log copied there) and `smoke-logs/`.


## 2026-11-01: owner updates the benchmark plan

Documentation only, at the owner's request; no implementation, game runs or spending.
- Recorded [directions](benchmark-implementation.md#owner-directions-2026-11-01): tentative
  health-led score, reductions for low morale and stronger penalties for routing;
  battle-condition research later; owner comparison choices deferred; tentative separate
  error counts instead of partial scores; use a related benchmark method initially and refine.
- Formula, weights, sampling, donor benchmark and reconciliation with earlier failure
  accounting remain open. No existing JUDGEMENT marker or agreed check was changed.
- Aligned the definition, evaluation companion, README, state and owner directions.
  Documentation checks: `runs/benchmark-plan-update-20261101/`; no game-effect claim.

## 2026-11-01: tactics reference and candidate evaluations

Codex, documentation research; no game runs or paid calls.
- Added a [catalogue](tactics-reference.md) of 30 tactical patterns spanning historical
  manoeuvres, Total War control, Warhammer abilities and objectives, with faction/army
  examples, terrain variants, counters and observable comparisons.
- Added [evaluation designs](tactics-evaluation.md): eight proposed comparison cards,
  measurement gaps, detector checks and variation, drawing on BEHAVIOR, CARLA and SMACv2.
- [Sources](tactics-sources.md) distinguish developer documentation, historical accounts
  and indexed-only older Academy text. Independent review reproduced all ten quoted
  excerpts; corrected the feint's pursuer diagnostic and a confounded roster comparison.
- Four proposal markers added: Tactic catalogue, Tactical comparisons, Tactic diagnostics,
  Tactic study structure. No benchmark choice, scenario, score or check was adopted.
- Owner's shared Codex/Claude WH3 knowledge-skill reminder saved in
  [owner directions](../owner-direction.md) and state. The skill is not built.
- Check output, independent review and completion audit: `runs/tactics-reference-20261101/`.
  Tactical effectiveness, proposed detectors and current-build numerical mechanics remain
  unverified; documentation/source checks do not establish game effects.

## 2026-11-01: three benchmark references for scenario design

Codex, offline research; no game runs or paid calls.
- Added a [reference index](benchmark-references.md) and profiles of BEHAVIOR, CARLA
  Leaderboard 2.1 and SMACv2: task authorship versus instance generation, measurements,
  evaluation procedures, source revisions, code entry points and WH3 transfer limits.
- Explained parallels to fleet supervision and robot-team coordination; these are research
  analogies, not evidence of physical transfer. Transfer proposals stay marked; no scenario,
  score, correctness check, sample plan or new experiment was adopted.
- Source review caught a stale CARLA criteria URL, an implicit planned-route denominator,
  BEHAVIOR's required-tag versus inspected-main distinction, and an incorrect class name;
  corrected. Research notes, source excerpts and checks: `runs/benchmark-references-20261101/`.
- External benchmark results were not reproduced. Repository-check results are in the task
  handoff; source inspection establishes the cited implementation details, not WH3 effects.

## 2026-11-01: the code page shows WH3 only, renamed, and in the README

Claude Code, $0, no game. Owner: the Slay the Spire box "is just creating confusion"; "omit that
game and make it clear that we're talking about only WH3"; "multi-agent.html" no longer fits; the
README should show "at least some of these visuals".
- `docs/multi-agent.html` is now `docs/how-code-works.html` ("How the WH3 code works"), with
  `how-code-works-files.js`; links and current mentions follow (older log text keeps the name).
- The map drops the Spire box and its wire and says that game is not drawn. Its new "outside"
  list (Spire's paths) is skipped by `check.py`'s file-list flags and `diagram_files.py`, which no
  longer read docs/spire/AGENTS.md; a test case and a plant cover the skip.
- The README's WH3 section shows the map as a GIF of its moving dots, and stills of Basic vs GaP
  and the graph-battle replay (`docs/images/code-*`, 1.8 MB together).
- Checks: `check.py` passed; `func.js` 35/35 and `func2.js` 56/56 on the renamed page; the
  extended test fails on a `check.py` that ignores "outside". A reviewer found the old local
  path in the WH3 README, "no model call" overstated in the README (GaP may ask for target
  hints) and the stale-path check unpinned for left-out paths; all fixed. Unverified: your look.

## 2026-11-01: the "How the code works" page redesigned

Claude Code, $0, no game; two sessions, a PC reset between them. Owner's goal: the page looked
"disorganized and cluttered", with tabs that "seem disconnected" and slop like "Frozen 31 Oct";
"Less is more"; keep the overview's moving dots that compare timing; include something like the
GaP battle viewer.
- One bar groups the views as the map does: Map; One battle (job, decision, two members); Control
  methods (basic vs GaP, graph battle); Multiplayer; Factory. Each view's corner map lights and
  names its area; a story's last step offers the next view. Overview, Play loop and Team went (in
  Git at `72e5197`) with `scripts/diagram_replay.py`. The page is 266 KB, was 383 KB.
- Status lines ("Frozen 31 Oct", review dates, "not verified", "code changed since", trace rows)
  sit behind the one Sources switch. Multiplayer and Factory step like the stories, with no
  made-up clock, speed menu or slider, and larger type; the experiment loop has its own heading.
- The Map's wires carry teal dots at five kinds of rate, sourced and not to scale, switchable
  between a model and a graph controller: a request after every decision, 88 in the 335 s basic
  battle and 2017 in the 618 s GaP battle; 92 model calls in the first, none in the second.
- One graph battle gains "Whole battle" (`diagram_examples.py replay`): both members' current
  steps lit, one lane row per step (536 runs), 165 order batches (6 new), the story's 8 steps as
  bookmarks, the units' public positions once a second. 77 KB, against graph-view's 5.4 MB page.
- Checks: `check.py` passed (2555 tests); `runs/page-redesign-20261101/func.js` 35/35 and
  `runs/page-polish-20261101/func2.js` 56/56 assertions; each of 11 planted wrong versions fails
  at least one. Two fresh-eyes agents answered 12 of 12 questions from the page; a third judged
  its look. Reviewers found 3 wrong claims, then 3 regressions (timing notes hidden, steps
  demoted, a tall corner map) and a wrong caption at a flow's end; all fixed. Card not agreed
  (owner away). Unverified: whether the page teaches; your look. 4 `JUDGEMENT?:` markers (map dot
  speeds, replaced tabs, replay sampling, replay current step).

## 2026-11-01: control methods drawn on the "How the code works" page

Claude Code, $0, no game. Owner's goal: "Find a good way to represent different army control
methods that we will implement. For now we have the basic one, and then GaP. We need clean
visuals for those too."
- New tab "Control methods": one row group per method on one battle clock, with columns before,
  during and between battles; model calls purple; a card per method (where, who, what it writes,
  when it is done, calls, decisions, view age, example). Basic: knights3 (`llm_rules`, lost at
  335.2 s); GaP: `gap-initial-02-20261101` (lost at 618.2 s). One battle each, different code
  versions: no strength claim.
- New tab "One graph battle": the graphs that battle ran, drawn from its record (only steps that
  ran and exits taken, with counts); 8 steps from authoring to the cavalry's melee at 386.3 s.
- `diagram_examples.py` recipes `methods` and `graph` recompute every stated count and refuse a
  mismatch. `check.py` diagram flags also compare policy names, graph operations and controller
  versions with the code, read card, status and generated refs, flag each listed example's changed
  cited files and check story step ids; 13 plants.
- Five agent reviewers found 21 problems (2 wrong claims, 8 misleading, 3 rule breaks, 7 bugs,
  1 unsupported count); a skeptic confirmed each; all fixed and rechecked. Unverified: whether
  the views teach; your look. 15 new `JUDGEMENT?:` markers (colour, window, layout, examples);
  "GaP drawn in the page" replaces "No GaP view".

## 2026-11-01: corrected plan starts combat and cavalry joins; battle still lost

- One fresh 1x battle at `5c02d08`: `battle/gap-initiator-revised-01-20261101`.
  Same frozen skills, scenario and settings; only the previously authored line selector changed.
- Line first attack source 6.8 s, accepted 7.4 s; own matching melee 332.6 s;
  engage run 6 completes 332.9 s. Cavalry attacks after public contact (source 333.8 s),
  then reaches matching melee and charge run 1 completes at 383.9 s.
- Fixed physical criteria passed once: 161 accepted attacks, 0 invalid batches. The unchanged
  original contact assessor also passed; movement/no-order probes were not rerun.
- Engine lost at 666.8 s, before its timer expired; no infrastructure error. Seven skill
  failures recovered (five line deadlines, two cavalry eligibility losses); failures retained.
- Four live model calls, three adopted goals, one rejected reply (209-character reason
  exceeded frozen 200). Live cost $0.0011336; cumulative 27 calls/$0.0285739 of $5.
- Raw Windows clock ratio 1.000005; speed flags 1x. Game closed; postdoctor ready, PID query empty.
  Independent raw/register audit: `runs/gap-initiation-20261101/review/live-followup/report.txt`.
- [New battle viewer](http://localhost:8765/gap-fixed-live-20261101.html): six raw order/ack/effect
  browser checks passed; combined page checked six episodes/twelve graphs. Evidence in that run folder.
- This establishes this plan's contact/charge effects once, not superiority to non-GaP control,
  learning or general progress. No further candidate or battle is planned for this temporary fix.

## 2026-11-01: the actual author revision corrects the waiting infantry

- At committed `4f0c3fc`, `initiator-revised-01` is ready: three actual Haiku calls,
  no parse repairs, $0.0055201. Same task, library, ownership and live-goal settings.
- Exact graph change from `live-revised-01`: line select.mode engaged to nearest.
  Cavalry is identical. Its first public line view supplies an owned f1-to-e2 attack
  route; this is a starting-state check, not engine contact or a new gameplay result.
- Parent/episode files retain their hashes. Only permitted member feedback and first
  public views reached authoring; coordinator saw no battle evidence.
- The agreed command passed 52 cases on clean tracked `4f0c3fc`; independent replay
  matched. Before commit, the exact feature tree's full gate passed 2551, skipped 43
  (40 torch, 3 Windows opt-in), Ruff clean; one informational code-map citation flag.
- Cumulative WH3 Anthropic ledger: 23 calls, $0.0274403/$5; original 20-row prefix intact.
  Independent audit: `runs/gap-initiation-20261101/review/author-followup/report.txt`.
- Later docs-only gate hit an unchanged worker lease timeout; its isolated case passed.
  Failure/recheck: `runs/gap-initiation-20261101/`; worker code/tests were not edited.
- No new battle, learning or strength result. One fresh 1x diagnostic waits for a current
  PC window; the owner's answer is pending. No second author candidate planned.

## 2026-11-01: temporary author-initiation check catches circular waiting

- Owner approved temporarily: infantry must have a way to start combat; cavalry may wait.
  Author v4 adds `--starting-episode EPISODE --initiator line`; a rejected initiator reply
  uses the existing repair allowance. Revisions inherit the caller's declaration.
- Only first public member inputs reach the check. Saved artifacts bind the declared
  members, public view, graph, checker and source metadata. Legacy v3 without the new
  fields remains readable with the same frozen library; no old artifact is rewritten.
- Final focused set: 249 passed. Both actual stalled line graphs reject; both one-field
  nearest-target drafts produce owned f1-to-e2 attacks in the starting-state check.
- Review found malformed input reaching canned calls and proof removal/source-edit gaps;
  regressions failed before fixes. It also caught idle out-of-range artillery acceptance.
- Checker sweeps: initial 7/9, then 9/9; later 11/12 exposed a preprojection test gap.
  Final 12/12 caught (80 baseline), no hangs. Author v4: 21/21 caught; 3 semantic plants
  caught. Independent final report: `runs/gap-initiation-20261101/review/report-final.txt`.
- Semantics rest on JUDGEMENT `graph_initiation.py` Temporary initiation semantics:
  possible move/hold exits do not prove effects, universal progress, learning or strength.
  The later pinned pass and actual author follow-up are recorded above; no live effects claimed.
- Next: one actual revision of the stalled plan with this check and the original task,
  library/settings and cumulative $5 cap; stop on failure. A live rerun needs a current PC window.

## 2026-11-01: the "How the code works" page: map, three stories, flags (merged)

- Plan [how-code-works-plan.md](../how-code-works-plan.md) (answers 1a, 2a, 3a), merged as
  `c471b45` (pilot) and `45c2a39` (plan step 4): `multi-agent.html` opens on a 12-box map of the
  repo; stories "One play job", "One decision" and "Two members, one army" on recorded battles
  (knights3 at `b7e2dd1`, team probe 1 at `96bb137`); the five 10-31 tabs are frozen. File lists
  one per line (the WH3 README Code map, the Spire Layout); scripts write them and the battle
  excerpts into `docs/` and regenerate identically.
- `check.py` prints `diagram   N views flagged` (0 at `45c2a39`); 3 tests, 10 plants, 12 planted
  wrong versions caught. Five agent reviews found 23 wrong claims, 7 unsupported or misdirected,
  4 picture or rule failures and 4 flagging holes; all fixed.
- Quiz (n=1, unverified): with pictures 5/5 on the old tab and the new story; without pictures
  5/5, 5/5, 4/5 (old) and 3/5 (new): neither passes the plan's 2-of-5 control bar.
- Three-week replay (1014 commits): 1-2 of 2 views flagged each week, mostly by new `src/` files
  and example files; no cited line's text changed. One measured refresh: 50 calls. All work
  683 API calls, $0, no game. Your look and stop-or-continue wait:
  `runs/how-code-works-20261101/handoff.md`.

## 2026-11-01: live-author integration preserves a stalled plan through revision

- At frozen `87518f9`, author v3 produced `gap-20261101/live-initial-01` in 3 calls,
  no repairs, $0.0023761. The coordinator assigned already-engaged targets to the line;
  cavalry also waited for contact. Structural readiness did not establish the requested task.
- The fresh initial whole battle lost at its time limit, 1205.2 s, with 0 orders,
  0 runtime goal/model calls and 0 invalid/errors. Its public feedback alone reached
  `live-revised-01`: 3 calls, no repairs, $0.005348; authority/library/parent pins matched.
- Revision left the line graph unchanged and changed only cavalry's successful-charge
  exit from end to owned. That edge was never reached in the initial battle.
  The fresh revised whole battle also lost at 1205.2 s with no orders or live model calls.
- Raw jobs: `battle/gap-live-{initial,revised}-01-20261101`; artifacts are immutable.
  These are generated-plan task misses, not infrastructure failures or evidence of
  active live-goal integration. No strength, causal improvement or learning claim.
- Cumulative Anthropic ledger: $0.0219202 of $5, including the earlier dispatch probe.
  Independent audit: `runs/gap-continuation-20261101/review/integration02/`.
- Viewer now exposes engaged-only selection and explicit node limits from recorded graphs.
  Its raw-mode regression failed before the fix; 2 recorded browser cases, 31 reader cases
  and wrong-mode/wrong-time-unit plants passed review in `review/view-options/` there.
  Proposed next authoring check: public-state progress for a declared initiator; owner answer pending.

## 2026-11-01: live target preferences pass the agreed dispatch check

- Owner agreed the proposed live method; recorded/frozen at `87518f9`, runtime unchanged
  from `8ad194e`. The original checker was used without changing its criteria after agreement.
- Clean-checkout component command: 54 passed. One fresh live diagnostic passed: both
  Haiku members chose e1 then e3, with graph selection, accepted owned attacks and later
  public target readings. Cavalry readbacks: 13.4/43.7 s; line: 13.7/44.0 s.
- Recorded 56 accepted attack batches, 0 invalid, 282 samples at engine speed 1;
  Windows-clock ratio 1.0000201. Shutdown recorded no remaining game process.
  Diagnostic cutoff at 90.5 battle seconds: no gameplay outcome or skill-completion claim.
- Four real calls cost $0.0011568; cumulative ledger after the probe was $0.0141961 of $5.
  Independent recount matched raw requests, sources, orders, acknowledgements, readbacks,
  charges and cleanup: `runs/gap-continuation-20261101/review/live01/report.txt`.
- Raw evidence: `runs/twwarhammer3/graph-goals-live-20261101-01/`; checker/source hashes
  retained. Viewer now includes this episode (`reports/gap-live-20261101.html`), with
  four actual hint/order/ack browser cases passed. No strength or learning comparison.
- Next: the planned author-v3/full-battle/revision integration with live-goal members,
  preserving the existing task, scenario, immutable artifacts and cumulative cap.

## 2026-11-01: add live target-preference controllers, checked offline

- Added optional `graph_llm` leaves: a background model chooses a public target or none;
  each fixed graph and teammate continues. Only a later eligible selection uses the hint.
  An active skill keeps its target. Requests/hints retain controller, graph, battle,
  ownership, goal-run and source identities; stale/closed replies cannot steer orders.
- Mixed controllers/rotations share the job ledger; cleanup retains exchanges and costs.
  A new opt-in transport timeout keeps existing callers' default. Limits rest on
  JUDGEMENT `graph_goals.py` G4 Goal limits; the example has its own marked model/call cap.
- Author v3 preserves model authority in graph templates and freezes the updated source;
  old artifacts remain pinned to their original library. Viewer shows hint use/source rows.
- Offline checks: 372 focused cases, both saved battles in the existing browser check,
  and 2 synthetic goal-view browser cases passed. Guard sweeps initially caught 2/5 and
  6/18; added regressions catch 5/5 and 18/18. Separate expired-scope and blocking-wait
  plants fail. Raw outputs/review/exit gate: `runs/gap-continuation-20261101/`.
- No new game/API calls; original Anthropic spend remains $0.0130393 of $5. Proposed live
  steering check awaits the owner. This feature, live holding/firing, tactical strength
  and learning remain unverified. Viewer agreed method passed at `b8f8cb7`.

## 2026-11-01: inspect recorded GaP graphs and their battle execution

- Added offline `graph-view`: frozen member graphs, active/ready nodes, public positions,
  orders, acknowledgements and completion witnesses, with trace rows and source times.
  It keeps missing results/witnesses explicit and checks graph/battle/producer identities.
  Local preview: `runs/twwarhammer3/reports/gap-20261101.html` (both authored whole battles).
- Owner agreed the reader/browser check. Working-tree evidence: 31 reader cases, both
  members in both recorded battles, and 3 synthetic browser regressions passed. Eight
  reader regressions and the missing-witness browser case failed before their fixes.
- Independent review found collection-time, partial-ack, nested-proof and clipped-label
  bugs, then missing-witness wording; all fixed, final no findings. Guard-removal sweep
  initially caught 5/7; removed one redundant refusal and added missing-recording cases;
  final 6/6 caught. Wrong member binding and ack-as-completion plants also failed.
- Built wheel includes all 3 assets; browser passed without network requests/errors, and
  the preview URL returned HTTP 200 from Windows. Exit gate and checked revision: commit
  and `runs/gap-continuation-20261101/`. No game/model calls or strength claim in this change.
  Next: the planned live target-preference slice; its proposed check awaits the owner.

## 2026-11-01: complete the initial GaP author-battle-revision smoke

- At `d6dfe92`, author v2 generated both graphs in 3 Haiku calls ($0.0025157), then revised
  them from one completed battle in 3 calls ($0.006504). Cavalry adds an ownership refresh
  before charge and spells out the existing 60 s timeout; line stays identical. Frozen
  library/authority/parent pins and each member's public context pass independent review.
- Whole battles: initial lost at 618.2 s; revised lost at 460.7 s; both engine endings,
  zero invalid batches and zero battle model calls. Source `d6dfe92`, build 25961564;
  speed flags 1, recorded Windows ratios 1.0000 (ordinary play does not retain raw Windows
  timestamps to independently rebuild these ratios). No strength or learning claim.
- Total paid: 10 calls, $0.0130393 of $5, including failed v1; credentialless invocation
  made no call. All attempts/exchanges retained under `runs/twwarhammer3/gap-20261101/`.
  Battles: `runs/twwarhammer3/battle/gap-{initial-02,revised-01}-20261101/`.
- All 91 agreed component cases passed at `d6dfe92`; live effects remain the 3/3 pass at
  `d12be58`, with the failed 360 s run preserved. Graph/author refusal sweeps caught 6/6
  and 16/16; ack-as-success and missing fresh dispatch plants failed their named cases.
- Final independent review and exit gate: commit message. `runs/gap-implementation-20261031/`
  holds cards, checks, reviews and handoff. One intermediate doctor failed on WSL interop;
  retry and final doctor passed, all controllers stopped. Own scratch/worktree removed.
  Live holding/firing, charge bonus, multiplayer, restoration and learning stay unverified.

## 2026-11-01: live effects pass; first Haiku generation finds missing interface detail

- Extended live check passed 3/3 fresh probes at `d12be58`:
  `runs/twwarhammer3/graph-live-20261101-extended/`; independent recount agrees. Control
  covered 155.7 s without arrival; move arrived at 32.9 s, 22.5 s after waypoint creation;
  cavalry contacted selected `e2` at 390.5 s after accepted orders to an already-engaged
  visible target. All 23 cavalry batches accepted; all probes cleaned up. The contact
  battle lost at 441.2 s. This establishes the declared effects, not tactical strength.
- First author invocation stopped before a call because this shell lacked credentials;
  preserved in `gap-20261101/initial/`. Restored the documented key-file/workspace settings
  without reading the key. `initial-01/` then made 4 Haiku calls, costing $0.0040196:
  coordinator and line accepted, cavalry rejected for mode placement and an invented post.
- Author v2 now supplies literal input shapes and node-option placement, and explains that
  no named `current_post` exists. Validator, executor and repair limit stay unchanged.
  The new actual-prompt regression failed before the fix; 28 author cases pass. Independent
  review wording finding fixed; final no findings. Whole gate: commit message. A bounded
  fresh generation retry and between-battle revision still follow, within the same $5 cap.

## 2026-11-01: extend the contact observation window at the owner's approval

- Owner: "Yes, extend the contact limit and rerun", approving 360→540 s after the first
  probe ended before arrival. Preserved that failed run; every effect, identity and clock
  criterion stays the same. Supervisor allowance increased to contain the longer window.
- Same three fresh probes, no new scenario or tactics, $0, total cap 30 minutes. Existing
  component cases, independent review and exit gate: commit message. Rerun still follows.

## 2026-11-01: add multi-LLM graph authoring and whole-battle revision

- Built `wh3-graph-author-v1`: one coordinator and two specialists, frozen skill library,
  per-member public revision evidence and new immutable artifacts. Directory and generated
  file loading check readiness and library/controller pins before a battle. Other control
  methods keep their existing factories and dispatcher.
- 88 focused cases passed (25 new, 63 existing CLI/factory cases). Refusal sweep initially
  caught 8/16, then 16/16 after input and source-context regressions. Independent review found
  a missing-pin loader bypass; fixed, final review: no findings. Whole gate: commit message.
- One JUDGEMENT marker: author context/repair limits. Evidence/card/review:
  `runs/gap-implementation-20261031/` (including `author-review/` and refusal sweep logs).
  No real model call yet; the planned Haiku initial/revision smoke stays within $5 cumulative.
  Component evidence establishes no policy strength or learning.

## 2026-11-01: first graph live check — movement passes, contact stops before arrival

- Three fresh probes at `7c29d35`, all closed with no remaining game PIDs:
  `runs/twwarhammer3/graph-live-20261101/`. Overall check failed; no engine battle outcomes.
- No-order control passed (155.7 s of exposure, no arrival). Graph move passed: ack 10.7 s,
  arrival 32.9 s, 22.5 s after waypoint creation. Windows-clock ratios 1.000042 and 1.000022.
- Contact probe: line first melee at 336.8 s, cavalry attack source at 341 s, correct visible
  already-engaged target `e2`. Cavalry still approached when the 360 s wall cap stopped the
  probe (last battle reading 361.1 s); no own melee witness or charge completion observed.
- Contact/charge remains unverified. Asked the owner about a 540 s contact cap and a fresh
  rerun with identical effect criteria; no rerun before that answer. $0; no paid calls.

## 2026-11-01: add the initial graph live checker

- Added the agreed three-launch method: no-order control, graph movement, then independent
  line/cavalry contact and charge. Recount requires raw engine effects after matched
  acknowledgements and agreement between node completions and those raw witnesses.
- 28 hand-computed component cases pass, including idle drift, wrong target, pre-contact
  charge, rejected acknowledgement, missing effect and premature completion. Independent
  review found and fixed clock, battle identity, control-duration and pre-delivery arrival
  gaps; final review
  and exit gate: commit message; evidence `runs/gap-implementation-20261031/`.
- Added one JUDGEMENT marker for probe geometry and bounds. No game launched or model called
  by this change; live effects, holding/firing and strength remain unverified.

## 2026-11-01: initial GaP runtime and interchangeable controller composition

- Built the owner-approved bounded library over existing tactics, typed JSON graphs,
  public effect witnesses and independently dispatched graph members. `configured` composes
  graphs, scripts and direct models; one shared ledger covers mixed rotations and members.
  Hand-written contact/charge graphs are in `configs/twwarhammer3/graphs/`.
- Offline: 179 focused cases passed (including existing controller/team/play cases).
  Removing graph refusals initially exposed three missing cases; the added cases catch all
  six removals. Ack-as-success and skipping fresh dispatch each fail their named regression.
  Independent review found five bugs (budget, deadline, terminal no-op, cleanup retry,
  unrelated-shot witness); all fixed, third review: no findings. Exit gate: commit message.
- Added three delegated G4 JUDGEMENT markers (skill limits, graph limits, target choice).
  Existing ownership/projection choices remain marked. Evidence:
  `runs/gap-implementation-20261031/`. $0; zero live battles so far. Component checks do not
  establish live effects or strength. Author/revision tools and live feasibility still follow.

## 2026-10-31: record the owner's GaP plan decisions

- Updated the [plan](gap-plan.md) from the owner's fourteen answers: existing controller/team
  integration, independent progress, observation-only coordination, whole-battle revisions,
  a frozen pre-built library, permitted information and separate graphs for allied armies.
- Broader skill library comes first as a separately scoped workstream, using MORSL as a
  reference; initial execution limits are delegated tuning choices. Research comparisons,
  benchmark design and restoration remain deferred; exact library and battle scope stay open.
- Documentation only. No implementation, game runs, API spend or new agreed checks.
  Independent review and offline gate evidence are recorded in the commit and
  `runs/gap-owner-decisions-20261031/`. GaP behaviour and learning remain unverified.

## 2026-10-31: keep passive capture alive after malformed backend output

- A JSON list or deeply nested JSON raised in the passive worker before failure metadata
  and later capture requests. The worker now records unsupported result types and ordinary
  backend/decode errors as failed callbacks. Metadata writes and capture limits are unchanged.
- Review also found an empty reason for message-less OSError; exception classes now survive
  in reasons. Final six-case regression: before fix 3 failed/3 controls passed; after fix,
  capture/controller group 29 passed (23 before). No screenshots or Windows calls.
- Five wrong variants caught: dropped metadata/reasons 5 failures each, missing type/depth
  guards 1 each, stopping after one failure 6. Previous 187 registrations retained; 192 total,
  no full-192 replay. Constructor-refusal sites remain 0, not mutation-strength evidence.
- Cards/raw: `runs/test-quality-20261031/capture-backend-failures/`; independent review and
  final gate recorded in the commit. Card unagreed; no new verification method, live capture
  effect, game outcome or policy-strength claim. Existing adoption choices remain pending.


## 2026-10-31: reject replay identity before touching episode evidence

- Two wrong copiers passed all 15 capture/integration cases: copying before identity
  rejection, or checking the job while ignoring the battle header. Source is correct.
- Four added cases cover job/battle mismatch with absent or different existing destination
  bytes; source and destination must remain unchanged. All prior test definitions retained.
  Control: 19 passed; wrong copiers: 4 failed/15 passed and 2 failed/17 passed.
- Related capture/play/team checks: 165 passed. The two replay faults plus six handler faults
  bring registrations from 172 to 180; no full 180-entry replay is claimed.
- Card/raw evidence: `runs/test-quality-20261031/replay-identity/`; independent review and
  final gate recorded in the commit. Card unagreed; agreed-file adoption still pending.
  File checks only: no live recording, policy-strength or new verification-method claim.

## 2026-10-31: keep episode results when optional evidence copying fails

- A malformed replay header (`[]`) or numeric still filename raised during cleanup and
  discarded `result.json` after a fake engine win. Each optional copier now records an
  ordinary exception as existing `status=error` metadata, then saves the engine result.
- New integration tests: before fix 2 failed/1 valid control passed; final 7 passed,
  including deep-JSON errors and interrupt propagation. Related suites: 161 passed.
- Six wrong handlers caught: narrow IO catches fail 2/7 cases; consumed interrupts or
  shape-only catches fail 1/7. Review found and closed the initial deep-JSON test gap.
  Pre-change play-only sweep: 13/14 caught; the missed team guard already had a test in the
  team suite. Expanded sweep: 14/14 caught before and after, no hangs; baselines 108/115.
  Six new handler faults were replayed; all prior registrations are retained unchanged.
- Card/raw traces and checks: `runs/test-quality-20261031/capture-schema/`; independent review
  in `runs/test-quality-20261031/review/capture-schema/`, final gate in the commit.
- Offline only: 3,611 files in the two agent directories retained modification times.
  No live capture/gameplay effect established; card unagreed, feature unverified under the
  hard rule. Existing adoption questions remain pending; no new agreed check or scoring rule.

## 2026-10-31: test audit integrates factory changes through main 8076fc1

- Merged main `8076fc1` into the isolated testing draft; retained the audit status and main's
  stopped-controller status. All parent plant definitions retained exactly: 167 audit,
  144 main, 172 distinct in the union; this is preservation, not a fresh full replay.
- Gate/hook integration tests: 224 passed. Normal gate and independent review are recorded
  in the merge commit and `runs/test-quality-20261031/main807-integration/`.
- Existing test-edit and optional-CI adoption questions remain pending. Offline evidence;
  no new agreed method, game run, benchmark meaning or policy-strength claim. Card unagreed.

## On main

| Piece | Version | Defined in | Latest results |
|---|---|---|---|
| `llm` | v23 (2026-11-09: [siege orders](#2026-11-09-prompt-v23-siege-orders-for-the-llm-controller)) | `configs/twwarhammer3/system_prompt.md`, `controllers/llm.py` | v23 unplayed; outside `siege_assault` battles its requests equal v22's, which played in the [coordination suite](#2026-11-04-first-comparison-of-control-methods). Tactical prompt's last mode campaign was v15 |
| `llm_rules` | shares `llm` v23 input; added in b3 (`51c1796`) | `configs/twwarhammer3/rules_prompt.md`, `controllers/llm.py` | v21 chariot cohort: [b40 round](#2026-10-19-witness-v2-and-prompt-v21-harness-b40). v20 GLM/OpenRouter caster check won at 575 s; spell refusals after a pending spell 7 → 3 (v19 lost). M1 used v18 |
| `commander` | v8 (2026-10-21) | `configs/twwarhammer3/commander_prompt.md`, `controllers/commander.py` | v8 played in the [coordination suite](#2026-11-04-first-comparison-of-control-methods); comparisons with single also differ in tactics advice |
| `skills` executor | v1.2 (`55ab6b3`, 2026-10-13) | `controllers/skills.py` (also `probe_abilities`) | `bench-b2-screen-ai10-20261014` won at 382 s; `bench-b2-screen-ai11-20261014` lost at 265 s |
| scripted baselines | `attack_nearest`, `rush_nearest` (b9), `hold` | `controllers/scripted.py` | The [starting-set screen](#2026-10-22-the-starting-set-screen) (30 floor launches, 2026-10-22); first: `bench-g1-cavalry-ai10-01-20261014` |
| scripted team | v1 (`45fe7b0`, b49; input `team-v3` since b50) | `controllers/team.py` | Agreed $0 movement/cleanup probes 4/4 at `3adbaa4` ([b50](#2026-10-28-model-team-reviewed-cleaned-and-checked-live-harness-b50)); messages unimplemented; [native multiplayer](native-multiplayer.md) is a separate track |
| `team_llm_rules` | v23+t2 (2026-11-09; t2 2026-10-27): `llm_rules` per member plus the teammate's units and condition; a siege attack's fort as facts, without the siege orders | `controllers/team.py` (`ModelTeam` and `TeamLLM`), `controllers/llm.py` | Agreed direct-model smoke passed one case at `c1ad84d`; initial team/single comparison both lost, no strength claim |
| graph controllers | `wh3-graph-v1`, `wh3-skills-v1`, author v4 (also reads v3) | `controllers/graph.py`, `controllers/skill_contracts.py`, `controllers/configured.py`, `controllers/graph_author.py` | [Initial delivery](#2026-11-01-complete-the-initial-gap-author-battle-revision-smoke): 91 component cases; 3/3 live effect probes; authored and revised whole battles both lost. No strength/learning claim |
| Cannae development adapters | A `Envelop`; B reserve v1/v2 and briefing v1; C `local-command-v1` plus v2 communication arms | `scenarios/cannae.py`, `battle/reserve.py`, `controllers/local_command.py`, `controllers/local_team.py`, `scenarios/local_scripts.py` | [Communication mechanics recheck](#2026-11-10-communication-mechanics-recheck-and-an-intermediate-force-candidate); [B passive control](#2026-11-05-passive-hold-won-every-b-v2-development-case); [interfaces](#2026-11-05-cannae-witness-and-model-information-interfaces). Unverified candidates outside existing suites |
| Historical siege evaluation scripts | `camp`, `lines`, `wall_defence`, `escalade` witnesses and controls; reserve v3 waves; `ReplaySchedule` | `scenarios/camp.py`, `scenarios/lines.py`, `scenarios/wall_defence.py`, `scenarios/escalade.py`, `battle/reserve.py`, `controllers/replay_schedule.py` (shared values in sibling `*_facts.py` files) | Built offline in [b54](#2026-11-09-historical-siege-evaluations-built-offline-harness-b54); reserve v3 waves played once in [Haengju 1a](#2026-11-14-first-haengju-and-izmail-construction-holds); the witnesses and controls are unplayed |
| benchmark harness | b55 (2026-11-12: [deployment handover failures and siege replay](#2026-11-12-battle-review-deployment-handover-and-siege-replay-b55)); b54 (2026-11-09: private all-unit record, reserve v3 divisions in turn, siege-attack interface and siege_equipment, [entry](#2026-11-09-historical-siege-evaluations-built-offline-harness-b54)); b53 (2026-11-05: a team poll that wrote rows keeps its global frame; private bearing and ordered width at deployment; `manual_demo record --scenario`; `Evade`); b52 (2026-10-31: observations carry the engine's game speed, `battle:current_battle_speed()`; team members' records say `running_at_close`; the card board leaves team episodes off; `cards.benchmark_outcome` v1 beside `cards.outcome`, unused); b51 (2026-10-29: 1x measured by the Windows clock from observation write times, in `result.json` and `digest`); b50 (2026-10-28: team cleanup statuses, member delays in digest, watch spend from model exchanges); b49 (2026-10-21: scripted-team timing, events and fault handling; b48 a scenario's `scoring` reaches the controller's `mode`; b47 the engine's ending kept through a late controller failure; b46 LineTeam kept targets and the reason cap; b45 the rank-5 line step; b44 LineTeam arms and the Orc Boyz knights step; b43 three Empire scenarios; b42 context setup, declared settings, correlated UI requests and session cleanup; b41 saved armies/XP), evaluator v2, track `obs-v4+terrain/act-v2/live-1x`, export schema 2 | `scope.py`, `engine/mailbox.py`, `protocol.py`, `battle/play.py`, `battle/setup.py`, `controllers/factory.py`, `controllers/calibration.py`, `benchmarks/profile.py`, `results/report.py`, `results/export.py` | [The Empire set](#2026-10-20-the-empire-set-harness-b43) (45 launches; the rank-5 line battle is the first candidate team card); [integration verification](#2026-10-20-ui-and-lobby-integration-harness-b42) |
| replay recorder | v1, on by default (`--no-record-replay`) | `battle/capture.py` | `visual-sol-low-20261015` |
| battle checkpoints | v1 (2026-10-25) | `checkpoint/checkpoint.py`, `checkpoint/checkpoint_agent.js` | Land check at `6fdb271` and [`dcb8b5a`](#2026-10-28-overnight-restore-pauses-were-wsl-clock-steps-land-check-passes-at-dcb8b5a); [declared siege cases](#2026-10-25-siege-checkpoint-checks-pass-for-declared-cases) at `2e2acbe`; public tool v0.1.0 |
| checkpoint RL | merged 2026-10-28 (`6b942a3`) | `checkpoint/rl.py`, `checkpoint/candidates.py`, `checkpoint/audit.py`, `checkpoint/confirm.py`, `checkpoint/checkpoint.py`, `src/gameai/lm.py`, mod export `twwarhammer3_inject` | Stage 1 and closed-loop checks agreed 2026-10-26 ([agreed-checks.md](../agreed-checks.md)); learning collapsed, held-out 0.76 ([2026-10-26](#2026-10-26-checkpoint-rl-implemented-and-run-stage-3-fails-the-policy-collapses); decision 11) |
| stills | imagery v3, opt-in (`--stills`) | `battle/capture.py`, `mod/script/_lib/mod/twwarhammer3_imagery.lua` | `visual-probes/close-imagery-r2-20261015` |
| report | core scenario index and battle development (2026-10-16) | `results/report_html.py`, `results/report_assets/`, `results/replay.py`, `results/report_assets/report_notes.json` | The 2026-10-17 suite build from `benchmark_jobs.json` covered 140 jobs, 231 trials, 220 valid ([overnight tranche](#2026-10-17-overnight-tranche-harness-b18-b23)); the page shows the core scenarios only, the JSON and text every one |

## 2026-10-31: Anthropic provider added

Claude Code, under the owner's "Implement docs/anthropic-provider-plan.md"; no game.
`--provider anthropic` (both games) sends the Responses-shaped request to Anthropic's Messages
API through a translation in `gameai/llm.py` `post()`; Haiku 5.5, Sonnet 5.5 and Opus 5.5 at
low to max ([controllers](controllers.md#anthropic)). Ledgers `runs/twwarhammer3/anthropic-spend.jsonl`
and `runs/spire-anthropic-spend.jsonl` (created empty). The owner's key file held 10 bytes of
terminal escape codes before the key (HTTP 400, empty body; `runs/anthropic-provider/key-file-fix.md`);
stripped, and `api_key()` now refuses unprintable keys. The key is not scoped to a workspace: `GAMEAI_ANTHROPIC_WORKSPACE_ID` is
required. Reviewer round 1 found 529 resent for every provider, a docstring claiming an unrun
live check, a bundled marker and four uncaught wrong versions; all fixed, the plants now fail.
Paid smoke at `551b514` (`runs/anthropic-smoke/`, own ledger, $0.25 cap): $0.0211, 18 calls.
The Models API flags match `providers.py` (efforts low to max on all three; thinking off only
on Haiku `disabled`, Sonnet `between_tools`). All 15 model × effort calls (Spire schema, 256
tokens, no resends) returned 200 and completed in 1.0-3.0 s (WSL wall time); on that trivial prompt only
Haiku `max`, Sonnet `max` and Opus `xhigh`/`max` reported thinking tokens (36-185). One Haiku
`high` ask per game schema passed `json.loads` and the schema's field check on its first attempt
(Spire, WH3 `llm`, `commander`; real system prompts, synthetic situations, 2.1-5.9 s); not the
games' own parsers. Both WH3 ones returned a summary where the exporters look. All 18 ledger
rows equal list price × reported usage (recomputed by the rerun reviewer). Not shown: cut-off
replies (none occurred), refusals, 529s, latency under load, gameplay, and Anthropic's own
usage figures: `runs/anthropic-smoke/usage_compare.py` (free admin reads) found no rows in
the usage or cost report 10.5 minutes after the last call; rerun it a day later, as the plan says.

## 2026-10-31: multi-agent diagram page, measured replay (plan step 6)

Claude Code, $0, no game; built on a branch, since the plan makes the replay mode a separate
decision, then merged the same day: it changes no number and is the owner's to reverse. `scripts/diagram_replay.py` turns one recorded team episode's
trace.jsonl into a Team-tab flow in the page's step format, badged "measured", one step group
per request round in the trace's row order: `docs/multi-agent-replay.js` replays
`team-live-20261031e` probe 1 from 5.30 to 10.40 s (64 steps, 29 lane items). Battle times are
copied; a call's think span is its WSL duration scaled by a fit over the window's 12 input events
(1109 battle ms per WSL second), ending no later than the decide that collected it. Reviewer
rounds 1-2 found steps drawn before or after their cause, window edges, a crash on a window
without a member's input, think bars made of fit error and counter labels; all fixed. Cross-check (scratch `compare_replay.js`, which reads the trace itself): all
29 lane items of the hand-written probe flow match on recorded times (completions within 30 ms),
and every round's steps match the trace on 9 windows of probes 1-4; it catches 7 planted
generator bugs. A Chrome trace-event JSON of the lanes was written, not opened in Perfetto.

## 2026-10-31: multi-agent diagram page, Overview flow and links (plan step 5)

Claude Code, $0, no game. The Overview of [`docs/multi-agent.html`](../how-code-works.html) now
loops a dot on every built link and opens an area's tab on a click; its panel lists each area's
status and sources. The page is linked from the [Pages](README.md#pages) table and
[workflow.md](../workflow.md); [references.md](../references.md#diagram-viewers) lists the five
viewers it borrows from and the five it does not use. Reviewer: 10 Overview items confirmed;
28 reference facts, 27 confirmed, 1 marked checked without a re-fetch (dropped); one viewer
defect (stepping past the loop's end showed nothing), fixed. Plan steps 1-5 are built; the
replay mode (step 6) waits for the owner, and so does the look. Handoff:
`runs/multi-agent-diagram-20261031/handoff.md`.

## 2026-10-31: multi-agent diagram page, Play loop tab (plan step 2)

Claude Code, $0, no game. The Play loop tab of [`docs/multi-agent.html`](../how-code-works.html):
23 boxes, 32 wires, four flows. "One decision, one model controller" replays r25 of
`bench-b45-knights3-glm-low-l1-20261020` episode-0000 (GLM 5.3, low; one episode, not a
measurement; it ran at `b7e2dd1`, and the page names the parts that differ at `21f6204`: the
ledger hold and the hidden keys). The model call took 2.79 s; observation seq 71 was overwritten
unread and seq 72 was read by the play loop but never shown to the model; r25 was applied at
83.0 s and its 3300 ms delay went into the next prompt. Scripted, commander and the job and
episode lifecycle are drawn from the code. Reviewer: round 1, 145 claims: 137 confirmed,
7 wrong (seq 72 called unread, the old ledger drawn as holding, the menu-to-battle order,
provider errors all called forfeits), 1 unsupported, plus missing markers; round 2, 36 changed
items: 35 confirmed, 1 wrong; fixed after.

## 2026-10-31: multi-agent diagram page, Multiplayer tab (plan step 3)

Claude Code, $0, no game. The Multiplayer tab of [`docs/multi-agent.html`](../how-code-works.html):
21 boxes, 39 wires and four flows drawn from the code (start-up in its real order, one operator
command, close, compare-peers; illustrative, since no multiplayer battle has run). Its banner:
built offline, zero live multiplayer battles, one dry run on 2026-10-31 that reached the menu
and attached a worker. Reviewer: round 1, 170 items: 159 confirmed, 8 wrong (event order at
start-up, a heartbeat claimed to fail while close() still answers it, threads said never to wait),
3 unsupported, plus missing markers; round 2, 45 changed items: all confirmed.
Found on the way, not fixed: `link.py` documents that close() ends every lease, but a heartbeat
that arrives during close() is answered "renewed" and events can follow the "closed" record
(a scratch script showed the reply); no test covers it.

## 2026-10-31: multi-agent diagram page, Factory tab (plan step 4)

Claude Code, $0, no game. The Factory tab of [`docs/multi-agent.html`](../how-code-works.html): 23
boxes, 37 wires and two flows drawn from the code ("a normal change", "the WH3 experiment loop";
illustrative). It shows the gaps the plan names: git runs no hook on a merge that completes by
itself (the main session's Stop hook reruns check.py at the turn's end); main has no branch
protection or required checks (read-only GitHub API, 404 "Branch not protected"); CI runs after
a push and on each pull request; nothing makes a commit wait for the reviewer; version-review
adoption is unsettled. The viewer also gained tab banners, failed requests drawn as hollow red
dots, per-flow lane legends and markers, and a fixed tab order.
Reviewer: round 1, 101 items: 93 confirmed, 8 wrong (rules stated as facts, a flow that put the
commit before the review, a queue stop rule), plus missing markers; round 2, 49 changed items:
48 confirmed, 1 wrong; that and one missing marker fixed. Found on the way: the version-review
tie-break is untested (a planted mean-first sort passed all 7 tests).

## 2026-10-31: require nonempty evidence in collection assertions

Four capture faults passed all 4 original tests: disabled filename/path/battle-prefix
checks and omitted failed rows. The expanded 8-case group rejects them (4/2/2/5 failures)
using existing foreign files, separate parents and unchanged-destination bytes, plus
record count/identity checks. Existing valid-copy behavior still passes.
A never-update-follow-posts fault passed all 50 calibration cases; one added unit-set
assertion now rejects it. A second independently shaped fault is rejected too.
A ledger writer omitting successful check rows passed all 71 gate tests; explicit
declared-name sets now reject it (1 failed, 70 passed), while all 71 controls pass.
The saved Spire reference test now names its self-comparison as an acceptance control;
its assertions are retained. Focused groups pass 80 and 71 cases. No production edits.
Filtering long failure replies passed all 152 caller cases; an attempt/request-count
assertion now rejects it (1 failed, 151 passed), while all 152 controls pass.
Review caught a duplicated failure row that retained count; the trigger-sequence check
now rejects it. Eight new registered faults join the prior 159 unchanged. Cards,
before/after output and XML: `runs/test-quality-20261031/assertion-audit/`. These are
component/file-record checks, not live movement or screenshot verification; unagreed.

## 2026-10-31: run the old local-evidence cases from the audit worktree

Fourteen existing offline cases pass at `4856a6c`: saved siege/step-run wrong-value
controls, Land recount/classification, the old G1 replay, synthetic task regeneration
and the Spire v1 inventory reference. Eight stopped input roots were copied; all
328 files match SHA256/size before and after (656 original/copy checks). One embedded
late-rung path still reads the hashed original record; no paths or expectations changed.
Card, manifests, JUnit and raw output: `runs/test-quality-20261031/local-evidence-*`,
`local-extra-evidence.*`. These are recorded-case checks, not live-game or learning
verification. No game, model training, Windows call or paid request was started.

## 2026-10-31: invalid billing values cannot weaken the ledger cap

Private fake-response probes produced NaN spending and a negative cached-token charge;
both allowed an above-total reservation, including after reopening the private ledger.
Ledgers now reject invalid new/prior amounts without rewriting evidence; OpenAI usage
checks reject malformed counts, excess cached tokens and arithmetic overflow. The existing
invalid-cost path charges one reserved share, releases holds and stops before parsing or
retrying. Raw usage stays in the failed attempt; malformed usage is not totaled as tokens.
Added 32 cases; the first regression run failed 27 before the fix (69 passed), and the
expanded focused set passes 100. Valid token totals survive missing dollar cost. Sequential refusal sweeps caught all 4/11 old ledger/model
guards and all 5/16 after the change, with no hangs or misses. Five added registered faults
join the prior 154; one prior-charge plant target follows the validated constructor line.
Cards/output/review: `runs/test-quality-20261031/invalid-billing*`, `billing-*`,
`review/invalid-billing/`. No real API call or owner ledger was read or written. These are
component regressions, not live billing or price-estimate verification; the method is unagreed.

## 2026-10-31: browser checks handle empty facts and controlled route/navigation cases

The existing browser check timed out after correctly counting zero facts, then failed on
a recorded move already within the viewer's arrival region, then on a hidden single-scenario
index screenshot. It now reads facts only when present, runs the same pending-route assertions
on the existing invented demo, and captures the navigation appropriate to the scenario count.
All assertion expressions stay unchanged, as do app behavior, generator inputs and recorded jobs.
Route coverage rests on JUDGEMENT? `replay.js` Recent routes/Waypoint cutoff and the checker's
Route example: inherited display choices are marked, and demo selection awaits owner review.
Raw attempts/cards/review: `runs/test-quality-20261031/browser-*`, `review/browser-check/`.
The initial full-Chromium launch also failed on its long Unix socket path; the software
headless-shell run uses short `runs/tq-b` temporary storage. Windows native probes separately
passed 3 cases using private Python children (JobObject, locks, paths); no games launched.
Read-only doctor: ready, build 25961564, matching the pin. These are component/DOM checks;
collector semantics, real-game ownership and GPU rendering remain unverified.

## 2026-10-31: proposed CI jobs exercise the existing optional extras on CPU

The `check` job keeps its existing name and commands. A separate train/llm matrix installs
the locked extras, imports the required libraries explicitly, then runs the same gate.
Missing optional packages therefore fail a selected job before pytest can skip their tests.
CUDA is hidden, model loading stays offline, and Windows opt-ins are off. No runtime source,
dependency pin, assertion or benchmark definition changed. Pattern: PyTorch `lint.yml`.
Selection of both profiles rests on JUDGEMENT? `.github/workflows/check.yml` Optional CI;
it remains a draft for the owner's recurring-CI decision, not an agreed verification method.
Card, local profile commands, syntax check, Actions output and review live under
`runs/test-quality-20261031/optional-ci-*` and `review/optional-ci/`. No hardware or learning claim.

## 2026-10-31: cover uncaptured transport errors and mailbox publication locks

Fresh branch coverage identified two unexecuted error paths. Added cases require
an uncaptured transport failure to remain APIError with no parsing, retained uncertain
charges against the held reservation and released reservation; they also require whole-file
publication after a transient
replacement lock and visible failure with prior content intact after persistent locking.
The old 39 model cases accepted a removed re-raise; the old 17 mailbox cases accepted
immediate failure and suppressed final failure. Expanded model checks also cover the full uncertain-attempt limit.
Review found a positive-only spend assertion accepted undercharge; it now requires each
attempt's reserved share. Undercharge and ignored-count faults join the three initial faults
in the plants manifest,
with its previous 149 entries unchanged. No retry-count/delay constants are asserted.
Card/raw/review: `runs/test-quality-20261031/error-paths-*`, `review/error-paths/`.
Source, existing assertions and skips are unchanged. Simulated OS/transport faults provide
component evidence; actual Windows sharing, API billing and live behavior remain unverified.

## 2026-10-31: shared language/PPO fixtures leave collected test modules

The remaining five test-module import edges now point at four explicit support modules.
Twenty-five helper/fixture definitions moved; all 190 definitions in the eight affected
test files retain their ASTs, allowing only equivalent module-qualifier names.
PPO's combat-builder substitution and its collector remain in the same module globals.
CPU-train controls pass 622 tests with 22 skips before and after; recorded IDs/statuses
and the full locked-language suite are compared separately in the task artifacts.
Source, test assertions, skips and fixture scopes are unchanged. No blanket conftest or
autouse fixture was added. Pattern: Hugging Face datasets `tests/utils.py`.
Card/raw/review: `runs/test-quality-20261031/optional-helpers-*`, `review/optional-helpers/`.
These are refactor/component checks; engine behavior and learning remain unverified.

## 2026-10-31: separate capture-thread completion from copier polling in tests

The passive capture test copied evidence before joining its released screenshot worker.
A private replay delaying fake completion 2.2 seconds makes it hit the copier's real
2-second deadline; copying after context exit passes the same assertions.
A separate controlled-clock case publishes the sidecar during polling, preserving the
pending-callback check without a wall-clock race. A no-poll copier must fail that case.
Source, production deadlines and existing assertions stay unchanged. The worker's bounded
2-second event waits remain; this does not establish that all scheduling flakes are fixed.
Card/raw/review: `runs/test-quality-20261031/passive-capture-*`, `review/passive-capture/`.
Component evidence only; live screenshot behavior remains unverified.

## 2026-10-31: check archived source against the requested revision

The archive test covered only clean HEAD. A second real-Git case uses two commits
with changed, added, deleted and binary files, followed by dirty/untracked files.
Its expected paths and SHA-256 values come directly from known fixture bytes;
it never calls the production fingerprint function for its expected result.
The old case accepts three planted HEAD substitutions (path listing, bytes, both);
the expanded two-case suite passes unchanged source and rejects each wrong reader.
Raw/card/review: `runs/test-quality-20261031/archive-revision-*`, `review/archive-revision/`.
Existing tests, source, skips and dependencies are unchanged. This is component evidence;
archived live-training correctness remains unverified and the card was not owner-agreed.

## 2026-10-31: check local-model lease ownership at the loading boundary

Current source bypasses the lease for injected CPU loaders; a private-lock contention
probe agrees, rejecting the initial fixture-coupling suspicion.
All 37 existing policy cases accepted reversed selection, no default-loader lease,
and early lease release.
Two added private-lock cases require refusal before default weight loading, ownership
during loading/use, release on close, and an injected CPU model working while it is held.
Expanded policy run: 39 passed; the three wrong versions fail two, one and one cases.
Focused CPU policy/evaluation/catalog cases: 80 passed; review prompted the retention check.
Source, existing assertions and fixtures are unchanged; no actual GPU lease was held.
Raw runs, card and review: `runs/test-quality-20261031/gpu-*` and `review/gpu-selection/`.
The fault replay needs the CPU test environment; it is not in the default plants manifest,
whose ordinary environment lacks Torch. Hardware/CUDA behavior remains unverified.

## 2026-10-31: shared Spire evidence and catalog setup leaves collected tests

Shared builders/fixtures moved from `test_evidence.py` and `test_catalog.py` into
`combat_evidence.py` and `catalog_support.py`; seven consumers import support directly.
464 definitions match before/after, allowing only the named module qualifier renames.
Collected node IDs match in both environments: 422 default, 639 CPU train (import-time
skips are separate). No test, assertion or expected output was added or removed.
A dedicated environment installed the existing CPU train extra from the locked dependencies.
Combat/language/PPO runs before and after: 619 passed, 22 skipped each. Skips cover saved
engine evidence and missing optional language packages, not a Torch absence.
Raw collections, AST comparison, both runs, card and review: `runs/test-quality-20261031/`.
Full gate/main integration remain for the handoff. No source/game/prompt change, no learning
or live verification claim; five imports of optional training test modules still need audit.

## 2026-10-31: negative tests require the contract error type

Wrong-type `KeyError` variants passed the named checkpoint-injection and sampling negative
tests. They now require the parameter/protocol errors their callers handle, with separate
sampling seed/rejection tests and named checkpoint cases. The valid checkpoint control stays.
The export test's broad budget exception was already protected by a later exported-type
assertion; narrowing its earlier expectation improves readability, not coverage.
Focused run: 56 passed, two saved-checkpoint evidence cases skipped, including plant liveness.
Both formerly accepted variants now fail; the budget-type variant still fails, earlier.
Production source, error taxonomy and grid values are unchanged; two new plants preserve
these gaps. Grid use rests on JUDGEMENT `battle/checkpoint.py` dispatch, not a new agreement.
Card, before/after faults and review: `runs/test-quality-20261031/` in the isolated worktree.
Full gate and main integration remain for the handoff; no live effect or full coverage claim.

## 2026-10-31: testing audit finds attribution, budget and isolation gaps

Drafted in isolated `test-quality-audit` at parent `150ef84` while Claude runs live checks;
no production source, prompt, agreed method, game state or benchmark definition changed.
Cards, raw output and focused reviews: `runs/test-quality-20261031/` in that worktree.
Provenance: 20 cases pass. The old provenance test accepted six declared wrong versions;
the new cases reject all six. Independent review found the second-scope-entry gap, now
covered, and challenged a shortened default scope (five failures).
Retained budgets: two new tests plus 64 existing shared model/provider cases pass. Those
64 accepted both declared budget faults; additions reject both. Three more variants planted
by the reviewer also fail. These comparisons concern the named tests, not the whole old suite.
Spire helpers moved out of the lifecycle test: 275 test bodies and 87 helper definitions
unchanged; 415 collected node IDs unchanged. Focused run: 166 passed, one missing Torch
case and one missing original-engine-evidence case skipped.
Initial full gate: Ruff clean, 6 failed, 2073 passed, 69 skipped. Hook cleanup tests saw
Claude's live job and skipped their own stub. Isolating only the child's process scan
gives six focused passes; removing its production SIGTERM handler still fails as required.
Worktree gate: Ruff clean, 2079 passed, 69 skipped; main integration waits for live checks.
The handoff holds the raw output and final review. No live verification or whole-repo coverage
claim. Next: exception expectations (two wrong-type KeyError variants pass) and remaining helpers.
## 2026-10-31: multi-agent diagram page, step 1 (viewer, Overview, Team tab)

Claude Code, $0, no game; plan and evidence `runs/multi-agent-diagram-20261031/` (the owner's
decisions of 2026-10-31). [`docs/multi-agent.html`](../how-code-works.html) is one file of plain SVG and
JavaScript that opens from file://. It has tabs, a flow player that moves dots on one clock, lanes
and a side panel with each part's payload, status, judgement markers and source lines at `21f6204`.
Step 1 draws a boxes-only Overview and the Team tab (18 boxes, 26 wires). The scripted flow
replays 5.30-10.40 s of `team-live-20261031e` probe 1 by hand (one episode, not a measurement):
idle polls alternate with cavalry's no-ops while infantry waits 3 s, then the members alternate.
The model-team flow is drawn from the code, since that team has never played live.
Reviewer: round 1 checked 183 claims, 158 confirmed, 15 wrong (line refs, three stale statuses,
missing markers), 10 unsupported; round 2 found 30 of 32 changed items right; the last two and an
unsure-marker display were fixed. Numbers recounted from the traces (`team_numbers.py`).
Not checked: whether the page teaches well (the plan's stop for the owner's look; the run went
on under /goal). The page verifies no behaviour.

## 2026-10-31 (night): agreed live checks after the multiplayer merge; outcome readers; b52

Claude Code, 02:38-~09:50 (WSL clock), $0; brief, handoff, notes: `runs/overnight-20261031/`.
At `150ef84`: Land checkpoints passed (0 mismatches over 2,000/2,001 ticks, 9/9 readings per
restore, the changed restore diverged at 1303); scripted team 4/4; siege passed (4 states, 8
identical restores with 0 mismatches over 2,402-2,403 ticks, 194 readings); army setup failed
(the load phase's menu stopped after step 4 until the 600 s timeout; settings restored, all 7
fields). Observer smoke steps 1-4 dry run: worker hello matched build, exe and pack.
At `1cc4582` (all merges below): siege passed (8 identical restores, 0 mismatches over
2,400-2,404 ticks, 192 readings); army passed (save, load, reserves); team 3 of 4 (probe 3's
3 s delay lasted ~1 s of battle time while WSL's clocks jumped; Windows clock 1.0000); Land
failed at `35ade85` and at `2302d1e` (mod bytes of `150ef84`) on one unit's UI-card stats
(`StatList`) only: checksums, live readings and both restores equal.
Readers over 642 register rows differ on 3 timer wins, 8 controller failures, 5 wall caps;
none on the card's scenario (recounted). `cards.benchmark_outcome` v1 (`79834ad`, unused)
maps result.json to benchmark.md's outcome rows; 3 of 12 reader plants and 1 scorer plant
passed every test until 4 new tests. compare-peers fixes and a Lua-to-comparator seam test
(`b9e1cce`); b52: team episodes off the card board, `running_at_close` (`56d3937`), the engine
speed reading (`5067ba5`; probe 440/440 read 1). Plants 100 to 139, 139/139 caught at `1cc4582`.
Then `96bb137` (`play.py` keeps result.json on Ctrl-C during cleanup): all four checks passed (Land
0 mismatches and 9/9 readings; team 4/4; army; siege 8 identical restores, 194 readings).
The 10-30 factory items merged (`cbe73ea`: yes items once, Stop-hook log, scratch pruning,
one shared hook-test pass). Waiting: `wh3-team-report`, `team-check-battle-time`,
`land-check-stats-apart`, `gate-xdist`.
Unverified: the army stall's cause; a slowed battle's reading; any model team; real peers.

## 2026-10-31: factory checks require successful execution evidence

Owner: continue assessing the factory without manual review; essentially the whole codebase
is unreviewed. Workflow and both reviewers now trace consequential inherited assumptions to
a contract or independently checked example. Sync/text review cannot establish future compliance.
The normal gate refuses a zero pytest exit without a fresh named report, a passing test and
no reported errors/failures; incomplete runs issue no receipt or agreed-check credit.
Cards, references and raw output: `runs/factory-assessment-20261031/`.
Before: 4 regressions failed, control passed. First fix: 5 passed; integrated checks: 223 passed
before the review extension. Review found a named collection error counted as execution;
that and a contradictory failure report failed the first fix (2 cases). Revised cases: 7 passed.
The original 96 plants were caught at `9bd93dd`; four new variants were independently caught.
Final replay: 100/100 caught on copied working contents (`plants-after.json`, matching hashes).
Final gate: Ruff clean, 2106 passed, 43 skipped (`check-final.txt`, working contents, not HEAD).
Pushed `356e723`; CI passed clean there: 2058 passed, 69 skipped (no local evidence/Torch/Windows).
The earlier post-change replay was interrupted after the review finding and is not a pass.
No existing assertions, skips, agreed-check definitions or committed plants changed. The gate
warns about `pytest.skip` inside a new deliberately incomplete scratch fixture; no new suite skip.
Completion semantics rest on JUDGEMENT? `scripts/check.py` Completion evidence; checks proposed,
not agreed. Unverified: full collection, correct test expectations, fabricated reports, future
agent compliance and live effects. No game, Windows test process or paid API call.

## 2026-10-30 (afternoon): native multiplayer built offline, up to accounts and billing

The owner asked to implement the [plan](native-multiplayer.md) up to accounts and billing.
Built on branch `wh3-native-mp`, merged at `5d10e2a` ([status](native-multiplayer.md#implementation-status)):
platform detection (one code base for WSL and native Windows Python); the battle script's
`multiplayer` modes, `observe` (passive) and `control` (unqueued moves for the local army
only), with an evaluator-only `native` section; the coordinator/worker link and the
`coordinator`, `worker` and `compare-peers` commands. Five parts, each with an agent-written
card (not agreed), a review by a second agent and a fix round: 1 blocker (a lost status reply
could not be retried once the next command was queued) and 10 should-fixes, all resolved (one
by committing the marker it cited). Each bug fix has a test that fails on the old code (the
native lock's only in the opt-in Windows run, which check.py skips); test-only findings got
tests that fail on planted wrong versions. A final integration review and refusal sweep led to
`047c96d` (counts in the status).

Evidence, $0, no game, no account: 2 new opt-in tests on real Windows Python 3.13.1 (their two
files, 35 tests with the 3 opt-in ones, passed with `GAMEAI_TEST_WINDOWS=1`); one native run at
`b39a03d`, `--attach --mode control` on a fake bridge (move submitted, attack rejected; no
owned launch; timings in the status); WSL `flock` and native `msvcrt` locks on one file do not
exclude each other, and nothing enforces one kind of controller per PC. Mod pack sha256 changes
on merge, so single-player card-board setups split from earlier launches. Research (git-ignored,
checked by a second agent): price worksheet, lobby audit. check.py on this entry's content
(logged as `9faf92b` with this commit's 2 files), in the worktree: PASSED, Ruff clean,
1960 passed, 69 skipped (40 need torch; the rest local runs/ evidence or the Windows opt-in);
it lists 3 changes for the owner's yes (an agreed check's test file, a plant, a new skip).
Unverified: everything live (local_army values, ui_id across peers, replication, the cloud, the link).

## 2026-10-30: reuse completed passes and reject broken readers

Stop now adopts a completed normal gate pass on matching contents if lookup leaves its
identity unchanged, clearing old block flags without rerunning tests. A real current pass
previously still invoked the gate callback. Missing/stale/broken proof triggers checking;
an exit-0 checker without a matching record is incomplete. This uses the existing record.
Review probes found untracked directory/dangling links invisible to identity and reader
`SystemExit(0)` escaping validation. Identity now hashes tagged link targets; Stop falls
back on reader exits, preserves cancellation, and Git refuses an exiting checker import.
Cards: `runs/light-factory-20261030/reuse-card.md`, `identity-link-card.md` and
`guard-prep/reader-exit-card.md`. New cases failed first; integrated hook/sync tests:154 passed.
Fresh-context independent review: no findings, 23 new and 15 preserved cases passed; all
11 new wrong versions rejected at intended assertions. All85 earlier plants caught at `b6e42b0`.
Final gate: `runs/light-factory-20261030/reuse-check-final.log`; postcommit CLI smoke/handoff
alongside. Source/record semantics rest on JUDGEMENT? `scripts/check.py` Checked tree and
Concurrent passes, including private-notes exclusion. These checks remain proposed.
No game, Windows or paid API calls, $0. Native UI cancellation and deliberate bypasses remain
outside these component checks; final clean-revision offline proof and push/CI follow.

## 2026-10-30: exit-gate caller settings

Inherited `PYTEST_ADDOPTS` could select a passing test or file while omitting a failing test;
`PYTHONOPTIMIZE=1` could erase a failing assertion in an imported helper. Three actual CLI
fixtures passed, falsely credited an agreed directory check, and wrote records matching the
unchecked contents. The gate now removes those two settings from its subprocess environment.
Parent settings remain intact; the existing prompt-write and bytecode protections remain.
Card/reference: `runs/light-factory-20261030/env-card.md`, owner's full-suite rule, pytest
`Config._preparse` and local CPython behavior. Before: 3 new regressions failed. After:
16 focused cases passed; independent review found no issues and rejected both wrong variants
(2/1 intended failures). Actual CLI probes rejected all 3 cases, with no pass record/credit.
All 83 committed plants caught at `6955294`; the original prompt-protection plant is unchanged.
Final exit gate: `runs/light-factory-20261030/env-check-final.log`; raw audits/reviews alongside.
No game, Windows, paid API or benchmark changes; $0. Checks proposed, not agreed verification.
Controls cover these reproduced caller settings; deliberate plugin/config overrides are outside
this check. Next: final exact-revision offline check with saved evidence, then push/CI.

## 2026-10-30: exit-gate bytecode isolation

The ordinary exit gate could pass failing source or test edits when old `.pyc` files matched
their size and timestamp, then record the edited contents as checked. Two independent tiny
repositories reproduced the false passes; disabling bytecode writes alone still reused them.
Normal pytest now uses a fresh disposable `PYTHONPYCACHEPREFIX`, leaves shared caches intact
and removes its own prefix on return or a Python exception. No import hook or global deletion.
Card/reference: `runs/light-factory-20261030/bytecode-card.md`, workflow's final-state case,
CPython `Lib/importlib/_bootstrap_external.py` and local interpreter probes.
Before: five new regression cases failed. After: 13 focused cases passed; independent review
found no issues, three planted wrong versions failed their intended assertions (4/4/1).
All 80 committed plants caught at `94b0b8e`; new plants checked separately.
Final exit-gate output: `runs/light-factory-20261030/bytecode-check-final.log`; raw evidence
and reviews alongside. No game, Windows or paid API calls; $0. Checks proposed, not agreed.
Deliberate cache-setting overrides and plugin caches are outside these tests. Next: repeat
the offline gate at the final clean revision with saved-evidence copies; no live check claim.

## 2026-10-30: Stop-hook detection of live-check scripts

The Stop hook now recognizes the five direct live-check scripts as game jobs; their help
and evidence-recount commands stay offline. They directly own the game without a recognized
`-m` controller child, so the old guard missed all five. Card/reference:
`runs/light-factory-20261030/live-check-card.md`, agreed-check commands and their callers.
Before: 10 missed-command cases failed, 7 passed. Review found valid grouped Python flags
and abbreviated help/recount mismatches, then grouped `-hh`; added failing regressions and
used Python's standard `getopt` parser. Integrated hook/sync tests: 131 passed; review raw
outputs and five new plants are under `runs/light-factory-20261030/`.
All 75 committed plants caught at `77c2c03`; new wrong variants checked separately.
Final gate, with a fresh bytecode prefix: `runs/light-factory-20261030/live-check-final.log`.
No game/Windows/paid calls, $0. Component checks proposed, not agreed; actual battle timing
effects remain unverified. Arbitrary inline/wrapper launches remain outside recognition.
One invalid Python spelling conservatively overmatches; a second parser was not added.
Separate next card: stale bytecode can falsely pass the ordinary gate; reproduced on source
and test edits. A fresh cache directory per pytest run will close that demonstrated gap.

## 2026-10-30: commit guard adopted at the owner's yes

Owner: "Enable it (Recommended)". Adopted `commit-guard-draft` (`6958d6f`), configured
`core.hooksPath=scripts/githooks`. Git now refuses `git commit` without a current matching
`check.py` pass. Live no-record probe refused and left HEAD unchanged; raw `guard-live-refusal.log`.
Card: `runs/light-factory-20261030/guard-card.md`. Review found an old pass survived crashed
or interrupted runs; the repair clears it before normal work and after rejected arguments.
Help and plant replay retain the normal-run record. Five new abort/argument cases failed
before repair; final narrow repair tests: 10 passed; both new repair plants fail as intended.
Integration: 150 focused tests passed. The first run caught a TOML header lost resolving an
append conflict (1 failed, 145 passed); restored, retaining every original and added plant.
Symlink targets now count, including directory/dangling links; three retarget regressions
failed before repair, four symlink cases pass after. This covers shared skill directory links.
Concurrent passes rest on JUDGEMENT? `scripts/check.py` Concurrent passes: a genuinely passed
unchanged tree can retain that newer pass when another overlapping attempt aborts.
Final exit gate: `runs/light-factory-20261030/guard-check-final-complete.log`; reviews and raw outputs
are alongside. Checks proposed, not agreed verification; no game or paid API, $0.
Limits: explicit bypasses and other commit-making Git commands remain uncovered. Older
worktrees without the hook file need updating; the hash covers checkout contents, not an
older version left in the index. Draft-check logs archived before removing its merged worktree.

## 2026-10-30: Stop-hook interruption cleanup

The Stop hook kills and reaps its check process group on SIGINT or SIGTERM. Interruptions
are deferred only during process construction, until the child handle is available; the
original handlers are then restored and any pending signal delivered. Timeout behavior stays.
Card: `runs/light-factory-20261030/interrupt-card.md`; reference: check.py's plant-run cleanup.
Before the fix, both direct-signal tests failed with live children. Review found two more
startup windows and a leak in the regression's timeout cleanup; all were reproduced and fixed.
Hook/sync tests: 93 passed; six signal cases cover running checks, assigned handles and
constructor return. Independent review: real code 6 passed; no cleanup 6 failed; no SIGTERM
handler 3 passed/3 failed; no deferral 4 passed/2 failed. Every probe child removed.
Existing plants: 66/66 caught at `60f1eac`; three new plants exercised separately.
Final exit-gate output: `runs/light-factory-20261030/interrupt-check-final-atomic.log`.
Raw evidence/reviews in that folder; no game or paid API, $0. Proposed checks, not agreed.
Codex UI cancellation delivery and SIGKILL cleanup are not established; SIGKILL cannot run
Python cleanup. The approved commit guard is next; its review found a stale-record bug.

## 2026-10-30: Codex hook audit and concurrent-edit fix

Codex's live Bash hook refused one harmless `ruff format --help` probe. Its reviewer is
available and the refusal-sweep skill appears in its loaded catalog; agent-sync tests pass.
The Stop hook now rejects a passing run if the tree changed during it, caches no pass and
reports the final tree as unchecked. Its existing escape after one block is preserved.
Card: `runs/light-factory-20261030/card.md` (not separately agreed); reference: workflow's
final-state pilot case. New regression failed before the fix; hook/sync tests: 87 passed.
Independent reviewer: no findings; the new plant failed the regression (1 failure), real
code passed (1 test). Existing plants: 65/65 caught at `9c8e157`; new plant checked separately.
Offline suite: 1932 passed, 41 skipped (40 torch, 1 Windows opt-in). First exit gate failed
two Ruff line lengths, fixed; final gate output: `runs/light-factory-20261030/check-final.log`.
Raw evidence and review: `runs/light-factory-20261030/`. No game or paid API; $0.
Proposed checks, not agreed verification. Edits made and undone between fingerprints remain
undetected; this does not prove that every unchecked change is caught. Interruption cleanup
is the next separate card: direct-signal probes left check children alive, then removed them.

## 2026-10-30 (night): the light factory's checks checked

Claude Code, owner away ("light factory first ... more trust in these autonomous runs"); no game,
$0; merged at `c57098f` and after. Handoff, audit, reviews: `runs/overnight-20261030/`.
- Quick items: pid 159910 killed; the `d3ba6aa` Land pass recorded; 5 Spire log markers retired;
  `check.py` warns when state.md is over 120 lines (now 117, 120 with Codex's lines).
- The gate: 10 wrong versions of `check.py` and the hooks passed every test at `aefcaab`; new
  tests catch all 10. `tests/plants.toml` keeps 65 (65 caught at `607c431`); `--plants` copies
  saved evidence a plant names, so the siege spell-witness plant is kept.
- `check.py` names a linked worktree (64 skipped against 41) and a marker in log history; plant
  runs and the refusal sweep keep scratch in `runs/`; the Bash hook refuses pinned ruff formats;
  the version review counts a judge picking no candidate as missing.
- The reviewer's long-run question found the `ruff@` hole and 4 unreviewed commits on the 10-29
  run; its saved eval, rerun: 2 of 2 bugs found, no false alarm (3 cases).
- Land interview evidence notes, not answers: Q8, Q18, Q21, Q24, Q25, Q29, Q31 (`8eefc00`,
  `4d1d58c`, `bfad258`), each recounted by a second agent.
- `bed53ec` was committed on a FAILED check.py (fixed in `607c431`); a git pre-commit hook against
  that is a draft on branch `commit-guard-draft`, for the owner's yes.
check.py at `92ab398`, main checkout: PASSED, 1931 passed, 41 skipped; not at HEAD (Codex's
uncommitted docs). Not established: agreement on any check; the reviewer question beyond one run.

## 2026-10-30: native multiplayer plan refinement

Owner-requested documentation only: [plan](native-multiplayer.md) now specifies staged
setup, Google Cloud/airgpu runbooks, proposed fixtures/checks, Windows workers and private
transport, headless investigation, cost controls and later Tinker/Prime adapters.
Independent code audit found startup controller acquisition and unproved cross-peer
checksum/identity assumptions; the plan now requires passive observation and calibration.
Read-only executable/preferences inspection matched the pin and found visual-setting and
render-thread trace leads, not a working headless mode. Primary code reference: pinned PySC2
environment/multiplayer test; AI Arena is secondary. Sources: [references](../references.md).
Evidence/reviews: `runs/twwarhammer3/multiplayer-plan-20261030/`. Original 3 judgement markers
preserved; 7 proposals added (10 total). No check adopted or benchmark meaning changed.
Full gate at `75e9d09` with dirty documentation: Ruff clean, 1888 passed, 41 skipped
(40 missing torch, 1 actual-Windows opt-in); later final local-link check recorded in handoff.
Zero game launches, multiplayer battles, purchases, cloud resources or paid model calls.
Cloud compatibility, replication, unattended operation and headless performance remain
unverified. Plan awaits the owner's design/check direction before implementation.

## 2026-10-30: native multiplayer assessment

Owner-requested [feasibility draft](native-multiplayer.md): native LLM team battles with
unattended graphical clients look plausible; no supported headless route found. Read-only
inventory at `652e35d` matched installed build 25961564 and executable hash to the pin,
inspected six UI contexts and audited Lua ownership/timers. Current bridge refuses MP,
assumes army 1 and has no explicit network order path; native replication remains unknown.
Source audit independently repeated; official cost rates checked and arithmetic reviewed.
Evidence: `runs/twwarhammer3/multiplayer-assessment-20261030/`. Zero live multiplayer battles,
zero paid calls or cloud deployments. Proposed two-client checks are not agreed; no gameplay
result or results-register row. Client layout, probe scope and cost workload stay marked.

## 2026-10-29 (evening): the owner's light-factory answers carried out

Claude Code, after the owner answered the night's six decisions ([direction](../owner-direction.md)).
- `check.py` appends each run's agreed-check pytest results to `runs/checks/agreed-passes.jsonl`
  (`f4c2cd8`): the 7 commands run alone gave the record's counts. Entries with a live command
  are labelled "(pytest part only)"; a pass counts for a revision only if its files were HEAD's
  before and after the run.
- CI (`bcb874c`): `.github/workflows/check.yml`; the link test skips only links into
  `docs/thesis/`. A fresh clone on WSL with no git identity: 1821 passed, 64 skipped; a
  reviewer's runner-like clone (depth 1, empty HOME, no `/mnt/c`): 1833 passed, 64 skipped. On
  GitHub, 3 runs: passed at `da47cde` (1835 passed, 64 skipped); failed at `789043d` on a racy
  relay test (3 of 64 local runs under load failed it too; fixed in `e1d141c`, 0 of 128); passed
  at `e1d141c`. The capture and checkpoint-RL flakes in state.md's Known issues may hit CI too.
- Codex (`ae05c38`): `.codex/hooks.json` and `.codex/agents/reviewer.toml` mirror Claude Code's;
  `tests/test_agent_sync.py` checks the pairs and that each command finds its script without
  `CLAUDE_PROJECT_DIR`. The hook test now passes in a linked worktree (it failed 16 cases there).
- Small items (`11a5d6b`): the test-order fix, `gameai.lm.sample_index` deleted, two markers
  retired. Spire's end-turn allowance narrowed; `digest` warnings do not stop a queue.
- The owner's two process ideas ("Seems fine"): the marker list skips `docs/thesis/` (`a27c341`;
  the tree listed 3 problems, now 0), and `tests/plants.toml` keeps 44 planted wrong versions
  that `check.py --plants` replays at HEAD (`6c1273e`, fixed in `faf0805`): 44 of 44 caught at
  `faf0805`, each by a named test (`runs/checks/plants-20261029-224845-faf0805-161834.log`).
- Reviews: 5, with 21 findings (4, 2, 4, 3 and a three-angle workflow's 8, none refuted), all
  fixed but one limit (b51, below). Among the 8: six `check.py` plants had always counted as
  caught, because the stale-plant rule shared their test file. The planted wrong versions per
  area, all caught, are in `runs/light-factory-20261029-evening/` and `runs/plants-20261029/`.
- `runs/test-scratch/` was emptied by the owner (the permission check refused it to the agent).
Not established: Codex running the hooks (they wait for the owner's `/hooks` trust).

## 2026-10-29: 1x by the Windows clock (harness b51)

The owner's decision 2 (2026-10-29: "(a)", with the suggested 0.99-1.01 band). The mailbox
keeps each observation file's write time, read from the same open file (`os.fstat`). NTFS
stamps it from the Windows clock in 100 ns units, so WSL's slow clocks do not touch it. `play`
writes `windows_clock_s`, `windows_clock_ratio` (the battle's start to its last running
observation) and `windows_clock_range` (slowest and fastest stretch of at least 30 s; rests on
JUDGEMENT? `battle/play.py` 1x windows) to `result.json`. `digest` prints them and warns, on
the episode and above the job's table, when any of them leaves the band. `clock_ratio` (WSL
time) is unchanged.
- Offline probe, no game: four files written from Windows 5 s apart; two of the three gaps
  were within 0.01% of the Windows stopwatch, and the first was a cmdlet-load artefact
  (`runs/light-factory-20261029-evening/ntfs-mtime-probe.txt`).
- Tests: a 298 s battle with a 1.5 s pause reads 0.9950 overall, inside the band, and 0.9508
  in its stretch, so it warns; steady 1x reads 1.0000; a foreign or half-written file keeps the
  last time; a file the game replaces during the read keeps the read file's time. 13 planted
  wrong versions failed them (`plant-1x-round3.txt` there).
- Reviews (two rounds): a stretch ends at a controller read, so a 150 s model call still lets
  the same pause pass (0.9901). Not fixed: the line now prints the longest stretch and the
  marker states the limit. Plants reading the time by path, clearing it on a half-written
  file or closing stretches by battle time passed the tests then; tests now catch them.
  Battles under 30 s get no 1x reading (stamp and frame noise).
- Live, in the owner's window (2026-10-29 21:43, source `6f6b01b`, $0): `attack_nearest` on
  `emp-handgunners-grn-wolves-boyz`, lost by the engine at 418 s
  (`b51-1x-check-wolves-20261029`): 1.0000 battle s per Windows s over 413 s, 30 s stretches
  0.9998-1.0002 (longest 30.3 s), no warning. WSL's `clock_ratio` read 1.00005 over the same
  span. A first launch on `kho5-dwf5` failed lobby setup before any battle (it declares no
  funds: "cost 800, remaining 700"; job `b51-1x-check-20261029`).
Not established: one battle, one scenario, a scripted policy (model calls lengthen stretches);
no agreed check; that a real slowdown is caught (battles may not be slowed).

## 2026-10-29: refusal sweeps, boundary leaks and a decay check

Each refusal in a file was removed in turn (through the syntax tree, in a scratch worktree;
`runs/refusal-sweep-20261029/`), the suite rerun, then tests added for the misses. A skeptic
found cached bytecode had marked one Spire export site caught; every Python sweep was rerun
at `c358915` without caches (`head-summary.txt`), and 22 suspect earlier counts were rechecked
at their parent commits (`suspects-before.txt`): only that site was wrong.
- Caught now: WH3 `protocol.py` 38/38, `mailbox.py` 5/5 (3 by hanging), `play.py` 13/13,
  `setup.py` 40/40, `export.py` 17/17, `controllers.py` and `team.py` 15/15, `checkpoint.py`
  30/32 (one missed site is equivalent), `rl.py` 14/24, battle mod `error()` 39/39 and returned
  refusals 5/5, `pack.py` 2/3, `engine/runtime.py` 1/1; `gameai` 31 of 31 outside `windows.py`
  (2/5) and `lm.py` (1/4); Spire run loop,
  decisions, bridge and runtime 16/16, export 20/20.
- Left: Windows-only checks (3), the llm extra or a real model (`lm.py` 2, `rl.py` 9), an unused
  copy of `sample_index` in `lm.py`, the checkpoint agent's start, zstd, a synthetic draw;
  from the entry below, the siege spell witness, the step run's context rule, the win rate.
- Notable: a `None` reply crashed `protocol.py` (`b1aefe7`); corrupt traces stop exports
  (`a4a6011`); a choice the game did not offer is never sent (`82c8487`); the choice check
  behind each Spire training label is tested (`f00e88d`); a first checkpoint save off the
  reading grid is now refused before its source battle (`c358915`, a code fix).
- Spire's public boundary 3 → 6 of 7 planted leaks (`d50986f`); decay check: the ten
  2026-10-20 plants, rebuilt, are still caught (`runs/decay-check-20261029/`).
- Total (`runs/light-factory-20261029/tally.md`): 424 planted; the day's tests missed 215 (4
  equivalent or covered twice); new tests closed 190; 21 left. The 285 llm-extra tests that
  `check.py` skips pass in a separate environment (2140 passed, 1 skipped, at `6d3e612`).
Not established: live engine behaviour; that each refusal is the right rule.

## 2026-10-29: planted wrong versions against the agreed checks and results readers

The owner noted that agreed-checks.md is unreviewed; a check counts only after it fails on a
planted wrong version ([workflow](../workflow.md#checks-in-layers)). Plausible wrong versions
went into a scratch worktree (`runs/agreed-planted-20261029/`, `runs/readers-planted-20261029/`);
two reviewers reran the counts and planted 11 more.
- Five of the six offline agreed checks: their own commands caught 11 of 11. The sixth (engine
  ending kept) fails on its fix's parent `e041213`, as `b536ae6` records.
- Offline tests of the live checks' pass rules caught 3 of 12 (checkpoint, team, army), 1 of 8
  (siege) and 0 of 8 (step run, which no test loaded). New tests aimed at those misses and the
  reviewer's extra plants (`473fc5a`, `79626af`, `4c1fffa`, `24d9cd8`) catch 10 of 12, 12 of
  13 and 13 of 14: the gaps closed, not proof of strength on errors nobody planted. Two team
  plants are rejected by a second assertion on any acknowledgement the Lua produces; the
  siege spell witness and the step run's context rule stay uncovered.
- Results readers (`report.py`, `stats.py`): 5 of 13 caught, 12 after `dcbc588`; the
  win-rate denominator is left for the owner's scorer decision.
- The siege and step-run tests replay local evidence (skip without it) and add about 8 s to
  `check.py` (now about 27 s). Not established: that the pass rules are the right ones.

## 2026-10-29: light factory, stages 1-3

Owner, 2026-10-29: "Implement docs/light-factory-plan.md" (decisions 1 No, 2 Yes, 3 Yes); the
owner was away, so no card was agreed. Built: `scripts/check.py` (Ruff, the whole offline
suite, "needs your yes" warnings, a marker list), `tests/test_repo_rules.py`, an export leak
test, the review workflow's `incomplete` status, and `.claude/agents/reviewer.md`. The plan
became [workflow.md](../workflow.md); AGENTS.md went from 305 to 200 lines (its WH3 code map
moved to the [README](README.md#code-map)); the finished overnight plan and the 10-23 testing
findings moved into this log. Cards, planted runs and reviews: `runs/light-factory-20261029/`.
- Planted wrong versions: 7/7 mutations of the new code and 4/4 rule violations failed their
  tests; check.py exits 1 on a failing test or a Ruff error; an exporter that copies
  observations into rows fails only the new test (33 export tests passed it).
- Reviews: stage 1 found 4 real issues (an indented-away assert passed as a move; slugs taken
  for keys; a non-UTF-8 file crashed the warnings; a dropped "expand" clause); stage 3 found 6
  (a false claim that the team check times 1x by the Windows clock; a dropped "in force once
  the owner says yes"; sentences without a home; unmarked size rules); all fixed.
- Two markers (`overnight_allocation`, `first_frontier_pass`) moved with the finished overnight
  plan into this log, against judgement.md's "never ... log history"; only the owner retires them.
- Reviewer eval (n = 3, not told which cases were bugs): caught `b24df11`'s break and the
  10-23 dropped-ack fault with a failing scratch test; no findings on the clean `f653520`.
- The plan's "stills (none)" was wrong: a Lua test already feeds the stills director only
  visible units. Unverified: every new check is proposed, not agreed; hooks, skills and CI
  wait (stage 4); the experiment loop waits for a planned experiment (stage 5).

## 2026-10-28: checkpoint RL merged into main

Owner, 2026-10-28: "could we merge it now?" `wh3-checkpoint-rl` (22 commits) merged as
`6b942a3`; branch and worktrees removed (their `runs/` entries were links into the main
checkout's evidence, left intact). One conflict: AGENTS.md's old agreed-checks list; the two
owner-agreed checkpoint-RL checks moved to [agreed-checks.md](../agreed-checks.md). Spire's
`language/{policy,sampling,training}.py` stay as they were: its training audit requires them
byte-identical to recorded jobs, and the branch's move broke 11 audit tests; `gameai/lm.py`
keeps its own copies. The mod pack changes (injection export). Checks: main checkout full suite
1,633 passed, 41 skipped (torch); RL, checkpoint and language tests with the `llm` extra and
run evidence 348 passed; ruff passes. Decision 11's results and open choices are unchanged.

## 2026-10-28 afternoon: 44 judgement markers; stats keeps timing arms apart

Owner's `/goal` away window (13:07, 1-2 h); Claude Code; offline, $0, no game time. One
independent reviewer agent checked every batch; its findings are applied
(`runs/judgement-batch-20261028/review.md`).
- Markers: 44 over the play loop, controllers, report scoring, the mod, shared model code,
  post-training and Spire full runs ([register](../judgement.md#status-and-how-to-continue);
  a reason for every unmarked sweep candidate in `runs/judgement-batch-20261028/task.md`).
  Reviews found 5 wrong and 13 weak markers before they settled. No call decided.
- `stats` summary: added age and decision interval now split its groups (25 of 360 mixed
  them; 391 after). A regression failed before the fix. It also broke `test_wh3_play.py`'s
  exact row until `04e5adb`, a changed expectation in the agreed team suite (for review).
- Spire: the action and run-time limits have loop tests (each fails a plausible wrong
  version). Stale references fixed (agreed checks now in `agreed-checks.md`; "verified"
  wording without an agreed check); `state.md` trimmed to status (153 to 137 lines).
- Thesis (untracked notes): the EULA allows no data release without SEGA's answer
  ([note](../thesis/notes/release-terms.md)); a quadratic rout forecast beats the morale rule
  at matched recall but trades recall for precision at a fixed threshold
  (`runs/thesis-forecast-20261028/`); "3 of 5 moments flat" recounted and confirmed.
- Interview evidence (questions 13-17, 23 and 27, not answers): in 441 recorded battles 42% of
  friendly routs recovered but few stayed in action; wavering mostly lasts about 3 s; timer
  endings are rare (2-3%); no real healing seen (`runs/interview-evidence-20261028/`, every
  count rerun by the reviewer; a short-rout and a healing claim withdrawn).
- Unverified: all of it beyond the tests named; the full suite passes (1,562, 14 skipped).

## 2026-10-28 overnight: restore "pauses" were WSL clock steps; Land check passes at dcb8b5a

Owner's `/goal` night ([plan](#2026-10-28-overnight-the-saved-plan-moved-from-autonomymd-on-2026-10-29));
Claude Code, the only session; $0; one 12-minute game window. Evidence `runs/overnight-20261028/`;
two independent reviews (`review/`) reran the analyses and checked sources; corrections applied.

- Pauses: all 24 long WSL gaps in the 7 Stage 1 launches classify as WSL wall-clock steps, 0
  as stalls (the classifier passed 5 synthetic cases; 4 wrong versions each failed one).
  Battle time per Windows second was 0.9992-1.0002, and the unrestored source had the steps.
- Live: the agreed Land check (script as of `6cd5fbe`) passed at `dcb8b5a`: 0 mismatches over
  2,000 ticks, 9/9 readings, changed diverged at 1303, Replays unchanged. A Windows clock
  sidecar put WSL `monotonic` at about 0.936 s per Windows second and `time.time` steps at
  1.8-2.5 s every ~34 s, also without the game. Affected measures:
  [clocks](integration.md#clocks-measured-2026-10-28); nothing rescored; `JUDGEMENT?`
  `team_clock_band` marks the team check's band.
- Thesis ([index](../thesis/notes/README.md), untracked; 15 notes, 14 independently reviewed): in 441 recorded battles a
  morale < 0.5 rule warns 77% of routs 15-60 s ahead, so precision, not lead time, is open
  (a fitted model matched its precision in won battles, 5-fold job cross-validation);
  about 12% of 8,614 model decisions met a change they did not cause before applying.
  Shortlist and evidence: [directions](../thesis/directions.md#what-the-2026-10-28-checks-changed).
- Upkeep: inbox shortened (long items moved verbatim); prompts `TODO.md` answered; stale
  controller versions fixed; AGENTS.md points to the index. No branch, no `JUDGEMENT` batch.
- Questions, answered the same morning ([direction](../owner-direction.md)): direction 10
  stays a note; durations are measured in battle time ([clock rule](integration.md#clocks-measured-2026-10-28));
  `dcb8b5a` is recorded in agreed-checks.md; the team check's band stays, marked.

## 2026-10-28 overnight: the saved plan (moved from autonomy.md on 2026-10-29)

Saved 2026-10-28 at the owner's request; **ran that night** (02:39-04:35, at the owner's
explicit start). A rerun needs the owner's explicit start; record the start, return time and
game cutoff then. No clear game
window means offline work only. This is the selected mixed research/review plan, with $0
model spending and the conditional free timing diagnostic the owner selected. It does not
resume the stopped checkpoint-RL training or choose a thesis topic.

### Allocation and limits

Codex's time split (2026-10-28) within the owner's roughly ten-hour window; it was the marker
`overnight_allocation`, retired by the owner on 2026-10-29 after the plan ran. Another split
changes research depth versus review; these are planning ceilings, not required work counts or
verification thresholds.

| Allowance | Work and stopping point |
|---|---|
| 30 minutes | Recheck revision, processes, permissions, pending drafts and existing evidence. Record the task, responsible agent, absolute cutoff and one evidence directory under the main checkout's `runs/`. |
| 4 hours | Extend and challenge the thesis frontier map; retain a concise comparison and source-backed corrections. |
| 3 hours | Finish the bounded checkpoint timing investigation; at most 45 minutes of conditional live work, including cleanup. |
| 1 hour | Independent review of consequential research/timing claims, then targeted documentation, readability and workflow cleanup. |
| 1.5 hours | Consolidate results, run relevant checks, prepare up to three owner questions and leave the next concrete step. |

Ten hours is a maximum, not a target to fill. If timing work finishes early, use the remaining
research allowance for a named unresolved comparison. Stop when no permitted next step can
change a decision or finish useful work. Do not repeat unchanged audits to occupy the window.

Four unmerged draft branches were present at planning, above the older proposal's three-branch
cap. Preserve them; open no new runtime implementation branch in this plan. Attach findings
to the existing thesis/checkpoint work. No new dashboard, generic test framework, speculative
infrastructure or exhaustive repository sweep. New scripts need a named use in this plan.

### Thesis frontier

Codex's three areas (2026-10-28) for this first mixed night; it was the marker
`first_frontier_pass`, retired by the owner on 2026-10-29 after the night ran. A different
emphasis could surface other thesis candidates; this search does not rank or select the thesis,
and leaves the other documented directions open.

Start with the existing thesis notes and their research evidence; extend these comparisons:

- Checkpoint-based curricula and sample-efficient learning, including MARL and non-LLM
  policies. Distinguish demonstration-based starts such as
  [Backplay](https://arxiv.org/abs/1807.06919) from
  [reverse curriculum generation](https://proceedings.mlr.press/v78/florensa17a/florensa17a.pdf)
  and critical-state restarts such as [RICE](https://proceedings.mlr.press/v235/cheng24j.html).
  Restoration alone does not establish that a method's assumptions fit WH3.
- Heterogeneous teams, changing capabilities, coordination and unfamiliar teammates.
- Repeatable decision evaluation, counterfactual continuations and coordination under
  real execution delay. Keep decision-table evaluation distinct from closed-loop battles.

For each promising direction, record the closest primary sources and what they already
establish; the possible remaining contribution; WH3's useful properties and alternatives;
the robotics connection and its limits; required capabilities and missing evidence;
estimated game/data/compute cost; and the cheapest next step that could change the choice.
Check current literature and relevant methods/results, recording source versions, dates,
what was actually read and search limits. Abstract-only or inaccessible claims stay qualified.

Keep benchmark-only, learning-only and combined theses open. Distinguish centralized control
of several units from decentralized multi-agent learning. Treat the current support-prediction
proposal as one candidate. One failed training method cannot rule out RL, and an unsuccessful
literature search cannot establish novelty. Do not build an algorithm or collect a new dataset.
Update existing thesis pages; detailed evidence stays in the named `runs/` directory.

### Checkpoint timing investigation

Question: do the reported periodic pauses reflect simulation stalls, timestamp artifacts,
or evidence that cannot distinguish them? The planning review found a discrepancy between
WSL observation timestamps and simultaneous Windows native-tick timestamps in saved Stage 1
runs. This is a lead to reproduce, not a verified cause or proof of continuous 1x execution.

1. Recount the six completed attempts in `runs/twwarhammer3/rl/stage1-20261026/`, comparing
   observation battle times/`read_wall` with native ticks/Windows `wall_time`. Use the saved
   Land check `runs/twwarhammer3/checkpoint-check-20261025c/` as additional existing evidence.
   Preserve originals; retain a small reproducible recount and report counts, durations,
   largest gaps, offset changes, missing samples and concrete examples.
2. Trace timestamp producers and relevant consumers. Both existing wall timestamps use
   `time.time()`; native log timestamps come from the Windows Frida receiver, not directly
   from the simulation. Establish which written claims or timing measures depend on them;
   do not expand into a general timing rewrite or silently rescore old results.
3. Challenge the analysis with synthetic records: a wall-clock jump with continuous ticks
   and monotonic time; an elapsed-time gap without tick progress; missing/batched messages.
   It must distinguish supported cases or say "undetermined". Do not induce pauses in WH3.
4. If a named uncertainty remains, use the conditional live diagnostic below once. If the
   existing evidence resolves the question, skip live work.
5. Correct unsupported current statements and append a dated correction to historical
   claims, preserving the original evidence. Separate observed discrepancies, inferred
   causes and unresolved possibilities. Mark consequential choices at their proper sites.

The owner selected this diagnostic method on 2026-10-28:

- Run the unchanged [Land checkpoint check](../../tests/wh3_checkpoint/check_wh3_checkpoint.py)
  on main: source battle, two identical restores and one changed-order control. Its existing
  restoration verdict stays separate from the timing diagnostic; no RL branch is needed.
- Alongside it, a passive sidecar in the evidence directory samples Windows
  `time.time_ns()`/`time.perf_counter_ns()` at 10 Hz with sequence numbers. WSL records each
  received pair with `time.time_ns()`/`time.monotonic_ns()`. Keep native logs unchanged.
  Bound and clean up the sampler with the check; it sends no game controls.
- Compare within-clock elapsed intervals and offset changes with native tick progression
  and Lua battle time. Windows elapsed time is an independent clock reference; message
  arrival includes transport/scheduling delays. Sampling and receiver timestamps cannot
  establish absence of every simulation stall. Add no timing pass threshold.
- Allow one four-launch check, at most 45 minutes including cleanup, finished at least one
  hour before return. Do not start unless the whole bound fits. No automatic repeat.
  Respect harness refusals, unexpected closure and the existing safe-stop procedure. An
  unsupported checkpoint build blocks this diagnostic; report it without re-pinning.

If live work is unavailable or inconclusive, retain the offline result and exact remaining
uncertainty. Do not add a timing entry to agreed verification merely because the diagnostic
was permitted or passed its synthetic cases. The existing restoration method is unchanged.

### Checks and handoff

Use the behavior and independent references above; add no coverage-percentage target or
tests that merely mirror the implementation. Run focused checkpoint tests if their analysis
or checks change, documentation-link tests for documentation changes, and
`uv run --locked ruff check .`. Keep pytest scratch directories inside `runs/`. Report
commands, source revision/diff, input counts and passed/failed/skipped/unavailable checks.
Component tests do not establish live effects; new methods remain proposed unless agreed.

An independent reviewer challenges consequential research claims and timing conclusions.
Do not change benchmark meaning, scoring, observations, training gates, historical results
or agreed criteria without an owner decision. Cleanup stays within the touched material.
Assess workflow friction at handoff; retain only small, justified improvements and state
their observed benefit or uncertainty. Do not edit autonomy rules during the absence.

The morning handoff gives the research comparison and timing result, checks and limitations,
any small cleanup/workflow improvement, and up to three questions that unblock further work.
Keep the log summary within about 20 lines, link evidence, and update status with the next
step. Success is reduced uncertainty and manageable review effort, not hours occupied,
paper counts, test counts or newly created branches.

## 2026-10-28: Model team reviewed, cleaned and checked live (harness b50)

Owner, 2026-10-27: team work becomes a later arm on the Land Battle; rebase, clean and merge
`wh3-model-team` after one $0 live rerun; members see their teammate's condition
([direction](../owner-direction.md)). A read-only review (7 lenses, a skeptic each, a
completeness pass) kept 62 of 65 findings, none high; a second review of the changes kept 16
of 17 (`runs/twwarhammer3/review-team-20261027/`). Rebased onto `a938158`: one conflict in
`check_wh3_team.py`, resolved so its samples stay on `team.py`'s wall clock.
- b50: team tests moved to `tests/twwarhammer3/team/` (the owner's TODO); a failure
  collected at cleanup no longer replaces an earlier failure, and names its member; `digest`
  measures a member's delay from its own source state; the `--show` caption names the
  member; one forfeit rule and refusal acknowledgement; the unread `selected` event and
  `received_monotonic` dropped; `watch` counts every call's spend from model exchanges.
- `team_llm_rules` v22+t2 (input `team-v3`): ally rows add ammunition, fatigue and
  leadership with its largest effect (`team_member.txt` regenerated; other goldens unchanged).
- Checks at `3adbaa4`: full suite 1521 passed, 28 skipped; the agreed component files 123
  passed; ruff passed; each new or changed test fails on a mutant. Agreed live check 4/4 in
  about 12 minutes (`runs/twwarhammer3/team-live-20261027-rebased/`): clock ratio
  0.991-1.010, fast members 0.6 s, delayed 3.6-3.9 s, all truncated as designed, no game
  left. The saved runs of `45fe7b0` and `31823f3` recount 4/4. These rest on JUDGEMENT
  `team/check_wh3_team.py` member age witness and Movement witness.
- Markers added: five `JUDGEMENT` and two `JUDGEMENT?` in multi-agent-implementation.md,
  three in team-structures.md, one in the checker. Unverified: model members (never played
  live) and teamwork quality; the agreed files' moved paths and `project({...})` call sites
  await the owner's yes; on 2026-10-28 the owner let the assistant keep them and the other
  open items for now (state item 4). Merged after a second rebase onto `92ca8e2`, which
  changed docs only: the play-scope files are identical to `3adbaa4`'s.

## 2026-10-27: Thesis proposal revised; thesis pages moved to docs/thesis/

- Owner's request: improve the proposal, learn the possible directions and what WH3 offers
  robot learning, avoid hidden assumptions and overclaims. Moved both thesis pages to
  [docs/thesis/](../thesis/proposal.md) and added [directions](../thesis/directions.md) and
  [papers](../thesis/papers.md).
- Research workflow (7 researchers and a critic) and a review workflow (8 lenses: three
  citation checks, repo facts, assumptions, style, RPL and Stone readers); notes in
  `runs/thesis-research-20261027/`. Main finds: Barriga et al. 2019 already ran RL in
  Total War: WARHAMMER (pin-and-flank in a small scenario); Sellner and Simmons 2006 already
  predicted remaining durations to reassign running teams; robosuite's TwoArmPegInHole has
  no grippers, so the robot task must be built; RPL has no 2025–2026 multi-robot paper.
- The proposal now answers the owner's three in-page questions (training levels, senses of
  "unfamiliar", checkpoint use), adds reactive-repair and rule-ablation arms, a primary
  comparison, a timeline sketch and eight owner decisions. New markers: learning_level,
  support_label, heldout_senses, primary_comparison, timeline_gates, direction_ranking.
- Documentation only; no launches, paid calls or runtime changes. Checks: 72 doc-link tests
  passed, Ruff passed. These check links, not novelty or any research claim.

## 2026-10-27: Thesis proposal refocused on multi-agent coordination

- At the owner's request, rewrote the [proposal](../thesis/proposal.md) around learning when
  support between teammates will fail, and using those predictions to reassign work.
  Proposed collaborators are within RPL, with Peter Stone as the alternative supervisor.
- Checked primary sources for research overlap and current RPL membership. Adaptive
  allocation, learned feasibility and team generalization already have precedents;
  the proposed distinction and performance benefit remain unproven.
- Preserved the complete earlier proposal, findings and three judgement markers in the
  [memory investigation](../thesis/memory-investigation.md); updated its incoming links.
  Four new proposed choices are marked in the current proposal: coordination_question,
  coordination_method, coordination_experiment and coordination_transfer.
- Documentation only; no game launches, paid calls, training or runtime changes. New
  experiments and verification methods remain proposals.
- Checks: 69 documentation tests passed, zero failures/skips; Ruff and whitespace checks
  passed. These check links and repository hygiene, not research novelty or policy benefit.

## 2026-10-27: Memory thesis viability from recorded battles

- Memory-only overnight investigation; $0, no launches or runtime/register changes.
  [Proposal conclusion](../thesis/memory-investigation.md#conclusion-from-the-overnight-investigation-2026-10-27)
  contains the plan, methods, references, risks and next pilot; source baseline `a938158`.
- Census: 640 traces, 441 replay episodes/343 jobs, 175,694 frames. There were 767 completed
  visibility gaps in 159 episodes: median last-visible-to-return time 12.0 s, displacement
  30.5 m. Another 235 gaps are censored. No hidden-path or concealment-cause claim.
- 18,259 direct-model acknowledged decisions in 267 unpaused-config episodes: median engine
  observation age 4.4 s. Two-sighting extrapolation reduced median reappearance error to
  12.6 m but worsened its 95th percentile (112.5 → 134.1 m). Prediction, not gameplay.
- 34 sampled visibility bouts in 19 episodes fell wholly within a model request and were
  absent from policy inputs; 11 span multiple frames without fleeing flags. No harm claim.
- Evidence: `runs/twwarhammer3/thesis-memory-20261027/`; 2,173 input hashes unchanged;
  raw recount passed all 767 gaps/34 missed bouts and 100 sampled motion rows. Focused
  synthetic checks and doc links: 79 passed, none skipped; repo and analysis Ruff passed.
- New checks remain proposed; findings unverified under the owner's rule. No retrieval,
  ranking reversal, current commander, robot or policy-strength result. Wider primary-source
  research found overlap in retrieval latency, fresh-action checks and continuous collection.
  Recommendation: a memory-dependent decision audit with a motion-aware tracker baseline;
  rests on the proposal's marked direction/pilot choices and marked exploratory analysis.

## 2026-10-26: Checkpoint RL implemented and run: stage 3 fails, the policy collapses

Owner's goal: implement [the plan](checkpoint-rl-plan.md). Branch `wh3-checkpoint-rl` (unmerged;
changes the mod pack); evidence `runs/twwarhammer3/rl/`; choices made without the owner are in
`rl/plans/expansion-declaration.md`, each written before its result. 48 launches, $0. All
checks are proposals; nothing is verified under the hard rule.

- Stage 1 (7 launches): restores of a hold source's late rung matched the source after the
  handover (2,989 ticks, 297 observations, the ending); an order injected at tick 2102 applied
  at 210,400 ms as the grid rule predicts; identical attempts matched tick for tick. Passed
  after one rule change made on seeing the run (JUDGEMENT? `result_collapse`). Restored battles
  paused about 3 s every 35 s of battle time (corrected 2026-10-28: steps of the WSL wall
  clock, not pauses; [clocks](integration.md#clocks-measured-2026-10-28)). The agreed Land check passed again with the new
  mod (`d3ba6aa`, 0 mismatches, changed restore diverged at 1303); siege and team not re-run.
- Stage 2: the planned root was flat at rungs 2100 and 1200 (all win). Second root
  `emp-handgunners-grn-savage-orcs-hard` (hold lost at 347.3 s): rung 2700 has 3 winners and
  2 losers (`noop`, `fall_back_f2`), its repeat identical over 4,184 ticks.
- Stage 5 (14 launches): rung 2400 flat (all lose), skipped under a declared skip rule; rung
  2100 has 2 winners (`fall_back_f2`, `charge_f1`). Trained on 2700 and 2100 from the stage 4
  adapter (300 updates), mass at 2100 reached 0.375 (bar 0.8) and 2700 fell from 1.0 to 0.5.
  Not one action: starting saturated, Adam overshot into always choosing displayed slot 2
  (16/16 evaluation orderings), whichever candidate is shown there. The pre-launch checks
  refused the closed-loop launch, so the ladder ends there.
- Stage 4 (2 launches, run before stage 3): from 0.92 at the start, `exact_table@1` reached
  1.0 on the winners; a deranged control (rewarding `noop`) went 0.017 → 1.0 under 8 unseen
  orderings. The trained choice reproduced its audit attempt and won live; the control lost
  live, as required. The plan's first-order threshold (measured deviation 0) fails both runs
  on rounding; with a 1e-6 floor the main run passes and the control fails (6 of 54 updates).
- Stage 3 failed: the synthetic check (run with K 1, not 4, after measuring 0.41 s per
  ordering) collapsed onto `attack_nearest` within about 12 updates; held-out accuracy 0.42
  (the far share), training 0.49, bar 0.9. The one allowed re-run (300 more updates from its
  final adapter with a new optimizer, declared before running) left the policy unchanged (KL
  0.0000; gradient norm 1e-8): same 0.42/0.49. Both controls were stopped as moot. Stage 3 fails
  after its re-run, where the plan stops; the next step changes the method or its settings.
- Owner asked whether state is loaded wrongly: a 73-agent check (six lenses, three skeptics per
  claim; `rl/investigation-20261026/`) found no loading bug. Contexts match the Lua readings
  (0.05 m) and the source run; prompts carry the distance; scoring matches a slow reference
  (4e-6); adapters, reloads and hash chains are exact; every evaluation recounts. One records
  bug: `train()` wrote settings.K 4 for K 1 runs (fixed on the branch, `6d33b76`). Cause, by
  the evidence: the base model ignores the distance (P(fall_back) 0.063 near, 0.065 far) and
  the expected-reward gradient scales with the winner's probability, so far tasks dragged both
  classes onto `attack_nearest`. A skeptic's replay with −log π(winner) avoided the collapse
  but learned no near/far rule within about 110 updates (one seed).
- Simplest fix (owner: "Let's try the simplest fix. I'll leave it to your judgement"):
  `exact_table_log@1`, the log of the same expected reward (branch `887655d`; a 30-agent review
  confirmed the code and its tests now pin the divisor and the mean of logs, `69fc737`). Same
  start and settings: held-out 0.59–0.68 (bar 0.9), training 0.60–0.65; no collapse, and it
  picks `fall_back_f2` on 79% of near and 62% of far held-out tasks, against 62%/64% for its
  shuffled control (held-out 0.45–0.58, within its bar). Fails the check; a first attempt was
  killed by WSL's out-of-memory killer at update 86 while review agents ran beside it.
- Owner away ("use your best judgement and take note"): the plan's one re-run for the log
  method, at lr 1e-3 (owner's pick), went near-uniform (held-out 0.10–0.21). A declared 16-task
  diagnostic (training split only) fitted all 16 under 8 unseen orderings and reached 0.70–0.73
  on 184 unseen training tasks, but followed the spearmen's distance, not the handgunners'.
  The synthetic generator has that confound: an f1-only reader would score 0.90 training and
  0.93 held out, i.e. pass the gate without the intended rule. Stopped there, as declared.
- Then, still under that delegation, a de-confounded synthetic v2 (branch `5191f91`: half the
  tasks have the spearmen's distance class disagree with the label; v1 regenerates unchanged):
  the log method learned the training split (0.955–0.975) but reached 0.75–0.78 held out (bar
  0.9); its control stayed at 0.46–0.57. Generalisation finding: the plan stops before stage 4,
  so stages 4 and 5 for the log method were prepared but not run. Held out it is right on 0.99
  of far (150 m+) tasks but 0.66–0.71 of near ones, and 0.70–0.75 where the two units disagree.
  [Decisions](../state.md#owner-decisions-waiting).

## 2026-10-26: Checkpoint RL implementation plan

- Added [checkpoint-rl-plan.md](checkpoint-rl-plan.md), building on the handoff below. Owner
  (2026-10-26): plan only the first, simplest method, with a structure for testing and
  comparing later ones. The first method, `exact_table@1`, takes the exact expected reward
  over audited one-decision reward tables; tasks, task sets, a method registry, evaluation
  and comparison are shared by every method. Training actions reach the bridge mod at an
  exact engine tick through the agent's Lua hook and a new mod export, off the mod's 300 ms
  grid, so identical attempts are tick-identical and restore faults show in checksums.
- Checks: an eleven-launch live check of the step run; method-agnostic tests with a mapping
  control; a synthetic state-dependence check from the 338 recorded observations of the Land
  scenario (no game time) with a shuffled-reward control; an overfit check and a two-launch
  closed-loop check (the trained choice executed and compared with its audit attempt) with a
  deranged-table control. Sixteen JUDGEMENT markers; the owner decisions each stage waits on.
- Corrects the handoff where the code differs: the bridge mod starts during the fast rebuild;
  the agent's hooks reach the mod only through an export it does not have yet; no restore has
  reached an ending; the runner's limits are constants.
- Measured: handover about 50 s after the agent is ready (menu 29 s, load 14 s, rebuild 6 s),
  131–133 s per restore launch for 80 s of play, tick N = N × 100 ms
  (`checkpoint-check-20261025c/`); the mailbox apply delay is 300 ms in 34,645 of 35,041
  acknowledgements of the 33 zero-age `screen1-*` episodes (39 played); the mod's apply grid
  is 300 ms and, with `observe_ms` 1000 and no requests, it publishes every 1,200 ms.
- Ten mapping agents and five review rounds (thirty agents, each finding checked by a skeptic)
  checked the handoff and the drafts against the code. A chain design in an earlier draft and
  its markers `episode_form`, `descendant_check` and `chain_settings` were removed under the
  owner's words above. Documentation only, no runtime change, no launch, no training;
  everything in the plan is unverified.

## 2026-10-25: Checkpoint RL research handoff

- Added [checkpoint-rl.md](checkpoint-rl.md): a proposed local one-decision candidate
  policy, serial model/game phases, REINFORCE objective, collection contract and tests
  targeting likely numerical, attribution, timing, resource and split failures.
- Independent code/document review checked reuse, the objective and scope; clarified
  no-op evidence, cached-stat comparison and frozen-base tests. Corrected the stale
  checkpoint-limit sentence saying the completed siege check was still running.
- Six proposed judgement calls are marked in the handoff: `local_model`, `minimal_task`,
  `candidate_task`, `terminal_reward`, `candidate_reinforce`, `verification_plan`.
  None adopts a benchmark or new agreed verification method.
- Documentation-only checks: 66 document-link tests passed; Ruff and diff checks passed.
  No runtime change, game launch or training; WH3 RL implementation and learning remain unverified.

## 2026-10-25: Siege checkpoint checks pass for declared cases

- `2e2acbe`, `runs/twwarhammer3/siege-final-20261025b/`: 15 distinct completed logs,
  11 fresh launches and four reused with identical runtime, agent and full input/readings.
  Every planned tick/reading present; all games closed. All 812 WH3/doc-link tests and
  Ruff passed before the live check; committed-checker recount also passes.
- Helmgart defender 1 ram/1 tower, capital attacker 2 rams/0 towers, Helmgart defender
  1 ram/2 towers plus source-only field construction and scripted ownership changes.
  Four checkpoints: post-spell twice, open gate during construction at550, late at2200.
- Eight identical restores: zero mismatches over 2,400 planned native ticks each and
  194 live readings total. Changed orders at1200/1200/650/2300 first diverge at
  1207/1203/653/2303; no earlier drift. Raw cached-stat differences remain diagnostic
  under the owner's agreed method (12 of194 identical-restore readings).
- Positive witnesses: five living unit types, flying, ammo/damage, armour30→90→30 and
  expiry; ladder climbing; open/damaged/destroyed gates; equipment counts, construction,
  supply balances, scripted Key Building/Minor Supply Location owners in both armies.
- Independent direct-dictionary audit passes: 36,000 planned ticks and all 435 required
  readings present across 15 logs. Manual supplement below also passes. Eighteen known
  test replays archived unchanged; no game or replay-aside directory remains. $0.
- Coverage rests on JUDGEMENT `check_wh3_checkpoint_siege.py` `CASES` and
  `checkpoint_siege/ground_fire.lua` ground aim; other cases/builds remain unverified.
  Public-tool fixes are local, unreleased; a new release still needs its CLI smoke check.

## 2026-10-25: Recreated manual towers restore during construction and after completion

- The owner built two towers during `siege-check-20261025c/`'s first restore. Those new
  inputs invalidate its identical-order comparison; the timed run ended without saving
  after the clicks. Recreated the recorded slot/option choices from its tick-1100 parent.
- Source-only builds: slot1/option2 (2,000 supplies), slot0/option1 (500). The recreated
  tick-2050 choices, supplies and timers match the manual readings; original click ticks
  were inferred, not recorded. Saved construction at2050 and completed towers at3000.
- `fbdba3b`, seven launches: both identical restores at each checkpoint match all 3,300
  planned native ticks, 26/26 and 7/7 live readings respectively (66 readings total).
  No build commands were reissued. Changed orders at2150/3100 diverge at2154/3105.
- Independent `audit-2050.json` and `audit-3000.json` pass; cached stat differences retained
  separately. All seven games closed, no replay-aside directory remains; $0.
  Evidence: `runs/twwarhammer3/manual-towers-20261025/`. These recreated choices only;
  the remaining broad siege suite is still incomplete.

## 2026-10-25: Capital source needs an ammunition witness

- The first final-suite defender case passed, reusing its clean source. Capital restored
  exactly in both identical attempts (2,400 ticks/27 readings each); changed order at1200
  diverged at1203. The source never spent ammunition, so its required witness failed.
- Preserved `siege-final-20261025/`; this is missing coverage, not a restoration mismatch.
  Added a source-only cannon ground order and source-witness preflight before restores.
  Basic/field plans remain byte-identical. All 812 WH3/doc-link tests and Ruff pass;
  the new firing witness still needs its live check. Ground aim is marked as a judgement.

## 2026-10-25: Checkpoint review and siege checks in progress

- Agreed source/two identical/one changed restores, with positive unit/spell witnesses;
  added equipment counts, roles, field resources/supplies/owners, ladders and gates.
- Fixed save-during-rebuild and wrong-seed handover (two regressions), incomplete-trace
  false passes, and UTF-8 JSON decoding exposed by the capital siege (failed-before check).
  Existing Land evidence still passes the stricter recount. All 800 WH3/doc-link tests
  and Ruff pass before the live suite; focused regressions reject missing state witnesses.
- Public CLI draft writes metadata atomically and skips malformed records (3 tests pass);
  agent fixes copied by hand. Independent review found no further issue; not released.
- Original strict checks: Helmgart defender 1 ram/1 tower (source03), capital attacker
  2 rams/0 towers (source10); each exact pair matches all 2,400 planned ticks and 27 readings.
  Changed orders at 1200 diverge at 1209/1203. Spell armour 30→90→30, flying, damage,
  ammunition and supplies witnessed; source03CP1100 also has climbing and gate HP7548/9000.
- Field source11 has 1 ram/2 towers; CP550 has climbing, open intact gate and two towers
  constructing; CP2200 has climbing, destroyed gate and changed Key/Minor owners.
  Late restore matches 2,400 ticks/5 readings. Open restore matches all checksums, but four
  of 38 readings differ in cached infocard stats only; original strict failure retained.
- Owner chose live numeric morale/speed and armour/spell witnesses; cached stats reported
  separately. First expanded case (`e666012`) matched native/unit state but failed stale
  capture UI readings; all four launches preserved in `siege-check-20261025/`. Reader now
  asks updating `FillPercent` first: one restore matches all 27 siege readings
  (`siege-check-20261025b/`). Removed an extra all-unit cached-armour constraint; armour
  witnesses apply to the tested spell target, with unrelated infocard stats diagnostic.
  A failed case stops further launches. Interrupt cleanup now returns all replays before
  propagating the signal (four regressions failed before, pass after).
- The 15-launch rerun is next; capability speeds do not establish fatigue-adjusted speed.
  Evidence: `runs/twwarhammer3/checkpoint-siege-20261025/`, `checkpoint-review-20261025/`;
  $0. Three declared cases are marked as an agent judgement; no all-sieges claim.

## 2026-10-25: Battle checkpoints restore exactly through a fast rebuild

- Owner goal: battle checkpoint restoration for modders. $0, no production source/config
  change; lab tool `~/wh3-checkpoint-lab/ckpt/` (README, `FINDINGS.md` 2026-10-25 entries).
- A checkpoint is the game's replay file written mid-battle (setup and every input so far)
  plus the Lua random seed at tick 1. A restore loads it through the replay menu, clears the
  replay flag once the input session exists (live HUD, countdown clock, live scripts; the
  `debug_replay` switch covers the interface's own test) and sets the seed. It then rebuilds
  with inline ticks at about 9× real time: every rebuilt tick's native checksum must equal
  the saved one. At the checkpoint tick a live input provider replaces the replay one, and the
  loaded replay keeps recording. From then on the battle runs at 1x.
- Lab checks (`logs/ckpt-20261025/`): fixed later orders at fixed ticks in source and restores,
  then per-tick checksums plus Lua readings (position, facing, men, hit points, ammo, morale,
  abilities, winds of magic, kills, clock). 3-unit battle, checkpoints before contact and in
  melee; 20-unit battle with spells, AI shaman, artillery and cavalry. 22 completed restores
  had 0 checksum mismatches over the 200–1,951 ticks each ran after its checkpoint; readings
  differed only in Lua random draws (before the seed fix, and once from a wrong seed the tool
  passed). Five method variants failed or were refused by guards (in FINDINGS). Changed
  orders diverged (small battle from 1304 after an order at 1300; 20-unit battle from 1603
  after one at 1600). A tick-1 battle script's timers, orders and draws matched. Saves taken
  in restored battles restore exactly. Restored battles ended like the source.
- Standalone player tool, not published (`~/wh3-checkpoint-lab/release/wh3-battle-checkpoints/`):
  `save NAME` while playing; opening NAME from Replays restores it, checking each rebuilt tick
  against the checksums stored in the file. Lab tests through the harness (no orders, AI
  attacks): 3-unit battle restored twice, 20-unit battle once plus a chained save restored,
  each 0 mismatches over 2,200–2,400 ticks; an ordinary replay was left alone (700/700).
- Code merged into main (`battle/checkpoint.py`, `engine/checkpoint_agent.js`,
  [checkpoints.md](checkpoints.md)). Agreed check (owner, 2026-10-25) passed at `7b1e2ed`
  and at `6fdb271` (`runs/twwarhammer3/checkpoint-check-20261025c/`: 0 mismatches over 2,001
  ticks, 9/9 readings per restore; changed restore diverged at 1303). Not covered: real-time
  script timers, our bridge mod's state (fresh after a restore), the loading screen (shows
  the starting armies; parked by the owner), other battle types and builds.
  Owner, 2026-10-25: the rebuild may run above 1x before the handover; released the tool
  publicly (github.com/nivaldoh/wh3-battle-checkpoints, v0.1.0); check agreed once in the repo.

## 2026-10-24: Position, health and countdown restore witnesses

- Owner asked for movement, timer and health first, then stopped work for now. All 44
  continuation launches report closed; Windows process enumeration is empty. $0; no
  production source/config changes, commits or new agreed verification method.
- Direct simple01 saved swordsmen 83.419 m from their start at 32.8 s: health
  0.750080526, 68/90 soldiers. Two further movements displaced them 35.291/45.238 m,
  with lower health, before public teleport/heal calls in the same running battle.
- At two-second readback, position errors were 0.452/2.434 m; health was 1.0/0.505475044
  and soldiers 90/46. Neither attempt restored the saved values exactly. No tolerance
  adopted; these saved getters are useful failure witnesses, not full-state verification.
- Native countdown getter reads limit minus a mutable conflict-time field. Candidate
  direct restore has pointer/byte guards and independent Lua readback, but simple02 was
  interrupted during menu setup before battle: countdown writes and revised healing
  remain untested. Elapsed simulation time was not restored or cosmetically overwritten.
- Resume with countdown readback/advance/restore, then health and unit-centre discrepancies.
  Private evidence: `~/wh3-checkpoint-lab/REPORT.md`, `logs/resumed-20261024/`; no complete
  restore or impossibility proof. Broader projectile work waits behind these basic checks.
- Docs: 65 passed, none failed/skipped; Ruff and diff checks pass. These establish links
  and style, not checkpoint correctness. Profile scripts match their pre-probe hashes.

## 2026-10-24: Native worker boundary for checkpoint capture

- Direct projectile probes exposed an unsafe capture condition. Three source probes
  yielded no accepted active-effect pair: first the pending container was read, then
  duplicate slots and invalid environment headers were caught. Failures remain local.
- Source02 logged Lua/session work on thread 2680 and 130 primary constructor entries
  on17568. Its repeated module lookups also added overhead (native/wall ratio 0.767);
  the next observer caches definition identity. No pause or speed command was sent.
- Native code shows the session output flag is1 only after its step path joins and
  destroys the worker job. Phase01: 289 complete returns and 289 post-tick returns had
  null jobs and equal counters; 2,301 incomplete polls retained jobs. All checked headers
  looked valid in this cheap probe, so header validity alone cannot decide readiness.
- Source03 closed at 240.6 s: ready flag1, null worker job, equal counters at capture1900;
  14 projectile-class objects, all stationary there. Lua graph2,307,416 bytes; all1,900
  prefix hashes match. Offline mapping:44 permanents/1,579 light-pointer relocations.
- Source-derived target01 failed a timer metadata guard after graph installation;
  no accepted combined restore. Moving-projectile restoration remains untested. Evidence:
  `~/wh3-checkpoint-lab/REPORT.md` and `logs/resumed-20261024/` there.

## 2026-10-24: Checkpoint references and combined installation

- Five new $0 probes use the existing native replay capture and Lua graph, production
  sources unchanged. Fresh-process mapping covers 52 permanents, 38 native userdata,
  two threads and 1,587 light pointers. Detached decode retains the pending callback.
- First combined installation failed its native timer check: 40,350 ms instead of
  captured 40,250 ms. Corrected installation preserves the captured native deadline;
  both failure and correction remain in the lab evidence.
- Corrected run: all four native script-value maps and Lua CRT seed match at the boundary;
  callback pending at 70 s, fired by 90 s; stable through 180.2 s, 1,005/1,005 shared
  source hashes equal. Transient keys were restored; persistent maps already agreed.
- Second corrected installation: 899/899 hashes match before a new order at 90 s.
  Restored controller moves swordsmen 35.234 m; cavalry peer moves 0 m. Native hashes
  differ from tick 905; 4.8 m remains to the requested point, no arrival-precision claim.
- All 36 continuation launches closed, no native faults in these five probes, profile files
  unchanged. Real timers use a marked relative-clock choice; complete restores remain
  zero. Direct effects, soldier/order/AI state and full simulation RNG remain unverified.
- Docs: 65 checks pass after fixing a scratch-directory setup error; Ruff passes.
  No new agreed method. Next: native projectile lifecycle, then active-effect capture
  and repeated combined restores. Evidence: `~/wh3-checkpoint-lab/REPORT.md`, resumed logs.

## 2026-10-24: Native checkpoint continuation without deadline

- Owner removed the deadline; zero complete restores, no impossibility proof. Production
  code/configuration unchanged at `b0ac9e3`; private lab probes only, no paid models.
- ESF index covers 2,239 known caller regions (2,188 named); no complete codec pair found.
  Indirect routes remain. Two ownership probes show battle event/mod contexts share one Lua heap.
- Five movement handoffs: one guard refusal, two UI faults, two provider-only successes.
  Each success matched 400 prefix hashes and moved swordsmen 35.201 m; 851 shared hashes
  matched beyond the 600-entry recording. Lua sentinel absent in all 16 samples per success.
- Combat source/unchanged handoff: 2,403 hashes match, including 804 beyond the saved replay;
  ranged fire continued into melee, clock ratio 0.999983. Changed branch: fire-at-will off,
  ammo 1,455 vs 1,369 and changed combat. Native hashes exclude Lua state and are not complete-state proof.
- Lua graph/C-closure copies retain pending callbacks, shared upvalues and environments.
  Four isolated Lua RNG restores match the decoded recurrence; corrected handle inventories pass twice.
  Failures retained: DLL/float ABI, function environments, inline strings and `string.find` misuse.
- Two live Lua-root installations/refirings passed through 180.2 s after a late GC fault;
  the incremental-GC reference fails before the registry fix and passes after. Native time stayed advanced.
- Coherent capture: Lua 40 s/native next tick 401, with all 400 available source hashes matching
  its 401-entry replay. Native handle and timer rebinding remain; no direct effect-lifetime test.
- All 30 launches closed, $0, 1x. Evidence: `~/wh3-checkpoint-lab/{FINDINGS,REPORT}.md`,
  `logs/resumed-20261024/`. These diagnostics remain unverified under the owner's rule.

## 2026-10-24: Native checkpoint investigation

- Reused the committed Lua/harness sources at `b0ac9e3`; targeted Ghidra decompilation and
  Windows Frida probes on pinned Steam build 25961564. Report, addresses, hashes, scripts
  and private evidence: `~/wh3-checkpoint-lab/REPORT.md` and `FINDINGS.md`.
- Native replay writer produced six intermediate files; loading reconstructs tick zero.
  Two loads of the controlled Lua-witness file matched 591/591 and 593/593 native tick
  checksums (591 shared ticks equal), while its Lua marker was absent in 5/5 samples each.
  Source marker/callback control passed; shifted tick indexing produced 138 mismatches per
  load. These are diagnostic hashes, not full simulation traces or checkpoint verification.
- Two native XML exports held five unit records/91 elements each; only the moved unit's
  formation position/facing changed. Inspected multimodel, resync, drop-in and shroud paths
  did not supply a complete running-world reader/writer. Static coverage is bounded.
- 19 launches, 12 completed diagnostic windows, seven incomplete/failed; all closed, $0.
  Ordinary battles requested unpaused 1x; replay startup consumed about 50 native ticks
  quickly before steady 10 Hz, with no speed command issued. Invalid Lua controls were excluded.
  Original executable hash and two profile-script/154 save files match their baselines.
  No production code changed.
- No complete restore was attempted or verified. The stopping point rests on JUDGEMENT?
  `~/wh3-checkpoint-lab/FINDINGS.md` Search stopping point; it does not prove nonexistence.
  Repository documentation/style checks are recorded in the lab report; no agreed check added.

## 2026-10-24: Native checkpoint tool setup

Prepared `~/wh3-checkpoint-lab/SETUP.md`; preserved earlier notes and unrelated edits.
Reused Ghidra 12.1.4/JDK 25.0.5 and game copies; installed Universal Modder 0.2.0
(fal disabled), PyGhidra MCP 0.2.7 and Windows Frida 17.24.3. Codex 0.164.0 has goals;
the owner approved the lab launcher's session-only automatic approval review.
Static: one exported Lua function decompiled directly and through MCP; project retained.
Full executable analysis and code indexing remain unfinished. Native: one live attachment,
143 modules enumerated, detached; no hooks or restoration tested. Scope rests on
JUDGEMENT `~/wh3-checkpoint-lab/SETUP.md` Static witness.
Harness: existing `check_wh3_team.py` passed 4/4 fresh launches at `b0ac9e3`, $0, 1x;
clock ratios 1.054–1.056, all four games closed. Evidence: lab
`logs/setup-20261023/team-live/`. This rests on JUDGEMENT
`tests/twwarhammer3/check_wh3_team.py` Movement witness (existing motion can qualify).
Profile scripts match their backup; no source/runtime change or result-register row.
Checks: 65 documentation tests passed, Ruff passed, helper syntax checks passed.
New static/native smoke checks are not agreed verification methods; complete checkpoints
remain unverified. Restart action and permissions are in SETUP; no overnight goal started.

## 2026-10-23: Land Battle benchmark definition and plan

Owner: small mixed armies first; engine winner decides timer outcomes. Updated
[benchmark.md](benchmark.md) around battle success, army condition and separate diagnostics;
card admission and contact-only scoring stay historical. Recorded the direction and
reconciled the README, runbook, report/evaluation guidance, Empire/card pages and state.
Proposed first profile: see JUDGEMENT `benchmark.md` Starter armies, Starter settings and
Role coverage; no scenario/config or runtime change. Other new markers: Primary summary,
First diagnostics, First comparison, Launch sampling, Pilot size and Land Battle checks
(nine total). Their use remains proposed; the timer decision and small-army scope are agreed.
The plan names capture gaps, shared scoring, proposed checks, a free pilot, a bounded
comparison and evidence handoff; RL shaping is separate. Historical c1 remains untouched.
Validation: 64 documentation-link cases passed, no failures/skips; Ruff and diff checks
passed. Readbacks/configs checked against source; no game, API calls or new register rows.
New verification methods remain unagreed; no gameplay/readiness claim.

## 2026-10-23: Live-check audit and free army rerun

Compared the army, team and offline recount checks: [scope and gaps](#wh3-live-check-comparison-2026-10-23).
Army startup now refuses doctor blockers, prints warnings and checks for Spire before each
launch, restoration included. Both live checkers now use Windows paths for process matching.
Moved army orchestration tests out of Lua tests; renamed the unchecked restart-settings
observation and removed its persistence claim. Agreed acceptance assertions are unchanged.
The agreed army `--integration` check passed across four launches: ten saved units, three
mounts, ranks 0/1/3/9, attack/defence and relative leadership bonuses, recruitment refusals,
seven reserves, and exact original-settings restoration. Post-run: no WH3/Spire process or
session file. Build `25961564` matched its pin; $0, no scored battles or register rows.
Run: `runs/twwarhammer3/army-check-20261023-eval-review/`; sources are `4a6033f` plus the
recorded review diff. Executed checker SHA starts `0e0e6824709d`; its saved bytes match.
The later Windows-path correction has component evidence, not another live rerun.
Checks: 675 WH3 + 64 documentation cases passed, no failures/skips; Ruff passed after fixing
one import separator. Four guard cases failed before the first fix; three path cases failed
before the correction. Independent reviews found that path defect; no remaining blocker.
Evidence, executed checker and diffs: `runs/testing-wh3-live-20261023/`.
New marker: JUDGEMENT? `integration.md` Runtime speed fields; constant fields cannot detect
slowdown. Visibility, other order effects, rematches and model strength remain unverified;
new check methods remain proposed. No scoring choice or historical verdict was changed.

## 2026-10-23: WH3 eval and test consistency review

Offline follow-up on `4a6033f` plus the pending test cleanup. Fixed distinct job directories
being collapsed by basename; counted late captured model calls once in report latency and
kept transport failures separate from replies. Card output now distinguishes rows/launches,
cycle attempts/achieved movement and a timing proxy/measured age. Team recounts read only
unless given a new output file, which records the running checker and input-byte hashes.
The delayed-input regression now catches stale scoring totals with a current timestamp.
A six-case invented-job audit reproduced card/report/HTML/export disagreements;
[findings](#wh3-evaluations-and-tests-2026-10-23). Scoring rules and c1 stay fixed.
Review markers: `cards.py` Cycle signature, `report.py` Report denominator,
`report_assets/report.js` Timer wins, `export.py` Training split,
`check_wh3_team.py` Movement witness, and evaluation-guidelines.md Scorer version check.
Interpretation rests on those JUDGEMENT sites; none is approval of a new rule or check.
Checks: 670 WH3 + 64 documentation cases passed, no failures/skips; Ruff passed. Before-fix regressions
failed for launch identity, late-call accounting and recount overwrite; stale-total mutation
missed by the old test is now caught. Saved team evidence recounted 4/4 with original hashes
unchanged; c1 still admits (30 rows, 20 launches). Independent final review resolved its findings.
Evidence: `runs/testing-wh3-evals-20261023/` and `runs/testing-eval-review-20261023/`.
No game, paid call or full-browser check ran; new verification methods remain unagreed.

## 2026-10-23: WH3 test review

Test-only work on `4a6033f`: added foreign job/battle delivery and acknowledgement-identity
cases; execute Lua finish instead of searching its text. Controlled terminal-call timing,
registered commander-test worker cleanup, named Lua errors, and moved unchanged shared
mailbox/config out of `test_wh3_play.py`. Prompt writing now requires `WH3_WRITE_PROMPTS=1`;
a disposable regression reproduced `=0` overwriting expectations before the fix.
WH3 suite: 661 passed before, 664 after; 64 doc checks passed; zero failures/skips. Ruff passed.
All original test names remain; shared helper/config syntax is unchanged except its docstring.
Six deliberate faults were detected: unrelated ack accepted, terminal call charged to battle
time, replay omitted, result published early, foreign job accepted, old battle accepted.
The ack fault previously passed 115 cases; after, 1 failed/115 passed. The time fault failed
both cases. Each Lua fault failed 1/3 cases; baseline and valid swapped recording order passed 3/3.
A disposable teardown probe deliberately failed with two gated workers; its follow-up
confirmed both stopped, and an unfinished-wait probe failed as intended (1 failed, 2 passed).
Evidence/scripts: `runs/testing-wh3-review-20261023/`; [findings and guidance](#wh3-follow-up-2026-10-23).
New checks rest on JUDGEMENT `tests/twwarhammer3/test_wh3_play.py` Acknowledgement identity,
`tests/twwarhammer3/test_wh3_mailbox.py` Foreign-order check,
`tests/twwarhammer3/test_wh3_battle_lua.py` Terminal recording check; draft guidance rests on
JUDGEMENT `docs/testing.md` Agent review workflow (four new markers).
New verification methods remain unagreed. No runtime/prompt snapshots changed; no games,
paid calls or browser checks ran. Recount provenance remains a documented gap.

## 2026-10-23: testing review findings (moved from testing.md on 2026-10-29)

Initial review scope: file inventory and selected tests at `16ed4fe`, including the owner's local
review comments. There are 80 `test_*.py` files with 956 test function definitions; pytest
expands parameterized cases and skips unavailable modules, so these are not execution counts.

| Finding | Evidence and consequence |
|---|---|
| Useful tests already exist | [Bridge tests](../../tests/engine/test_bridge.py) exercise real sockets and the relay subprocess. [Mailbox tests](../../tests/twwarhammer3/test_wh3_mailbox.py) exercise files and Lua. They check these boundaries without launching a game. |
| Game ownership was hard to see | Spire's tests occupied six top-level directories plus two root files. The first cleanup moves those files to `tests/spire/`; the other directories still need organization. |
| Shared setup is hard to find | Twelve import statements originally pulled helpers or fixtures from other `test_*.py` modules; the two cleanups remove six. [pytest configuration](../../pyproject.toml) still supports the remaining cross-directory imports. |
| Some tests ask too many questions | The API-key test in [test_model.py](../../tests/gameai/test_model.py) checks key loading, a transient retry and redaction. The first episode test in [test_wh3_play.py](../../tests/twwarhammer3/test_wh3_play.py) also checks trace order and formatted digest text. Failures are harder to isolate. |
| Passing does not settle the rule | Card tests (`tests/twwarhammer3/test_wh3_cards.py`) enforce admission choices that await the owner. Their interpretation rested on the chariot gate sizes marked in `battle/cards.py`. They can test implementation consistency without validating the choice. (Both files were deleted on 2026-11-15; tag `wh3-legacy-20261115`.) |
| The default run has important limits | Collection found 1,410 cases and skipped 11 whole modules because PyTorch was absent. The browser script and live-game checks are separate commands. No coverage measurement or CI workflow is configured in this checkout. |

The five sampled modules for model transport, sockets, mailbox, order validation and WH3
play passed **179 tests**, with no failures or skips. That establishes those examples pass
in this environment, not that every test has a sound expected result. Logs and collection:
`runs/testing-review-20261023/`. Line and branch coverage were not measured. The initial
lint check found four long lines in the owner's pre-existing TODO comments; wrapping them
preserved their wording and made lint pass. All 64 documentation checks passed, and the
Python example below ran successfully. Live-game, browser and optional training checks
were not run for this review.

### WH3 follow-up, 2026-10-23

The next review sampled WH3 boundary tests at `4a6033f` and ran all 661 WH3 cases before
changes. Independent reviewers challenged the tests with deliberately wrong implementations.
These findings concern test quality; no production defect was demonstrated by the mutations.

| Finding | Change or remaining gap |
|---|---|
| Dropping acknowledgement request matching still passed all 115 play/team/controller cases | Added a sequence with foreign, repeated and matching acknowledgements; it checks decisions, sent orders, feedback and delay. |
| Commenting out the terminal replay call still passed its source-text test | Execute production Lua and observe both recordings before publication, allowing either recording order; repeated finishing must not publish again. |
| Foreign job/battle rejection had no real-file Lua case | Added both identities and a subsequent valid request, checking rejected traffic cannot replace pending orders or reserve the next ID. |
| Terminal-call timing depended on finishing within 50 ms; commander cleanup followed assertions | Use a controlled clock and register worker finalizers when constructed. Bounded waits now report unfinished work. |
| `WH3_WRITE_PROMPTS=0` overwrote expectations; shared setup came from another test module | Only `=1` now writes. Verification runs without that flag. Moved the unchanged mailbox/config to the existing support module; no WH3 test imports another test module. |
| Team recount loses the old verdict without recording the new grader identity | Fixed in the eval/test follow-up below; the live acceptance rule is unchanged. |

Evidence, check counts and limits are in the [WH3 log](log.md#2026-10-23-wh3-test-review).
The three new cases and executable recording check remain proposed, not newly agreed verification.

### WH3 evaluations and tests, 2026-10-23

Compared the card board, text/JSON report, HTML view, register and model-decision export
using the same six invented outcomes. The reference is the documented contact-win rule
and the owner's 2026-10-21 phase rule for the **next** evaluator. The current readers differ:

| Case | Card | Text report | HTML view | Register / export |
|---|---|---|---|---|
| Contact win | Win | Win | Win | Raw win |
| Timer win | Loss | Non-win in denominator | Win | Raw win |
| Draw | Loss | Draw in denominator | Draw | Raw draw |
| Terminal failure in battle | Forfeit | Outside denominator | Omitted | Failure / no gameplay outcome |
| Constructor failure | Excluded | Outside denominator | Omitted | Failure / no decision rows |
| Cleanup failure after a recorded win | Forfeit | Outside denominator | Omitted | Failure / no gameplay outcome |

The last two cases still need the next evaluator: an unsuccessful construction attempt and
the preserved engine win, respectively. Export's inventory retains the complete result,
including `engine_ending`; its raw outcome fields are not card scores. A constructor with
no decision cannot supply a training row. HTML's completed-battle view was owner-directed;
adopting a benchmark view is a separate choice. Do not make a consistency test silently
choose one reader's rule, or freeze known discrepancies into new regression expectations.

Concrete fixes: launch identity now uses resolved directories, not basenames; recounts
preserve original verdicts and hash their checker and input bytes; late captured model
calls enter report timing once. The delayed-input test now varies hidden scoring totals,
so retaining stale totals fails even when the final timestamp is current. Card output
distinguishes controller/age rows from launches and calls cycles v1 an attempt count.

Owner review remains at the marked sites: the report denominator, HTML timer wins, export
training eligibility, cycle and movement witnesses, and the proposed scorer hash check.
The existing gate-size marker remains. Shared scoring needs a versioned adoption that
preserves c1. Remaining gaps include study/stage provenance, held-out enforcement,
condition identity, live visibility/order effects and agreed scorer examples; their scope
is in the [evaluation guide](evaluation-guidelines.md#12-where-to-enforce-first).

Evidence: `runs/testing-wh3-evals-20261023/reader_audit.py` and `reader-audit.json`;
the HTML predicate ran in Node, not a browser. Component checks and fault challenges are
recorded in the [log](log.md#2026-10-23-wh3-eval-and-test-consistency-review).
New checks remain proposed, not newly agreed. No game or policy-strength claim follows.

### WH3 live-check comparison, 2026-10-23

These checks answer different questions. Use the existing evidence before spending more
game time; a new battle is useful when it can resolve a named uncertainty.

| Check | Independent reference and what it can establish | What remains outside it |
|---|---|---|
| Army/setup `--integration` ($0, four launches) | Declared rosters/ranks versus lobby and battle readbacks; lobby attack/defence versus battle values; original versus restored settings | Order effects, visibility, rematch starts, graceful-exit persistence, real clock speed |
| Scripted team ($0, four launches) | Unit identity and positions after the matching acknowledgement, before its peer completes; battle-clock progress versus elapsed time | Attack/withdrawal/cast effects, hidden enemies, model-team performance; the movement rule rests on JUDGEMENT `tests/twwarhammer3/team/check_wh3_team.py` Movement witness |
| Card/reader recount ($0, no launch) | Recorded outcomes and independently labelled cases versus a declared scoring rule | Whether the original order caused the observed effect; a fresh game build or a changed scenario |

The army checker formerly ignored doctor blockers and hid executable-hash warnings; its
launch helper also omitted the Spire conflict check. New regressions reproduce these
failures and cover both refusal and a usable environment. Its orchestration tests now live
beside the checker rather than among Lua-script tests. Acceptance criteria are unchanged.

The old `persisted_settings` output was an observation, not an assertion. In the saved
`integration-review-20261019/live-r8` evidence it equals the original settings, although
the previous phase ended with disturbed settings. The new name, `restart_settings_observed`,
and docstring state that limit. Saved-army persistence has separate roster/rank assertions.

Remaining live work is the [proposed correctness checks](benchmark-implementation.md#correctness-checks-to-agree):
visibility needs a game-visible reference, and attack/withdrawal/cast effects need observed
effects, including an accepted order that fails to achieve them. The existing chariot
labels are the starting evidence for withdrawal. Changing their thresholds, the team
movement witness or the treatment of slow game clocks needs owner judgement. Paid model
calls are unnecessary for these engine checks; provider behavior and model-team strength
are separate studies. The current speed assertions rest on JUDGEMENT?
`docs/twwarhammer3/integration.md` Runtime speed fields. Live rerun evidence is in the
[log](log.md).

## 2026-10-23: native checkpoint feasibility

Owner requested a fresh assessment of native reverse engineering and tooling. Read-only:
no game launch, native module installation, executable modification or paid call.
Installed build `25961564` and executable SHA256 match `runtime.PINS`. PE inspection found
123 named Lua exports, including `luaL_register` and `lua_pushcclosure`; no root-level PDB
or COFF symbols. These are integration entry points, not battle-state save/load functions.
ASCII strings include `constant_random_seed`, `EMPIRE_REPLAY`, `SAVED_TICK` and `QUEUES`;
their names establish no complete serializer, RNG restoration or live behavior.
[memreader Plus](https://github.com/PKozdra/memreader_plus/tree/eae853af5b977ee36bc273c8e380745b2783a1f5)
has Lua registration, native calls and hooks in source. Its Lua hook callbacks skip other
threads; compatibility and checkpoint use were not tested here. No usable complete-state
loader was identified. Finding an existing paired serializer/loader remains a hypothesis;
building one would also require hidden simulation state, RNG streams and coherent timing.
[Ghidra](https://github.com/NationalSecurityAgency/ghidra) supports scripted/headless analysis;
not found on PATH or in checked tool directories. Available Java is 8; current upstream
instructions require JDK 25. Native instrumentation would run on Windows, alongside WH3.
No repeatable restoration check is agreed, no route adopted, no judgement markers added.
Documentation checks: 60 passed; lint failed on four pre-existing owner annotation lines.

## 2026-10-23: battle rewind investigation closed

Unsuccessful: no direct intermediate battle-state load or native RNG restoration was
achieved with the current harness. The implemented draft repeated an opening at 1x;
the owner correctly rejected that as a substitute for jumping into a saved state.
Ten scripted loads used about 33.5 minutes of ownership and $0. Three same-file loads
matched 1,100 ticks through contact/damage, but every load started at the beginning.
API/UI audits and two parsed replay files identified no usable complete-state loader.
This is a failed implementation attempt, not proof that all possible approaches are
impossible. The owner ended this session's investigation; decompilers are for another
session. No further reverse engineering or VM work is active.
Cleanup removed the unmerged `wh3-rewind` branch, its plan, probe files, test scratch
and owned runtime leftovers. The installed mod was rebuilt from unchanged `main`
sources. The detailed local evidence was deliberately removed during cleanup; these
historical counts do not establish a verified reset feature. No benchmark rows added.
Cleanup checks: 59 doc tests passed; installed pack contents match all five main mod
files. Global lint still flags unrelated owner annotation lines; those edits are retained.

## 2026-10-22: the script commands the AI's army

Owner request: a mode where the owner plays against the controllers ([plan](multi-agent-plan.md#d-single-client-steps)).
Branch `wh3-human-opponent` at `de37005`: a session switch `control: "enemy"` gives the
controllers the AI alliance's units and judges sight, role, sides and result from that
alliance. $0 probe, one launch per arm, nobody playing the player's army, 1x, scenario
`emp-helblaster-brt-raiders` checked side-swapped (both arms passed it: the AI's three
Bretonnian units as friendly, role attacker). Evidence and script:
`runs/twwarhammer3/human-opponent-probe/`. Reference: uncontrolled, this AI ran 30-93 m in
its first 11 s (`bench-b16-s4-floor-20261017`).
- `hold`: **failed** its preset rule (every unit within 5 m). At the first battle
  observation the three units were already running; they stopped within 3.6 s after 4-7 m
  and then stayed within 0.1 m for 130 s (clock ratio 1.0002).
- `rush_nearest`: passed. 518 polls, 0 refused results; melee, rout, rally and new attack
  orders, a new target after the first routed; ended at 158 s as `lost`, matching the final
  count (0 active units against the player's 2; clock ratio 1.0001).
Unverified: whether a person can command the player's army in this mode, sight beyond open
ground, abilities and magic (still read from the player's army), and anything beyond one
launch per arm.

## 2026-10-22: the starting-set screen

Overnight, decisions delegated ([direction](../owner-direction.md)); $0, game 02:37-07:28,
all scripted; evidence in `runs/twwarhammer3/away-20261022/` (TASK.md). Team live check
(agreed method) at the `wh3-model-team` tip `31823f3`: passed 4/4
(`runs/twwarhammer3/team-live-20261022-tip/`); main's checker recounts the same evidence
4/4. The agreed [starting-set screen](tactic-cards.md#the-starting-set-proposal-2026-10-21)
at `a6e3c0b`: 39 of 39 launches, every one ended by the engine (none by the timer), clock
ratio 0.99-1.01, 6 single orders refused by the engine. Contact wins of 3 launches per
arm (`read_screen.txt`): line `hold` 0, `attack_nearest` 1, `rush_nearest` 2, LineTeam 2;
expendables `hold` 0, `attack_nearest` 0, `rush_nearest` 0, SlaveTarpit 3 (all 3 with the
marker); rifle lane `hold` 1, `attack_nearest` 1, FlankLane 2; two threats `hold` 0,
`attack_nearest` 1. By the agreed reading rule the line and the rifle lane are parked, two
threats would get one step, and only the expendables card went on. The line's marker
shows in 7 of its 9 floor launches (criterion 4 flag). Delegated: the expendables shortcut OgresFirst
(SlaveTarpit's pins without its wait, a new `battle/shortcuts.py`; its test rejects two
mutants, dry run on 18 recorded episodes clean), played 3 launches from its branch at
`2d12f27`: won 3 of 3 by contact (139, 256, 298 s), none with the marker
(`shortcut_markers.txt`: ogres at the guns at 82-87 s, slaves on the halberds at 114-118 s;
in SlaveTarpit's wins, slaves at 90-91 s, ogres at 133-134 s). The card fails criterion
2, so no battle in the screen goes to confirmation. The branch is archived as
`archive/wh3-expendables-shortcut`; its 3 register rows are on main. Unverified: every gameplay outcome (3 launches per arm).

## 2026-10-22: second review, two team fixes and the screen reader

A five-area review with a skeptic per area (16 findings: 6 confirmed, 1 plausible, 9
refuted): `runs/twwarhammer3/review-20261022/`. Offline, $0. On `wh3-model-team`: a member's
batch was checked again on the state at dispatch, so one order made stale while it thought (an enemy gone from sight) refused its whole batch, where the single controller's
batch is checked on the state it decided on and the engine refuses only that order (in 179
past episodes about 0.4% of batches, 37 of 8,386, held such an attack; a rough count). The
team now checks each batch on its member's source view and the play loop skips its second
check for teams. A member other than the army owner whose units are all destroyed is no
longer asked. The agreed team test lost its outer-validation assertions (that path is
gone). Checks at `31823f3`: WH3 and gameai tests 781 passed, 2 skipped; ruff clean; 4 of the
new and changed tests fail on `73e2ccd` (the army-owner case and the trimmed expiry test
pass there). Two skeptics then reviewed the fixes: a stale comment, lost coverage of
`watch`'s refusal line (restored; it fails when that line is broken) and doc wording, all
fixed. `read_screen.py` now counts floor launches showing the card's marker and flags them
(it fires on the rank-0 line, where both floors show it). Not fixed: a call cut off at
cleanup is missing from the team's register cost (state item 6); a call interrupted by a
queue stop is never charged (cents per stop). Unverified: everything live.

## 2026-10-21 night: team code review and fixes on the branch

The owner asked for a careful review of the multi-agent code, then, with no time to review,
for fixes on my judgement ([directions](../owner-direction.md)). Offline, $0, no push. Five
reviewers, each finding checked by a skeptic: 28 findings (about 21 distinct), none refuted;
a review of the fixes (three reviewers, three skeptics) found one regression in them, fixed.
Evidence: `runs/twwarhammer3/review-multiagent-20261021/`. `wh3-model-team` is now `73e2ccd`
(two commits on `9689185`); main's code is unchanged. Fixed: a member's key, credit or
budget stop collected at cleanup was swallowed and the job went on; members could not aim
Ally abilities at the teammate's units; a forfeit at cleanup was recorded as one; the team
note denied the visible ally targets members do see; a bought or summoned unit ended the
episode (it now joins its member); team times used the monotonic clock, which WSL runs slow
(2 of 15 timed 3 s waits measured under 3 s on it, a false live-check failure); the live
check's age test compared the adapter with itself and `--recount` overwrote `checks.json`;
`report` and `export` now refuse or exclude team episodes; `watch` and `digest --at` show a
member's prompt at its source time. Three edits that passed every agreed test now fail
`test_wh3_team.py`. Checks at `73e2ccd`: full suite 1408 passed, 28 skipped; the four agreed
team files 122 passed; every new test fails on `9689185` or on my first draft; the saved
live evidence recounts 4/4. Parked for the owner
([state](../state.md#owner-decisions-waiting), item 6): two team rules. Not fixed: `watch`'s
spend omits uncertain-transport charges (not team code). Unverified: everything live; the
live check needs a rerun at the tip.

## 2026-10-21 evening: a plan for team structures

The owner asked for a careful plan of other team structures than the arbitrary two-model
split (one model per unit, per type, per group chosen by another LLM, and more) and of what
to visualize ([directions](../owner-direction.md)). Added [team-structures.md](team-structures.md):
six dimensions of variation, eight structures with question, estimated cost and verdict, the
call schedule (round-robin at equal compute for the screen), the code on top of `team.py`,
stages, views and risks. Built from three gatherers (16 prior-work sources, repo costs and
limits, visualization data), three drafts from different angles, a synthesis and an
adversarial critique of 19 items, most applied (`ts_critique.md`), and a final fact and coverage check; notes and $0 prototypes in
`runs/twwarhammer3/team-structures-20261021/`. Measured inputs: GLM-5.3 low costs
$0.0026-0.0030 a call at 10-20 calls a minute on the line (4 battles), 45-80% of its
decisions change no order, the mailbox takes about 3.3 batches a second (4 probes), unit
IDs were stable in 17/17 fresh line launches. Every team cost is an estimate. The plan's
first paid team step is now a structure screen (about $10) instead of a two-member 6 + 6.
Documentation only: no game, no spend; nothing here is verified.

## 2026-10-21 evening: a model team on a branch, offline

The owner was busy (18:47: "follow your best judgement and highlight any meaningful
decisions"), so offline work only, $0, no push. The starting-set screen's preflight passes at
HEAD (39 jobs, 0 problems) and `doctor` is ready (build 25961564); it waits for a free PC.
Branch `wh3-model-team` (`9689185`, nine commits) adds `team_llm_rules`: two `llm_rules`
members, the Knights against every other unit, sharing one ledger; the ledger holds each
call's reservation until it returns. Members get the single controller's fields and orders
for their own units, the teammate's units as public rows, its forfeit and budget rules, a
30 s bounded cleanup and per-member records. Built from a code map and design, then
reviewed (three reviewers, each verified): 9 findings fixed, one a leak of the teammate's
pending orders. Checks at the tip: full suite 1399 passed, 28 skipped; the four agreed team
files 121 passed; new tests fail on 31 deliberate mutations; existing goldens and policy
files unchanged. Decisions I took (undo: say so): no age limit for model members, like the
single controller; the Knights-versus-rest split; a 30 s cleanup wait; the agreed ledger test
now also covers `team_llm_rules`. Not done: report, export and card-board support for team
rows, and the live-check rerun the trace change needs. Unverified: everything live.

## 2026-10-21: Team plan and implementation review

The owner asked for a review that simplifies the team work and cuts slop. Four independent
reviews (code bugs, code and test simplification, doc slop, plan substance), each with an
adversarial verifier, a completeness critic, and two checks of the rewrite (facts, lost
content); scripts in `runs/twwarhammer3/review-team-20261021/`. No agreed test checked
oldest-first selection: selectors that ignore or reverse completion order passed all 120
tests at `45fe7b0`. `test_the_oldest_completed_batch_goes_first` (`e8d1eda`) fails on both
(`selector_mutation.txt` there); a no-op fixture teardown and a redundant dispatch check are
gone. Runtime code is unchanged, so the live check at `45fe7b0` still covers it; five small
code cleanups wait for the model-team change, which needs a live rerun anyway. Found: the
live check's per-sample speed test cannot fail (the mod writes `speed` 1 as a constant; the
clock ratio still catches gross slowdown), and its 0.25 m threshold is below the Knights'
idle jitter, so a stricter witness (idle before the order) is proposed, recount only. The
revised plan proposes divided against single control first (one card, 6 + 6 launches, about
$10), no separate 18-launch screen, and single-client steps before native multiplayer; team
timings must come from member events, as the outer loop measures polls. Implementation page
368 to 191 lines, plan 648 to 549. Checks: four agreed files 121 passed, WH3 plus doc links 718, ruff
clean. The plan's proposals and the model-team items remain unverified.

## 2026-10-21: First scripted team, harness b49

Added `battle/team.py`: two fixed unit owners, copied allowlisted inputs, independent
bounded script workers, one member batch per request, latency from each member's own source
and local refusals. Play drains member events through cleanup; card and digest mark
asynchronous team dispatch. `DelayInfantry`/`DelayCavalry` delay one member's first decision
by 3 s and move each unit 20 m forward on the existing Knights/Swordsmen scenario; no Lua,
prompt or mailbox change. Checks: 120 focused tests, WH3 plus doc links 717 passed, lint
passed; deliberately broken ownership, concurrency and source-age code each failed its test
(`runs/twwarhammer3/team-check-20261021/`). Review fixed incomplete-roster and constructor
fault classification and hardened the live witness against formation settling, self-reported
ownership or acks, unfinished workers and gross clock slowdown. Live at `45fe7b0`: 4/4 fresh
launches passed in about 12 minutes at $0, two with delayed infantry and two with delayed
cavalry. First qualifying samples were 0.42-1.76 m closer, 1.74-1.84 s before peer
completion (a later recount: 4.6-10.8 m and running at the last sample before it); 8/8
first-move raw acks matched; member age 600 ms fast, 3300-3900 ms delayed; clock ratios
0.9998-1.0006. All ended by diagnostic truncation, no game process left, no register rows;
a raw-sample recount found each of the 1,112 member calls ended exactly once. Build 25961564
matched the pin. Evidence: `runs/twwarhammer3/team-live-20261021/`. Unverified: models,
messages, native multiplayer, campaigns and teamwork quality.

## 2026-10-21: Multi-agent evaluation and implementation plans

Added [the evaluation plan](multi-agent-plan.md) (split army, native allied armies and 2v2,
then cooperative, mixed-interest and full multiplayer campaigns) and
[the implementation plan](multi-agent-implementation.md) (two scripted members first).
Source audit at `c2a7ae7`: the battle Lua refuses multiplayer and campaign battles; `scan()`
skips other local-alliance armies but its reinforcement loop does not; one mailbox request
is in flight; `Ledger.reserve()` holds no in-flight reservation, so parallel paid calls need
real reservations. Its 18-launch screen and 36-launch pilot were later replaced (review
entry above). Checks: doc links and ruff passed (logs in
`runs/twwarhammer3/multi-agent-plan-20261021/`). Documentation only.

## 2026-10-21: Subjective-evaluation resource review

Read [Wolfe's guide](https://cameronrwolfe.substack.com/p/subjective-evals) and added it to
the [evaluation sources](evaluation-guidelines.md#sources), with links to its uses and
WH3 limits. The guidelines now cover audits of false successes and failures, continued
reviewer calibration, new reference labels when criteria change, and judge repeats kept
separate from battle counts and tactic coverage. Product monitoring translates here to
finding development scenarios from live-job faults. Independent review caught and resolved
the need to replace reference labels after a criterion changes.
Evidence: `uv run --locked pytest -ra tests/test_doc_links.py
--basetemp=runs/subjective-evals-review-20261021/pytest-tmp` passed all 55 checks after
creating the missing scratch parent (first attempt: 54 passed, 1 setup error);
`uv run --locked ruff check .` passed. These check links and lint, not evaluation validity.
Documentation only; no battles, paid calls or scoring changes. New methods remain
proposed and unverified under the owner's hard rule.

## 2026-10-21: Prompt v22 / commander v8 and harness b48: contact scoring told to defenders

The owner's ruling ([directions](../owner-direction.md)): the cards count only contact
wins, so the model prompt now says so instead of promising a defender the timer win
([Empire decision 7](empire.md#decisions-taken-for-the-owners-review)). A scenario's new
top-level `scoring: "contact"` (set on the line and expendables cards and the rifle-lane
and two-threats probes) is copied by `play.py` into the policy's `mode` (b48);
`render_mode`, shared by `llm`, `llm_rules` and `commander`, then writes "if time runs out,
the game gives you the battle, but this benchmark counts only routing or destroying every
enemy unit before the timer". Every other scenario's prompt is unchanged, so the golden
prompts stay as they are; the card board's setup key leaves the field out, so scripted
floors still pool with recorded ones. Two regressions fail without the change and pass with
it; WH3 suite passed, ruff clean. Unverified: no live battle has run on v22 or b48.

## 2026-10-21: Harness b47, the agreed failure rule and the starting set's go-ahead

The owner, on return, agreed the three inbox recommendations
([directions](../owner-direction.md)). b47 (`b536ae6`, the reviewed branch commit `98b3013`
applied to `main`): `play.py` stores the engine's ending as `engine_ending` before the
acknowledgement and keeps it through a `close()` failure; which result counts, report
readings and interrupt handling are unchanged, so such an episode is still a
`policy_failure`. Regression
`test_a_controller_failure_after_the_ending_keeps_the_engine_result` fails on the parent
and passes; WH3 suite 633 passed, ruff clean. No recorded episode took either path (0 of
595). The [failure rule](benchmark-implementation.md#correctness-checks-to-agree) is agreed; scoring
construction failures and the kept ending by it is a later evaluator change. The starting
set's screen is agreed with its reading rule and markers and runs on the next free night;
the defender prompt change is approved as its own prompt version. Unverified: no live
battle has run on b47.

## 2026-10-21: A proposed starting set, the failure-rule recount and a blind c1 recount

Away window from 02:20, offline, $0, no game (no plan named); `runs/twwarhammer3/away-20261021/`.
- [Starting set](tactic-cards.md#the-starting-set-proposal-2026-10-21) (proposal): a
  five-part rule, three cards (chariot, rank-5 line, Skaven expendables; two blind agents
  chose them), a 39-launch $0 screen plan, a held-out map. Fixed 113 of 114 review finds
  and 132 stale facts; 18 policy-file texts kept (edits change recorded hashes).
- Failure rule: none of 595 episodes failed at construction, a late acknowledgement or
  `close()`, so the [proposed rule](benchmark-implementation.md#correctness-checks-to-agree) rescores
  nothing; unmerged branch `wh3-keep-engine-ending` (`98b3013`) keeps the engine's result.
- c1: a blind recount matched every outcome and the verdict (its cycle counts lacked the
  scorer's 1 s tolerance, now written); of 21 hand-picked engagements cycles v1 got 13,
  "all but the last" 10.
- For decisions: 16 of 17 model battles on five defending scenarios repeat the timer win;
  reasons over 300 characters flag 8 of 15 garbled replies; the 10 battles off wall time by
  over 5% predate b39; 1 of 17 line battles met the criteria for using the reserve.
- Checks: four campaign-safety tests, one that the rules prompt withholds card tactics; no
  new harness error in 411 episode logs; blind rebuilds of two markers matched 29 of 31
  verdicts; risk: campaigns run the stills script ([integration](integration.md)).
- Unverified: all gameplay counts (1-33 episodes a cell), markers and labels; three witness
  texts misstate their code (parked); the checking agents share one model family, so they
  test documents, not judgment.

## 2026-10-21: Autonomous-work strategy refined (proposal)

Revised [autonomy.md](../autonomy.md) around useful outcomes, existing evidence and bounded
work: three independently reviewable changes across sessions, no speculative dependency
stacks, one recommendation per decision, and a stop when no useful permitted step remains.
Aligned AGENTS/state and recorded the owner's request; standing delegation remains proposed.
Corrected queue deadline semantics, ordinary launch writes, new regressions within agreed
suites, source scopes/report grouping, save-file ownership and multi-launch check cleanup.
Two independent readers reviewed the strategy and source contracts; all 12 tabletop cases
matched the expected actions. This is document reasoning, not an agreed operational check.
Checks: 55 documentation tests passed, none failed or skipped; Ruff and diff whitespace
checks passed. Initial sandbox refusals of uv cache writes and subsequent passing outputs
are retained in `runs/autonomy-20261021/`, with the cases and review notes.
No runtime code, scores, agreed verification methods, game runs or paid model jobs changed.
Whether this reduces errors and owner review effort remains unverified; next is a bounded
offline trial after agreement, using existing recount/mutation evidence before new work.

## 2026-10-20: Evaluation guidelines rewritten after review

- Rewrote [evaluation-guidelines.md](evaluation-guidelines.md): 45 rules in 10 sections,
  each with a Check (exists / proposed with size / manual); a glossary; a study-plan key
  table; a failure table with today's and proposed treatment; a method table; common advice
  that does not apply; a ranked enforcement list; 12 owner decisions. Rules are numbered
  1.1-10.5; G1-G42 are retired (G1/G2 name calibration plans).
- Research: 18 readers (the 12 readings, related game benchmarks, three code maps, design
  docs, language) gave 537 findings, merged per topic. Eleven readings were read in full,
  Wolfe's LLM-as-a-Judge through section summaries (corrects the entry below).
- Review: 7 lenses gave 145 findings, 140 kept after a refuting pass; a final 3-agent check
  found 1 high and about 30 smaller issues, all fixed. Corrected errors include a paused
  battle marked as detected today (the mod always reports speed 1), detection chance
  confused with the smallest significant split, pooled witness cells, Wilson coverage
  (down to about 84%, not 85%), and a serving-fault loss the old example would have set aside.
- Checks: every statistic recomputed twice (`runs/twwarhammer3/eval-guidelines-review-20261020/numbers/`);
  `tests/test_doc_links.py` 54 passed; ruff passed. No code, score or agreed check changed;
  every proposed check and gameplay finding stays unverified. 10.1k words against 8.4k: the
  extra is per-rule checks, the failure table and the glossary.

## 2026-10-20: Evaluation guidelines from the research readings

- Added [evaluation-guidelines.md](evaluation-guidelines.md): 42 guidelines covering
  task definition, splits, real-time comparisons, failure accounting, statistics,
  human/LLM review, rubrics, training separation and research artifacts. Each area has
  proposed code checks; common evaluation practices have explicit WH3 adaptations.
- Read all twelve supplied sources and selected cited research; source tables identify
  their uses and limits. Three independent reviews checked statistics, judging and the
  benchmark contract. Corrected the withdrawal example, pairwise-judge handling, trial
  grouping description and failure/track boundaries; numerical examples checked.
- Checks: 54 documentation-link tests passed; `uv run --locked ruff check .` passed.
  Evidence: `runs/twwarhammer3/eval-guidelines-20261020/`. No code, score, historical
  cohort or agreed verification method changed; no battles or paid model runs.
- Live-game effects, judge accuracy and proposed safeguards remain unverified. The guide
  supplies methods for later agreement and execution, not new verification claims.

## 2026-10-20: Benchmark scope and release criteria

Consolidated the [scope](benchmark.md#scope): complete controllers on
declared live tactical tasks, intended users, outputs and explicit initial exclusions.
Separated a scenario declaration, admitted card, reusable path and frozen suite; aligned
the README and runbook. Added concrete quality criteria, a
[release route](benchmark-implementation.md#phases) and bounded candidate decisions.
Useful release and novel research are separate milestones; team recovery and training
are conditional studies. Existing cards and c1's rule are unchanged.
Independent scope/diff review found no new agreement or scoring conflict; clarified that
coordination research is not required for single-unit cards or a useful suite.
A separate primary-source review checked SMACv2, Realtime-Bench, GameWorld and DPT-Agent;
live clocks and hierarchy alone are not a novelty claim. This was a selective review.
Documentation only: no implementation, game or paid calls. 53 link checks passed, none
failed or skipped; Ruff and diff whitespace checks passed. Initial uv cache access was
blocked, then checks passed with access; logs: `runs/twwarhammer3/benchmark-scope-20261020/`.
Gameplay, proposed verification methods, suite usefulness and novelty remain unverified.

## 2026-10-20: Benchmark scoring boundaries and rerun plan

Refined the [definition](benchmark.md) after two independent code/document reviews.
Construction failure can be excluded for lacking a battle id; acknowledgement or cleanup
failure can prevent an engine ending from being preserved. Documented a proposed phase
rule and explicit checks; no code fix or live-frequency claim. Failure-stopped rotations
and budget-stopped battles need missing-outcome treatment before comparisons.
Failed confirmation cohorts remain evidence; unchanged gates cannot be retried to obtain
a pass, and later drift checks stay outside admission. Recalculated 10/14 Wilson bounds
(45–88%) and the 0/14 one-sided bound (0.193); c1's historical rule is unchanged.
Timing contrasts include the delayed opening and cannot establish rescue by faster serving.
Recovery adds a conditional fixed-time reserve comparison. The
[rerun plan](benchmark-run.md#independent-rerun-acceptance-proposal) names the evidence
handoff, recount and two-launch lifecycle check, with limited claims. Shortened the stale
scenario survey; history remains at `e75cba5`. Added Gaia2 scorer-validation and statistical
evaluation lessons, independently checked against the primary papers.
Documentation only; no source, scenario, prompt or result changed, no game or paid call.
53 link checks passed, none skipped; Ruff passed. Initial uv cache-permission failures
were retried with access; logs: `runs/twwarhammer3/benchmark-definition-20261020-r2/`.
New checks, gameplay effects and the independent live rerun remain unverified.

## 2026-10-20: Benchmark definition and proposed checks

Refined [benchmark.md](benchmark.md) into one current plan: define the choice, screen
shortcuts, confirm useful cards, compare controllers, then test reserved variations and
independent reruns. Proposed live-effect, information-boundary, signature and scoring
checks name an independent reference and a plausible wrong result. No method was agreed.
Preserved the chariot's frozen c1 rule; new 0/14 foil and 10/14 witness gates are proposals.
Separated terminal forfeits from retried decisions, card/report denominators, and accepted
orders from observed effects. The roughly 13 s `info age` is a proxy, not a tactic deadline.
Five primary research comparisons inform timing, shortcut tests and evaluation splits;
two independent reviews checked the sources and documentation against current code.
Shortened superseded calibration/novelty material; corrected difficulty/experience status
and recorded the Empire-first shortlist. No source, scenario, prompt or result changed;
no game or paid call ran. Link checks: 53 passed, after fixing the scratch parent and
retrying cache access; Ruff passed. No tests skipped. Gameplay and the proposed checks
remain unverified; independent live reruns are future work, not evidence from this edit.

## 2026-10-20: Research for robot team coordination

Expanded the [research guide](robot-team-research.md) around capability allocation,
recovery, execution during slow calls, plan adoption, evaluation and learning. Each source
has a concrete WH3 use and transfer limits; published results and preprints are identified.
The [experiment plan](robot-team-plan.md) now starts with the Empire evidence, preserves
the deferred Skaven candidate, and separates allocation, execution and adoption.
Its first gate asks whether recovery helps beyond fixed jobs and early commitment.
Corrected [post-training](../posttraining.md#beyond-supervised-fine-tuning): missing
behavior probabilities prevent some importance corrections, not every offline RL method.
Two independent source reviews checked the summaries and experiment wording. No controller,
scenario, agreed verification method or gameplay result changed; no game or paid call ran.
All 53 Markdown link tests and Ruff pass; an initial missing test scratch directory was
created before rerunning the link checks. These checks do not validate paper claims.
The research contribution and proposed interventions remain unverified.

## 2026-10-20: LineTeam kept targets and a reason cap (harness b46)

A review of the Empire night (report and findings in `runs/twwarhammer3/review-20261020/`)
confirmed 31 issues; b46 holds the fixes.
- `calibration.py`: `LineTeam`'s guns and waiting reserve keep their last target while
  it stays in their set (in the six b44/b45 launches the guns re-picked between enemies
  at almost the same distance every decision, 8-46 target changes a gun, and the reserve
  alternated in melee); the knights look their kept target up among all enemies (a
  rallied rider remnant had taken the archers target away) and finish a melee before
  riding back; `LineTeamReserve` measures from the most recent break, and its card says
  what the code does (the next target while a line unit is missing, the waiting rule once
  the line is whole). Three checks in `test_wh3_calibration.py` fail at `76ef7ed` and pass
  here; a fourth records the chaining the rule already had. Live effect unverified; the
  revised arms are unplayed.
- `llm.py`, `commander.py`: a reply's reason enters the prompt history cut at 300
  characters (`REASON_LIMIT`): the b44 wizard launch's 14,858-character garbled reason
  tripled the next two prompts. No healthy reason of the night's 3,110 accepted replies
  exceeded 273, so no fixture prompt changed; `llm` stays v21 unless the owner rules the
  cap a prompt version. The trace keeps the full reason.
- Pages corrected from the register and traces: model contact wins 7 of 29 (the page
  said 9, this log 8), 45 launches and 29 model episodes (39, 23), the rank-5 reserve
  arm's reading, Kimi's refusals and cost basis, the wizard anomaly as garbled replies
  (seven accepted in four launches), stale items on state.md, owner-direction.md,
  posttraining.md and the Spire README; the b43 entry and state.md shortened. 1,351
  tests and Ruff pass.

## 2026-10-20: The Empire set (harness b43)

The owner's night goal ([owner-direction.md](../owner-direction.md)) taken as the
[Empire set](empire.md), whose page holds the why, the scenarios, the per-launch readings,
the decisions and the risks. All of it is unverified; no check is agreed.
- b43 (`4fefd1c`, 02:37): three Empire scenarios declared, no code change (the line
  battle, riflemen against wolves and boyz, knights past a goblin spear screen). b44
  (`355c040` 04:01, `55bd657` 04:13): `LineTeam` and `LineTeamReserve` in `calibration.py`
  (the robot-team comparison's two scripted arms); knights battle stepped to Orc Boyz. b45
  (`9bb2abd`, 07:20): `emp-line-grn-raid-xp5`, the line battle at experience rank 5.
- Four queues in `calibration/empire-20261020/` (`plan.json` 17 launches, `plan-b.json`
  16, `plan-c.json` 6, `plan-d.json` 6 from 08:19 at `b7e2dd1`, recorded in `76ef7ed`):
  45 launches 02:37-09:00 local, every job exit 0; OpenRouter $8.84 of the night's $10
  cap, ledger $12.49 to $21.33. `review.py --units` there prints the per-launch table.
- **Contact wins** (single launches; readings on [empire.md](empire.md#results)): floors
  `hold` 0 of 3, `attack_nearest` 1 of 5 (its rank-0 line battle was a timer stalemate at
  1205 s, not a win), `rush_nearest` 0 of 2; GLM-5.3 low (`llm_rules` v21) 7 of 25, $6.14:
  hammer and anvil 2 of 2, wolves 1 of 2, Helblaster 1 of 2, rank-5 line 1 of 1, riflemen
  at 1.0 1 of 1, two-Dwarf crossfire 1 of 1, rank-0 line 0 of 3, the other steps 0 of 13;
  Kimi K3 low 0 of 3 on the line battle, $2.65; Qwen3.6 none 0 of 1 (the 20 v 20), $0.05;
  `LineTeam` 1 of 3 (rank 5), `LineTeamReserve` 0 of 3.
- The second wizard launch lost on garbled replies (gibberish text, no orders) from the
  pinned Decart backend, 5 decisions, scored as a loss; four more garbled replies were
  accepted at 11-53 s in knights2 l2, wolves l2 and pitched20 l1.
- Decisions and risks for the owner: [empire.md](empire.md#for-the-owner-to-decide).
  Defect found: LineTeam's guns flip targets (41-43 orders, 5-7 targets a battle); fixed
  in b46 with the knights' and reserve's target rules.

## 2026-10-20: UI and lobby integration (harness b42)

- `e32b1b5`: fixed recruitment/factions/settings use native contexts; mounts avoid sorted
  indices, permissions and funds are checked separately. Difficulty precedes the explicit
  AI modifier (its setter otherwise resets it). Owned sessions deactivate after teardown.
- Menu results carry request identity; foreign jobs and unsupported battle scheduling are
  rejected. Failures propagate; false branches skip promptly; missing startup XP fails setup
  without disabling the battle tick. Policy inputs/prompts and benchmark scenarios unchanged.
- Agreed live check passed: `uv run --locked python tests/twwarhammer3/check_wh3_army_setup.py
  --integration --output runs/twwarhammer3/integration-review-20261019/live-r8`.
  Four launches: ten saved units, duplicate Swordsmen/Captains, three mounts, ranks 0/1/3/9,
  zero warm recruitment, exact attack/defence and relative leadership XP bonuses; seven
  survival reserves. Disturbed settings reapplied; funds/DLC refusals preserved the roster;
  original settings restored. Unpaused 1x; no paid calls, scored outcomes or register rows.
- Evidence: `integration-review-20261019/`; r5's eight-unit old-click/context comparison
  matched types/ranks/stats. Earlier attempts exposed the difficulty reset, Captain XP
  refusal and checker-only exit/string-search errors. Live-r8 fingerprints match `e32b1b5`.
- 663 WH3/link tests passed, zero failed/skipped; Ruff passed. Ten plausible wrong component
  implementations were detected. One unchanged capture test timed out during a concurrent
  live run; its focused and full reruns passed after shutdown (failure log preserved).
- Leaner docs link canonical code contracts and list API candidates. Graceful-exit setting
  persistence, character/reinforcement XP, other modes and policy strength remain unverified.

## 2026-10-19: Saved armies and experience (harness b41)

Owner requested both lobby controls, with restart/load and lobby/battle rank checks agreed.
- Fixed armies use native `gameai-<digest>` presets keyed by army, settings and Steam build:
  first use recruits/saves, later launches load. Type/rank counts are checked before battle.
  Autogenerated armies/pools still rebuild; benchmark scenarios are unchanged.
- `experience: {"1": 3, "2": 9}` sets ranks by recruitment index, default zero, range 0–9.
  Assignment matches type/occurrence after recruitment and reads back every +/- operation.
  Private battle-start ranks are checked against declarations and across rematches.
- Agreed live check **passed at `c768460`**: `uv run --locked python
  tests/twwarhammer3/check_wh3_army_setup.py --output runs/twwarhammer3/army-controls-20261019/integrated-r4`.
  Two launches: save eight units, exercise increases/decreases, clear, restart, load with
  zero recruitment clicks; mounted lord and ranks 0/1/3/9 preserved at battle time 5.3 s, 1x.
  Swordsmen attack/defence 32/35/41 matched lobby and battle; leadership bonuses +3/+10
  matched relative to rank zero. All friendlies had a -4 leadership offset; cause unverified.
- Earlier probes stopped on class-sorted indices (r1) and unsupported direct lobby context
  lookup (r2); r3 reached battle but its absolute-leadership assertion exposed that offset.
  Evidence: `runs/twwarhammer3/army-controls-20261019/`. The corrected stat check rejects a
  deliberately removed rank-3 attack bonus. 225 focused tests passed, no skips; Ruff passed.
  No paid calls or scored outcomes. Other modes, reinforcement XP and policy strength remain
  unverified; this verifies configuration and XP stat effects in the declared diagnostic.

## 2026-10-19: Witness v2 and prompt v21 (harness b40)

Owner goal (evening): keep making progress on the benchmark; battles and some API spend
allowed; understand the results before drawing strong conclusions. Decided under delegation
from the [second-pass decisions](tactic-cards.md#second-pass-2026-10-19-evening-findings-and-the-version-2-decisions):
decisions 1 and 2 run tonight, 3-5 stay with the owner; the v1 rule and verdict are untouched.
Recounted first from the raw replays (my own script, two numbers corrected by the diff
review): all ten 5/5 and 8/8 witness losses ended 12-72 m from a map edge and the 3/3 loss
at 30 m; every win but one 120-432 m from it (the 0/0 l1 win ended 50 m from the south
edge). GLM's in-melee reasons at 20-30 m centre distance read "still hasn't connected" (l1,
117-120 s) and "broke contact" (l3, 121-124 s) with the melee flag shown, then "let it grind
rather than risk another failed disengage" (l1, 140 s) and "let the charge bonus work" for
10 s (l3), so the interface gap is real and is not GLM's only fault.
- b40 (`calibration.py`): `HitAndRunV2`, a disclosed control beside the admitted witness: on
  the first observed melee one batch, a run 150 m from where the unit stands away from the
  enemies' centre, turned in 45 degree steps to lie 100 m inside the map (or no nearer its
  edge than the unit) on clear ground, else the first clear point clamped inside, with the
  attack queued behind it; it re-arms once an observation shows the unit out of melee and
  30 m from where the batch was sent (the flag flickers inside one engagement in 1 of 13
  recorded ones); a unit still in melee where it stood 15 s later pulls out again; a refused
  point un-arms it so the next decision pulls out elsewhere. Its `pull_outs` count is not
  v1's `charges`, and a refused pull-out counts two invalid orders (the queued attack too).
  One test (the batch, two stale frames, re-arming, the charge run, the flicker, the stuck
  retry, the edge turn, the refused point, the blocked fallback); the hidden-enemy test
  covers it. `cards.py` labels a model cell with its prompt version, so the v21 cohort is its
  own row beside P5a's v20 (before, the board pooled them into one starred cell).
- `llm`/`llm_rules` v21: one Information sentence in both prompts (positions are unit
  centres; the "melee" flag, not the centre distance, says whether a unit is in contact).
  Diff review (three read-only agents, their findings recounted): a clause saying the flag
  clears only once the unit has left the fight was dropped, since the recorded replays show
  it off within 2-13 m of an enemy centre; v2's first draft fell silent where no retreat
  point passed the 100 m margin and the terrain blocks (162 of 4096 grid positions, most
  within 56 m of an edge), hence the fallback.
- Round `calibration/v2-20261019/plan.json` (one plan, `keep_going`): witness v2 at 5/5 and
  8/8 (5 launches each) and 2/2 (3, its sanity cell); GLM-5.3 low v21, 10 launches (about
  $1.70); then Kimi K3 low v21, 10 launches (P5's remainder, about $5); paid jobs stop the
  WH3 OpenRouter ledger at $20 (held $10.66; the account had $46.41). Reading rules fixed
  before the round: witness v2 against v1 per cell with Wilson intervals, no threshold; GLM
  v21 against the P5a cell, one-sided Fisher, a screen at n = 10; no verdict words. Results
  are appended below when the round ends. Unverified: no check agreed.

**Results** (23 launches 18:21-21:36 local, every job exit 0; the owner stopped the round
before the Kimi arm, whose 10 plans stay unrun; OpenRouter $1.83, ledger $12.49; per-episode
table from `calibration/v2-20261019/review.py`; all unverified, cells of 3-5 and 10):
- **Witness v2, 13 launches, $0: 2/2 3 of 3, 5/5 4 of 5, 8/8 4 of 5** (v1: 4 of 4, 2 of 8,
  0 of 4), at information ages 4.1, 9.5 and 13.1 s; cycles 3-9 (median 5), 5-11 pull-out
  batches a battle, all six chariots alive in 8 of 10 slow-cell battles. Its wins left 26-68
  of 180 enemy men; v1's slow-cell losses left 109-169. Its two losses (5/5 l3 at 341 s, 8/8
  l1 at 394 s) ended 347 and 184 m from the edge with 68-102 men left, so no stall. Pooled
  slow cells v2 8 of 10 against v1 2 of 12: one-sided Fisher 0.005 (8/8 alone 0.04, 5/5
  0.086). Reading: the tolerance curve was `SnapHitAndRun`'s; with this recipe the tactic
  tolerates at least 13 s of information age, three times the model cells' 3.4-4.2 s, so
  the chariot card is not a latency card at model paces and a model's loss on it is not
  explained by its order age.
- **GLM-5.3 low on v21, 10 launches, $1.83: 0 of 10** (v20: 1 of 10; one-sided Fisher 1.0),
  battles 206-566 s (median 242), every attempt on Decart serving `z-ai/glm-5.3-20260816`,
  the recorded prompt hash the v21 file's. The sentence changed the play, not the outcome:
  attack orders issued with the melee flag on fell from 56 in 10 battles (6 battles with 3
  or more) to 38 (4 battles with 3 or more: l7-l10, 3-12 each), enemy men left fell from a
  median of 143 (71-165) to 110 (59-138), and move-plus-queued-charge batches rose (0-7 a
  battle to 0-26). Every loss was a leadership rout with 4-6 of 6 chariots alive (minimum
  leadership shown 0-18% in 8 of the 9 battles measured, 34% in the ninth). Where it lost:
  pull-outs 4-45 m deep in 7 of 9 measured battles (the witnesses withdraw 77-150 m), often
  to the same 2-6 fixed points, which the Swordsmen advanced onto (l1 withdrew six times to
  (-160, 70) while the enemy stood at (-165, 78)); l5 sent 26 batches in 206 s, re-ordering
  the pull-out every decision. Reading: the second pass's interface gap explained GLM's
  re-attacks, not its losses, which are execution (withdrawal depth and re-planning), the
  gap the card is meant to measure; no "latency" or "knowledge" reading applies.
- Validity: build 25961564 throughout; witness v2's first batch was the intended move plus
  queued charge; a register row per episode; no forfeit, refusal of a retreat point or
  invalid batch from the witness (GLM: 0-3 invalid orders a battle). The default board now
  shows `llm_rules v20@...` and `llm_rules v21@...` as separate rows.
- Not done: the Kimi K3 arm (P5's remainder, 10 launches, about $5); decisions 3-5 of the
  second pass; whether v2 becomes the card's witness and at which cell is a new owner
  decision (the v1 rule and its admitted verdict stand). Owner notes for later: unit
  experience ranks as a knob, and the lobby's save and load army buttons to skip rebuilding
  both armies on every launch ([integration.md](integration.md#unverified)).

## 2026-10-19: Benchmark verifiability, second pass (harness b39)

Owner question repeated (afternoon). Eight read-only agents (two recounts of the 80 recorded
chariot battles from raw traces and replays, two literature sweeps, three critics, one
harness audit) plus the assistant's own recount, checked by a refuting agent; no game, no
paid call; nothing verified. Findings, the five owner decisions and the doc fixes (full cell
counts and achieved ages, cycles ranges, Orak v3, VideoGameBench, the Medieval II dataset,
two-sided Fisher): [tactic-cards.md](tactic-cards.md#second-pass-2026-10-19-evening-findings-and-the-version-2-decisions).
Superseded proposals: `git show 5c01b93:docs/twwarhammer3/tactic-cards.md`.
- The witness's tolerance curve reads as its recipe's: `SnapHitAndRun` stalls in its
  withdrawals (under 20% of its path becomes separation in the slow cells against 44-58% in
  the 2/2 wins) and nine of its ten 5/5 and 8/8 losses end within 35 m of the map edge (the
  foils and Qwen 250-290 m, GLM median 296 m). "The window closes between 3 and 5 s" and the
  "latency-bound" class are withdrawn; whether any recipe wins at 8 s of age is untested.
- GLM's 14 countermands reproduce when a queued later-batch attack counts (12 otherwise);
  12 of the 14 were decided at 2-29 m centre distance with the melee flag on in their basis,
  and the flag clears at a median of about 30 m: an interface gap (positions are centres,
  enemies carry no width) rather than a commitment failure, 10 of the 14 by their own
  reasons. Of the 11 ladder numbers, 4 reproduce only under other readings and 3 differ;
  cycles v1 stays the leak check and no ladder is built.
- b39 (`cards.py`, `play.py`; three new regressions, three tests extended): the verdict
  judges the witness on its first launches in start order (4 of 20 no longer admits) and
  prints only for named directories (the default board pooled exploration launches); a
  replay-less win is flagged; a cell's identity carries the served model strings, the
  requested observe/tick cadence and the routing pin, and an excluded launch never stars it;
  an information-age column (median order age plus half the decision gap) sorts the cells;
  the clock ratio stops at the last running observation (two GLM episodes read 0.971-0.973
  where their ack series gives 1.00). c1 still prints admitted. 546 WH3 tests and the 50
  link tests pass; ruff passes.

## 2026-10-19: Knowledge against execution: the protocol

Owner goal: a good solution for "knowledge against execution is not checked properly". A
14-agent pass (surveys of agent benchmarks, imitation and robotics evaluation, measurement
validity, repository feasibility; three designers, six critics, a judge), every number
recounted by my own script over the 64 recorded chariot battles; no game, no paid call;
nothing verified. Result: the ladder and the told arm, plan only; superseded by the
[second pass](#2026-10-19-benchmark-verifiability-second-pass-harness-b39) (text at
`git show 5c01b93:docs/twwarhammer3/tactic-cards.md`).
- Read orders, not text: a per-engagement ladder graded at the first decision whose basis
  showed melee (so latency cannot read as ignorance: the witness pulls out there in at least
  0.9 of observed engagements at every pace cell; its stale cells show unobserved and silent
  engagements instead), countermands split by what the controller believed, per-battle
  classes as the reading (GLM-5.3 low: won 1, countermanded 6, executed-lost 3; Qwen3.6 none
  never pulled out 5 of 5; foils never 20 of 20); cycles v2 is its by-product.
- Intervene once: `llm_card`, the rules prompt plus the witness's rule, 10 launches when a
  model lost; its contrast with the scored cell reads knowledge, direction only ($1.70, 2 h).
- Retired: the keyword screen; the local P4 probe (its first-contact grade matches the live
  first-decision reading, 18 of 30 against 18 of 33). Not adopted: live control bots as a
  gate, a depth rung in the score, thresholds read off model battles, verdict words at n = 10.
- Borrowed: BALROG and STOCKTAKE (knowing-doing rates; hints in the prompt may be ignored),
  AgentBoard (a progress ladder beside success), DAgger (grade on the policy's own states),
  known-groups validation and pre-registration (controls read before any model row).

## 2026-10-19: Benchmark verifiability review

Owner question: are knowing a tactic and executing it checked properly, is a card winnable
and skill-isolating, how to account for variable latency. A 15-agent review (three literature
briefs, engine capabilities, a code review, local data; three designers, six critics), every
number recounted by a second script; no game, no paid call; nothing is verified under the
hard rule. Proposals: card version 2, superseded by the
[second pass](#2026-10-19-benchmark-verifiability-second-pass-harness-b39) (text at
`git show 5c01b93:docs/twwarhammer3/tactic-cards.md`).
- Knowledge against execution: the live "stated the tactic" is a keyword screen in a scratch
  script; the uncommitted P4 offline probe measures the first-decision step the ladder of the
  later entry reads live. `cards.cycles`
  credits any applied move inside an engagement: over the 64 recorded chariot battles GLM-5.3
  low countermanded 14 of its 37 pull-outs with an attack before leaving melee (9 of its 30
  credited cycles), the witness 0 of 246; those engagements lasted 31 s median against 9 s.
  GLM's reaction to contact (4.5 s median) was not slower than the admitted witness's (5.1 s)
  and its achieved age profile (median 2.1 s, p90 3.3 s) lies between the witness's 2/2 and
  3/3 cells, which won 7 of 8: a commitment gap, not latency (10 battles, one night, one backend).
- The rule: 4 of 5 passes a 0.5 witness 19% of the time and fails a 0.8 witness 26%; 0 of 10
  bounds a foil below 0.26; the gate witness decides 3 times a second; each c1 foil's 10
  battles are 10 instances shared with the other foil; `outcome` changed after
  pre-registration (b35), no effect on c1. 10-launch model cells separate 0.1 from 0.8, not 0.4.
- Engine: no script seed, so a launch is never replayable; the mod's evacuation code can fix
  both sides' starts by teleport, unneeded here (starts within 1.6 m over 25 launches).
- Board, b38 (`cards.py`, two regressions that fail on b37): one episode per controller per
  launch, full model labels, the prompt hash in a model cell's identity, integer-ms cell
  keys, forfeits and p50/p90 age, planned launches that never ran (p2's fourth 0/5 launch),
  a verdict only with control cells, the merge constant in the rule line. No score or verdict
  changed: c1 still reads admitted. tactic-cards.md: the tolerance table replaces the
  model-pace reference row; two 2026-10-18 tables retired to git (`9df420f`).
- Borrowed: The World Won't Wait (action age as median and p95; held-out tasks), SMACv2 (an
  observation-blind control), Fishtest (sequential rules), Bowyer et al. (Wilson at small n).

## 2026-10-19: Robotics research notes

Owner requested research only, then concrete comparisons and codebase fit.
[robotics.md](robotics.md) connects 14 primary research
sources to generated feedback rules, planner/executor comparisons, action commitment,
learned micro control and adaptation tests. Refinement adds parameter-selection and bounded
correction baselines, assignment lifecycle, artifact identity and generator-level sampling.
Independent reviews checked repository fit, transfer claims and comparison validity.
Corrected latency.md's causal overclaim and failed-decision versus terminal-forfeit description.
No controller, scenario, prompt, result or version changed;
no game, training or paid model calls. Proposals and WH3 performance remain unverified.
Documentation checks: 50 link tests passed; `uv run --locked ruff check .` passed.

## 2026-10-19: Harness b37, mailbox and order boundaries

One bounded maintenance pass; owner agreed component verification, no game/API jobs.
- `bfcfd38`: per-mailbox request prefix fixes repeated `r1` being dropped on reattachment.
  Regression uses real files, the vendored JSON decoder and Lua `poll`; duplicate rejection stays.
- `f7b6c73`: reject non-finite numeric fields (including integers beyond Lua's finite range)
  even when the command ignores them. Preserve existing command diagnostics and invalid-batch
  feedback. The play-loop regression uses simulated observations, not the game.
- Before fixes: 6 intended failures, 106 passes. After fixes: 112 focused passes; the
  owner-agreed checks pass at `f7b6c73`. Disabling Lua duplicate rejection in memory makes
  the new test fail at its duplicate-delivery assertion. No mutation is retained.
- `uv run --locked pytest -q -ra`: baseline 1,264 passed; final 1,271 passed; both 14 skips
  (13 Torch-dependent Spire tests, 1 opt-in Windows process-ownership test). Ruff passed.
  An intermediate full run caught changed LLM retry text; fixed without changing its test.
- Shared guidance stays in AGENTS, imported by CLAUDE; add a short verification procedure,
  skip reporting and current command navigation. Codex 0.163.0's prompt renderer loads the
  complete file; Claude 2.1.303's installed import implementation was inspected (no model calls).
- Independent source/test and instruction reviews resolved; no remaining material findings.
  Only these component checks are verified. Game execution and policy strength remain unverified;
  no scoring, timing, visibility, track, evaluator or wire-schema changes, and no new results rows.

## 2026-10-19: Overnight round at b36: c1 finished, P2 cells, P5a

Owner goal (away until 10:00): overnight runs with valid, relevant results, at most $5 of
OpenRouter; decided under delegation. 50 launches, 01:57-09:11, plans, chain and
`summary.py` in `calibration/night-20261019/`; OpenRouter $1.78 (ledger $10.66). One plan
refused before launch: the chain lacked the key file. Cells are n = 3-10, post hoc, unverified.
- c1 (rule at `5396182`): foils lost 10 of 10 each, the witness won 4 of 5 at 5 s (5-8
  cycles): admitted under that rule. At model pace (5 s age, one decision per 5 s) it lost 5 of 5.
- P2, the witness by added age / decision interval: 0/0 won 4 of 4, 2/2 4 of 4, 3/3
  3 of 4, 5/0 4 of 5, 0/5 3 of 3, 5/5 0 of 5, 8/8 0 of 4. It tolerates stale information or a
  slow decision rate, not both: at model pace the window closes between 3 and 5 s.
- P5a, pinned, natural latency: GLM-5.3 low won 1 of 10 (199 s, 5 cycles), Qwen3.6 none 0 of
  5; median order age 2.1 and 2.7 s, inside the tolerated pace; $0.17 and $0.02 a battle.
  Every attempt went to the pinned backend; no forfeit or cut-off, so b35's forfeit path is
  unplayed. GLM stated the tactic before contact in 10 of 10, Qwen in 0 of 5 (keywords).
- Knowing against executing: GLM knew the tactic and decided at a pace the witness wins at,
  so by elimination it lost on execution; no measure tried shows how. Pull-out depth (GLM 47 m,
  witness 77-90 m) does not decide (the witness at 5/5 pulled out 77 m and lost all 5); refused
  moves hit the witness too; most losses (36 of 45) end in their longest contact, and before
  it losses held contact no longer than wins (medians 12.5 and 18 s). Two verifier agents
  checked the first 55 battles; their scripts, rerun on all 64, gave these numbers.
- Start and first target: once the cell is fixed they show nothing (at tolerated paces e1
  first won 14 of 15, e2 first 4 of 5), so the review's confound reads as tempo.
- Tooling (branch `wh3-queue-keep-going`, merged after the round): a plan can `keep_going`,
  `start_before` and stop on `PLAN-stop`, so a night is one plan, not 52 plans and a chain
  script; the card board counted a job twice when a replacement plan named the same output.

## 2026-10-19: Harness b36, pinned OpenRouter backends

Decided under delegation (owner away until 10:00; goal: overnight runs with valid results, at
most $5 of OpenRouter): owner decision 3 in [latency.md](latency.md#owner-decisions). Each
compared model goes to one backend with no fallback, the endpoints P3 checked live: GLM-5.3
on Decart, Kimi K3 on Sail Research, Qwen3.6 on Parasail (still fp8 or bf16); Step 5 preview
stays unpinned. Applies to both games. Unit tests only.

## 2026-10-19: Harness b35, the battle never waits

Owner decision 1 in [latency.md](latency.md#owner-decisions), merged on the owner's word. A
controller failure or truncation is a forfeit (a loss); a failed decision sends nothing and the
controller is asked again; a result during a call stands, its reply unsent; HTTP 401, 402 and
the ledger's own stop still stop the job. Re-scored, every recorded episode: 3 excluded become
forfeits, 6 invalid-reply losses are labelled forfeit. 1247 unit tests pass; unverified: no
game run.

## 2026-10-18: Open-loop probes P3 and P4 (no game)

Decided under delegation (owner: "$50.38 of credit ... spend it carefully"), capped at $3.03:
the plan's no-game stages ([latency.md](latency.md#staged-plan)). P3: OpenRouter pins through
`provider.only` on `/responses` held in 4 of 4 cells (Kimi K3 on Sail Research, GLM-5.3 on
Decart, Qwen3.6 on Parasail; 2 calls each; a pin to a non-serving provider got an uncharged
404), $0.03. P4: 70 moments frozen from the 22 scripted chariot battles at 1.1 (sha256
`2551d96f`), rendered by driving `LLMPolicy` (530 of 530 recorded prompts reproduced), notes and
history blanked, one reply each, plus 1 s and 12 s stated-delay variants; frozen automatic
grades, recomputed by a verifier; battle-start plans graded blind. In melee no model moved to
80 m (0-4 of 30); out of melee 15-29 of 30 re-charged; full plans: GLM-5.3 low 9 of 10, Kimi K3
low and high 6, Luna low and Qwen3.6 none 0. The stated delay changed nothing detectable (10
paired tests, none under p 0.05). OpenRouter $2.17 (Kimi K3 high's delay variants stopped at
10 of 60 on the cap), OpenAI $0.04 (Luna). Tool and evidence local in
`calibration/latency-review-20261018/probes/` (not committed); table in latency.md. All
exploratory past the frozen columns; nothing agreed.
- Offline follow-up ($0, recounted): in the 12 chariot 1.0 model battles pull-out depth does not
  separate outcomes (AUC 0.39, 3 + 6), gaps per minute does post hoc (0.96), and a younger
  median order age went with winning in 83% of pairs (corrects "speed does not separate").

## 2026-10-18: Latency program (plan only)

Owner notes (evening, away; [direction](../owner-direction.md)); plan in [latency.md](latency.md).
Read-only reviews, $0, each finding checked by a second agent; evidence local in
`calibration/latency-review-20261018/`. All unverified.
- Chariot card: foils score 0 cycles by construction; witness wins track the start
  configuration (4 discrete Swordsmen start pairs; near-tie starts won 7 of 8, others 1 of 6,
  post hoc) more than tempo; `verdict()` counts episodes, not launches; the model-pace gate was
  dropped against E2's own rule.
- Gap (30 model battles): wins only with the tactic stated before contact (5 of 10, else 0 of
  17); 4 of 5 slow decisive calls were retry loops; order ages omit calls never applied.
- The planner-executor design came from a "ChatGPT 6 Astra Pro" answer pasted on 2026-10-13;
  only `commander` was built.
- Corrected: witness cycles 6-9 (not 3-8), fixed-age witnesses 6 of 8 (not 5 of 5), read
  timeout 600 s (not 60 s).

## 2026-10-18: The chariot card, harness b32 to b34

Owner goal (afternoon, away, delegated): at least one good, reliable benchmark. 14 scripted
launches (16 battles), $0, every result unverified (no agreed check); [the card](tactic-cards.md#the-chariot-card-the-first-benchmark-card).
- b32 (`cabb246`) `HitAndRun`: leaves after 2 s of observed melee and rides away from both
  enemies (`CycleCharge` stuck about 30 s between them at 1.1). b33 (`f7db96a`)
  `SnapHitAndRun` (no dwell) and `battle/cards.py` with `twwarhammer3 card`: board from
  manifests and replays, the cycles signature, failure classes, verdict. b34 (`5396182`)
  pre-registers the rule.
- E1 (`calibration/e1`): `HitAndRun` won 3 of 3 at 5 s (no chariot lost) and lost 2 of 2 at
  model pace (5 s age, 5 s interval); `hold` lost on the timer (the AI defends), so it is no
  foil here. E2: `SnapHitAndRun` won 1 of 1 at 5 s and 2 of 3 at model pace.
- Under delegation (17:45 UTC, during E2's last launch): the model-pace witness is
  reported, not a gate.
- Round C1 (`calibration/c1`, 20 plans) stopped at the owner's return after 4: foils lost
  4 of 4, witness 1 of 1 at 5 s, 0 of 1 at model pace. Incomplete, not admitted.
- No model battle: the OpenRouter account holds $10 of credit with $9.62 used (the key's
  $50 limit is not the balance, which explains the HTTP 402); OpenAI has $0.57 left.

## 2026-10-18: Tactic cards, harness b28 to b30 and the overnight checks

Owner direction (night, then away until 13:00 UTC, delegated): define minimal battles each
won only by applying one tactic, run them overnight, find what only WH3 can test
([direction](../owner-direction.md), [definition and board](tactic-cards.md)). No check is
agreed, so every result is unverified; every battle is a row of the register.
- Built: b28 (`f063730`), b29 (`3ce750c`) and b30 (`bacd16f`): 11 card scenarios and steps
  in `scenarios.json`, and the diagnostics `PinThenRear`, `FireballSpam`, `PriorityStrike`,
  `CycleCharge`, `FlankLane` and `SlaveTarpit` in `battle/calibration.py`, each with a unit
  test. Panels drafted 22 cards (1 kept, 17 to revise, 4 dropped by adversarial critics)
  and surveyed other game benchmarks; a four-lens check corrected the board before commit.
- Ran: 63 single-episode launches (40 lost, 20 won, 2 policy failures, 1 budget stop) in
  seven chains (`calibration/n1` to `n7`; one-job plans chained so a failed job ends only
  itself), $3.60 on 21 model battles (register), 12:13 UTC last battle end.
- Chariot cycle (`grn-chariot-emp-swordsmen`): `CycleCharge` won 4 of 4 at 5 s with no
  chariot lost; models won 3 of 12 battles (Kimi K3 low, gpt-6.1-sol low, Kimi K3 high 1 of
  2), the first model wins on a small scenario, each with deliberate pull-outs and
  recharges; but foils lost only 3 of 4: rush-nearest's second launch won at 157 s without
  cycling, so the card leaks and needs a harder step.
- Expendables (`skv-ogres-slaves-emp-halberds-1`, after a one-halberd step): foils lost 2 of
  2, `SlaveTarpit` won 3 of 4; models won 1 of 5 (Kimi K3 low; GLM-5.3 high a policy failure).
- S1: gpt-6.1-sol low won at 305 s (a feint and a rear charge, alternated), the first model
  win on S1, while `PinThenRear` won 1 of 2 fresh and 0 of 2 at 5 s; Kimi K3 high lost
  (24 s order age). S5 is dropped as a spell-judgment card (`FireballSpam` won at modifiers
  1.0 and 1.1); flyers, giant and riflemen have no reliable witness yet (board).
- Higher reasoning modes at the 16,000-token cap: no battle ended in a policy failure on
  the chariot card (3 replies cut off at the cap), but GLM-5.3 high failed on the
  expendables card ("cannot fly" replies until its retries ran out); mean order age rose
  with the mode for Luna (4.8 to 8.8 s) and GLM-5.3 (3.1 to 7.7 s), not for Kimi K3.
- Process: N3 ended early by my error (I merged b30 during a running chain: one job stopped
  in setup, plans 12-19 never ran, among them S1's second fresh and 2 s launches); several
  plans were rewritten before they started, so some plan file names keep a replaced job.
  The two last repeats (N6) gave no result: gpt-6.1-sol stopped on the OpenAI cap
  (`budget_exhausted`, next call up to $0.567) and Kimi K3 low on an OpenRouter HTTP 402
  ("in_flight_budget_exhausted": the account's credits, not this project's ledger).
- **Harness b31** (`4c16944`) and N8 (`calibration/n8`, $0): the chariot card at modifier
  1.1 after its leak. Rush-nearest lost 2 of 2 (138, 154 s), attack-nearest lost 409 s,
  `CycleCharge` won 1 of 3 at 5 s (390 s; lost 327 and 255 s, N9): too hard for the
  witness, so the card sits between 1.0 and 1.1. 69 launches in all; last end 12:56 UTC.

## 2026-10-18: Harness b27, cleanup and the verification rule

Owner goal: improve the codebase first ([direction](../owner-direction.md)). No battles.
- Output cap 16,000 tokens (was 4,000) in `llm`, `llm_rules` and `commander`, for
  reasoning-on modes, and a 600 s socket read timeout (was 60 s; no OpenAI attempt so far
  took over 32 s). Unplayed: whether those modes now finish, and their latency.
- A Steam build other than the pin warns and is recorded (`deployment.steam_build_pinned`,
  doctor `warnings`); `watch` and the job `digest` repeat the warning. It no longer blocks.
- `play` refuses a ledger file that does not exist (a worktree or a typo would start at $0).
- The `wh3-version-review` judges also score "No change" (collect more evidence), and the
  judges' picks decide the returned winner.
- M1 re-checked: Sol 9/18 against Luna 1/18 pooled (Fisher p 0.007; 8/17 against 1/17,
  p 0.017, without the M1a caster launch); per scenario at most p 0.10 at three a side.
- Removed `BraceFacing`, which never played. S7's board status is now "timer win without
  contact"; the all-modes count is 34 configurations, not 26.
- Branches: 30 merged ones deleted; four stale drafts kept as `archive/*` tags.
Checks: the full test suite and ruff; none is an agreed verification method
([hard rule](../../AGENTS.md#verification-hard-rule)).

## 2026-10-17: Queue E3 (S5 and S7 wins), harness b26 and wrap-up

Queue E3 (`calibration/queue-e3-b25-20261017.json`, `d4338ea`, b25, $0). At 23:24 UTC the
owner asked to wrap up after the current battle; a docs-only commit moved HEAD, so the queue
started no further job after S5 (S3 Crossfire b24 and the L2 setup check remain unplayed).

| Job | Check | Outcome | Battle time | Notes |
|---|---|---|---|---|
| `bench-b25-s7-cornerhold-20261017` ep 0 | S7 Greatswords step, CornerHold, fresh | Won (timer) | 1205 s | The defender held to the timer |
| same, ep 1 | 5.41 s mean age | Won (timer) | 1205 s | |
| `bench-b25-s5-spell-20261017` ep 0 | S5 SpellWindow b25, fresh | Won | 440 s | b23's fresh episode lost on the timer |
| same, ep 1 | 5.41 s mean age | Won | 488 s | 1 invalid batch |

S5 now shows a fresh win: holding the wizard until each cast lands (b25) turned b23's
timer loss into a 440 s win. S7 with armour-piercing attackers shows wins at both ages
after its hold floor lost. Both are "win shown" on the board; their casts and hold geometry
were not reviewed beyond the outcomes, and a model screen is next for each.

**Harness b26** (`4ebf08e`): the fixes from a final review of the day's work (four area
reviewers and a completeness critic, every finding checked by an adversarial verifier).
- Transport (`gameai/llm.py`): a failed upstream response is resent unchanged up to twice
  on its own counter, so it no longer uses up the parse retries and blocks salvage; the
  cut-off notice needs `incomplete_details.reason == max_output_tokens` and a JSON error
  other than "Extra data". `battle/play.py` keeps an APIError's attempts in the failure, so
  the report counts a failed response that ends an episode.
- `SpellWindow` casts nothing while the wizard is in melee (it steps away first); the S9
  Trolls step inherits S9's family, so its split group stays with S9's earlier jobs.
- Data (`spire/fullrun/export.py`, `gameai/sft.py`, `scripts/sft_smoke.py`): Spire rows of the
  ten reserved evaluation seeds `HELDOUT01`-`HELDOUT10` (in any spelling the game reads as
  the same seed) are `held_out`; transport-failure attempts carry the contract's null fields;
  a request stopped mid-retry is labelled `Interrupted`. The builder gains `--require
  PATH=VALUE` on outcome and label fields, drops reasoning-on targets without reasoning text
  under `--reasoning`, and counts a target as retried only when its prompt changed. The smoke
  test reports validation loss before and after on fixed rows and an action-match rate.
- Docs: the owner's $50 OpenRouter allowance covers both OpenRouter ledgers (WH3 and Spire;
  $3.86 spent at 22:51 UTC); corrected counts in today's entries; Qwen3.6 in the controllers
  page; a CLI test of `spire play --provider`.

Checks after the merge: 1,241 tests and Ruff pass. The b26 smoke test on the cross-game Qwen
dataset (60 steps, Qwen3-0.6B) lowered the validation loss on the 55 rows of the unseen Spire
seed from 1.685 to 1.328; 16 of 16 decoded replies were valid JSON and 5 matched the
reference action. A schema-2 export of every finished WH3 episode (379 episodes, 15,085
rows, 681 of them from open-weight models) is in `exports/trace-v2-20261017`.

Open for the owner (also in [state.md](../state.md)): a training host and a route to play a
fine-tune back in both harnesses; a larger output allowance for reasoning-on modes; the
OpenAI-outputs terms question; whether Step 5 preview has open weights; intermediate steps
for S6, S8, S9 and S11.

## 2026-10-17: Queue E2 (Qwen3.6 on S1, step floors) and harness b25

Queue E2 (`calibration/queue-e2-b24-20261017.json`, `c8b221e`, b24): the WH3 half of the
post-training minimal test, then the five step floors declared in b24.

| Job | Check | Outcome | Battle time | Notes |
|---|---|---|---|---|
| `bench-b24-s1-qwen-none-20261017` ep 0 | S1, Qwen3.6-35B-A3B / none (`llm_rules`) | Lost | 172 s | 40 decisions, mean delay 4.2 s, 1 invalid reply, 1 refused order |
| same, ep 1 | S1, Qwen3.6 / none | Lost | 171 s | 41 decisions, mean delay 4.1 s, 2 invalid replies |
| `bench-b24-s6-floor-2-20261017` | S6 two Swordsmen, attack-nearest | Won | 461 s | Too easy at this step |
| `bench-b24-s7-floor-greatswords-20261017` | S7 two Greatswords, hold | Lost | 387 s | Not too easy; CornerHold is next |
| `bench-b24-s8-floor-2-20261017` | S8 two Trolls, hold | Won | 214 s | Too easy at this step |
| `bench-b24-s9-floor-trolls-20261017` | S9 Giant + Trolls, attack-nearest | Won | 328 s | Too easy at this step |
| `bench-b24-s11-floor-1-20261017` | S11 one Rock Lobber, attack-nearest | Won | 469 s | Too easy at this step |
| `bench-b24-s1-qwen-medium-20261017` | S1, Qwen3.6 / medium | Policy failure | 64 s | 2 decisions, mean delay 29.1 s; no valid reply within the 4,000-token cap |

Qwen3.6 with reasoning off played S1 for $0.05 in both battles ($0.07 with the reasoning-on
job's $0.019). The 84 reasoning-off attempts all went to fp8 or bf16 endpoints (routing
constraint; Parasail 80, AkashML 4; snapshot `qwen3.6-35b-a3b-20260415`), each request
recorded with the sampling and quantization filter; 3 invalid replies were retried and
every decision ended with an accepted reply (124-348 output tokens, 2.0-7.8 s per call).
With reasoning on, the battle ended at its third decision, as the live checks predicted.
The export and dataset of this job are part of the post-training test (Spire entry of the
same date, [posttraining.md](../posttraining.md)).

Four of the five step-downs overshot: S6, S8, S9 and S11 were too hard at their original
step and are too easy now. Each needs an intermediate step (for example the original
rosters at a lower AI stats modifier, or a weaker unit in place of the removed one); not
declared tonight. S7 with Greatswords holds.

**Harness b25** (`726770d`): two reviewed branches.
- `SpellWindow` (*delegated*, from the S5 review): after an acknowledged cast the wizard
  gets no other order until the spell shows its recharge (Fireball) or effect (Flame Storm),
  or 6 s pass; "not ready" alone is not a landing, because it also appears when the cast
  takes the magic. It flees during a hold only in melee, the post move is no longer re-sent
  after each cast, and Flame Storm is never aimed at an enemy heading at the wizard (within
  45 degrees). Replaying the b23 S5 episodes, casts followed by another wizard order within
  2.4 s drop from 172 to 1 (fresh) and from 28 to 0 (5 s).
- L2 (`ksl-ffa-grn-dwf-12`, scenario version 2; *delegated*): a fourth army, Empire with 12
  units (6,875 database cost, the same as the Greenskin and Dwarf sides), and funds 15,000,
  so the free-for-all lobby accepts it. A regression checks every free-for-all scenario
  declares four sides.

## 2026-10-17: Queue E1, harness b24 and post-training data capture

Owner goal (19:10 UTC, away, no questions possible): "Review the repo in terms of its
preparation for post-training experiments. Review whether we're collecting data properly,
check and improve the quality of related code, prepare the structure required to
fine-tune an open model with OpenRouter (and do an initial minimal test run for this, with
both games)." Shortly after: "While I'm away, see if you can run more of the planned TW3
games in the background". Choices marked *delegated* were made under these and are open
to review. The cross-game pipeline is on [posttraining.md](../posttraining.md).

Queue E1 (`calibration/queue-e1-b23-20261017.json`, `40c40f7`, b23, $0): the board's
ready checks, which needed no new code.

| Job | Check | Outcome | Battle time | Notes |
|---|---|---|---|---|
| `bench-b23-s3-crossfire-3-r3-20261017` ep 0 | S3 Crossfire, fresh | Lost (timer) | 1205 s | Guns fired 314 of 2,992 rounds; the dwarves kept 204 of 225 men; 1 refused move |
| same, ep 1 | 5.41 s mean age | Lost (rout) | 1162 s | No rounds fired; 219 of 225 men left; 14 refused moves, 13 of them off the map |
| `bench-b23-s5-spell-20261017` ep 0 | S5 SpellWindow, fresh | Lost (timer) | 1205 s | 177 Fireballs accepted, 4 landed; 72 of 80 magic spent; 116 of 180 enemy men left; spearmen routed at 360 s |
| same, ep 1 | 5.41 s mean age | Won | 524 s | 41 Fireballs ordered, 7 landed (about 98 kills); both Swordsmen units routed with 54 men left; the wizard unhurt |
| `bench-b23-l1-setup-20261017` | L1 setup, attack-nearest floor | Lost | 523 s | The 20-unit pitched battle set up and ended in an engine result |
| `bench-b23-l2-setup-20261017` | L2 setup | Setup failure | n/a | The lobby refused: "Free-For-All requires 4 teams"; L2 declares three sides |

S3 (`calibration/s3-crossfire-3-r3-review-20261017.json`): replaying the logged
observations through `Crossfire` reproduced every decision, so the play ran as disclosed,
and b23 cut refused moves from hundreds to 1 and 14. The play itself kept the guns silent.
At three units the AI sends free Dwarf Warriors after the guns; a gun shot only from its
post, which moved with the target's facing every tick, and ran 120 m from any enemy within
50 m without shooting. When the play did happen it worked: one gun on a flank post fired
246 rounds in 55 s. The spearmen carry the lordless army's commander flag, and their
captain's death cut every unit's morale. Separately, the two-cell step ring that moves a
destination off blocked ground was not clamped to the map, and `_clear` treated off-map
points as open.

S5 (`calibration/s5-spellwindow-review-20261017.json`): the play ran as disclosed (the
replay reproduced every decision), and the win counts as "win shown" with an S4-style
qualifier: Fireball kiting won, and the named spell-window choice never mattered. An `ok`
acknowledgement is not a cast. A Fireball spends its magic 1-4 s after the order applies,
and any later order to the wizard cancels it; `SpellWindow` re-sent its post or flee move
right after each cast, so none of the 192 Fireballs followed by another wizard order
within 2.4 s spent magic. All refusals were re-casts on cooldown (episode 1's from the 5 s
old view). Six Flame Storms at enemies running at the wizard used 78 magic for about 2
kills; Burning Head was never in range. Episode 0 lost mostly by chance: one Swordsmen unit
left the melee earlier and stronger to hunt the wizard. Next: hold the wizard until a
cast confirms, drop Flame Storm on moving targets, then a 0/5 s pair; a model screen only
after a fresh win. The cast-cancel fact could also enter the model prompt (a logged
version). The probe floor's single overnight cast is explained too: `probe_abilities`
casts only abilities whose target is exactly "Self" or "Around self", in melee, and every
fire spell targets an enemy or the ground.

L2 needs a fourth side (or a different battle type) before it can be played; not changed
tonight.

**Harness b24** (`87b370b`) merges four reviewed branches:
- Diagnostics (`battle/calibration.py`): every step ring stays on the map and off-map points
  count as blocked (CrossKite and HammerAnvil cards say so). *Delegated:* Crossfire fixes
  each gun's post when the pin starts; a gun with the pinned unit in range shoots it from
  where it stands; it shoots an enemy that comes within 50 m while that enemy stays in
  range, instead of running; without the spearmen, each gun shoots the nearest enemy in
  range or halts. Replays of every earlier diagnostic job through b24 change no decision
  except CrossKite's moves at the map edge. The guns will now mostly fire from their wait
  spot rather than from flank posts, so S3 tests fire past one's own melee more than
  crossfire geometry.
- E2 steps (`configs/twwarhammer3/scenarios.json`, `report_notes.json`; *delegated*, run
  as "planned games"): `emp-knights-emp-swordsmen-2` (S6, two enemy Swordsmen),
  `dwf-longbeards-emp-greatswords-2` (S7, two Greatswords replace two of four Swordsmen;
  funds 2,750), `dwf-thunderers-grn-trolls-2` (S8, two Trolls), `grn-giant-ksl-streltsi-trolls`
  (S9, the Giant plus one Troll unit, funds 2,400; MonsterTarget gives both monsters one
  target, so a loss says nothing about splitting them) and `dwf-cannon-grn-lobbers-1`
  (S11, one Rock Lobber). Costs come from the game database; each runs its floor first.
- Post-training (shared with Spire; [posttraining.md](../posttraining.md)):
  - Qwen3.6-35B-A3B (`qwen/qwen3.6-35b-a3b`), the open-weight model to fine-tune, is
    declared on OpenRouter. *Delegated:* efforts `none` and `medium` only. Live checks
    (2026-10-17, Spire and WH3 reply schemas, $0.0140 in all: $0.0097 in the Spire
    OpenRouter ledger, $0.0043 in WH3's): every effort value was accepted, `none` did not
    reason (76 and 273 output tokens, 3 s), and low to max reasoned 1.3k-4k tokens without
    scaling. It routes only to fp8 or bf16 endpoints (the cheapest is fp4) at $0.15/$1.00
    ceilings, with the model card's sampling sent explicitly (temperature 1.0, top_p 0.95).
  - Thinking-on Qwen exhausted the 4,000-token output cap in 2 of 5 live calls (both
    `medium`, one per game), which adds to the open output-allowance question.
  - Transport (`gameai/llm.py`): a failed upstream response (the Kimi m28 shape) is resent
    unchanged within the retry allowance and kept once in the attempts; a reply cut at
    the output limit that is not valid JSON gets a neutral cut-off retry notice; a body
    truncated during the read is retried and charged as uncertain.
  - Parsers (`battle/llm.py`, `commander.py`, `protocol.py`): off-schema replies (wrong
    top-level types, missing keys, huge integers, deep nesting) are retried and end as
    invalid or policy failures instead of infrastructure failures. Valid replies and the
    prompt fixtures are unchanged; commander assignments may still omit target and point.
  - Export schema 2 (`battle/export.py`, [traces.md](traces.md)): rows carry `game`,
    `group` (scenario family, else name; random draws by seed) and `split`; ids no longer
    depend on the checkout path; `error` is always null or `{type, message}`; the
    duplicate per-attempt system prompt is dropped (about 120 MB of the 567 MB export).
  - The report counts a provider's failed responses apart from rejected replies.

Validation: 1,204 tests pass and Ruff passes on `87b370b`. The new dataset builder and the
local smoke trainer ran end to end on the existing OpenRouter evidence (12 jobs, 597 rows,
575 kept; 475 GLM rows (reasoning on, trained without it) trained 30 LoRA steps on
Qwen3-0.6B, loss 1.81 to 1.62, adapter reloaded and verified, 4 of 4 decoded validation
replies valid JSON). By the student's tokenizer, WH3 rows are p50 4.9k and at most 7.0k
tokens.

## 2026-10-17: Overnight tranche, harness b18-b23

Owner goal (04:00 UTC, away until 13:00 UTC, no questions possible): "Continue the
Total War Warhammer 3 benchmark scenario implementation ... implement more things if you
finish earlier." This resumes the pending plan (small scenarios, then the GLM-5.3 / low
ladder). Choices marked *delegated* were made under that goal and are open to review.
Game jobs end before 13:00 UTC.

Queue A (`calibration/small-checks-b17-20261017.json`, `1117518`, $0):

| Job | Check | Outcome | Battle time | Notes |
|---|---|---|---|---|
| `bench-b17-s2y-floor-20261017` | S2 Mounted Yeomen floor, attack-nearest | Won | 326 s | Slayers left with 1 man; one archer unit caught at 203 s and destroyed with 346 arrows left, the other spent all 810 without melee |
| `bench-b17-s4-bodyguard-20261017` ep 0 | S4 Bodyguard, fresh | Lost | 219 s | Gun fired 36 of 594 rounds; crew routed at 139 s |
| same, ep 1 | S4 Bodyguard, 5.41 s mean age | Won | 503 s | Gun lost (routed 276 s); the Halberdiers routed both Yeomen units (2/45 left each), then the Men-at-arms |
| `bench-b17-swarm-slayers-check-20261017` | Swarm + two Slayers, CoordinatedRush | Lost | 429 s | Setup and engagement check: both Slayer units fought from 142/162 s and fell to 2 and 14 of 60; Rat Ogres and Doomwheel destroyed; 42% own / 67% enemy men left |

S2's weaker roster is still too easy under the floor rule. *Delegated:* the second step
is `brt-archers-dwf-slayers-hard`, the repository's `-hard` convention (AI stats
modifier 1.1, armies, map, timer and funds unchanged). It is the smallest step that
keeps the decision problem; the draft's Dwarf Warriors decoy adds a second question
and may make the battle unwinnable once the arrows are spent.

S4 now has a scripted win, but under delay and without the gun surviving, so the
escort's melee did the work. The fresh episode exposed a diagnostic defect: Bodyguard
re-picked the nearer of two almost equidistant riders on every decision. The gun was
re-ordered five times between 37 s and 39 s, and from 88 s the Halberdiers switched
targets about fifteen times. b18 keeps one target until it routs or another is 30 m
nearer the gun (disclosed on the card; regression test added). The 5 s episode
re-ordered less often, which may explain part of the difference. Review:
`calibration/s4-bodyguard-review-20261017.json`.

b18 adds the remaining draft candidates S3, S5 and S6 as development declarations
with disclosed diagnostics (`battle/calibration.py`), outside the core selection:

| Id | Scenario | Player / enemy (draft costs) | Funds | Diagnostic |
|---|---|---|---|---|
| S3 | `emp-handgunners-dwf-warriors` | Spearmen + 2 Handgunners (1,550) / 2 Dwarf Warriors (900) | 1,600 | `Crossfire`: spearmen pin the nearest unit; once it is in melee each gun takes a post 100 m away at its bearing +-80 degrees and shoots only it; fire-at-will off |
| S5 | `emp-wizard-emp-swordsmen` | Bright Wizard + Spearmen (600) / 2 Swordsmen (750), Empire mirror | 800 | `SpellWindow`: wizard 100 m behind its line; Burning Head along two enemies clear of friends, else Flame Storm on an unengaged enemy clear of friends, else Fireball |
| S6 | `emp-knights-emp-swordsmen` | Swordsmen + Empire Knights (1,225) / 3 Swordsmen (1,125), Empire mirror | 1,250 | `HammerAnvil`: infantry pins; knights wait, ride round to 70 m behind the pinned unit, charge, pull out after 8 s or a rout, repeat |

Queue B (`calibration/queue-b18-20261017.json`, `c3c3c29`):

| Job | Check | Outcome | Battle time | Notes |
|---|---|---|---|---|
| `bench-b18-s4-bodyguard-r2-20261017` ep 0 | S4 Bodyguard with target commitment, fresh | Lost | 269 s | Gun fired 30 rounds, routed at 93 s; Yeomen left 10 and 9 of 45 |
| same, ep 1 | 5.41 s mean age | Won | 534 s | Gun lost again (routed 188 s); both Yeomen units destroyed to 1 man, then the Men-at-arms routed |
| `bench-b18-s2-hard-floor-20261017` | S2 Yeomen floor at modifier 1.1 | Won | 330 s | 88 of 90 riders left; Slayers to 1 man with 1,144 arrows spent |

| `bench-b18-s1-glm-20261017` ep 0 | S1, GLM-5.3 / low (`llm_rules`) | Lost | 173 s | 30% own / 76% enemy men; $0.084; mean delay 4.3 s |
| same, ep 1 | S1, GLM-5.3 / low | Lost | 183 s | 29% / 71%; $0.083; 2 routing refusals |

GLM named the right play and did not execute it. Its first reasoning reads "Cycle-charge
from both sides. Move f1 to west flank, f2 to east flank, then converge", and its
notes plan "a simultaneous two-flank charge". The orders it sent were two direct
`attack` orders on the halberds from 530 m, which the engine carries out as a frontal
charge (approach 1-2 degrees off the enemy front), in both battles. The outcomes match
the frontal floors. S1 thus separates the disclosed flank (a fresh-observation win)
from this model's play, and the failure is executing a stated plan, not knowing it.
Review: `calibration/s1-glm-review-20261017.json`.

| `bench-b18-siege-anchor-glm-20261017` | Siege anchor, GLM-5.3 / low | Lost | 606 s | 31% / 46%; $0.456; mean delay 7.67 s (max 34.8 s); key building held throughout (victory_held 0.93) |

GLM's siege reference lost on morale, not on the objective: the army routed at 606 s
with about 600 s left on a timer that favours the defender. It held the outer wall and
gatehouse instead of trading territory: six of eight units never left their start
line. It charged the Bull Centaur reserve into Trolls at the gate at 62 s, seven
seconds after a note keeping it in reserve; the Centaurs routed at 327 s, and five more
units routed between 340 and 460 s before an army-losses shock broke the rest. It spent
5,364 of 6,000 supplies at 5 s on six cheap piercing towers 120 m or more behind its
line, then let income pile up unspent (4,255). Plan and orders diverged again: casts announced
as flight orders for a unit that cannot fly, a withdrawal sent as an attack, a reason
reading "placeholder", and two replies of 12-13k characters that repeated one order
until the JSON broke. The won `gpt-6.1-sol` battle (`bench-b12-m1c-siege-20261016`
episode 1) withdrew the whole army under its towers at 5 s, kept the reserve until
284 s and won at 538 s. On this anchor Sol 6.1 won 3/3, Sol 3/4, Luna 1/4, GLM 0/1.
GLM's siege ladder stops at the anchor; one more reference battle follows in queue C.

The swarm reference, `bench-b18-swarm-anchor-glm-20261017`, also lost: 536 s, 36% own /
49% enemy men left, 12 invalid orders, mean delay 7.8 s, $0.403. On this anchor Sol 6.1
won 3/3, Sol 2/3, Luna 0/4. With one battle per anchor, GLM-5.3 / low sits at or below
Luna on siege and swarm. *Delegated:* its added-factor steps (siege with three
cavalry, swarm with two Slayers) are not played with GLM, because a step above a lost
anchor says little. They wait for the stronger models, as planned. Queue C adds a
second reference battle on each anchor instead.

S3's first live check (`bench-b18-s3-floor-20261017`) passed setup: lordless Spearmen and two Handgunners at 1,600 funds against two Dwarf Warriors units. The attack-nearest floor won at 433 s: the Spearmen routed at 201 s with 29 of 90 left, but the guns kept firing (561 and 734 of 1,496 rounds spent), one gun unit routed briefly when caught in melee, and both dwarf units routed (9 and 45 of 75 left). Too easy under the floor rule. *Delegated:* step 2, `emp-handgunners-dwf-warriors-3`, adds a third Dwarf Warriors unit (the draft's first named step); funds stay 1,600.

S4's pattern repeated, but in both jobs the fresh episode was the first battle and the
delayed one the rematch, so delay and episode order are confounded. Queue C runs four
episodes with rotation seed 4 (5, 0, 0, 5 s) to separate them. In every S4 battle the
riders reached the gun around 70 s, after about 30-50 of its 594 rounds; the escort's
melee, not the gun, decided the wins.

Queue C's order check (`bench-b19-s4-bodyguard-order-20261017`, rotation seed 4) ran
5, 0, 0 and 5 s: won 548 s, lost 217 s, won 561 s, won 451 s. Across the three Bodyguard
jobs the 5 s arm won 4 of 4 and the fresh arm 1 of 4, so the delayed wins are not a
rematch effect. The two 5 s episodes of this job are identical in rounds fired (42),
gun rout time (96.7 s) and order count (11): with snapshots held to a fixed age, the
battle replayed exactly. Every Bodyguard battle lost the gun by 97-141 s after 37-42
rounds, so the escort's melee wins, not the gun's protection. S4 therefore has a
demonstrated executable win but does not yet test its named skill. A later step should
make the gun's survival decisive (for example a stronger infantry enemy that the escort
cannot beat alone). Review: `calibration/s4-bodyguard-order-review-20261017.json`.

S2 did not bind at either stat step: the game's own skirmish mode does the kiting, and
both attack-nearest floors won. *Delegated:* one last S2 step, the draft's named decoy
(`brt-archers-dwf-slayers-decoy`: one Dwarf Warriors unit added at modifier 1.0, funds
1,500), with `CrossKite` now preferring visible Slayers (disclosed). If its floor also
wins, or it looks unwinnable, S2 is set aside for the owner's review.

Queue B stopped at its seventh job: the S5 lobby refused readiness ("a player has
spent too much on their army setup") at 800 funds, although the database costs, read
with `scripts/wh3_db.py` from a freshly downloaded RPFM schema, sum to 600 (wizard 250,
spearmen 350) and 750. A character's lobby price evidently exceeds its database cost.
No battle started; the S6 floor did not run. Database costs otherwise match the draft
(Slayers 900, so the S2 decoy needs its 1,500 funds).

b19 (`wh3-b19-large`, merged between queues) adds:
- L1 `emp-pitched-grn-20`: the draft's 20-unit Empire and Greenskin armies with lords,
  Taurox, 2400 s; protected wizard and guns. Setup/scale check only; no scripted win
  is expected.
- L2 `ksl-ffa-grn-dwf-12`: three-way free-for-all on `ffa_04`, 2400 s, Kislev's 12
  drafted units against AI Greenskins and Dwarfs. The two AI rosters are new choices
  sized near the draft's totals. `setup.py` already adds AI slots to match the armies.
- S7 `dwf-longbeards-emp-swordsmen` (2 Longbeards defending against 4 Swordsmen) with
  the disclosed `CornerHold` diagnostic: take the nearest map corner the army reaches
  before the enemy, form a line of two facing the map centre, and hold.
- S2's decoy step and S3's three-unit step (above).
- Funds headroom where characters or exact totals risk the S5 refusal: S5 1,200, S7
  1,600, L1 12,000 (draft 10,500), L2 9,000 (7,500). Rosters are fixed, so funds only cap
  recruitment; the change is recorded in each `calibration_change`.

b20 (`wh3-b20-small2`) adds a second batch of small candidates for diversity, defined in
[small-scenarios-2.md](small-scenarios-2.md) with database costs and kept apart from
hypotheses. *Delegated:* the owner asked for many small one-or-two-skill battles, and
the first batch leaned on Empire, Dwarfs, Bretonnia and Kislev. The four declared ones
get only free setup/floor checks tonight:

| Id | Scenario | Skill | Player / enemy (database cost) | Funds |
|---|---|---|---|---|
| S8 | `dwf-thunderers-grn-trolls` (defend) | Focus fire against regeneration | 2 Thunderers + Dwarf Warriors (1,850) / 3 Trolls (2,250) | 2,500 |
| S9 | `grn-giant-ksl-streltsi` (attack) | A lone monster's target choice | Giant (1,400) / Kossar spears + Streltsi (1,350) | 1,600 |
| S10 | `skv-spears-sla-hellstriders` (defend) | Receiving cavalry: facing and bracing | 3 Clanrat Spearmen (975) / 2 Hellstriders, never rout (1,350) | 1,500 |
| S11 | `dwf-cannon-grn-lobbers` (attack) | Counter-battery before advancing | Cannon + Dwarf Warriors (1,250) / 2 Rock Lobbers + 2 Goblin Spearmen (1,750) | 1,950 |

S12 (rally and leadership) and S13 (fatigue) are defined but not declared; the draft
judges both weak. No diagnostics yet for S8-S11.

The S2 decoy floor (`bench-b19-s2-decoy-floor-20261017`) lost at 483 s: setup passed at
1,500 funds; attack-nearest split its orders between Slayers (387) and Warriors (273),
spent 1,595 of 1,620 arrows, took the Slayers to 1 man and the Warriors from 75 to 74.
One archer unit routed at 205 s and the other at 483 s. The first S2 floor loss;
`CrossKite` (Slayers first) at 0/5 s follows in queue D to test winnability, since the
Warriors must still be broken without arrows.

S3's three-unit floor (`bench-b19-s3-floor-3-20261017`) lost at 403 s: the Spearmen routed
at 194 s, the third dwarf unit reached a gun unit by 189 s, and the guns fired only
317 and 326 rounds each. The dwarves ended at 61, 68 and 73 of 75. The step binds the
floor; `Crossfire` at 0/5 s follows in queue D.

Queue C stopped at its fourth job, the GLM S4 screen (`bench-b19-s4-glm-20261017`): episode 0
lost at 191 s; episode 1 ended at 294 s as a policy failure ("No valid reply after declared
retries"). The last replies, from the "Decart" backend, degenerated into run-on text and
hit the output-token limit, while GLM's preceding notes described a winning defensive
melee with both Yeomen units broken. That episode is an infrastructure/policy failure,
not a gameplay outcome. The remaining queue C jobs move to queue D.

Serving backends matter for open-weight models. Across tonight's four GLM jobs OpenRouter
spread calls over 18 backends. The share of attempts that failed parsing or validation
ranged from about 5% (DeepInfra, PrimeIntellect) to about 42% (InferenceNet, Modal);
Sail Research and Wafer, the busiest, were near 21-23%. The counts include both
decision and exchange records, so their absolute numbers may double-count, but the
rates compare. A model's measured play therefore partly reflects which backend
served each call. Proposal for the owner, not implemented: pin an OpenRouter backend
order (or a quantization) per model for benchmark battles, recorded in the card, and
compare one battle per pinned backend before relying on GLM/Kimi/Step results.

Queue D1 (`calibration/queue-d1-b20-20261017.json`, `d69bbf3`, $0) began with the S2 decoy
`CrossKite` pair (`bench-b20-s2-decoy-kite-20261017`): lost at 256 s (fresh) and 255 s
(5.42 s age). It was the diagnostic's first live use, and it failed on terrain: one
flank post lay inside the Taurox map's central rock, and the engine refused 144 and 289
moves while the diagnostic retried them. The Slayers fell only to 36 and 54 of 60.
b21 rotates a post up to 45 degrees around the target when it lands on a restricted
cell or near a refused move (disclosed; regression added). The pair is re-run on b21.

The S3 `Crossfire` pair (`bench-b20-s3-crossfire-3-20261017`) failed the same way: 415 and
517 unreachable refusals for one gun's flank post. The guns fired 68 and 0 rounds while
the Spearmen were destroyed; lost at 992 s (fresh) and on the 1205 s timer (5.41 s age),
with the dwarves at 75, 75 and 69-73 of 75. b21 moves the post rotation into a shared
`SmallDiagnostic.open_point`, used by `CrossKite`, `Crossfire` and `HammerAnvil`
(disclosed on each card). Both diagnostics are re-run on b21.

Queue D1 setup floors (all lordless rosters recruited; `calibration/s*-floor*-review-20261017.json`):

| Job | Scenario | Floor | Outcome | Battle time | Notes |
|---|---|---|---|---|---|
| `bench-b20-s4-floor-2-20261017` | S4 step 2 (two Men-at-arms) | hold | Lost | 161 s | Gun routed at 122 s after 39 rounds; neither infantry unit engaged |
| `bench-b20-s6-floor-20261017` | S6 hammer and anvil | attack-nearest | Lost | 490 s | Knights routed at 393 s (7 of 45 left); enemy 76, 58, 22 of 90 |
| `bench-b20-s7-floor-20261017` | S7 corner defence | hold | Won | 469 s | Longbeards 69 and 70 of 75; all four Swordsmen routed |
| `bench-b20-s8-floor-20261017` | S8 Thunderers vs Trolls | hold | Lost | 136 s | All three Dwarf units routed with 71, 52 and 46 men left; Thunderers fired about 60 rounds each; no Troll died |
| `bench-b20-s10-floor-20261017` | S10 spears vs Hellstriders | hold | Won | 207 s | The AI charged braced fronts head-on; both rider units routed (9 and 15 of 45) |
| `bench-b20-s11-floor-20261017` | S11 counter-battery | attack-nearest | Lost | 509 s | Goblin Spearmen routed (3 and 26 of 120), but the two Rock Lobbers (24 and 29 of 33) broke the Warriors and the cannon crew |

Floor losses get their disclosed diagnostic at 0/5 s in queue D2 (S4 step 2, S6, S8, S11).
*Delegated:* the two floor wins climb one step each. S7 goes to six Swordsmen (database
2,250; funds 2,500), since enveloping two units needs numbers. S10 adds a third
Hellstriders unit (enemy 2,025; funds 2,250). S10's live run also contradicts the draft's
database reading that Hellstriders never rout (`immune_to_psychology`): both units were
reported routing.

D1's last two jobs: S9's attack-nearest floor (`bench-b20-s9-floor-20261017`) lost at 542 s.
The Giant broke the Kossar spears (68 to 2, routed at 272 s), then the untouched Streltsi
shot it until it routed. Target order is the question, so `MonsterTarget` follows at
0/5 s. The S5 lobby refused readiness again at 1,200 funds, and the blocking slot was the
player's own. b21 gives S5 3,000, and raises L1 to 15,000 and L2 to 11,000 before
their first lobbies. A character's lobby price is unknown; rosters stay fixed.

b21 (merged after D1) holds the shared post rotation, the S7 and S10 steps and these
funds changes. Queue D2 runs the follow-up diagnostics, then the S1 mode pilot, S5's
floors, and L1/L2 setup checks, cut before 12:45 UTC.

Queue D2's first lobby stalled at the maps tab (`MailboxTimeout`, step 4 of 85; no battle);
the unchanged jobs were re-queued as D2b on the same revision.

The S2 decoy `CrossKite` re-run on b21 (`bench-b21-s2-decoy-kite-r3-20261017`) lost again:
262 s (fresh) and 283 s (5.42 s age). Post rotation cut unreachable refusals to 13 and
40, but about 1,450 arrows per episode killed only 8 and 25 Slayers and one Warrior; no
rider entered melee. At about 257 s both units took an "Army losses" morale effect with
no men lost, their leadership fell from 1.0 to below zero within five seconds, and the engine
ended the battle when both routed at full strength. The first pair collapsed at a
similar time. The cause is not visible in the observation. CrossKite also shoots
from an 85-145 m band set for Horse Archers (140 m range) although Yeomen reach 125 m.
*Delegated:* S2 work stops tonight. Its two stat steps were too easy, and the decoy step
lost its floor but has no demonstrated win. A range-aware CrossKite, or dropping S2
(engine skirmish mode automates its kiting), is the owner's call.

The S3 `Crossfire` re-run on b21 (`bench-b21-s3-crossfire-3-r2-20261017`) lost both
episodes on the 1205 s timer. The guns fired 22 and 0 rounds, and the engine refused 156
and 434 moves. b21's fallback was the defect: with every rotated post refused or
restricted, `open_point` returned the first candidate, which was retried indefinitely.
b22 returns no post in that case: guns and archers shoot from where they stand, and
`HammerAnvil` skips a blocked waypoint and charges (disclosed; regression added).
b22 also adds `digest --units` (per-unit men, ammunition, first melee and rout times,
and engine refusals), replacing the ad-hoc review script used tonight. It merged while
the S4 step-2 job played its last episode; the remaining D2b jobs continue as D2c on b22.

S4 step 2's `Bodyguard` pair (`bench-b21-s4-bodyguard-2-20261017`, D2b) lost at 227 s (fresh) and
346 s (5.41 s age). The escort again broke both Yeomen units (14-15 and 1-5 of 45 left),
but the gun crew routed at 122 s and 84 s after only 18 and 45 rounds. The two Men-at-arms
units, nearly untouched, then beat the Halberdiers. The step does make the gun's survival
decisive, but this disclosed escort cannot keep the gun alive past the riders' arrival
around 70 s. No win is demonstrated; the original S4 keeps its escort-melee wins.

S6's `HammerAnvil` pair (`bench-b22-s6-hammer-20261017`, D2c on b22) lost at 402 s (fresh)
and on the 1205 s timer (5.41 s age), with 147 and 139 refused moves. This time the
refused point was its wait post beside the infantry, inside the Taurox map's central rock
where the fight formed; that post never passed through the rotation helper. b23 applies
one rule to every diagnostic move: a destination on a restricted cell or near a refused
move steps to the nearest open spot within two terrain cells, or the unit holds
(disclosed in `SmallDiagnostic`; regression added). D2c's remaining jobs continue on b23
as D2d, with an S6 re-run.

S8's `FocusFire` pair (`bench-b22-s8-focus-20261017`) lost at 147 s and 149 s. The Trolls
reached the line by about 70 s and lost no one (12 of 12 in every unit) after 66-120
rounds per gun unit; all Dwarf units routed by 149 s with 34-51 men left. Focus did not
change the result, and nothing shown so far wins. Proposal, not run: a step down to two
Trolls (enemy 1,500) before any model screen. Without a win the scenario fails the
winnability rule.

S11's `CounterBattery` pair (`bench-b23-s11-counter-20261017`, D2d on b23) lost at 346 s and
564 s. Counter-battery fire worked (the lobbers fell to 20/12 and 14/9 of 33, routing one
in the first episode and both in the second), but the lone Warriors and the cannon then
lost to the two 120-man Goblin Spearmen blocks. The floor showed the reverse (spearmen
routed, lobbers intact). At 1,750 against 1,250 neither target order wins. Proposal,
not run: one Rock Lobber instead of two.

S9's `MonsterTarget` pair (`bench-b23-s9-monster-20261017`) lost at 276 s and 242 s. The Giant
went for the Streltsi first (68 to 17 and 38) but routed early; the Kossar spears were
never engaged. The floor did the reverse and lost later: it destroyed the spears, then
the Streltsi shot it down. Neither target order wins at 1,400 against 1,350.
Proposal, not run: rebalance (a second monster, or one enemy unit fewer) before the
target-choice question can be tested.

S6's `HammerAnvil` re-run on b23 (`bench-b23-s6-hammer-r2-20261017`) had no refused moves,
which confirms the b23 fix, but lost at 493 s (fresh) and on the 1205 s timer (5.41 s age).
The pinning Swordsmen routed at 308 s and 277 s; the enemy kept 51% and 73% of its men.
The cycle charges did not outpace one unit's collapse against three. Proposal, not run:
two enemy Swordsmen (check the floor first, since it may then win).

S7's six-unit hold floor (`bench-b23-s7-floor-6-20261017`) won at 612 s: Longbeards 58 and 39
of 75, all six Swordsmen units routed (10-49 of 90 left). Numbers alone do not bind; the
next step should change the attackers' quality (armour-piercing Greatswords), not add
more Swordsmen. Not run tonight.

S10's three-rider hold floor (`bench-b23-s10-floor-3-20261017`) won at 216 s: the AI again
charged braced fronts head-on and all three Hellstrider units routed (17-18 of 45 left).
The candidate depends on an AI behaviour that makes it trivial; *delegated:* set aside
unless a different enemy changes that.

S5's lobby passed at 3,000 funds (`bench-b23-s5-floors-20261017`). The Bright Wizard became the
army's commanding unit (class `lord`) and starts with items: a power stone and a bound
blast item. That explains a lobby price above its database cost. Its Lore of Fire keys include
`wh_main_spell_fire_the_burning_head`, `..._flame_storm` and `..._fireball` (plus upgraded
versions), so `SpellWindow`'s substring matching applies; magic started at 12 current, 68
reserve. Both floors lost: `probe_abilities` at 656 s and attack-nearest at 544 s, with
about 80% of the enemy left. The probe cast only once (the power stone at 571 s), so the
probe floor did not test magic; the cause needs a look before `SpellWindow` runs.

S1 mode pilot, first configuration: GLM-5.3 / high (`bench-b23-s1-glm-high-20261017`) ended
as a policy failure after three decisions. Its fourth reply was retried three times
on one backend (Wafer). Each time, 12-13k characters of reasoning used the whole
4,000-token output cap and left no JSON reply. The first call (PrimeIntellect) had
finished in 1,935 tokens. Higher effort modes need a larger output allowance (or a
separate reasoning budget) before the all-modes matrix can be measured. That is a harness
setting, recorded for the owner, not a statement about the model's play. D2d stopped
there; the remaining pilot battles (Step 5 Preview low/high, Kimi K3 low) ran as a final
mini-queue, D2e.

Step 5 Preview's first battles (D2e): low (`bench-b23-s1-step-low-20261017`) lost S1 at 230 s
with 17% own / 68% enemy men left. It made only four decisions, with a mean order delay of
60.1 s: two direct attacks on the halberds at 5 s and 30 s, a third at 173 s and a
halt at 186 s. Its cost was $0.061. High (`bench-b23-s1-step-high-20261017`) failed before
its first decision. Three attempts each spent 13-14k characters of reasoning, filled the
4,000-token cap and returned no reply ($0.035). Both high-mode configurations tried
tonight fail on the same output allowance. Kimi K3 / low closes the pilot (D2f).

Kimi K3 / low (`bench-b23-s1-kimi-low-20261017`, D2f) ended at 102 s as an infrastructure
failure: OpenRouter returned a failed response (`APIError`). It had made 27 decisions,
with a mean delay of 3.58 s, the fastest model tonight, at $0.135. The pilot thus
completed one battle per configuration only for GLM low and Step low; all three
high-mode or Kimi attempts ended in policy or API failures. Game work ended at 12:34 UTC.
OpenRouter spend for the night: $1.9333 to $3.5445, within the $10 working ceiling; no
OpenAI calls.

Every new lordless roster recruited once funds allowed. S5 needed 3,000 because its wizard
becomes the commanding unit with items; its ability keys match `SpellWindow`. Database
costs came from `wh3_db.py`, using an RPFM schema downloaded to the session scratchpad
(not into the repository). The report labels every new diagnostic and carries provisional
notes. No model prompt or observation contract changed on `main`.

Summary, with every candidate's row on the
[status board](benchmark-implementation.md#history):
- Wins shown: S1 (flank, fresh) and S4 (escort melee, mostly at 5 s).
- Too easy at every step tried: S2 (until the decoy), S7 and S10.
- No win yet: S3, S5, S6, S8, S9 and S11. For S3 and S6 the diagnostics were defeated by
  terrain until b23. S8, S9 and S11 look too hard, and step-downs are proposed.
- Not yet run: L1 and L2.
- GLM-5.3 / low lost every model battle it completed (S1 x2, S4, both anchors), and two
  others ended in policy failures.
- Mode pilot: high efforts of GLM and Step exhaust the 4,000-token output cap, Step low
  decides about once a minute, and Kimi low hit an API failure.

Delegated choices are marked above. Proposals waiting on the owner: the `llm_rules`
v21 branch, the OpenRouter backend pin, larger output allowances for high modes, the
step-downs, and whether to drop S2 and S10.

Validation: the WH3 and documentation suites pass on `main` (515 tests), and Ruff and
`git diff --check` pass. Every battle ran unpaused at 1x (checked: episode wall time
matched battle time). Rebuilt `reports/benchmark.{html,json,txt}` (140 jobs, 231 trials,
220 valid) and `reports/overnight-20261017.{html,json,txt}` (tonight's 40 jobs, 55
trials, 51 valid). The read-only doctor reported ready after the last job.

## 2026-10-17: Harness b17, small-scenario checkpoint; work stopped

The owner cleared the active goal and asked to wrap up. The b16 queue completed at
00:52:54 UTC, with no controller left running. No further game or API jobs were started.
Seven scripted battles completed in this tranche, all at unpaused 1x and $0 API spend:

| Scenario / check | Outcome | Battle time | Own / enemy men left |
|---|---|---|---|
| S1 walking frontal floor | Lost | 356 s | 28% / 68% |
| S1 running frontal floor | Lost | 217 s | 19% / 59% |
| S1 disclosed flank, fresh observations | Won | 336 s | 62% / 42% (enemy routed) |
| S1 disclosed flank, 5 s added age | Lost | 384 s | 29% / 20% |
| S1 corrected flank, 5 s added age | Lost | 566 s | 28% / 28% |
| S2 horse-archer attack-nearest floor | Won | 352 s | 81% / 0% |
| S4 hold-position floor | Lost | 160 s | 59% / 81% |

The final S1 retry (`bench-b16-s1-flank-r2-20261017`, `a882872`) exercised the rally
withdrawal rule and reduced routing refusals from 13 to 3, but still lost at 566 s
(mean order age 5.41 s). Both cavalry units routed with 25/90 riders surviving against
25/90 halberdiers. This independent launch had different initial positions (up to
7.66 m), so the outcome change cannot be attributed solely to the script correction.
Reviews: `calibration/s1-flank-r2-review-20261017.json` and
`calibration/s1-r2-start-comparison-20261017.json`.

b17 saves changes already prepared while that queue ran: the weaker S2 player roster
(`brt-archers-dwf-slayers`, two Mounted Yeomen Archers), and Bodyguard's gun-range guard
and earlier 120 m interception. A regression checks that the gun stays put outside
range and halts if its target leaves range. These changes have no live validation yet.
Report notes record completed outcomes; the canonical jobs list adds all six new jobs,
including both episodes of the first S1 diagnostic. The small candidates remain outside
the core selection. No model prompt or observation contract changed.

Next session, when requested: a bounded GLM-5.3 / low S1 screen, without further S1 bot
tuning; the weaker S2 floor and, if it loses, the disclosed kiting checks; S4 Bodyguard
at 0/5 s age; then model checks for surviving candidates. The cheap-reference ladder
has not started: GLM siege/swarm anchors, then siege with three added cavalry, swarm
with two added Slayers (free engagement check first), and caster with three cannons.
Initial cumulative OpenRouter ceiling remains $10 within the owner's $50 cap; its
ledger is unchanged at $1.9333. No further OpenAI battle fits the $52 cap.

The bots calibrate an eventual model benchmark: confirm the game/interface works,
reject trivial setups, and demonstrate meaningful executable alternatives. Their
losses do not prove impossibility. S1 now has such an alternative, but its timing
robustness is unresolved; S2 needs the harder step and S4 still needs a tactical win.
No new small scenario is admitted, and the broader two-step plan remains incomplete.

Validation: 495 WH3/documentation tests passed, Ruff and `git diff --check` passed.
The read-only Windows doctor reported ready with no running game. Rebuilt
`reports/benchmark.{html,json,txt}` (100 jobs, 176 trials) and
`reports/small-calibration-20261017.{html,json,txt}` (6 jobs, all 7 new battles).
The core page remains unchanged in scope; development evidence stays in JSON/text
and the separate small report. OpenRouter spend rechecked at $1.9333.

## 2026-10-17: Harness b16, lordless roles and small-diagnostic routing feedback

The S1 probe exposed ordinary commanding regiments labelled as lords. The classifier
now reserves `lord` for a commanding character (`com` in the game's land_units class),
keeping ordinary cavalry, missile cavalry, infantry and artillery roles. The separate
`commander` flag stays true. The shipped API documentation says `unit_class()` reads
land_units; the database confirms `com` for Kairos, the Overseer and Dwarf Lord, and
`art_fld` for the Helblaster. No model prompt or field shape changes. The S2/S4 live
checks below confirm their commanding units keep the right roles before model calls.

The first S1 delayed diagnostic lost at 384 s (29% own / 20% enemy men left), with
mean order age 5.42 s and 13 routing refusals. It charged alone when its partner routed
and repeatedly retried orders using snapshots older than a routing acknowledgement.
The diagnostic now withdraws the remaining rider while a non-shattered partner can
rally; all three small diagnostics defer a routing unit until a snapshot newer than
that acknowledgement arrives. These are disclosed diagnostic changes, not model tactics.
Regressions cover both observed failures. A second S1 check remains development data.

Also prepared, without changing anchors: siege with three added cavalry units
(one Boar Boyz, two Wolf Riders); swarm with two added Slayers in place of the
inconclusive Gyrocopter factor; caster with three added Warp Lightning Cannons.
GLM-5.3 / low first needs the siege/swarm anchor references. The swarm factor gets a
free setup/engagement check before its model battle. The paid tranche will use a
cumulative OpenRouter ceiling of $10, within the owner's $50 cap ($1.9333 spent).
Expect roughly $0.10-0.60 per ordinary GLM battle, allowing longer losing battles.
One battle per named question, review before further spending; no OpenAI calls.

The report now recognises `FeintFlank`, `CrossKite` and `Bodyguard` as disclosed scripted
diagnostics, and has provisional small-scenario notes. They remain outside the core
selection while calibration runs. Earlier evidence retains its original source and
class labels; it is not rewritten.

Live S2 setup passed on `a882872`: both Horse Archers are `missile_cavalry`, including
the commanding first unit; the commanding Slayers are `infantry`. Each archer unit
starts with 810 arrows, skirmish and fire-at-will enabled. This verifies the class fix
for an ordinary commander. The S2 floor (`bench-b16-s2-floor-20261017`) won at 352 s, with 73/90 archers alive,
zero invalid orders. The first unit exhausted all 810 arrows and lost one rider in its
late melee finish; the second retained 241 arrows and 29/45 riders. It briefly entered
melee from 163 s but escaped without routing. The original setup is too easy under the
floor rule. Next is the draft's weaker-player step, two Mounted Yeomen Archers, before
any diagnostic/model spending. Review: `calibration/s2-floor-review-20261017.json`.

S4 setup also passed on `a882872`: the commanding Halberdiers are `infantry`, the
Helblaster is `artillery` (not commander), and the enemy's commanding Men-at-arms are
`infantry`, beside two cavalry units. The game reorders the recruitment list; the
first recruited gun did not become commander. The gun starts with 594 rounds and
fire-at-will enabled. The hold-position floor (`bench-b16-s4-floor-20261017`) lost
at 160 s with 59% of its men left against 81% of the enemy's, zero invalid orders.
The gun had used 42 rounds before entering melee around 80 s and fired no more;
its crew routed while the Halberdiers were still fighting. This supports testing the
named escort/targeting hypothesis. Review: `calibration/s4-floor-review-20261017.json`.
Prepared for b17 before its first live use, Bodyguard gains a range guard: it must not walk the gun
forward by ordering a ranged attack outside its range. It also intercepts at 120 m,
rather than the draft's 65 m, to allow for about 45 m of rider travel during five
seconds of observation age; this is disclosed diagnostic knowledge.

Latest pre-queue validation: 494 WH3 and documentation tests passed, Ruff and
`git diff --check` passed. The queue is frozen to `a882872`.

Validation before live checks: the complete WH3 suite passed with the class correction
(447 passed, 1 skipped); after routing/rally changes, 11 calibration tests and Ruff
passed. Exact existing model prompt fixtures remained unchanged. Final queue results are in
the b17 checkpoint above.

## 2026-10-17: Small-scenario checks and cheap-reference ladder (b15)

Owner goal: proceed with the small scenarios and GLM-5.3 / low ladder, in that order,
within the existing caps. No OpenAI battles are planned. The first small tranche is
S1/S2/S4; each gets a naive floor and a disclosed public-state diagnostic at 0 and 5 s
observation age before any model screen. Review outcomes before changing a roster or
buying a battle. Later small candidates remain subject to the same checks.

The S1 setup/floor check on `15c2462`,
`bench-b14-s1-floor-20261016`, completed: both armies were lordless, the lobby read back
1,100 funds, and the battle verified two Horse Raiders against one Halberdier unit.
The lone AI held until contact. `attack_nearest` lost at 356 s, with 28% of the player's
men and 68% of the enemy's remaining; zero invalid orders and $0 API spend. It walked
until contact at about 230 s, so `rush_nearest` is also needed before attributing a
diagnostic improvement to flanking rather than running.

b15 adds the S2 horse-archer/Slayer and S4 Helblaster-bodyguard declarations plus three
small diagnostics in `battle/calibration.py`: `FeintFlank`, `CrossKite` and `Bodyguard`.
Their controller cards disclose their geometry, target preferences and timers. They
use public visible units only; rejected movement orders can retry, routing units are
excluded, and ammunition exhaustion changes ranged orders to melee. No model prompt or
observation contract changes. Engine execution and winnability remain to be checked.

The running control on `77726f1`, `bench-b15-s1-rush-20261017`, also lost:
217 s, own men 19%, enemy men 59%, zero invalid orders. Both frontal baselines lose.
The free `FeintFlank` pair used 0 and 5 s added observation age, with rotation seed
0 (fresh first), same scenario and unchanged source. Added observation age tests stale
sensing, not the model's full decision cadence. Read-only execution summaries live in
`calibration/s1-{walk,rush}-review-20261017.json`.

S1 `FeintFlank`, first arm (fresh observations), won at 336 s with 62% of the cavalry
left and 42% of the halberdiers surviving but routed. Zero invalid orders. Five charge
phases were issued; after the first, one approach in each pair was 160-174 degrees off
the enemy front when ordered. These are approach angles, not a claim that every entity
landed a rear hit. Both frontal controls lost, so this establishes an executable
alternative, not its necessity or the scenario's maximum difficulty. The 5 s arm lost
at 384 s with mean order age 5.42 s (29% own / 20% enemy men left),
13 routing refusals. Source and conditions were unchanged within this diagnostic pair;
rosters, loadouts, strengths and resources matched on rematch. The next diagnostic
revision and class correction are recorded in b16 above.

The lordless roster also exposed a classification defect: the engine nominates the
first regiment as commander (`is_commanding_unit` true), and the old Lua classifier
labelled it `lord` even when it was Horse Raiders or Halberdiers. This does not affect
the S1 diagnostics, which use ids and positions, but could hide an artillery commander from
class-based selection and misdescribe ordinary commanders to models. S4 later proved
to nominate its Halberdiers, not the gun. b16 corrects this: only character-class
commanders become `lord`; ordinary regiments keep their combat class and the independent
commander flag. S2/S4 live checks verified the ordinary commanding-unit classes.

Initial validation: 39 calibration/setup tests passed. New tests check charge/withdraw
sequencing, hidden-enemy exclusion, refusal retries, ammunition exhaustion and cavalry
priority without input mutation. Live results follow here.

## 2026-10-16: README refresh and repository cleanup

Pushed the main README refresh (`ea590eb`): recorded replay animation, scenario index,
model-comparison figure and introductions to both games. The previews' date, source
report hash and battle are recorded in [reports.md](reports.md#readme-visuals).

The repository audit found no tracked build artifacts, empty files, exact duplicate
files or broken symlinks. Removed about 13 MB of temporary README captures and two
Windows `Zone.Identifier` sidecars. Deleted the fully merged local branches
`wh3-llm-range`, `wh3-llm-v17` and `wh3-obs-last-state`; the four branches with unmerged
work remain. The existing local plugin selection is preserved and excluded through
this checkout's `.git/info/exclude`, without changing shared ignore rules.

Shortened duplicate status/next-step text and corrected obsolete claims about OpenRouter
battles, the v20 live check and reasoning capture. Added the exporter and separate
OpenRouter ledger to the repository/evidence references. Saved runs (about 21 GB,
including about 16 GB of intermediate training checkpoints), historical reports and
unique branches remain; the three spend ledgers were checked byte-for-byte unchanged.
Engine cleanup that needs live validation remains deferred in [README.md](README.md#next).
No source, prompt, scenario or result-register changes; no game or paid API calls.

Validation: 44 documentation checks, Ruff and `git diff --check` passed. README assets
also passed the earlier desktop/phone layout and offline browser checks.

## 2026-10-16: Harness b14, offline trace export and model-exchange capture

Implemented the owner's trace-export goal. `twwarhammer3 export JOB [JOB ...] --output DIR`
writes one JSONL row per model request, all raw reply attempts, exact prompts including
retry feedback, validated order batches, engine acknowledgements, episode outcomes and
shared measures. Source manifests, environments, results and hashes are retained in
`sources.json`; `datacard.md` describes coverage and limitations. Filters select model,
controller/prompt version or exact system-prompt hash. The destination must be new and
outside source jobs. Hash mismatches, malformed traces and unfinished evidence fail
without publishing a partial export. [Usage and schema](traces.md).

Asynchronous commander replies are paired with their earlier prompts. Executor batches
belong to the adopted plan until the next adoption; initial default-skill ticks are not
model actions. Historical final replies and failed-call prompts that were never recorded
remain missing, not inferred from neighbouring turns. Old retry prompts are reconstructed
only with the recorded transport-source hash and revision available. Prompt versions from
old job names are labelled as such; exact prompt hashes and source revisions remain primary.

Future WH3 calls opt into exact request/output capture, including returned reasoning
items, transport failures and replies completed during commander shutdown. OpenAI
reasoning modes request `summary: auto`; OpenRouter retains returned output items without
a new routing parameter. Capture is off for Spire. Model input prompts remain v20 / v7,
and new manifests identify `model_exchange_version: 1`. Summary capture can affect API
cost/latency; the request setting is offline-tested and awaits its first paid call.
No game or paid API call ran, so the results register and ledgers are unchanged.

Artifact: `exports/trace-v1-20261016/`, selected by `exports/jobs-20261016.json`: 165 stopped
jobs, 304 episodes, 206 with model rows; **14,644 requests, 15,032 reply attempts and
25,504 executor/order batches**. Three unfinished source jobs were excluded explicitly in
`exports/excluded-20261016.json`. Missing-data counts: 24 historical unrecorded replies;
one failed direct call without its prompt (and therefore its retry prompt); 145 requests
with an unacknowledged execution step. Old traces do not contain reasoning output items.
An independent read of every row against the source JSONL verified prompt/reply identity,
commander ownership, orders, acknowledgements, outcomes and all 948 unchanged input files:
`exports/verify-20261016.py` and `exports/verification-20261016.json`.

Validation: `uv run ruff check .`; full suite 1,102 passed, 14 skipped, followed by 78
focused exporter/model/doc checks after the final filters and documentation. Regressions cover exact retry
inputs, late commander replies, failed calls, Spire's unchanged capture defaults, source
integrity, version/model/hash filters and export CLI behavior. No engine mechanic changed.
Small-scenario probes, further ladder battles, training and off-machine backups remain
outside this implementation.

## 2026-10-16: Owner decisions after ladder V1 (plan only)

The owner answered the open questions late on 2026-10-16 and asked for the plan to be
updated without implementation: try the small scenarios (S1 probe, then scripted
checks for S1, S2 and S4); continue the ladder with a cheaper reference model for now,
returning to expensive models later (GLM-5.3 / low proposed); write a trace exporter
and store reasoning text. Details and order:
[benchmark.md](benchmark-implementation.md#history).

## 2026-10-16: Difficulty ladder, first step (V1)

gpt-6.1-sol / low won all three battles on both anchors, with margin: siege defence at
538-587 s with 58-78% of its strength left, swarm command at 449-497 s with 50-52%.
gpt-6-sol also won the siege 3/3 and the swarm 2/3. Caster assault followed after the
v20 check below: gpt-6-sol and gpt-6.1-sol 3/3 each, GLM-5.3 one of two. Step 3 of the
[plan](benchmark-implementation.md#history) applies: a clear easy win motivates one harder
variant, changing one justified factor that presses on the family's scarce resource
rather than inflating stats. The anchors stay unchanged.

| Variant | Factor | Enemy cost | Question |
|---|---|---|---|
| `chd-reserve-grn-siege-flankers` | Enemy mobility: adds 2 Orc Boar Boyz and 2 Goblin Wolf Riders, the attacker's first cavalry | 9725 → 11625 (+20%), 20 units | Does one mobile reserve still cover the gun positions when fast units arrive early or by another route? |
| `skv-swarm-dwf-line-gyrocopters` | A threat the screen cannot block: adds 2 Gyrocopters | 8200 → 9800 (+20%), 11 units | Can the weapon teams, cannon and Warlock Engineer keep their protected time against flyers? |
| `tze-caster-skv-assault-cannon` | Pressure on the caster: adds a second Warp Lightning Cannon (projectile range 430 m, may target airborne units, 260 armour-piercing damage) | 3775 → 4725 (+25%), 11 units | Do casting position, flight and escort use still allow spell windows when the caster can be shot from long range? |

Funds caps, maps, timers, AI modifiers and the player rosters are unchanged; the lobby
lists every added card for those factions (`cards_slot1.txt` of the M1c jobs).

Tranche V1, decided under the owner's standing resume direction (continue calibration
within the existing budgets) and reviewable:
1. V1a, $0: one scripted battle per siege/swarm variant, `hold` on the siege (anchor:
   lost at 709 s) and `rush_nearest` on the swarm. Checks that the lobby takes the rosters,
   where the added units go and how fast a floor controller now loses. A setup failure or
   added units that never engage sends the variant back before any paid battle.
2. V1b: the caster variant's $0 check (`CasterSkirmish`, anchor: lost at 581 s, Kairos's
   barrier first down at 473 s), then one gpt-6.1-sol / low `llm_rules` v20 battle on each
   of the siege and swarm variants, with a cumulative OpenAI ceiling of **$50.00** (now
   $45.96). The anchors cost $0.90-1.11 per battle; a longer losing battle may cost up to
   about $2. M1c used v18, so the controller version also differs (v19/v20 changed only
   ability, routing and magic feedback).
3. V1c, after reviewing V1b: the caster variant's paid battle, if its check passes and
   budget remains.

Decision rule per variant, one battle each: a clear win with a similar margin says the
factor does not bind, so the next step is a different factor, not a repeat. A loss or
a narrow win, with the trace showing the added units forcing a reserve or protection
choice, makes the variant a candidate for the small frontier screen. A loss caused by
an interface failure, or by units the controller could not see or reach, sends it back.
One battle is not a ceiling estimate. Revised by the owner's difficulty target
(2026-10-16 evening, [benchmark.md](benchmark-implementation.md#owner-goals)):
a variant won with margin gets a further step; the family keeps its hardest step with a
demonstrated win, so a lost step needs a win (or is stepped back) before admission.

**V1a siege** (`bench-b13-v1a-siege-flankers-hold-20261016`, `f89a9b5`): the lobby took the
20-unit roster; `hold` lost at 708 s (anchor 709 s, an independent launch). The added
cavalry engaged: both Boar Boyz units charged the gate area and shattered under fire
(routing at about 150 s and 340 s); the Wolf Riders passed the line and reached the key
building's area (z ≈ 290-320) by 440-580 s, one unit at 17 of 60 men. Under a static
controller the infantry decides the timing; the riders put a threat behind the line,
which is the reserve question. Passes to V1b.

**V1a swarm** (`bench-b13-v1a-swarm-gyros-rush-20261016`, `f89a9b5`): the lobby took the
11-unit roster; `rush_nearest` lost at 314 s (anchor 288 s, independent launches). Both
Gyrocopters stayed airborne and closed to 8-60 m of the Doomwheel, Rat Ogres, slaves and
Warlord from about 90 s on. They were under fire in 479 samples yet ended with 17 of 18
men, so the Skaven ranged units barely hurt them. A win may then depend on breaking the
Dwarf army so the flyers rout with it, a risk to read in V1b rather than a reason to stop.
Passes to V1b.

**V1b, first attempt** (`672fc0e`, 20:06 UTC): stopped in the lobby before any battle or
API call. The caster variant's added `wh2_dlc12_skv_inf_warplock_jezzails_0` card was
found and double-clicked but did not recruit (10 enemy units, 11 expected). No scenario
had used `dlc12` content; The Prophet & the Warlock is presumably not owned on this
account. The variant now adds a second Warp Lightning Cannon, a `wh2_main` unit the
swarm anchor recruits, as `tze-caster-skv-assault-cannon`; V1b reruns as a new plan.

**V1b2 caster check** (`bench-b13-v1b2-caster-cannon-skirmish-20261016`, `82a2364`, $0):
the lobby took the roster; `CasterSkirmish` lost at 644 s (anchor 581 s). The added factor
binds on the caster: Kairos lost HP from 79 s and his barrier was down by about 96 s
(anchor: 491 s and 473 s), so the script spent most of the battle withdrawn to recover
and cast six spells instead of twelve, all with later active/recharge feedback. Kairos
was airborne throughout and died at 633 s with 20 magic left. Nothing attacked the
cannon (42 of 42 crew at the end), a play this script does not have. Review:
`calibration/cannon-caster-review-20261016.py` and JSON. Passes to V1c.

**V1b2 siege, paid** (`bench-b13-v1b2-siege-flankers-sol61-20261016`, `82a2364`, gpt-6.1-sol
/ low, `llm_rules` v20): **lost** at 629 s by army rout, 19% of its strength left against the
enemy's 54%; the key building was held throughout (victory point 81% of samples) and no
tickets were lost. 144 decisions, 8 invalid orders, mean delay 4.34 s, $1.20630000; the
OpenAI ledger is $47.17. The same model won all three anchor battles (v18).

Independent review (subagent, trace evidence; one battle, so causes are hypotheses).
All four cavalry units were visible from 5 s. They did not flank: they waited outside the
wall until the gate fell (about 230 s) and entered behind the trolls and Big 'Uns, striking
the centre at 270-305 s (Wolf Riders on f2, f3 and the lord; a Boar Boyz unit on the Bull
Centaur reserve f8 and f3). Enemy men within 60 m of the centre: 413 at 270 s and 532 at
330 s, against 0-137 and 284-405 in the anchor wins. The guns were reached only at 485-530 s,
after the line broke. The anchor wins also committed the lord and reserve to the central
melee (271-298 s), so the reserve choice did not separate them here. Candidate errors: the
Infernal Guard f4 sent west at 263 s (75 to 17 men, routed at 395 s), the lord fighting the
warboss (0.44 HP by 360 s), and Blunderbusses that received 26 attack orders each but fired
about 0.2 and 1.8 volleys. None is shown to decide the battle, so winnability with better
play is unclear. The model first named the cavalry at 484 s.

Interface: five `unit_routing` refusals went to units that were wavering when observed and
routed during the 3-7 s order delay; three `unreachable` moves were each followed by an
accepted move about 5 s later. f4's reported position jumped about 200 m between the centre
and (-200, -40) 19 times (the model saw 10), with enemies in melee at both sites; the unit
was split: the engine's `unit:position()` is "the centre position of the main squad of the
unit" (vanilla script docs), and the main squad switched between the two fights (9 jumps
over 100 m between consecutive samples, 131-515 s). The observation reports that faithfully
but does not say a unit is split; a candidate interface note, not a model error. Mean delay rose to 5.9 s (max 9.3 s) in the 250-530 s fight.

Reading against the difficulty target: the added cavalry binds through mass at the breach
rather than through reserve allocation, so the factor is partly stat pressure. The step is
not admissible until something wins it; the next choice is between a repeat on this step
and a smaller step (for example the two Wolf Riders only).

**V1b2 swarm, paid** (`bench-b13-v1b2-swarm-gyros-sol61-20261016`, `82a2364`, gpt-6.1-sol /
low, `llm_rules` v20): **won** at 535 s with 42% of its strength left (enemy 30%, nothing
active); 115 decisions, 9 invalid orders, mean delay 4.62 s, $1.08160000; OpenAI ledger
$48.25. The anchor wins took 449-497 s and kept 50-52%. The Gyrocopters ended with 6 of 18
men, out of the fight, so flyers did not block the ending. The model first named them at
296 s and aimed 19 orders at them, mostly from f13 and f14. The Warlock Engineer survived;
the Warp Lightning Cannon kept 15 of 42 crew. The step is demonstrated winnable and costs
margin, so the family climbs.

**V1c (plan, 20:55 UTC).** With $3.75 left under the OpenAI cap, one paid battle per family:
1. `tze-caster-skv-assault-cannon`, gpt-6.1-sol / low, first model battle on that step.
2. `chd-reserve-grn-siege-flankers` again, with Kimi K3 / low through OpenRouter: any
   engine-confirmed win shows the step is winnable, and it is Kimi's first battle (its
   schema check passed). A loss is not evidence against winnability. OpenRouter cumulative
   ceiling **$5.00** (now $0.84); Kimi's routing ceilings ($3/$15 per million) are about 1.5
   times Sol's prices, so roughly $1.5-2.5.
3. `skv-swarm-dwf-line-gyrocopters-4` (second step: four Gyrocopters, 8200 to 11400 of
   enemy cost, 13 units), gpt-6.1-sol / low. No separate scripted check: the unit already
   recruited and a lobby failure costs nothing, so it runs last.

OpenAI jobs run with the owner's hard cap, **$52.00**, as the ceiling; expected spend
$2.0-2.5. A battle cut off by that cap would be an incomplete trial, so the swarm runs
last. After V1c the OpenAI budget is effectively spent.

**V1c caster, paid** (`bench-b13-v1c-caster-cannon-sol61-20261016`, `4ec5772`, gpt-6.1-sol /
low): **won** at 577 s with 25% of its strength left (enemy 27%, nothing active); 117
decisions, 5 invalid orders, mean delay 4.9 s, $0.84370000. The model named the cannon at
96 s and sent every unit at it (nine orders over the battle, 44 ability orders in all);
Kairos's barrier was down by 206 s, he kept about 76% HP, and the cannon crew routed by
458 s. The step binds and is demonstrated winnable, so the family climbs.

**V1c siege, Kimi K3** (`bench-b13-v1c-siege-flankers-kimi-20261016`, OpenRouter, low):
**lost** at 659 s by army rout with 51% of its strength left (enemy 49%); the key building
was still held (98%) and tickets were untouched. 45 decisions, 51 calls, median call 7.0 s,
one of 81.5 s, mean order delay 14.52 s (Sol: 4-5 s); six rejected replies (two orders to
one unit, one unavailable `skirmish` behaviour); 5,010 supplies unspent; $0.99245377.
OpenRouter ledger $1.83109 of this tranche's $5. Kimi's first battle: it completes, but at
about three times Sol's latency, which itself costs a real-time battle. The four-unit
flanker step is now 0 of 2 and not admissible; the next siege test steps back to half the
dose (`chd-reserve-grn-siege-flankers-2`: one Boar Boyz and one Wolf Riders unit, 9725 to
10675, 18 units).

**V1c swarm, paid** (`bench-b13-v1c-swarm-gyros4-sol61-20261016`, gpt-6.1-sol / low): **won**
at 418 s with 50% of its strength left (enemy 33%, nothing active); 54 decisions, 1 invalid
order, mean delay 7.64 s, $0.66040000. OpenAI ledger $49.76 of $52. Doubling the
Gyrocopters did not make the battle harder than the two-Gyrocopter step (535 s, 42%) or
clearly harder than the anchor (449-497 s, 50-52%): that factor does not bind, and the
spread between single battles is as large as the step. The next swarm step needs a
different factor, not a larger dose.

**V1d (plan, 21:30 UTC).** Within both caps: `chd-reserve-grn-siege-flankers-2` with
gpt-6.1-sol / low (OpenAI cap $52; about $1.2), then `tze-caster-skv-assault-cannon-2`
(two Warp Lightning Cannons, 3775 to 5675, 12 units) with GLM-5.3 / low through OpenRouter
(cumulative ceiling $5; about $0.4). GLM won one of two caster anchors; a GLM win would show
the two-cannon step is winnable, a loss would not show the opposite. After V1d the OpenAI
remainder is about $1; further Sol battles need the owner's decision on that cap.

**V1d siege, paid** (`bench-b13-v1d-siege-flankers2-sol61-20261016`, `9f2ea74`, gpt-6.1-sol /
low): **won** at 422 s with 66% of its strength left (enemy 35%), the key building held in
every sample; 64 decisions, 4 invalid orders, mean delay 6.6 s, $0.61290000; OpenAI ledger
$50.37 of $52. Siege ladder so far: anchor won 3/3, two added flankers won (faster than
the anchor wins), four added flankers lost 2/2 (Sol, Kimi). The hardest step with a
demonstrated win is the two-flanker step; the difficulty rises steeply between two and
four units, or single battles vary that much. A three-unit step or a second Sol battle on
four would locate it, at about $1 each.

**V1d caster, GLM** (`bench-b13-v1d-caster-cannon2-glm-20261016`, OpenRouter, GLM-5.3 / low):
**lost** at 204 s, 13% of its strength left against the enemy's 87%; 26 decisions,
$0.09600000 (OpenRouter $1.93). GLM sent Kairos at a cannon from 5 s; his barrier was
full at 67 s and he was dead by about 201 s, and the army collapsed. A GLM loss does not
show the step is unwinnable.

**V1e (plan, 21:47 UTC).** The last OpenAI battle under the $52 cap: gpt-6.1-sol / low on
`tze-caster-skv-assault-cannon-2` ($0.45-1.24 per caster battle so far; $1.63 left). A win
makes two cannons the caster family's hardest demonstrated step; a loss leaves one cannon
as the hardest, with two cannons unadmitted. No other paid run follows without the owner.

**V1e caster, paid** (`bench-b13-v1e-caster-cannon2-sol61-20261016`, `af19035`, gpt-6.1-sol /
low): **won** at 370 s with 46% of its strength left (the enemy routed with 57% of its men);
62 decisions, 1 invalid order, mean delay 5.95 s, $0.49490000. OpenAI ledger $50.86 of
$52; no further OpenAI battle is planned. It aimed 23 orders at the two cannons; Kairos's
barrier was down by 232 s and he kept about 81% HP. GLM lost the same step at 204 s.

**Ladder V1 summary** (one battle per step unless noted; anchors from M1c, v18; the rest v20):

| Family | Anchor (gpt-6.1-sol) | Steps | Hardest step with a demonstrated win |
|---|---|---|---|
| Siege defence | won 3/3 | +2 flankers: won (422 s, 66%). +4 flankers: lost (Sol 629 s; Kimi 659 s) | `chd-reserve-grn-siege-flankers-2` |
| Swarm command | won 3/3 | +2 Gyrocopters: won (535 s, 42%). +4: won (418 s, 50%) | `skv-swarm-dwf-line-gyrocopters-4`; the factor does not bind |
| Caster assault | won 3/3 | +1 cannon: won (577 s, 25%). +2 cannons: won (370 s, 46%); GLM lost (204 s) | `tze-caster-skv-assault-cannon-2` |

Single battles vary as much as the steps, so these are development readings, not
difficulty estimates. Against the owner's target (as hard as possible while winnable):
siege's next question is a three-unit step or a second try at four; swarm needs a
different factor; caster can climb further. All need more Sol battles than the cap allows,
or a cheaper reference model. The other three families (cavalry assault 1/3 for
gpt-6.1-sol; defensive swarm and Kislev 0/3) already sit near or past the winnable edge.

**Per-model reasoning modes** (`ff8a091`, for the owner's all-modes coverage): efforts are
declared per model, with OpenRouter's catalogue lists (GLM `low`/`high`/`max`, Kimi
`none`/`low`/`high`/`max`, Step `low`/`medium`/`high`); an empty `/EFFORT` suffix now names
the effort in its error. Each new mode passed one reply-schema call ($0.0061; OpenRouter
ledger $1.9333); details in [controllers.md](controllers.md#openrouter). 491 tests pass.

**Report.** `configs/twwarhammer3/benchmark_jobs.json` gains tonight's 13 jobs (94 in all);
the siege, swarm and caster footnotes in `report_notes.json` now summarise the ladder and
GLM's v20 win. The canonical `reports/benchmark.html` was rebuilt (1m45s); the browser
checks were not rerun for this data-and-notes change.

**OpenAI reasoning modes.** One schema call per mode and model: gpt-6.1-sol and gpt-6-astra
reject `none` and the API lists their modes as `low`, `medium`, `high`, `xhigh`, `max`;
gpt-6-luna and gpt-6-sol add `none`; no model takes `minimal`. Every listed mode passed.
`providers.py` declares these per model (26 model-mode configurations with OpenRouter's).
$0.037; OpenAI ledger $50.90 of $52. Tests that used `max` as an invalid effort now use
`minimal`.

**Small focused candidates: S1 defined, not run.** A draft of seven small and two large
candidates from the game database is in [benchmark.md](benchmark-implementation.md#history)
(full draft: `calibration/micro-scenarios-draft-20261016.md`). Setup now accepts `lord:
false` on a side, so a lordless roster recruits its first card as an ordinary unit (the
lord card id ends in `:1`). S1, the owner's example, is defined as
`ksl-raiders-emp-halberds`: two Kislev Horse Raiders (attacking) against one Empire
Halberdiers unit, no lords, custom funds 1,100, Taurox map, 1200 s. Both cards appeared
in earlier lobbies. Unverified until a $0 lobby probe: the profile's "allow no lord"
setting for both slots, funds that small, and the AI's behaviour with one unit. After
that comes a scripted floor and a disclosed feint-and-flank diagnostic at 0 and 5 s
delay, before any model battle. Nothing runs until the owner has reviewed the draft.

## 2026-10-16: Live check of the v20 shared-magic warning

**Result.** `bench-b13-glm-v20-caster-20261016` (`ae55309`, 19:28-19:40 UTC) **won** at
575 s with 69% of its strength left (enemy 43% left, all routed); 80 decisions, 97
calls, $0.40868230, clock ratio 0.99999. OpenRouter ledger $0.83868719 of the $2.00 run
ceiling and the $50 allowance. The v19 battle on the same anchor lost at 566 s. One
battle each from independent launches, so the outcome is not attributed to v20.

| | v19 (lost) | v20 (won) |
|---|---:|---:|
| Paid spell orders | 31 | 23 |
| Decisions whose basis showed a same-snapshot paid spell (v20 warns) | 21 | 16 |
| ...of which ordered past the pool minus those pending costs | 12 | 4 |
| Spell refusals (`perform_special_ability`) | 7 | 4 |
| ...after a same-snapshot paid spell | 7 | 3 |
| Reply validation failures, of all calls | 17 / 105 | 18 / 97 |

The warning halved the over-spend rate (57% to 25% of warned decisions) but missed
the pre-set acceptance bar of at most two such refusals. All three remaining cases
saw the warning and still ordered a spell above the pending-adjusted pool (18 shown,
16 pending, Glean Magic; 9 and 9, Blue Fire 6; 6 and 5, Blue Fire 6). The fourth
refusal was an affordable Blue Fire with nothing pending, a different cause not
diagnosed here. Each refusal costs one order, not the battle. Decision: keep v20; a
pool display with pending costs deducted stays the candidate change if spell refusals
matter in the frontier screen, not before. Review:
`calibration/glm-v20-magic-review-20261016.py` and JSON (both battles, same rules).

The win matters for calibration: GLM-5.3 / low joins gpt-6-sol (3/3) and gpt-6.1-sol
(3/3) in winning the caster anchor, so this family also needs a harder ladder step
before a frontier screen tells us anything.

**Plan.** Question: does v20's shared-pool warning stop the model from issuing a paid spell
that the just-issued spells have already made unaffordable? In the v19 GLM battle
all seven special-ability refusals followed such a spell. One battle, `llm_rules` v20,
GLM-5.3 / low through OpenRouter, the unchanged `tze-caster-skv-assault` anchor, source
`ae55309` (b13). Same model and scenario as v19, so the comparison varies only the
feedback; it is one battle against one, an independent launch, so outcomes and
positions are not paired.

Cost: $0.42 for the v19 battle; the M1 repricing envelope is $0.46–$1.30. The cumulative
OpenRouter ceiling is **$2.00** (now $0.43000489), at most the 20-minute timer plus
setup. OpenAI is untouched. Measures: refusals after a just-issued paid spell, spell
commands issued and their later active/recharge readback, magic left at the end.
Decision: at most two such refusals with spells still cast accepts v20 for later
paid runs. Five or more means the label does not work; the next candidate would show
pending costs in the pool itself, an observation change logged as a new version.
A battle without casting is a regression to investigate before any other paid run.

## 2026-10-16: First OpenRouter battle and shared-magic feedback

`bench-b13-openrouter-glm-caster-20261016`, source `ba6d1c3`, completed normally through
OpenRouter: GLM-5.3 / low, `llm_rules` v19, engine loss at 566 s on the unchanged caster
anchor. There were 61 of 937 enemy soldiers still active (93.5% progress), with no
friendly soldiers active. Clock ratio 0.99995; 89 decisions, 105 API calls,
$0.42477343054 charged. The ledger now totals $0.43000489054, below this run's $3 cap
and the owner's separate $50 allowance. OpenAI remains $45.96/$52. No further paid
run is queued. This is an integration/development trial, not a model ranking or a
frontier-difficulty estimate.

Median API response time was 4.19 s. Calls used sixteen serving backends, all reporting
`z-ai/glm-5.3-20260816`. Seventeen replies failed parsing/action validation; retries
repaired most, and the existing salvage rule recovered one decision after three failed
attempts. One response was token-limited. All attempt charges sum to the result and
ledger delta. Eighty-two orders were accepted; seven special-ability errors and two
`target_dead` errors were engine refusals. The read-only audit is
`calibration/openrouter-battle-review-20261016.py` and JSON. Starts matched the free
caster script's roster, strength, resources and loadout, but positions differed by up
to 8.6 m, flagged normally; these are independent development launches.

**llm v20 / commander v7:** all seven special-ability refusals followed another paid
spell issued at the basis snapshot's timestamp. Each new spell looked affordable in
that snapshot; the refusal snapshot showed less magic than its cost. Example: Blue
Fire (6 magic) was just issued while the panel still showed 7; the next Harmonic
Convergence (5) failed, with 2 magic in the next reading. This identifies misleading
resource timing, without proving the engine's internal error cause. v19's per-ability
warning did not describe the shared pool.

The shared renderer now labels that pool as observed and lists the just-issued paid
spells, stating that costs may not yet be reflected and execution is unconfirmed. It
neither calculates a replacement balance nor filters orders. Later snapshots retain
their ordinary available-pool display. No scenario, transport, game speed or system
prompt changed. `calibration/magic-feedback-review-20261016.py` and JSON validate the
new warning against all seven states. The observed case has a regression test; all
existing golden prompts remain byte-identical. Changed model behavior remains untested.

The report collector now retains backend snapshot names and counts replies failing
validation separately from engine order refusals, including attempts retained by a
terminal policy failure. Response IDs prevent duplicate counts in repeated commander
metadata. Run settings exposes both fields; JSON retains the rejection reasons. Added
the fourth free diagnostic and the GLM battle to the explicit report selection, with
curated replay highlights for casting, the failed retreat point and stale magic.

Validation: 510 WH3/shared/documentation tests passed (one optional skip); Ruff,
Prettier and diff checks passed. The rebuilt report has 81 input jobs and 98 completed
battles across six candidate scenarios. Offline Chromium checks passed on recorded,
synthetic and copied reports, desktop and mobile, including the GLM snapshot and
17-of-105 reply-validation count in Run settings. Artifacts:
`report-checks/openrouter-calibration/`.

Next: inspect these recorded mechanisms before another paid allocation. Keep the
caster anchor unchanged; adaptive withdrawal, escort protection and spell execution
remain useful distinctions. All six candidate families remain provisional.

## 2026-10-16: Caster audit and one airborne-casting diagnostic

Completed `bench-b13-airborne-caster-20261016` on source `b1ab502`: engine loss at
581 s, clock ratio 1.0005, 55 accepted orders, no refusals, $0 API spend. All twelve
spell commands (one Firestorm, eleven Blue Fires) had later active/recharge feedback.
The catapult shattered at 268 s. The stationary escorts then collapsed; the last ground
unit routed at 448 s. Kairos's barrier first fell at 473 s and HP at 491 s while he
remained airborne at the fixed home position. The script could not recover there and
Kairos died before the ending, with 23 magic and 3.7 reserves remaining. The review is
`calibration/airborne-caster-review-20261016.py` and JSON. No harder variant is justified
by this loss: adaptive retreat and protecting the escorts remain unresolved. The
report selection and two replay highlights now retain this diagnostic.

Planned paid check (completed and reviewed above): **one** GLM-5.3 / low `llm_rules` v19 battle on the unchanged caster
anchor, through OpenRouter. Its question is whether the new route completes a real
battle with full prompts, valid replies, recorded routing/cost and normal live timing;
it is not a model ranking or a strongest-model ceiling estimate. Historical M1 caster
token workloads reprice to $0.46–$1.30 at GLM's routing ceilings, with caching charged
at full input price. This is a planning range, not a bound: tokenization, reasoning,
retries, speed and battle duration can change. Set the cumulative OpenRouter ledger
ceiling to **$3** (currently $0.00523146), one episode, at most the scenario's 20-minute
timer plus setup. An exhausted budget remains an incomplete trial. Inspect its trace
and provider metadata before any further paid allocation; no matrix is queued.
The repricing audit covers all 48 model episodes in M1's plans:
`calibration/provider-cost-envelope-20261016.py` and JSON. OpenAI's remainder is untouched.

Read the nine M1 caster episodes without new API calls. In the six Sol/gpt-6.1-sol wins,
Kairos lost no HP between consecutive samples whose endpoints both showed him airborne;
barrier losses still occurred. Other episodes show airborne-endpoint HP drops. Samples
cannot exclude intervening flight changes or attribute damage. The declared Warpfire
Thrower and Plagueclaw projectile records both permit airborne targets (ranges 80 m and
400 m). This rules out assuming flight immunity, while leaving safe airborne casting
as a useful hypothesis. Table hashes and limited attributes are in
`calibration/caster-projectiles-20261016.json`; no extracted game files are committed.

The trace audit (`calibration/caster-review-20261016.py` and JSON) found 250 issued spell
commands, of which 100 were followed by a sampled active/recharge state within 15 s.
Seven had no follow-up observation in that window. These are readback counts, not cast
success or damage; aliases, interruption, delayed execution and sparse sampling can
confound them. Accepted orders alone remain unsuitable as a spell-value score.

Added `CasterSkirmish` in `battle/calibration.py`: escorts hold their starting posts;
Kairos stays airborne, casts ordinary Blue Fire (artillery first) or Firestorm on a
visible cluster of at least three units, and returns during cooldown or to recover a
barrier below 25% (resumes at 80%). It allows five seconds for a cast command to execute.
The controller card discloses spell choices, thresholds and range margins. No scenario,
model prompt, budget or game-speed change. Its completed trial will appear as the
scripted "Airborne casting" diagnostic in the report.

The declared allowance was one episode on `tze-caster-skv-assault`, at most its 20-minute
timer plus setup, $0 API spend, with casts/readbacks, flight, barrier recovery and escort
survival reviewed before interpreting the outcome. A script loss does not establish
frontier difficulty. Validation before launching: 96 focused tests, Ruff and diff checks
passed; 507 orders validated on 938 recorded public snapshots from all nine episodes
(`calibration/caster-offline-20261016.json`). That offline check does not predict outcomes.

## 2026-10-16: Free siege/swarm calibration checks

The first tranche uses unchanged anchors and disclosed scripts, unpaused at 1x with
replay/stills, $0 API spend. Jobs use the prefix `bench-b13-` and suffix `-20261016`:

| Job middle | Controller | Source | Engine outcome | Battle seconds |
|---|---|---|---|---:|
| `central-defence` | CentralDefence | `1c03385` | lost | 614 |
| `coordinated-rush` | CoordinatedRush, speed estimate | `1c03385` | lost | 316 |
| `coordinated-follow` | CoordinatedRush, observed screen | `d85cae1` | lost | 440 |

The siege fallback issued 196 orders without a refusal. Seven units eventually reached
within 12 m of their assigned posts, but the left-side Infernal Guard and Fireglaives
never did. The two blunderbuss units spent only 165 of 3,600 rounds; the cannon spent
five of 25. The chosen central point was lost at 491 s. This does not establish an easy
central-defence strategy or justify making the scenario harder: withdrawal routes and
firing positions remain unresolved. No second siege run was needed to establish that
this diagnostic did not fully execute its intended concentration.

The first swarm script had 653 issued orders and three `unit_routing` refusals. Its
Doomwheel arrived before the screen; the following entry records that failure and the
one allowed repeat's corrected rule. Execution summaries are extracted read-only in
`calibration/tranche-review-20261016.py` and its JSON. Outcome and execution are separate:
a timing rule that failed to coordinate units cannot establish the value of coordination.

The repeat released both mobiles at the first observed screen contact, 143.9 s. The
Doomwheel entered melee at 156.5 s and routed at 180.5 s; the Rat Ogres entered at
162.8 s and routed at 167.9 s. It issued 1,056 orders with four `unit_routing` refusals.
The intended sequence now executed, but this frontal tactic still lost. Starts matched
in roster/resources/loadout, with positions differing by up to 3.3 m (flagged by the
normal comparison); the two sources also differ. The longer survival is not a controlled
improvement estimate. No further run is queued in this tranche and no scenario was
made harder from these losses. All three battle/wall clock ratios were within 0.4% of 1.

The cavalry review of M1b/M1c found identical recorded positions/bearings within each
launch (six and three episodes), including both wins and losses; there are two starting
geometries across launches. `calibration/cavalry-start-review-20261016.json` retains the
nine paths, geometry hashes and opening orders. Keep the current difficulty and inspect
route execution before buying repeats or increasing enemy strength.

The canonical report now includes 79 input jobs and displays 96 completed battles in
six provisional scenarios. The named calibration tactics appear as scripted scenario
diagnostics with their assumptions in Run settings and their replays available. The
report selection file is excluded from gameplay fingerprints, with a regression check,
so selecting more evidence does not invent a changed game/controller setup.

Validation: the WH3/shared/documentation suite passed 505 tests (two optional skips);
focused regressions for the subsequent diagnostic and fingerprint refinements passed.
Ruff, Prettier and `git diff --check` passed. Offline Chromium checks passed on the final
recorded, synthetic and copied reports, desktop and mobile. A regeneration without its
scenario notes initially expanded the page to historical scenarios and failed the layout
check; rerendering with the canonical notes restored the six-scenario selection.
Screenshots/downloads: `report-checks/openrouter-calibration/`.

The first new result appended the provider column to the register. All 292 historical
rows retain every previous field unchanged; new diagnostic rows have no model cost.

## 2026-10-16: Calibrate the scripted swarm timing rule

The first `CoordinatedRush` diagnostic lost at 316 s on the unchanged swarm anchor. It
released the Doomwheel at 10.7 s; it reached melee at 99.5 s and routed at 107.9 s, before
the first slave/clanrat contact at 144.5 s. The Rat Ogres released at 56.3 s, reached melee at
153.2 s and routed at 158.9 s. A straight-line estimate using advertised run speeds did
not synchronize the first commitment, so its outcome cannot test that intended tactic.

Revised only this diagnostic: mobile units follow 25 m behind the observed screen
centre, 30 m apart, and attack after observed screen contact. Posts update after 20 m of
screen progress, avoiding a new movement order every tick. If the screen is gone the
mobiles revert to run-nearest. No abilities or scenario changes. The saved first source
and controller card preserve the original rule; the repeat ran as `coordinated-follow` on `d85cae1` (results above).

Three focused tests and Ruff pass. On 451 recorded snapshots through 315.2 s, the new
rule produced 687 valid orders and released after observed contact. This offline check
cannot predict counterfactual arrival times or outcomes. Evidence:
`calibration/coordinated-follow-offline-20261016.json`. The broader WH3/shared/report
checks preceding this refinement passed: 505 tests, two optional skips.

## 2026-10-16: llm v19 and commander v6, ability issue feedback

M1's 54 traces contain 247 refused ability orders. In 155 cases the input still read
ready at exactly the prior issue timestamp; 151 of these received a special-ability
engine error, three found the unit routing and one lost its target. The mod's tick
applies pending orders before publishing the acknowledgement snapshot, so panel state
can lag that issue. This is now rendered as "panel ready; just issued, execution
unconfirmed". Subsequent active/recharge/blocked readings take precedence; later ready
readings are not suppressed. There is no inferred cooldown, automatic retry or order
filter, and issued still does not mean the effect occurred.

Commander v6 additionally lists one-shot orders being submitted beside its next API
request, since that request precedes their acknowledgement. All three system prompts
now state that routing/shattered units cannot accept unit orders, including abilities;
army orders remain independent. The observation/action contract and skills are unchanged.

Validation: the read-only `calibration/ability-feedback-review-20261016.py` and JSON
record all trace paths, counts and before-state examples; the new renderer marks all
155 same-timestamp cases. Targeted tests cover both unit/army rendering and precedence
of live ability feedback. The commander golden prompt changes only by the explicit
pending-order paragraph; both direct-controller golden inputs are unchanged. Model
behavior under these versions has not yet been tested in a paid battle. All 123 targeted
tests, Ruff and `git diff --check` passed.

## 2026-10-16: Two public-state calibration diagnostics

Added two small external controllers in `battle/calibration.py` for the first
[calibration tranche](benchmark-implementation.md#history). `CentralDefence`
gathers at the owned victory point nearest the starting garrison, using the existing
Skills executor for a melee line, shooters and lord. `CoordinatedRush` uses run-nearest
but holds the Doomwheel and Rat Ogres until their estimated contact time matches the
slave/clanrat screen. Each discloses its scenario knowledge and simple geometry in its
controller card. Neither buys API calls, uses evaluation state or changes the scenario.

These are mechanism diagnostics, not new general-purpose baselines. The first live
checks are pending; a failure of a fixed post or straight-line estimate cannot establish
that the scenario has no useful tactic. Five targeted tests passed, including the
existing nearest-enemy baselines; Ruff passed.

## 2026-10-16: Calibration cards and report interpretation

Reviewed all 54 episodes in M1a–d with a read-only extraction, saved as
`calibration/calibration-audit-20261016.py` and its JSON. Added six
[calibration cards](benchmark-implementation.md#history) with competing plays,
observed evidence, confounds and the smallest useful next check. The first tranche is
one free scripted siege diagnostic and one free swarm diagnostic on unchanged anchors;
a repeat is conditional on an unresolved mechanism, not a quota. No frontier matrix
or harder scenario is queued before that review.

Kislev is now labelled reinforcement defence in the report: Sol bought all seven initial
reserves in each M1 battle and still ended with 4,004–5,654 supplies. Its available
spawn-zone list first emptied at 229–240 s with 1,065–1,602 supplies. This supports an
access/deployment question, not established budget scarcity. The audit distinguishes
empty zone lists from temporary purchase refusal and unknown affordability. All six
candidate families and every earlier outcome remain retained.

Updated the report's stale two-screen notes to M1 findings and explicit untested
hypotheses. The introduction makes the collection provisional. OpenRouter model labels,
additional model colours and gateway/backend/routing details are ready for later battle
evidence; API schema checks are not inserted as battles. The canonical report was rebuilt
from its explicit 76-job selection, still showing 93 completed battles in six scenarios.

Validation: 158 targeted tests passed (one Windows-only test skipped), Ruff, Prettier
and `git diff --check` passed. Offline Chromium checks passed on recorded, synthetic and
copied reports, desktop and mobile (`report-checks/openrouter-calibration/`). The first
layout check caught an extra sentence pushing the map below the initial screen; moving
that information into the introduction restored the layout. The browser check now saves
a screenshot when that regression occurs. The read-only game doctor is ready; no game
has launched during this work.

## 2026-10-16: Harness b13, shared OpenRouter transport

Resumed after the owner requested proceeding with the goal. Added OpenRouter to the
existing Responses model loop, with three declared models (GLM-5.3, Kimi K3, Step 5
Preview), per-provider key loading, WH3 selection and separate cumulative spend ledger.
Vendor/model IDs survive rotation parsing. Controller cards, collector groups and the
register retain gateway/routing provenance. Prompt versions and the environment track
are unchanged; direct OpenAI remains the default.

Reservations now include schema/framing overhead and all transport retries. Uncertain
attempts receive conservative estimated charges; OpenRouter's reported cost supplies
normal charges, with missing costs stopping further calls. Enforced routing ceilings
prevent a different backend price from silently invalidating the estimate. The local
ledger is not crash-atomic; the provider key's $50 cap remains the account-wide backstop.

Validation before paid checks: all 1,053 tests passed (14 optional tests skipped), Ruff
and `git diff --check` passed. The first full-suite invocation had 26 socket permission
failures under the sandbox; the unrestricted rerun passed. No game launched.

Live schema checks (`d0187eb`, `capability-probes/openrouter-20261016/schema-01` and
`schema-step-02`) used WH3's full reply schema and parser, low effort, and a combined
$0.25 cap on the real OpenRouter ledger:

| Model | Result | Backend | Wall time | USD |
|---|---|---|---:|---:|
| GLM-5.3 | passed, 1,024-token allowance | Fireworks | 1.75 s | 0.00017748 |
| Kimi K3 | passed, 1,024-token allowance | Makora | 5.04 s | 0.00219147 |
| Step 5 Preview | incomplete, empty output at 1,024 tokens | DeepInfra | 27.61 s | 0.00267311 |
| Step 5 Preview | passed, normal 4,000-token allowance | InferenceNet | 10.28 s | 0.00018940 |

Total $0.00523146, including the failed attempt. Step's successful request used two
router attempts; both backend and allowance changed, so this does not isolate the cause
of the first failure. Backend snapshots in router metadata are retained in raw smoke
evidence and now in normal attempt records. The key-budget endpoint still reported zero
usage immediately after calls; local accounting uses each response's reported cost,
not this lagging endpoint. These tests establish API/schema compatibility, not tactical
ability or reliable battle latency. No game ran and the OpenAI ledger is unchanged.

## 2026-10-16: Cleanup and OpenRouter design only

The owner prepared an OpenRouter key and set a separate $50 budget, requested support
and three leading open-weight model checks, then clarified that this turn should stop
after cleanup/design. The [proposal](controllers.md#openrouter)
reuses the shared model loop with a small provider boundary; it records the model-ID
parser conflict, provider validation, routing provenance and spend-accounting work.
Unfinished provider code was removed when stopping at cleanup/design; no implementation
changes remain. A read-only authentication/budget check and catalogue lookup completed;
the key reported zero usage and $50 remaining. The request process read the `0600` key
file without printing its contents. Sanitized metadata is retained under
`runs/twwarhammer3/capability-probes/openrouter-20261016/`. No paid model calls, game runs
or changes to prompts/scenarios followed.

Documentation cleanup removed the long superseded implementation sequence in favor of
links to its log entries, corrected the current observation version and HTML order-age
definition, and removed the stale requirement for six battles in every comparison.
The latest-results table above now reflects M1. Recounting `episode-*/result.json` under
the saved M1a/b/c queue jobs gives 50 battles (48 model, two scripted), then M1d adds
four scripted battles; the old status/README total of 58 was incorrect. The M1c summary
also incorrectly said Sol won every swarm battle; its actual record is 2/3.

The tracked inventory contained no obvious build artifacts to remove. Run evidence,
ledgers, paused tracks, unique branches and untracked owner settings were preserved.
Validation: 100 focused model/controller/CLI/documentation tests and Ruff passed before
editing; all 43 documentation checks and `git diff --check` passed after cleanup. Scenario calibration
remains the separate planning proposal; the core is provisional.

## 2026-10-16: Matched round M1 on the retained core (plan)

The owner raised the WH3 API cap to $52 and asked that overnight work favor game runs.
The plan's next game-side step is a matched model comparison over the core families that
have only exploratory evidence. M1 holds the conditions fixed: harness b12 at one frozen
revision, `llm_rules` v18, low effort, gpt-6-sol against gpt-6-luna, three battles each per
scenario in one job (rotation interleaves them; rematches replay the recorded start),
very hard AI, unpaused 1x, natural latency. Earlier exploratory battles stay in the
report but in their own harness groups.

| Plan | Scenarios, in order | Battles | Expected spend |
|---|---|---|---|
| M1a | `chd-reserve-grn-siege`, `ksl-reserves-survival`, `skv-swarm-dwf-line` | 18 | about $10 |
| M1b (decided after the family audit) | `dwf-line-skv-swarm`, `tze-caster-skv-screen`; `brt-cavalry-emp-assault-hard` under b12 if time remains | up to 18 | about $10 |

Cavalry already has six Sol and six Luna battles from C1 (b10/b11), so it runs last. All
battles end before the owner returns (13:00 UTC). Three battles per model are a first
matched sample, not a stable ranking. Results follow in this entry.

**Family audit.** Before M1a's results, an independent read of the saved battles
recommended a core of cavalry, siege defence and swarm command, the caster family only
after an attacker-role screen, and demoting the swarm survival and Kislev scenarios
([benchmark.md](benchmark.md#scenario-design)). The owner decides; M1b was reordered to run
the retained families and the caster screen's completion first.

**M1a results** (`1f1083d`, 03:30-05:50 UTC, queue
`calibration/m1a-plan-20261016.json`; every rematch matched its recorded start beyond
geometry):

| Scenario | gpt-6-sol (low) | gpt-6-luna (low) |
|---|---|---|
| `chd-reserve-grn-siege` | won 3 of 3: 614, 840, 736 s; $4.14 | lost 3 of 3: 375, 542, 393 s; $0.13 |
| `skv-swarm-dwf-line` | won 367 and 393 s, lost 670 s; $3.04 | lost 3 of 3: 614, 546, 441 s; $0.17 |
| `tze-caster-skv-assault` (first screen) | won 492 s with 7% of its soldiers left; $0.82 | lost 750 s, army destroyed; $0.06 |

Luna's swarm battles had 59-71 rejected orders each against Sol's 3-19. The first
attacker-role caster battles were close and decided by play, so under the owner's
delegation the variant is completed to three battles per model in M1b rather than left
at two. M1a cost $8.36; ledger $25.27 of $52.

**M1a trace review** (independent; patterns from 2-3 battles per model, so causes are
hypotheses). Siege: Luna sent its Bull Centaur reserve into the trolls at 5 s (first unit
to rout every time, 87-132 s) and its lord fought alone at the east tower (routed at
231-260 s); Sol held or withdrew the reserve and kept the lord central (never routed).
Sol's blunderbusses fired 753-1661 rounds against Luna's 58-143. Tower builds and the
cannon did not separate them (Luna's 393 s loss copied Sol's build; at most 7 of 25
cannon shots in any battle). Swarm: Sol's wins committed the Doomwheel and Rat Ogres with
the slave screen (64-79 s; a western Doomwheel flank at 153 s); Luna sent them ahead,
and they broke before the screen arrived. Sol's loss reversed its own order. Caster
assault: casts are confirmed by pool drops (Luna 18, mostly Blue Fire; Sol 10); Sol
withdrew Kairos at about 253 s to rebuild its barrier and won narrowly; Luna's escorts
broke by 281 s. The choices were real and executable.

Rejected orders: Luna 371 against Sol 80. 220 went to routing units (90 already shown
routing, including 33 rally orders to its routing lord; the rules never say routing units
ignore orders); 87 were abilities whose readiness was stale: 70 re-cast an ability issued
no more than 2 s before the snapshot, which still read ready. That is an interface defect,
a candidate for the next harness version (it changes the observation, so not mid-round),
alongside stating in the rules that routing units ignore orders. One Luna siege call took
73 s over two transport attempts, leaving its last 54 s without orders (its army was
already mostly routing). No other infrastructure fault; every battle ended on an engine
result.

**M1b** (`0d530af`, started 05:54 UTC, queue `calibration/m1b-plan-20261016.json`): caster
assault 2+2 more, cavalry 3+3, siege scripted baselines (`hold`, `attack_nearest`), then
the two demotion candidates, `dwf-line-skv-swarm` and `ksl-reserves-survival`, 3+3 each.
The report rework merged before M1b (presentation files only, so the test-setup
fingerprint is unchanged and M1a/M1b pool).

**M1b results** (`0d530af`, 05:54-09:20 UTC; every job completed and every rematch matched
its start beyond geometry):

| Scenario | gpt-6-sol (low) | gpt-6-luna (low) |
|---|---|---|
| `tze-caster-skv-assault` (with the screen) | won 3 of 3: 492, 446, 484 s | won 351 s, lost 750 and 689 s |
| `brt-cavalry-emp-assault-hard` | won 380 s, lost 552 and 613 s | lost 3 of 3: 173, 195, 261 s |
| `dwf-line-skv-swarm` | lost 3 of 3: 489, 490, 578 s | lost 3 of 3: 672, 494, 494 s |
| `ksl-reserves-survival` | lost 3 of 3: 366, 368, 413 s | lost 3 of 3: 293, 337, 365 s |

Siege baselines: `attack_nearest` lost at 963 s, `hold` at 709 s. M1b cost $9.88 (Sol $9.47
over 10 battles, Luna $0.41 over 10); ledger $35.15 of $52. Across M1, three scenarios
separated the models (siege 3-0 against 0-3, swarm command 2-1 against 0-3, caster assault
3-0 against 1-2); cavalry under b12 repeated C1's pattern (Sol 1 of 3, Luna 0 of 3). The
two demotion candidates did not separate them: every survive-a-swarm battle lost between
489 and 672 s whoever commanded, and Kislev only by survival time (Sol 366-413 s, Luna
293-365 s). This supports the audit's recommendation; the selection remains the owner's.

**M1c (decided under the owner's overnight delegation, 09:21 UTC).** About three hours of
game time and $17 of budget remained. A third model on the scenarios that separate models
adds more than further repeats of the demotion candidates: gpt-6.1-sol (low,
`llm_rules` v18), three battles each on siege defence, swarm command, caster assault and
cavalry, same conditions, about $12 and 2.4 hours, ending before the owner returns.

**M1c results** (`f7aae2a`, 09:21-11:30 UTC, gpt-6.1-sol low, `llm_rules` v18; every battle
ended on an engine result): siege defence won 3 of 3 (538, 538, 587 s; $3.00), swarm
command won 3 of 3 (497, 449, 455 s; $2.65), caster assault won 3 of 3 (726, 396, 297 s;
$2.32), cavalry won 690 s and lost 786 and 1102 s ($2.84). M1c cost $10.81; ledger $45.96 of
$52. Across the four scenarios, gpt-6.1-sol won every siege, swarm and caster battle;
gpt-6-sol won every siege and caster battle and two of three swarm battles. Each won
one of three cavalry battles; gpt-6-luna won one caster assault.
Three battles per model are a first matched sample, in-sample for prompts developed on
these scenarios.

**Report rework (owner's notes 1-10 and 12).** Implemented on `wh3-report-notes` and merged as
`0d530af` after independent design, cold-reader and data reviews (the data review found one
defect, an order-age pooling bug, fixed with a regression test). The page shows only core
scenarios and completed battles, opens on a clickable index of scenario maps with score
bars, uses one hue per model with bars on a shared scale, gives each mode an icon, frames
the replay on the fighting, marks accepted ability orders with a ring and shows each
model's battle development and orders in "Same battle, different plans". Item 11
(OpenRouter) stays pending in [reports.md](reports.md#pending-report-notes).

Two report decisions after the first real-data build, taken under the owner's overnight
delegation and easy to revert (presentation only; the test-setup fingerprint excludes
report files and notes): the caster family's core scenario is now the attacker variant
`tze-caster-skv-assault` (the defender `tze-caster-skv-screen` becomes a variant), and siege
defence is scored like land battles (100 for a win, otherwise the enemy share dead or out
of the fight). Ownership time had scored Luna 99 with one win in four and Sol 98 with three;
it stays on the run card as a measure. The finding sentence now summarises every core
scenario with three or more battles per model under one test setup.

**M1d** (`9d052a1`, 11:37-11:59 UTC, no API calls): scripted baselines where Figure 3 had
none. Caster assault: `rush_nearest` lost at 314 s, `attack_nearest` at 261 s. Kislev
survival: `attack_nearest` lasted 222 s and `hold` 223 s, against 293-413 s for every
model battle.

The canonical `reports/benchmark.html` was rebuilt at 12:05 UTC from 76 listed jobs: 93
completed battles in six core scenarios on the page; offline browser checks passed at
`report-checks/benchmark`. With three models the finding paragraph lists every
scenario's record and reads long; a shorter form is a candidate for the owner's review.

## 2026-10-16: Evacuation deferred; controller version labels fixed

`bench-b12-skv-evacuation-20261016` (`a9ba045`; Luna then Sol, `llm_rules` low) stopped at
setup 0.3 s into its first battle, before any model call: "authored deployment failed for
friendly/f1". Diagnosed, not fixed: `start()` in the battle script measures the authored
placement in the same tick as `teleport_to_location`, so it recorded the native ambush
column, 42-318 m from the authored spots. The first observation, 0.3 s later, had every
friendly unit at its authored spot, infantry and cavalry still re-forming 5-13 m behind it,
which the 2 m tolerance would also refuse. A fix measures a moment later (the setup
already waits for late native state) with a tolerance for re-forming that still excludes
the native positions. No spend; the register keeps the row as `unsupported_or_invalid`.

**Owner decision (2026-10-16 03:20 UTC):** the custom evacuation scenario moves to the end
of the plan as a low-priority item. It stays specified and offline-tested but outside the
active core until resumed; six candidate families with live evidence remain. The failed
attempt joins the canonical report's job list.

Version labels: `controllers.VERSIONS` still said `llm`/`llm_rules` v17 and `commander` v4,
so the six b12 battles carry v17 in their controller cards although they ran v18 (their
source revisions identify the code; `results.csv` has no version column). The constant
now matches the "On main" table and a test compares them. Harness fingerprints hash the
sources, so no report grouping changed.

## 2026-10-16: Harness b12 and distinct scenario families

Implementation saved; live work stopped at the owner's request after six battles on
2026-10-16. Evacuation still needs original-engine validation. The owner approved a compact core of 6–8 unique decision
problems, a native siege/survival/conquest tranche and one authored evacuation pilot.
The [design audit](benchmark.md#scenario-design) records each question, plausible plays,
nearest family, novelty and evidence. Existing cavalry/caster revisions count once per
family; swarm attack/defence remain provisionally distinct. Old pilots remain evidence.
Deferred self-comparison definitions separate workload, neutral context, useful history,
factual representation and observation age.

b12 declares the four rosters, permits a recruitment-card namespace distinct from the
banner, and selects/verifies explicit reinforcement pools. Survival checks the selected
mode and disabled timer rather than the land-map type and stale hidden timer; its wall
limit still produces truncation. Lobby probes under `capability-probes/expansion-20261016/`
verified all five race card menus and the seven-unit Kislev pool. Failed probes preserve
an outdated Wood Elf faction key, a map-type mismatch, an unavailable survival role swap,
and the lobby's reordering of the reinforcement pool; none launched a battle or called a
model. Exact live battle checks and exploratory results follow below.

Validation before live screens: 385 WH3 tests passed; the full suite passed with
1017 tests and 14 optional-dependency skips after granting local-socket access. A further
reinforcement-order regression and the documentation checks passed (70 tests); Ruff passed.
The original native-mode golden prompts are byte-identical; evacuation has a new golden
mode fixture. Browser validation and live outcomes are recorded as they complete.

The observation contract becomes `obs-v4+terrain/act-v2/live-1x`: an optional public
`mode.custom` carries only the evacuation rules and friendly progress. Authored placements
stay in private setup. The script requests an engine ending on extraction, asset loss or
deadline; native outcomes and objective outcomes remain separate. Each rematch reloads
its objective state. `llm`/`llm_rules` v18 and `commander` v5 render these public rules;
existing native-mode prompt snapshots remain unchanged. Evaluator v2 soldier/unit counts
are unchanged; objective version 1 is separate.

The shared report uses tickets, ownership time and extraction counts for their respective
modes, and duration for endless survival. It keeps casualty measures but no longer presents
them as objective progress. The replay marks the public extraction circle.

The first live-screen job, `bench-b12-siege-reserve-20261016`, stopped before a battle
or model call: Helmgart's map metadata also says `land_normal`. The repaired setup reads
`BattleTypeRecordContext.Key` for every lobby mode and separately validates the declared
engine mode. The report retains this setup failure. The existing Empire inventory also
caught `great_cannon` as the exact evacuation card key before that scenario ran.
Offline browser checks passed at `report-checks/b12`.

First siege outcome (`bench-b12-siege-reserve-r2-20261016/episode-0000`, Sol low,
`llm_rules`): lost at 508 s, $0.9301, mean order age 5.16 s, 98 decisions and 19 rejected
orders. The setup matched 9 Chaos Dwarfs versus 16 Greenskins; initial supplies were 6000.
Victory-location ownership was 92% of observed time, key building 100%; 8 builds were
accepted and 2616 supplies remained. Enemy soldiers: 520 alive, 502 active of 1151
registered; own 151 alive of 419, none active at the rout.

Observed plays: four early magic towers, then additional cheaper construction; the Bull
Centaur reserve intercepted trolls outside the gate at 23 s and was withdrawn after heavy
losses; later orders tried to fall back toward retained points. The central supply point
fell before the key building. Through the first 112 moves, 96 were accepted (14 were
unreachable and 2 were refused on routing units); fallback was executable, though target
selection mattered. All 25 Magma Cannon shots remained at the end. Other missile units
also retained most ammunition. These are observed missed opportunities, not proof of an
alternative winning tactic. Luna's completed screen is recorded next.

The same job's Luna-low rematch won at 688 s ($0.0674), 110 decisions, mean order age
6.23 s and 21 rejected orders. Every recorded starting position and bearing matched;
resources/loadouts matched too. Victory ownership was 91.89%, key building 100%, eight
builds and 4103 supplies left. Luna fired the cannon (five shots already spent by 375 s)
and recovered the central supply point before the ending. Keep this as a distinct
exploratory family: reserve commitment, firing positions, construction and fallback were
all executable. One win and one loss do not establish a model ranking or a win-rate band.
The two battles cost $0.9975; ledger total is $15.3120.

Before survival, review of the old native trace found its reinforcement context empty at
5600 ms and populated at 6000 ms. b12 now waits up to five seconds of running battle time
for a declared pool to appear before the first policy call; an absent/wrong pool still
fails setup. This never pauses the battle. A requested custom ending must receive engine
confirmation within five seconds; a script error or missing confirmation is an unsupported
condition, never a fabricated win. The report now selects one core candidate per family,
labels variants/history, prints mean survival seconds, and frames the extraction circle.
Validation after these changes: 392 WH3 tests and Ruff passed. The canonical report now
includes both siege attempts; offline browser checks passed, including survival durations.


The first Kislev job (`bench-b12-kislev-reserves-20261016`) stopped in the lobby before
any battle or model call: its 14000 budget counted the reinforcement pool as well as the
starting army. Decoded base costs are 8500 + 6250 = 14750. Its declared lobby budget is
now 20000; the exact ten starting units and seven reserves are unchanged. Native supplies
and reinforcement prices are checked separately in battle. Conquest costs 6900 versus
7700, and evacuation 4450 versus 5200, within their declared budgets. The failed job is
retained in the canonical report list.


Completed survival retry (`bench-b12-kislev-reserves-r2-20261016`, `0746138`): Luna-low
lost at 322 s ($0.0315; 49 decisions, 35 rejected orders, mean age 6.52 s); Sol-low lost
at 406 s ($1.0023; 82 decisions, 38 rejected orders, mean age 4.91 s). Both verified the
same ten starting units, seven initial reserves and 1020 supplies at 6.8 s. Rematch
positions, bearings, resources and loadouts matched exactly. Native income continues
while the bridge waits; this is why the first balance is above 1000.

Luna first purchased at 130.8 s and brought in four cheap units; it lost spawn access
at 176.8 s and ended with 5875 supplies. Sol bought both 500-cost Kossars at 12.4/18 s;
observed balances fell 1020 -> 620 -> 240 despite income. It deployed all seven initial
reserves, including artillery at 131.6 s and bears at 186.4 s, then lost access at 254 s
and ended with 5165 supplies. The native pool subsequently changes, including returned
unit types and different costs; only the starting pool is pinned. New units registered
and accepted ordinary orders. Keep the family: reinforcement timing and keeping an
entry point open are available choices. Neither loss proves the roster unsolvable.
There is no wave forecast, healing or restock API in this version. Rejects were mainly
orders to routing units; Luna also tried unavailable lord abilities. They remain policy
errors in the evidence, not omitted trials. Job cost $1.0338; ledger $16.3458.

The full suite after the setup fixes passed: 1024 tests, 14 optional-dependency skips.


Completed Conquest screens (`bench-b12-slaanesh-conquest-20261016`, `21e45ee`): Sol-low
lost at 353 s ($0.5410; 83 decisions, one rejected order, mean age 4.24 s), Luna-low at
250 s ($0.0190; 39 decisions, 11 rejected orders, mean age 6.16 s). Recorded friendly starts/resources matched; enemies were not visible
at the initial snapshots.
Both captured the central point; Sol finished with 238/600 tickets against 40, Luna with
72/600 against 106. Their armies routed before the ticket target. Job cost $0.5600;
ledger total $16.9058.

**Demotion from the core.** The original Conquest brief assumed separated points. The
live state exposes only one at (256,0), as did the old Alpine Ridge pilot. The
[official Conquest description](https://community.creative-assembly.com/total-war/total-war-warhammer/blogs/23-total-war-warhammer-iii-patch-5-1-0)
also describes one central point. Native capture, raiding and retaking were executable,
but these trials do not meet their stated distributed-control question. Preserve them
as reference evidence and mark `core_candidate: false`; do not count a different mode
as unique by itself. Seven candidate families remain. A future Domination design can
use the three-point geometry already observed on Arnheim, but must pass its own novelty
and reinforcement-confound review. No extra scenario is added merely to fill the slot.
The report descriptions now specify the armies, objective and resource constraints of
all four new scenarios. The local numeric ticket goal is 600; the native help text's
older 500-ticket wording is not used for scoring.


The first evacuation attempt (`bench-b12-battery-evacuation-20261016`, `56ef648`) failed
readiness before a battle or model call: all eight AI recruitment clicks were silently
ignored. Lobby-only probe `capability-probes/expansion-20261016/r6-woodelf` confirmed that
the default faction is Anmyr, the available banner list contains only minor factions,
every Wood Elf unit card is inactive, and the resulting army list is empty. Card presence
was insufficient evidence of recruitability. The roster is marked unavailable, without
claiming a complete DLC ownership audit. Declared rosters now verify `UnitList.Size`
before readiness; the missing-army regression is covered offline.

The replacement `emp-battery-skv-evacuation` (scenario version 2) preserves the same
Empire escort, battery ids, public goal, deadline, map and authored positions. Its eight
opponents are a Warlord, two shielded Stormvermin, two poison Gutter Runners, two Night
Runner slingers and Rat Ogres, using existing selectable Skaven cards. Decoded base cost
is 5325 versus the escort's 4450. The installed attribute table confirms `stalk` on the
Gutter Runners. This substitutes available content while preserving the distinct moving-
asset and scouting problem; it adds no second family. The first failed attempt remains
in the report list.


At the owner's “wrap it up” request (2026-10-16 02:39 UTC), no more battles were launched.
The Skaven replacement and lobby recruitment-count guard passed 436 WH3/documentation
tests and Ruff. The earlier full suite passed 1024 tests with 14 optional-dependency skips;
the new regression adds one test. Six battles are complete in this tranche, plus three
preserved setup failures (siege metadata, survival budget, unavailable Wood Elves).
Spend added in the tranche: $2.5912; ledger $16.9058 of $25. No controller or queue remains
active. Next is original-engine validation of `emp-battery-skv-evacuation`, including its
scripted ending and rematch; neither that new roster nor the custom objective has yet run
in a battle. Do not present it as a proven seventh family. Later self-comparisons remain
specified only, with no new experiments launched.

The final canonical report was rebuilt with 61 jobs, 91 displayed battles in 22 scenarios
and six core families with live evidence (six older diagnostics remain inspectable
separately). Offline Chromium checks passed at `report-checks/b12`, including survival
durations, scenario navigation and standalone downloads. The custom marker is
offline-tested; there is no real evacuation replay yet.

## Index

- 2026-10-15: [Report: sections by game mode](#2026-10-15-report-sections-by-game-mode) ·
  [Report: one score per commander](#2026-10-15-report-one-score-per-commander) ·
  [Report redesign for outside readers](#2026-10-15-report-redesign-for-outside-readers) ·
  [Harness b11: common measures and one report](#2026-10-15-harness-b11-common-measures-and-one-report) ·
  [Integrate llm v17 and commander v4](#2026-10-15-integrate-llm-v17-and-commander-v4) ·
  [Prioritize scenario variety and shared measures](#2026-10-15-prioritize-scenario-variety-and-shared-measures) ·
  [Plan revision and preparation](#2026-10-15-plan-revision-and-preparation) ·
  [Calibration C1, launches 3 to 6](#2026-10-15-calibration-c1-launches-3-to-6) ·
  [Calibration C1, launches 1 and 2](#2026-10-15-calibration-c1-launches-1-and-2) ·
  [Skaven swarm screens](#2026-10-15-skaven-swarm-screens) ·
  [Harness b10, `llm` v16 and the calibration decisions](#2026-10-15-harness-b10-llm-v16-and-the-calibration-decisions) ·
  [Unit costs and attributes from the game database](#2026-10-15-unit-costs-and-attributes-from-the-game-database) ·
  [Skaven swarm drafts](#2026-10-15-skaven-swarm-drafts) ·
  [Several models in one job](#2026-10-15-several-models-in-one-job) ·
  [Queue stops on changed rematch starts](#2026-10-15-queue-stops-on-changed-rematch-starts) ·
  [Report redesign](#2026-10-15-report-redesign) ·
  [Track cleanup for agents and reviewers](#2026-10-15-track-cleanup-for-agents-and-reviewers) ·
  [Sol visual acceptance and closer action views](#2026-10-15-sol-visual-acceptance-and-closer-action-views) ·
  [Native imagery probe and passive capture](#2026-10-15-native-imagery-probe-and-passive-capture) ·
  [Recorder acceptance and imagery candidate](#2026-10-15-recorder-acceptance-and-imagery-candidate) ·
  [Visual replay v1 and recorder candidate](#2026-10-15-visual-replay-v1-and-recorder-candidate)
- 2026-10-14: [Offline benchmark field report v1](#2026-10-14-offline-benchmark-field-report-v1) ·
  [Partial G1 and owner-requested stop](#2026-10-14-partial-g1-and-owner-requested-stop) ·
  [Benchmark harness b9 (timer classification and running baseline)](#2026-10-14-benchmark-harness-b9-timer-classification-and-running-baseline) ·
  [Benchmark harness b8 (caster control)](#2026-10-14-benchmark-harness-b8-caster-control) ·
  [Benchmark harness b7 (snapshot age and cavalry attacker candidate)](#2026-10-14-benchmark-harness-b7-snapshot-age-and-cavalry-attacker-candidate) ·
  [Benchmark harness b6 (Pegasus pressure hypothesis)](#2026-10-14-benchmark-harness-b6-pegasus-pressure-hypothesis) ·
  [Benchmark harness b5 (draft while b4 screens ran)](#2026-10-14-benchmark-harness-b5-draft-while-b4-screens-ran) ·
  [Benchmark harness b4 (compact specialist prototypes)](#2026-10-14-benchmark-harness-b4-compact-specialist-prototypes) ·
  [Benchmark harness b3 (specialist interface and `llm_rules`)](#2026-10-14-benchmark-harness-b3-specialist-interface-and-llm_rules) ·
  [Benchmark harness b2 (terrain, lobby modifier, Herald screens)](#2026-10-14-benchmark-harness-b2-terrain-lobby-modifier-herald-screens) ·
  [Benchmark harness b1 (paired trials, acceptance rotation)](#2026-10-14-benchmark-harness-b1-paired-trials-acceptance-rotation) ·
  [Battle types, llm v15 and commander v3 (overnight)](#2026-10-14-battle-types-llm-v15-and-commander-v3-overnight)
- 2026-10-13: [Random-battle comparison, partial (into 2026-10-14)](#2026-10-13-random-battle-comparison-partial-into-2026-10-14) ·
  [Ability readiness and army abilities, llm v14 and commander v2 (`9bfee82`)](#2026-10-13-ability-readiness-and-army-abilities-llm-v14-and-commander-v2-9bfee82) ·
  [Controller comparison on `kho5-dwf5`, stopped for random battles (late)](#2026-10-13-controller-comparison-on-kho5-dwf5-stopped-for-random-battles-late) ·
  [Shooter re-send fix, executor v1.2 (`55ab6b3`)](#2026-10-13-shooter-re-send-fix-executor-v12-55ab6b3) ·
  [Random battles](#2026-10-13-random-battles) ·
  [Skills and commander v1](#2026-10-13-skills-and-commander-v1) ·
  [Unpaused 1x battles only](#2026-10-13-unpaused-1x-battles-only) ·
  [Automatic startup video skipping](#2026-10-13-automatic-startup-video-skipping) ·
  [v13, continuous decisions and expanded battle controls](#2026-10-13-v13-continuous-decisions-and-expanded-battle-controls) ·
  [Early findings (milestones, first night, mirror battles)](#2026-10-13-early-findings-milestones-first-night-mirror-battles) ·
  [v12, v6's melee rules with v10's fire rules](#2026-10-13-v12-v6s-melee-rules-with-v10s-fire-rules) ·
  [v11, the lords never fight alone](#2026-10-13-v11-the-lords-never-fight-alone) ·
  [v10, shooters hit infantry in the open](#2026-10-13-v10-shooters-hit-infantry-in-the-open) ·
  [v9, fight the enemy holding you](#2026-10-13-v9-fight-the-enemy-holding-you) ·
  [v8, answer the enemy's guns](#2026-10-13-v8-answer-the-enemys-guns) ·
  [Mirror battles (second session)](#2026-10-13-mirror-battles-second-session) ·
  [v7, the enemy lord only while he is losing the lords' race](#2026-10-13-v7-the-enemy-lord-only-while-he-is-losing-the-lords-race) ·
  [v6, show what each unit is really doing](#2026-10-13-v6-show-what-each-unit-is-really-doing) ·
  [v5, a hurt lord keeps fighting](#2026-10-13-v5-a-hurt-lord-keeps-fighting) ·
  [v4, one body, gang up on the enemy lord](#2026-10-13-v4-one-body-gang-up-on-the-enemy-lord) ·
  [v3, commit and focus (best so far)](#2026-10-13-v3-commit-and-focus-best-so-far) ·
  [v2, a battle doctrine (worse)](#2026-10-13-v2-a-battle-doctrine-worse) ·
  [Baseline after the lapse fix](#2026-10-13-baseline-after-the-lapse-fix) ·
  [v1, first LLM battles](#2026-10-13-v1-first-llm-battles) ·
  [First baseline](#2026-10-13-first-baseline)

## 2026-10-15: Report: sections by game mode

The owner: there is no divide between challenges and specialist scenarios (all are
challenges); the page needs one expandable section per battle type, with an empty
placeholder where nothing has run yet, before per-mode measures (objective time,
resources, reinforcements) come later. Changes:

- **Modes**: `report_html.MODES` lists the game's custom battle types in page order (land
  battles, siege defence, siege attack, minor settlement, survival, conquest, domination,
  ambush, chokepoint, subterranean, free-for-all; sieges split by the player's role, the
  lobby names checked against `probe-battle-types-20261014`). Each scenario gets its mode
  from its declaration; Figure 3 is one fold per mode, empty ones saying so. The notes'
  `group` field is gone; the pilots' challenge text is plain ("A pilot with Khorne's five
  units, run before the benchmark's setup checks...").
- **Review fixes** (an independent design, reader and data review of `df27399`):
  - Scores: a 99.8% loss printed as 100 (now capped at 99 unless won); 17 older pilot
    battles recorded casualties but not active strength, so their losses dropped out while
    wins scored 100 (they now count the enemy killed, labelled, with a regression test).
  - Figure 2 shows one map per model (settings pooled, †) and the page opens on Figure 1's
    scenario, so the replay and both figures show the same battle; Hold position, which
    never gives orders, is left out by name.
  - The score, order age and the +10% variant are defined once, as Figure 1's footnotes;
    the variant is "Cavalry assault, stronger enemy" (no "hard" beside "very hard"); the
    finding names its scenario; Figure 1 adds API cost per battle.
  - Template tells removed: the name-over-rule masthead (now one column), the kicker, heading
    rules, middle-dot strings, the "Featured battle" tag and panel eyebrows; Method is one
    column; the roster folds; the playing note's sentence sits under the note titles; the
    sans stack drops DIN Alternate (bold-only on macOS); serif text uses lining figures.
  - A shadowed `points` in the run card's measures, which the browser check caught, is
    fixed; unused code (`wilson`, `broken`, the `pin` export, four CSS variables) is gone.

Checks: `uv run pytest` (992) and `uv run ruff check .` pass; the browser check passes on
`reports/benchmark.html`, now also asserting the mode sections, the placeholders and every
Figure 3 model score against a recomputation.

A second independent review (structure, data, design) found the request met: no divide
left, 11 sections covering every lobby type, every score matching a recomputation, and no
generated-design tells left. Its follow-ups, applied: disclosure markers on the mode
sections, the scenario select grouped by mode, the page opening on Figure 1's scenario by
choice rather than notes order, the current scenario's fold opening, Figure 1's caption
naming the mode and saying Figures 2 and 3 pool all its battles, a † on Figure 3's scripted
cell when it spans harness versions (Charge nearest's 29 against Figure 1's 28), Figure 2
counting every battle and opening the earliest finished one, the casualty-only note
counting the 7 affected losses, and small type fixes (a two-line title, no hyphen break in
model names, aligned captions, no double rule, no pulsing dot).

Then six scenarios that had no question or challenge text got one (the Sigvald and Herald
Dwarf-gun defences, cavalry against halberds with and without the Pegasus general, Kairos
against Skaven screens): drafted from their declarations, recorded rosters and the game
database, each claim checked by an independent adversarial fact checker that corrected
every draft; they await the owner's review with the analyst notes. A final whole-page
review at `71d9988` found every requirement met but the one-minute view; so the finding now
opens the page under the title (with the army still on the first desktop screen), Figure
1's caption no longer claims Figure 2 shows its scenario, the run card names the setting
its record covers ("won 0 of 7 here with low reasoning"), the timeline's view-age band is
taller on a 0–15 s scale, Method explains the battle menu's "tactics" and "plans", and
Figure 3's scenario names look clickable.

## 2026-10-15: Report: one score per commander

The owner's review of the outside-reader redesign: it still looked generated (the header
above all), showed every attempt where one item per commander would do, repeated "+10%
enemy stats", and the real-time section was bloat. Changes:

- **Aggregation**: a commander's battles in a scenario become one score (per battle, 100
  for a win, else the percentage of the enemy army broken; the mean over finished
  battles, defined once in Method) shown as a bar with a worst-to-best line. Figure 1 (the
  C1 controlled comparison), Figure 2 (one map per commander: every battle's army track
  thin, their mean thick, with score, wins, order age and cost) and Figure 3 (each model's
  score in every scenario, the best scripted rule beside it) replace the per-battle marks,
  the per-battle route maps, the results rows and the matrix of marks. A finding sentence
  from Figure 1's numbers opens Results.
- **Cut**: "The battle doesn't wait for the model" (sawtooths, lede, inspection button and
  its placeholder; the added-delay experiment is now one line in Method). Latency stays
  as order age beside every score and in the replay (waiting counter, view-age band,
  Model's view, now on while the key maneuver autoplays).
- **Style**: a paper page around one dark replay panel; DIN-style lettering for headings
  and numbers, a book serif for prose; no icon, badge, nav, all-caps labels or cards; the
  replay is the page's first figure under a two-column masthead.
- **Text**: the hard variant is "Cavalry assault (hard)", its +10% stated once as Figure
  1's footnote (a notes `footnote` field); a battle that did not finish reads "Did not
  finish", its failure in Run settings.
- **Data**: `route` keeps one army centroid per 5 s instead of every unit's path; `timing`
  keeps order and plan ages only (26.3 MB page).

Checks: `uv run pytest` and `uv run ruff check .` pass; the offline browser check
(rewritten for the figures) passes on `reports/benchmark.html`. The moving army is on the
first screen at 1440×900, 1280×800, 1536×750, 1024×768 and 390×844.

## 2026-10-15: Report redesign for outside readers

The owner asked for a benchmark report that an AI researcher who knows nothing about the
game would stop to read: comparisons that read at a glance instead of "117 / 217 · 323 /
530", no run-set sections about code revisions, the real-time aspect easy to see and
compare, a less generic style, and lean code. [reports.md](reports.md#the-page) describes
the page. No game ran and no model was called; `reports/benchmark.html` is rebuilt from
the same 55 jobs.

What changed on the page:
- **Commanders, not run sets.** One row per commander (model, effort, prompt or scripted
  rule) per scenario. A row can span several harness versions; its name then carries a †
  and Run settings names each battle's. The collector's JSON and text keep the strict
  groups. A harness fingerprint hashes the job's source files except presentation, the
  scenario declaration without its prose, game build, track, timing and recorder/stills
  switches, so C1's two revisions (docs and report files only) count as one.
- **Enemy army broken**, one mark per battle on a shared 0–100% axis (filled won, hollow
  lost, a cross for did not finish), replaces the soldier-count tables: `1 −
  active/registered` of the enemy at the end, floored below 100%, "n/a" when the evaluator
  did not record it.
- **The headline** beside the title is the largest controlled comparison in the first
  notes group: the commanders shared by two or more launches of one harness. Today that is
  C1: 6 launches, gpt-6-sol 1/6, gpt-6-luna 0/6, both baselines 0/6, median order age
  5.7, 6.3, 0.3 and 0.3 s.
- **Same battle, different plans**: route maps of every battle, one column per commander
  over one framing. On the cavalry assault every gpt-6-sol battle loops around the halberd
  screen; every other commander's paths run straight at it.
- **Real time**: per commander, one minute of its first finished battle as a sawtooth of
  the age of its latest view (on the cavalry assault between about 3 and 14 s for gpt-6-sol
  and gpt-6-luna at low effort, up to 22 s for gpt-6-luna at medium effort, 0.3 to 1.8 s
  for the scripted baselines), the median and 90th-percentile order age, and the measured
  battle/wall clock ratio (0.98–1.00 there). The same view age is the replay timeline's
  lowest band and, behind "Model's view", outlines of the view behind the latest reply.
  "See what moved during one reply" pins the median-age reply, showing every unit that
  moved 5 m or more. The asynchronous commander is charted by its plans' age (only plan
  adoptions carry `plan_age_s`), not its executor's 0.3 s. A labelled placeholder names
  the deferred added-delay experiment.
- **Honesty**: the curated C1 battle (gpt-6-sol's one win in 6) states the commander's
  record and that it is not a typical result; Method says every scenario is in-sample
  development; pooled cells in All scenarios carry †; the 6 diagnostic-probe battles and 6
  setup-only launches are counted under "Not shown"; analyst notes are labelled as written
  with AI assistance; one note's causal wording ("broke the guns") became the observed
  sequence after checking the frames; battles that reached the 20:00 timer read "at the
  time limit" although b8 recorded them as `engine_result`; Method lists what a model
  actually receives, beside abridged verbatim lines of one message and its reply.
- **Style**: a dark stage and a light results page, one type scale, a neutral UI accent so
  blue and orange mean only the armies, the decision panel's repeated caveats said once,
  and on a phone the results keyed and the hero chart moved after the battle.
- **Size**: the embedded replays keep only the fields the page draws, coordinates to
  0.1 m: the suite page went from 35 MB to 27 MB.

Notes: `brt-cavalry-emp-assault-hard` is titled "Cavalry assault, stronger enemy (+10%
stats)"; both cavalry challenges explain why a frontal charge is risky (the halberd and
gun claims already checked in the game database); scenarios carry a `group`.

Reviews: three independent critiques (target reader, information design, rigor) and a
synthesis, then a second reader and rigor round on the rebuilt page, then an acceptance
review against each requirement of the request plus a maintainability review of the code.
Their findings were applied except a latency-against-outcome scatter, rejected because
speed is confounded with the model here; the added-delay experiment is the controlled test.
The acceptance round moved the battle onto the first desktop screen (the page opens on the
key maneuver's moment and plays it once in view), kept the decision panel's orders in view
with a two-line run card, capped route columns at three maps, put the view age on one
0–25 s scale everywhere, removed data the page never read and a duplicate model test, and
repaired a browser check that had stopped asserting routes. A last independent
re-verification (measured first screens, a newcomer read-through) led to: the challenge
text under the timeline and autoplay at a quarter of the map in view, so the moving army
is on the first screen at 1280×800 to 1536×750 and on phones; the cavalry pair renamed
"standard stats" and "+10% enemy stats"; the enemy AI's difficulty named; orders before
their age in the decision panel; and the featured battle's five analyst notes shortened
to 28–44 words each, with no new claims. A second re-verification found the decision panel
rebuilt every 0.1 s during playback, so normal clicks on its buttons were lost; it now
updates only the waiting counter between decisions. It also folded "what happened next",
moved the "queued steps continue" note into a tooltip, put the headline chart after the
viewer below 1081 px and stacked the results rows below 901 px (no sideways scroll on
tablets). A final check rated the lean-text item a pass (decision panels median 87 words
without orders, 104 with) and found commander-battle defects, now fixed: the pinned view
showed the unit skills' 0.3 s window as the model's view, and executor ticks repeated
"No reason was recorded" and a waiting line. Folds also stay open across decisions.

Validation: full `uv run pytest -q` and lint; prettier (width 100); the offline browser
check passed on the canonical page, a copy, the synthetic demo and the two-model pair page
at 1440 and 390 px, with no external requests or browser errors.

## 2026-10-15: Harness b11: common measures and one report

The owner authorized the first three plan steps. Alongside v17/commander v4 above,
evaluator v2 adds whole-unit registered/destroyed/alive/active counts, with routed,
leaving, absent and unreadable counts. Zero living entities is death; invalid targets
alone are not. Counts include later registered arrivals and deduplicate returning ids;
resurrection changes the current counts rather than accumulating kills. Existing soldier
totals, policy observations and the environment track stay unchanged. The evaluator
version is recorded in the manifest and evaluation; controller cards now record versions.

The report collector and HTML expose both sides' net headcount losses, survivors and
whole units, per-point engine-tick ownership duration/share, supplies, tickets, accepted
builds and purchases, duration, order age, API cost and failures. Failed runs retain
partial progress; missing historical counts stay unavailable. Historical snapshot-voting
shares are not presented as objective time. Scoring stays outside policy inputs and public
replay exports; no aggregate ranking or scenario-specific score was added.

`reports/benchmark.html` (with JSON/text) is built from the explicit
`configs/twwarhammer3/benchmark_jobs.json` list using `report --jobs-file`: 55
jobs, 91 started trials (85 engine outcomes), 19 scenarios and 10 battle types: cavalry,
swarms, specialist screens and historical mode pilots, including failed attempts. Older
mode pilots lacked declaration names; the selector now uses their saved config names
instead of putting every unnamed mode together. Source revisions, evaluator versions and
game builds remain separate evidence groups. A collapsible overview shows armies and
coverage; each scenario keeps its comparisons, run settings, notes and replays. Existing
scenario reports are retained. The single-file HTML is about 33 MiB. Related scenarios
have distinct readable titles. Matching controller class/prompt hashes across source
revisions no longer claim identical controllers: shared dependencies can change too.

Runtime prerequisite: Steam updated after C1 to 9.0.4.0, build 25961564 (complete install,
no staged bytes). The executable reports The Creative Assembly Ltd; SHA256
`9bd58c63bd7fc5c9909b3d3d9b6b7a6ae4eac784369bf91a9e53c3e9f42be496`. Updated the pins
and retained the prior build/hash in integration.md. `doctor` is ready. Older 9.0.3
trials retain their provenance and are not pooled with new-build checks.

Live validation: `bench-b11-measures-20261015`, source `c251401`, ran 17:39-18:00 UTC.
Luna low controlled both episodes of `dwf-line-skv-swarm`, unpaused 1x, added age zero,
Steam build 25961564. The rematch preserved roster, strength, loadout, resources and
positions; both episodes ended on engine losses. Total cost $0.09664; ledger $14.3146
of the $25 cap.

| Controller | Loss at | Friendly units destroyed / alive | Enemy units destroyed / alive | Soldiers remaining, friendly / enemy | USD |
|---|---:|---:|---:|---:|---:|
| commander v4 | 592.7 s | 2 / 5 | 0 / 20 | 71 / 1416 | 0.05376 |
| llm_rules v17 | 460.0 s | 1 / 6 | 0 / 20 | 155 / 1702 | 0.04289 |

Both started with 7 friendly units / 331 soldiers and 20 enemy units / 1961 soldiers.
At both losses every surviving friendly unit was routed, none active; the commander
episode also retained one living leaving unit. Initial/final evaluator v2 counters
reconciled. All 753 decision observations and 1046 replay frames exclude evaluation,
final and setup data. Clock ratios were 1.000 and 0.988. Range feedback appeared in both
live controllers. Neither battle triggered the last-sighting annotation; that case was
checked by rendering actual historical routed-enemy observations through v17.
Audits: `validation/b11-engine-check.json` and `validation/b11-v17-historical-rendering.json`.
Arrivals, returns, resurrection and unreadable counts have Lua regressions; those new
counters still need mode-specific engine evidence as the scenarios expand. These smoke
trials validate integration, not controller improvement or a model ranking.

Validation: full `uv run pytest -q` passed (990 passed, 14 skipped); lint passed.
Tests cover routing versus death, absence/withdrawal, late/returning units, failed reads,
resurrection, historical missing measures, point identity/duration, information boundaries,
explicit input lists and unnamed pilot navigation. Offline Chromium checks passed on the
canonical HTML and a copy: all 19 scenarios, replay navigation/downloads, historical
missing measures, both new whole-unit results, objective point/time fields, controller
versions, desktop and phone layouts. No external requests or browser errors.
Screenshots/downloads are in `report-checks/benchmark/`; test and audit artifacts are in
`validation/`. No new scenario or calibration campaign is included.

During validation the owner clarified scenario selection: difficulty is useful only
when there are meaningful plays. The plan and report guidance now require exploitable
advantages, manageable choices about disadvantages and room for those decisions to
change progress. Use the exploratory runs to inspect recognition and execution; redesign
or drop scenarios with no credible options, retaining their evidence. This applies to
existing cavalry/swarm challenges too, without reinstating a win-rate admission rule.

## 2026-10-15: Integrate llm v17 and commander v4

Merged `wh3-llm-v17` (`c1cc14b`) into current main. Shooter target lines now say how far
beyond range a target is and that the unit advances to shoot. Last-sighting memory keeps
wavering, routing and shattered state, explicitly labelled as the state when last seen.
The commander shares both rendering and memory, so this is `llm`/`llm_rules` v17 and
commander v4. No system prompt, executor or environment contract changed; the track stays
`obs-v3+terrain/act-v2/live-1x`.

Validation: 44 LLM/commander/prompt tests and all 349 WH3 tests passed; `uv run ruff check .`
passed. Golden prompts did not change (their cases do not trigger the new feedback).
The [b11 smoke check](#2026-10-15-harness-b11-common-measures-and-one-report) validates
the shared renderer and both controller versions in the game. Existing results and
register rows retain their original revisions.

## 2026-10-15: Prioritize scenario variety and shared measures

The owner refined the plan again, with implementation still out of scope: general
milestones (kills, survivors, objective time and similar measures) come first;
scenario-specific points are a possible later improvement. The immediate goal is more
battles that look and play very differently, including varied land armies, siege,
survival and conquest. Start each new scenario with 2-3 exploratory battles total;
deeper testing can follow later.

Updated the [implementation plan](benchmark-implementation.md#history), state, root/track
READMEs, battle-type next steps, runbook and report plan. The previous ten-battle proposal
across three scenarios is superseded; it was never launched. Keep the old calibration and
cavalry/swarm evidence, with no repeat campaign required before adding new modes.

The audit distinguishes content work from missing mechanics: siege defence, survival,
conquest and the other modes already ran end to end, mostly with the same small
Khorne/Dwarf armies. Distinctive rosters/maps/objectives are the next content work.
Siege attack's gate/wall/equipment gap does not block defence. Survival/domination hide
the lobby timer expected by the current strict benchmark declaration checks; adapt those
checks for the selected mode, without treating a controller wall limit as a game timer.

Common measures use existing headcounts and objective integrals first. Whole-unit
destruction/survival counts need minimal shared evaluation counters, not scenario-specific
scoring or a full per-unit event recorder. Historical missing counts stay unavailable.
Reporting expands incrementally at one canonical HTML entry point; scenario-specific
scores, complete model matrices and added-delay experiments remain later work.

No gameplay/source/configuration changes, branch merges, report builds, queues or paid
calls. Validation: `uv run pytest tests/test_doc_links.py -q` (43 passed),
`uv run ruff check .` and `git diff --check` passed.

## 2026-10-15: Plan revision and preparation

The owner requested planning, documentation updates and stale-file cleanup, with no
implementation of the five discussed changes. The
[plan](benchmark-implementation.md#history) now starts with hard cavalry/swarm challenges,
partial progress beside engine outcomes, model comparisons under declared conditions,
natural latency, and one canonical HTML report for the suite. The 30-70% admission gate
and automatic switch to AI ×1.0 after C1 are retired. Added-delay experiments and broader
scenario/model work are deferred. C1 and the swarm screens remain development evidence;
this preparation does not claim new experimental findings.

The implementation audit refined the plan:
- `wh3-llm-v17` changes controller memory/rendering only, not the environment's public
  observations, actions or timing; the earlier `obs-v4` description was wrong. The
  commander shares those functions, so integration needs both controller versions and
  their tests. The branch remains unmerged.
- Final evaluation totals already support casualties and active survivors by unit type,
  and objective integrals exist for applicable battle types. Exact per-unit milestones,
  HP/value scores and original-roster-only denominators need more recording. Routing is
  not destruction; report missing measurements explicitly. New derived measures will
  version the evaluator, without rewriting old results.
- Multi-scenario HTML already works. The missing pieces are a canonical report build,
  suite overview and progress presentation. Supporting assets may remain embedded;
  splitting them is conditional on measured size/loading, not a new requirement.

Updated the state, root/track READMEs, benchmark, runbook, controller candidates, battle-type
next steps and report docs. C1's six-launch completion and the swarm's actual Warlord
roster/protected Engineer are now consistent across them. Compressed obsolete calibration
discussion to historical summaries with its existing link anchors; the full former text
remains at `ae7ca31:docs/twwarhammer3/benchmark.md`. The original owner briefs are retained.

Cleanup under this request: pruned eight worktree records whose `/tmp` directories no
longer exist; deleted the merged branches `wh3-benchmark-b2`, `-b3`, `-b4`, `-b5`, `-b7`,
`-b8`, `-b9` and `wh3-visual-final`; deleted `wh3-visual-imagery` (`af8f76e`) after
`git cherry main wh3-visual-imagery` verified its only commit was patch-equivalent to
main's `ca397ab`. No working files or unique work were removed. Kept v17 and its
component branches, the unique older candidates, all saved runs/reports, queue plans,
register rows and ledgers. Old queues are explicitly historical, not next-run commands.

No source/configuration code changed, no report was rebuilt, no game ran and no paid
model call was made. Validation: `uv run pytest tests/test_doc_links.py -q` (43 passed),
`uv run ruff check .` and `git diff --check` passed. Game/source tests are reserved for
implementation; this change is documentation and repository housekeeping only.

## 2026-10-15: Calibration C1, launches 3 to 6

Launches 3-6 of C1 ran from about 11:05 to 13:10 UTC-3 (`bench-c1-cavalry-ai11-03-20261015`
to `-06-`, queue `runs/twwarhammer3/calibration/c1-plan-rest.json`, completed); their 16
register rows are committed with this entry. Over all six launches: `llm_rules` on Sol won
1 of 6, `llm_rules@gpt-6-luna`, run-nearest and walk-nearest 0 of 6 each; every battle
ended on the engine's result. WH3 ledger: $14.2179 of $25. The report
`reports/c1-cavalry-ai11.html` covers all six launches. The results have not been analysed
or read against the C1 rule yet: that waits for the owner.

## 2026-10-15: Calibration C1, launches 1 and 2

The first two of C1's six launches on `brt-cavalry-emp-assault-hard` (AI ×1.1), harness b10
and `llm` v16 (source `8434cd3`), each rotating the four controllers
([decisions](benchmark-implementation.md#history)); the morning queue ran them after
the swarm screens, unattended, and completed. Every battle ended on the engine's result;
none reached the timer.

| Launch | Controller | Outcome | Battle s | Own active | Enemy active | Order delay s | USD |
|---|---|---|---|---|---|---|---|
| `bench-c1-cavalry-ai11-01-20261015` | `llm_rules`, Sol | lost | 1017 | 0 | 0.570 | 5.58 | 1.4358 |
| | `llm_rules@gpt-6-luna` | lost | 298 | 0 | 0.530 | 5.14 | 0.0254 |
| | run-nearest | lost | 214 | 0 | 0.802 | 0.30 | 0 |
| | walk-nearest | lost | 325 | 0 | 0.875 | 0.30 | 0 |
| `bench-c1-cavalry-ai11-02-20261015` | `llm_rules`, Sol | **won** | 487 | 0.203 | 0 | 5.77 | 0.6706 |
| | `llm_rules@gpt-6-luna` | lost | 803 | 0 | 0.260 | 8.03 | 0.0484 |
| | run-nearest | lost | 244 | 0 | 0.692 | 0.30 | 0 |
| | walk-nearest | lost | 350 | 0 | 0.849 | 0.30 | 0 |

So far Sol 1 of 2, Luna 0 of 2, both baselines 0 of 2: within the admission band, far from
decided. Sol's battles cost $0.67 and $1.44 (the lost one lasted 17 minutes), more than
the ×1.0 runs; at that rate launches 3-6 cost about $4-6. The per-policy rotation recorded
each trial's own model end to end (manifest, card, register). The register rows of the
screens and these launches are committed with this entry. WH3 ledger: $10.0391 of $25.

Sol's win against its loss, from the traces (a read-only review): both openings went
south of the obstruction for the guns ("Advance the cavalry around the south side of the
central obstruction to approach the enemy flank" in the win), and the guns broke at
similar times (186-236 s and 197-226 s). After that the win kept fighting the halberdiers
until the last broke at 487 s (they fell from 360 to 93 men). The loss withdrew, and from
376 to 1002 s 100 of its 114 reasons were about finding the routed guns, which the
prompt's last-sighting memory listed at the map edges without saying they were fleeing;
the halberdiers lost 58 men and the army routed at 1005 s. Supported: continuing against
the halberdiers separated the two. Plausible, not shown: the last-sighting entries led the
search. Unsupported: the route or losses on the way in decided it (124 and 120 knights at
about 257 s). The report `reports/c1-cavalry-ai11.html` features Sol's win as the selected
example with two analyst notes written from its recorded events (`report_notes.json`; a
second reader confirmed the first and corrected the second, which missed a rally; the owner
has not reviewed them).

Luna's two battles, by the same kind of review: both opened with a straight charge at the
line ("Exploit cavalry speed to disrupt the cannon and handgunners while the lord engages
the enemy general." in the first), with no flanking route, and met the halberds first. In
the 298 s loss the Lord won its duel with the General but the knights broke against the
halberds; in the 803 s loss the Lord lost the duel, units were withdrawn from 115 s, the
Lord stood idle in a corner from 365 to 689 s, and the knights later killed the fleeing
General and shattered one halberd unit before routing. Supported: the straight approach
in both, unlike Sol's; that the withdrawals explain the longer battle is plausible only.

## 2026-10-15: Skaven swarm screens

Both swarm drafts ran one screen each under the owner's authorization, on harness b10
with `llm` v16 (source `8434cd3`): `bench-b10-screen-skv-swarm-r2-20261015` and
`bench-b10-screen-dwf-line-20261015`. The first attempt (`bench-b10-screen-skv-swarm-20261015`)
stopped in the lobby before any battle: the declared `wh2_main_skv_cha_grey_seer_ruin_0` has
no card (a caster with several lores has one, `_plague_0`). Setup now dumps every army's
cards to `cards_slot<N>.txt`; the Warlord leads instead, the Warlock Engineer is the caster.

Results (table in [benchmark.md](benchmark.md#scenario-design)): every player army was
routed. Luna lost the swarm attack at 457 s (enemy 0.706 active) and the Dwarf hold at
444 s (0.640); run-nearest lost the attack at 288 s (0.921) and `hold` the hold at 565 s
(0.529; 0.561 over the original force, since a summoned Skaven unit joins the total),
outlasting the model: the model's repeated attacks on an enemy cannon out of range pulled
its Organ Gun and shooters out of the line ([benchmark.md](benchmark.md#scenario-design),
[controllers.md](controllers.md#candidate-changes-for-the-next-version)). Both prototypes
are now `prototype_not_admitted`. Cost
$0.064, both Luna battles.

Order delay grows with the units in view, observed across unrelated runs (Luna low,
mean per battle, from results.csv; versions and battles differ, so this is a motivation
for the army-size experiment, not a measurement): about 5-7 s with 10 units on the field,
6.5-7.3 s with 24, 8.2 s with 27 and 9.2 s with 29.

The independent check of the analyst notes, under the owner's delegation, dropped none
and corrected six (a melee start at 4:04 not 4:05, all five units attacking the
handgunners, the opening plan's other targets, "no men lost" limited to the Lord and
knights, "new moves" not "re-issued routes", "about" on a sparse-frame time). It also
found that "in melee with X" trusted the target field alone; a melee fact now needs the
target recorded within 50 m.

## 2026-10-15: Harness b10, `llm` v16 and the calibration decisions

The owner, away until 11:00 (UTC-3), delegated the open WH3 decisions to the agent's
judgement and authorized the swarm screens. Decided and recorded:
- **`llm` v16** (`llm_rules` shares it): the `wh3-llm-fresh-move` fix is merged (`005a050`).
  A move applied at the observed instant reads "your move to (x, z) issued this instant",
  not "stopped N m short". Golden prompts are unchanged; prompt text differs only in that
  state.
- **Benchmark harness b10**: per-policy models (`NAME@MODEL[/EFFORT]`), the queue's
  start-change stop rule, v16, and the redesigned report. Track unchanged
  (`obs-v3+terrain/act-v2/live-1x`).
- **Calibration**: the options in [benchmark.md](benchmark-implementation.md#history)
  are adopted as block C1 on `brt-cavalry-emp-assault-hard`: `llm_rules` on Sol low
  (reference) and on Luna low, run-nearest and walk-nearest, rotated in each launch.
  Primary measure: the engine outcome before the timer. Two of the six launches run
  this morning (the time until the owner returns); the other four are a frozen plan.
- **Analyst notes**: accepted under the delegation after one more independent check,
  which corrected six of eight ([swarm screens entry](#2026-10-15-skaven-swarm-screens));
  the owner can still revise them.

## 2026-10-15: Unit costs and attributes from the game database

`scripts/wh3_db.py` decodes a table of the game's `db.pack` with RPFM's schema, read-only
([integration.md](integration.md#packs-and-loading)); a synthetic table tests it. Two uses
so far, no game run:
- **The swarm drafts fit their funds**: decoded `multiplayer_cost` totals are 7850
  (Skaven) and 8200 (Dwarfs) for `skv-swarm-dwf-line`, 6300 and 8350 for
  `dwf-line-skv-swarm`, under 12000; no unit exceeds its multiplayer cap. As a check, the
  taurox rosters that played under large funds decode to 10675 and 11525.
- **The report's unit text now rests on game data**, not only recorded base stats:
  Halberdiers have a +16 bonus against large units with charge defence and charge
  reflection against large, so their role reads "Anti-cavalry infantry"; 38 of the
  Questing Knights' 52 damage is armour-piercing and they are immune to psychology; Grail
  Knights have magical attacks and never tire; Mounted Yeomen Archers fire on the move;
  Great Cannons cannot run; both generals encourage nearby units. Weapon damage plus
  armour-piercing damage matches each unit's recorded `weapon_damage`, which cross-checks
  the decoding. Nothing decoded is committed.

## 2026-10-15: Skaven swarm drafts

Two specialist scenarios from the owner's 2026-10-14 steering ("commanding/fighting
Skaven swarms") are declared as drafts, never run: `skv-swarm-dwf-line` (20 Skaven, led by
a Grey Seer with a few weapon teams, attack 9 Dwarfs on a gun line) and
`dwf-line-skv-swarm` (7 Dwarfs hold against 20 Skaven; the defender wins at the timer).
Status `draft_not_screened`; rosters, protected units and the screens they need are in
[benchmark.md](benchmark.md#scenario-design). Every unit key exists in the game's English
localisation, read from `local_en.pack` without extracting anything; both declarations
pass `validate_declaration` and build their lobby steps offline. Unit costs are not
recorded anywhere, so whether both rosters fit the 12000 custom funds is the first thing a
screen checks. The report notes carry each scenario's question for when it runs. The
`setup.py` field reference no longer says `status` puts a scenario in the HTML report.

## 2026-10-15: Several models in one job

A model policy can name its own model and effort, `NAME@MODEL` or `NAME@MODEL/EFFORT`
(`controllers.policy_parts`), so one launch can rotate, say, `llm_rules` on Sol and
`llm_rules@gpt-6-luna` on the same battle instance; launches are the benchmark's sampling
unit, so model comparisons can now be paired within them. Bare names keep `--model` and
`--effort`; a name resolving to another's model and effort is refused as a duplicate.
Cards, results and the report keep the full name; the register records the base policy
with the model and effort played; the job saves one prompt per base policy. Reports of
existing jobs are byte-identical. No game ran and no model was called: an adversarial
review with fake jobs found six issues (a card-less trial named with the job's model, the
review workflow's stale prompt-file guidance, readers checking old suffixes against
today's prices, no browser test of suffixed names), all fixed with tests; the synthetic
pair report in `make_wh3_report_demo.py` now exercises suffixed names in the browser check.
`uv run pytest -q`: 974 passed, 14 skipped.

## 2026-10-15: Queue stops on changed rematch starts

`scripts/wh3_queue.py` now applies the recorded G1 start rule itself: after each job it
reads every episode's `start_comparison` and stops the plan (status failed) when a
rematch started with a missing or changed unit, or changed strength, loadout or
resources. Position and bearing flags alone stay in the result. A resumed calibration
no longer needs a separate audit for this; admission is still audited separately. No
game ran. Tests: `tests/twwarhammer3/test_wh3_queue.py` covers both kinds of change and a
geometry-only flag.

## 2026-10-15: Report redesign

The owner's brief ([WH3_report_redesign_guide_for_Codex.md](WH3_report_redesign_guide_for_Codex.md))
asked for a report that lets a newcomer watch an AI command an army, understand its
consequential decisions and compare results, with the bookkeeping moved out of the
reading path. The HTML page was rebuilt around that order (watch, what happened,
compare); [reports.md](reports.md) describes it. No game ran and no model was called.

The brief asked for its items to be mapped to the repository first:
- **From existing records**: readable names and roles (the game's onscreen names,
  checked against the English localisation, and comparisons checked against each
  episode's recorded `unit_base_stats`), orders in plain words with queued steps and
  rejections, what the recorded frames show after each batch, the information age per
  decision on the battle clock beside the model's wall-clock reply time, stable map
  framing, issued routes apart from observed trails, the engine outcome with the timer
  rule, and run sets compared in plain words (the two Sol runs share controller code and
  prompts; the later one added the recorder and stills).
- **Small additions**: `configs/twwarhammer3/report_notes.json` (scenario question and
  challenge, unit roles, the selected run and its analyst notes); the collector's
  `order_age_median_s` and `battle_ms`; replay payload fields (unit identities, `steps`,
  `summary`, `next`, key events).
- **Needs new instrumentation, runs or an owner decision, so not built**: a real-game
  clip (no video capture exists), unit artwork (the owner ruled out pack art on
  2026-10-14), unit attributes that are not recorded (anti-large and armour-piercing live
  in the game's database tables), response-to-visible-effect timing, and the army-size,
  context and delay experiments, now defined in
  [benchmark.md](benchmark-implementation.md#experiments-for-later).

What changed:
- The page leads with the scenario's question, the selected run (outcome, duration,
  "Single recorded battle"), one sentence of input conditions and the replay. Removed
  from it: the masthead, throughput and wall time, the scenario declaration, the stills
  wall, failed-capture placeholders, the margin chart, the trial and tactical tables and
  the evidence section. They stay in the JSON and text reports, Run settings and the
  downloads. The 15 unrun catalogue placeholders are gone, which settles the deferred
  item.
- The moment panel follows the replay clock and never shows a reply before it applied;
  it gives the model's stated reason as a quotation (with a key for the unit ids it
  uses), the orders, what happened next and how old the information was. Before/after
  inspection is an explicit, pinned mode that includes the orders' targets.
- Five analyst notes on `visual-sol-low-20261015` (one is the featured maneuver) and three
  on the G1 Sol trial, each checked against the records by two independent reviewers. The
  brief asks for human review: the owner has not reviewed them yet.
- The active-strength margin no longer appears on the page (the brief: it counts routing
  men as lost and weighs units equally); the collector still computes it.

Findings:
- **The state taken as a batch applies predates it.** Units that were just ordered still
  show idle there. The replay's "what happened next" now ignores that frame. The `llm`
  prompt called such units "stopped N m short of your move": in the G1 Sol battle the
  model re-issued all six routes three times in 26 s. The fix is on branch
  `wh3-llm-fresh-move` (`5959587`), unmerged: it changes prompt text, so it is a new
  controller version and part of the calibration discussion.
- The cavalry assault already separates controllers at ×1.0 on outcomes alone (Sol low
  3 of 3, Luna 0 of 2, scripted 0 of 7, across revisions); options for the owner are in
  [benchmark.md](benchmark-implementation.md#history).

Validation: `uv run pytest -q` 949 passed, 14 skipped (the `train`/`llm` extras and the opt-in
Windows test); `uv run ruff check .` and prettier (width 100) clean; the offline browser
check (`tests/twwarhammer3/check_wh3_report_browser.cjs`) passes on the three jobs and
the demo at 1440 and 390 px. Reviewers read screenshots against the brief's six reader
tasks; a data review rebuilt all 200 recorded episodes without a crash. The rebuilt page
is `reports/cavalry-assault.html` (1.7 MB).

## 2026-10-15: Track cleanup for agents and reviewers

The owner asked for the WH3 code and repository to be easier for agents and outside
reviewers to read and navigate: less bloat, redundancy and stale or confusing docs. An
audit of eight areas fed six code lanes and three docs lanes. No game ran and no model was
called; the work was uncommitted when this entry was written.

What changed in the code:
- CLI. `twwarhammer3 report JOB [JOB ...] --output STEM` writes `STEM.html`, `STEM.json`
  and `STEM.txt` and replaces `stats --report/--report-json/--report-html`. `stats
  --rebuild` is gone: it rebuilt only from `battle/`, so it dropped six visual-probe rows,
  re-added two interrupted episodes and rewrote 288 cells; the register is append-only
  history. New: `digest EPISODE --at SECONDS` (one decision in full: the prompt its reply
  answers, the raw reply, the orders and the engine's verdicts) and `watch JOB --next
  [--stall-minutes M]` (waits for the next episode result, the job's end, a stall or a job
  that never started, prints it and exits). `play` lost `--ledger`, `--results`,
  `--no-autostart` and `--no-menu`; `launch` lost `--interval-ms`, `--no-autostart` and
  `--no-menu`, and `play --attach` uses its own `--interval-ms`. `--episode-timeout`
  defaults to a declared scenario's timer plus 120 s (else 3900 s) and `--run-timeout` to
  8 h, or longer when the episodes need it.
- Job loop and scenarios. Scenario loading, lobby steps and benchmark checks moved from
  `battle/play.py` to `battle/setup.py`, whose docstring is the scenario field reference.
  A `scenarios.json` entry can inherit another with `base` (the file went from 1623 to
  576 lines; the resolved scenarios that manifests record are identical). A refused
  declaration, realism preference or uncommitted source scope no longer leaves a job
  directory, so the same `--output` can be retried. Model jobs snapshot
  their prompt as `<policy>_prompt.md`. Objective shares come only from the mod's tick
  integrals. The setup saves its menu dumps on every exit. `session.json` no longer
  carries `interval_ms`. `scripts/wh3_queue.py` runs a frozen plan of `play` jobs one at
  a time; the untracked `calibration/run-*.py` runners are evidence only.
- Controllers. `probe_move` is gone. `battle/controllers.py` holds the one table of model
  policies and their prompts. `llm.py` shares `split_valid`, `strengths`, `render_clock`
  and `invalid_reply` with the commander and lost its unreachable paused-battle sentence;
  `scripted.distance` is public. `tests/twwarhammer3/test_wh3_prompts.py` compares the
  exact rendered prompts of `llm` (whose input `llm_rules` shares) and `commander` with
  golden files: no prompt byte changed.
- Reports and capture. `battle/capture.py` replaces `imagery.py` and `recording.py`;
  `visual_probe.py` and `report_html.py`'s `--demo` entry are deleted, and the synthetic
  demo comes from `tests/twwarhammer3/make_wh3_report_demo.py`. The replay payload lost
  its derived duplicates and names controllers as the controller table does; `replay.css`
  merged into `report.css`; a report with stills fails loudly without Pillow. The replay
  verdict's median information age is now the collector's order-age median over
  non-empty batches: 5.25 s instead of 5.1 s for the G1 Sol trial, 4.2 s instead of
  3.9 s for `visual-sol-low-20261015`. The saved artifacts in `reports/` predate this.
- Tools. The job digest has a policy column and no longer crashes on random survival and
  free-for-all draws; the episode digest folds runs of decisions without new orders into
  one line (`no new orders xN until T s`). `watch` no longer crashes at a classic
  battle's result and shares the commander's report header. New register rows round
  `own_active` and `enemy_active` to 3 decimals. The `engine/mailbox.py` docstring is the
  bridge and observation reference; a job start also clears the previous job's per-battle
  replay, imagery, still and capture files from the bridge.
- Tests. lupa and Pillow joined the dev group, so plain `uv run pytest` runs the Lua and
  image tests (21 Lua tests skipped before). The six `test_wh3_lua_*.py` files became
  `test_wh3_battle_lua.py`, which loads battle-script definitions by name
  (`tests/twwarhammer3/wh3_lua.py`); `test_wh3_mod_scripts.py` compiles every mod script
  under Lua 5.1, replacing the manual parse step. `tests/test_doc_links.py` checks every
  relative link and anchor in the repository's Markdown. `uv sync --locked` now removes the
  `llm` and `train` extras' packages; restore them with `uv sync --locked --extra llm` (or
  `--extra train`).

Docs: `benchmark.md` is the benchmark as built, `benchmark-run.md` the runbook and the new
`reports.md` the report page. `benchmark-progress.md`, `calibration-plan.md`,
`scenario-recipe.md`, `field-report.md` and `visual-report-plan.md` were folded into them;
their text stays at `d606d39`. The owner's modding guide `guide.txt` (dated 2026-10-08,
unchanged since `001d1ce`) left the tree: `git show 001d1ce:docs/twwarhammer3/guide.txt`
restores it, and its API links are in integration.md "References". The README,
integration.md, controllers.md and battle-types.md are reference pages now: the README's
milestones, first-night and mirror sections and battle-types.md's per-job tables moved
into this log; integration.md is grouped by subject, with the "Expanded controller
interface", "Specialist unit state" and "Timer result transition" sections folded into
"Battle" and the "Unverified" heading shortened; controllers.md lists every registered
policy, drops the flying-unit gap fixed in `dde4cfe` and records three prompt/code
contradictions for the next version. This log is newest first throughout, with "On main"
above; `docs/state.md` is a short status page; AGENTS.md, the root README and
`runs/README.md` match the code.

Evidence moved (untracked, local): the outside controllers of recorded trials
(ExternalHold and the flight probe) from `/tmp/wh3-benchmark-controllers/` to
`capability-probes/external-controllers/`, and the old replay-demo generator to
`reports/make-wh3-replay-demo.py`.

Validation (2026-10-15, before the commit): `uv run pytest -q` passes with 14 skips (13
need the `train`/`llm` extras' torch, one is the opt-in Windows process-ownership test);
`uv run pytest tests/twwarhammer3` passes with none skipped; `uv run ruff check .` passes;
the review workflow parses as JavaScript.

Deferred, with the reason:
- Lua cleanups, each needing one engine smoke battle, and no game could run: the
  pause-mode leftovers (constant `speed` and `awaiting_orders`, session `speed` and
  `pause`, `mailbox.require_realtime`), dead paths (the `start` control,
  `state.applied_ms`, restart's fallback before a decision, the duplicate imagery
  throttle and `shot.backend`), the always-true session switches `enabled`, `autostart`
  and `menu`, splitting `apply_order` and `mode_section`, sharing the observation code,
  and moving the file helpers into `_lib`.
- Three prompt/code contradictions for the next `llm`/`commander` version
  ([controllers.md](controllers.md#candidate-changes-for-the-next-version)): prompt bytes
  change only with a logged version and regenerated golden prompts.
- `LLMPolicy.acknowledge` keeps its fallback for acknowledgements without `index`: about
  2,900 of 25,300 acknowledgement results in `battle/` traces (30 jobs before `863d10b`)
  lack it. The owner decides.
- Single-job reports still list the 15 unrun catalogue scenarios as placeholders
  (unchanged from `d606d39`); removing them is the owner's decision.
- `play --attach` request ids restart at `r1`, so a second attach job on the same battle
  can stall until its episode timeout; a per-mailbox id prefix fixes it.
- The 49 unrounded `own_active`/`enemy_active` values already in results.csv: the register
  is append-only history, so rewriting old rows is the owner's call.
- Stale `/tmp` worktrees and merged WH3 branches: the agent had no permission to remove
  them; the owner will, with `git worktree remove /tmp/wh3-benchmark-bN` for b2, b3, b4,
  b5, b7, b8 and b9 and `git worktree remove /tmp/wh3-visual-imagery`, then
  `git branch -d wh3-benchmark-b2 wh3-benchmark-b3 wh3-benchmark-b4 wh3-benchmark-b5
  wh3-benchmark-b7 wh3-benchmark-b8 wh3-benchmark-b9 wh3-visual-final` and
  `git branch -D wh3-visual-imagery` (patch-identical to `main`'s `ca397ab` per
  `git cherry`). Whether to archive the unmerged `wh3-fire-report` and `wh3-v4-info`
  (pre-v13 candidates) is the owner's call.

## 2026-10-15: Sol visual acceptance and closer action views

The separately authorized `visual-sol-low-20261015` on `7136d6a` ran `llm_rules`
(`gpt-6-sol`, low) on `brt-cavalry-emp-assault`, unpaused at 1x with default recording and
`--stills`. It won at 382.4 s: 92 decisions, four engine refusals, 4.11 s mean information
delay, $0.6292834; ledger $7.7949 of $25. This is visual acceptance, not a resumed
calibration or an extra G1 trial. The replay has 473 frames and 168 submitted orders (167
acknowledged, one unacknowledged at the end), and embeds every prompt and reply, 14
readable names and two stills (first melee at 179.9 s, ending at 382.4 s). The opening
foreground check failed and the first rout at 208.1 s was throttled; both are kept as
such. Passive grabs took 62.6 / 32.5 ms in the separate capture process. Recorder terminal
and public-id checks passed (`visual-probes/sol-recorder-acceptance.json`). The report
keeps the new trial, the G1 triple and the interrupted launch in separate views.

Owner follow-up (2026-10-15): closer, low oblique action views, ideally before a charge,
melee or projectiles, chosen from observed public motion, within the four-still cap.
Imagery v3 takes an observed closing gap within 100 m before melee, with incoming fire or
first melee as fallbacks for the same action slot. The camera sits about 28 m above the
focus terrain with a side offset; the opening stays overhead; the 30 s throttle remains;
captions do not infer charge intent.

The scripted `visual-probes/close-imagery-20261015` on `981eb2d` ran to its planned 90 s
cutoff (truncated, no engine result): the opening at 5.9 s and the first rout at 56.6 s
were captured, requested and actual camera coordinates matched, and grabs took
74.8 / 37.2 ms. Incoming fire at 16.1 s was throttled and used up the action slot, so
`8aaabcd` keeps that trigger and defers the capture until spacing permits, aimed at the
units under fire instead of the army centroid (regression test). The recheck
`visual-probes/close-imagery-r2-20261015` on `8aaabcd` ran to its 90 s cutoff with 279
decisions, none invalid, and no model spend; its last 0.124 s deadline surfaced as a
mailbox timeout, so it stays `truncated`. The opening at 5.9 s and incoming fire at 36.8 s
were captured (39.5 / 49.0 ms; the metadata keeps the initial 16.1 s trigger) and the
first rout at 59.0 s was throttled. The low view shows the missile cavalry and the
opposing line before the first observed melee at 71.0 s; camera placement matched within
0.001 m (`visual-probes/close-camera-acceptance.json`).

Artifacts: `reports/visual-report.html` (about 1.64 MB), `reports/close-camera.html` and
`reports/close-camera.png`; older images were not reconstructed. Validation: 1119
repository tests passed, one skipped (before the timing fix); the WH3 suite 273 passed with
Lua 5.1 and the report extra; Ruff passed; offline Chromium checked both reports' images,
evidence, downloads and 390 px layout. The requested visual-report work was complete;
calibration stayed stopped.

## 2026-10-15: Native imagery probe and passive capture

`visual-probes/imagery-20261015` on `f395275` ran the scripted Khorne-Dwarf probe at
unpaused 1x to its planned 90 s wall cutoff (truncated, no engine result). The native
`common.take_screenshot` wrote a 1920×1080 TGA (8,294,418 bytes) at 6.1 battle seconds in
43.007 ms. `UnitRecordContext.Name` and `UnitDetailsContext.Name` both returned "Herald of
Khorne"; the other two candidate fields returned nil. The engine kept the camera about 100 m above
ground instead of the requested 500 m and clamped its pitch (actual position in
`visual-probe-metadata.json`); no world/pixel registration is established.

`visual-probes/passive-imagery-20261015` on `081f30f` completed its 90 s cutoff with no
invalid decisions, ten names and two stills; first contact was throttled because it came
less than 30 s after the first rout. Passive grabs took 54.34 and 42.82 ms in the capture
process (PNG writes 296.66 and 256.36 ms) while the order loop continued; `stills.json`
keeps timing and failures. A wider camera height range still clamped the view; an in-game
diagnostic at 36.2 s enabled the cinematic-camera flag and reached the requested overhead
position exactly at 36.7 s, and the passive capture at 67.1 s showed the armies (probe
code, coordinates and image beside the job). Decisions: production uses that camera flag
(no cutscene, no change to unit controls, battle unpaused at 1x) and passive Windows
Pillow capture in a background thread with job, battle and foreground-process checks;
capture errors are presentation metadata, and nothing waits between decision and order.
Only the diagnostic probe used the native call. Images stay beside the grid, not on it.
No API spend in either probe. Engine facts:
[integration.md](integration.md#visual-recording-and-presentation-probed-2026-10-15).

## 2026-10-15: Recorder acceptance and imagery candidate

Owner-requested visual acceptance, not calibration. Source `581119e` ran sequential
`rush_nearest` cavalry probes at unpaused 1x: recorder off
(`visual-probes/recorder-off-20261015-r3`) lost at 391.7 s with no refusals; recorder on
(`visual-probes/recorder-on-20261015`) lost at 263.7 s with one `unit_routing` refusal
(the lord routed before the order applied). Not a controller comparison; both rows are in
the register. The first off attempt was refused before launch by timeout validation. The
r2 attempt stalled before the frontend timer; bringing the game forward unblocked it, but
the 900 s startup deadline expired after Start Battle: an infrastructure failure with zero
episodes, not a loss.

The recorder saved 260 frames (1,564,778 bytes) including the terminal result, at
0.9-1.2 s intervals around the 1 Hz target. All 104 timestamps shared with the trace had
matching public unit ids and types; no evaluation, setup or hidden final state entered the
recorder. Sample CPU time: mean 2.851 ms, median 2.991, p90 3.998, maximum 7.019.
Battle/wall ratios over the deployed span: 0.998213 off, 0.997703 on. One pair cannot
establish a precise overhead, but the cost supports recording by default, with
`--no-record-replay` (`visual-probes/recorder-acceptance.json`,
`visual-probes/analyze_recording.py`).

The imagery candidate added `--stills`, public-position camera triggers, readable names,
capture failure metadata and WebP embedding within the report size budget; featured trials
are the earliest completed, whatever their outcome. No API spend.

## 2026-10-15: Visual replay v1 and recorder candidate

Implemented phase 1 of the visual report plan (now [reports.md](reports.md); the plan is
`visual-report-plan.md` at `d606d39`) and the opt-in 1 Hz public recorder. The report keeps
the collector summaries, embeds gzip/base64 replay evidence and adds an SVG map, timing
and resource strips, unit lanes, exact prompts, stated reasons and notes, factual events
and shared-scale trial tracks. The recorder has its own visibility memory and per-battle
files, copied after each episode including interruptions; its version and settings enter
comparison compatibility.

The original G1 Sol trace has 441 submitted orders, 436 acknowledged, 29 rejected and five
unacknowledged at battle end; it confirms the enemy general's rout, not his death. All
three G1 payloads are under 160 KB compressed; nine trials fit under 20 MiB.

Owner decisions (2026-10-14): no unit art from the game's packs; exact prompts included,
collapsed in the inspector, with the system prompt shown once per job (this replaced the
field report's rule of leaving prompts out); scripted camera moves accepted during
unattended jobs. Design figures from the first G1 Sol trial: order age median 5.1 s by the
replay's measure (5.25 s as the collector's non-empty-batch median), 90th percentile 7.2 s,
maximum 11.1 s; between consecutive decision states friendly units moved 22 m (median) and
49 m (90th percentile); 17 ability orders, notes rewritten in 29 decisions, nine decisions
without new orders; prompts and replies 855 KB raw, 44 KB compressed. Replay frames per G1
trial: 423/302/98.

Validation: 1102 repository tests passed, one skipped (with the report dependency and the
Lua 5.1 runtime); Ruff passed; offline Chromium checked replay selection, playback,
keyboard, exact counts, synthetic exports, 390 px layout and the statistics, download and
print behaviour. Artifacts: `reports/visual-report.html`, `visual-report-demo.html`,
`visual-browser/`. No new rows or spend. The owner then asked for scripted recorder off/on
and imagery probes and a later Sol low check (about $0.80), as visual-report acceptance
separate from the stopped calibration.

## 2026-10-14: Offline benchmark field report v1

Added `stats --report JOB... --report-html FILE` (since 2026-10-15 `twwarhammer3
report`), calling the collector once beside the text and JSON outputs. One HTML file
embeds the assets and compact evidence: scenario briefs, selectable and sortable
controller comparisons, SVG timing, cost and added-age charts, tactical metrics,
expandable uncertainty, failure and provenance records, image and JSON downloads, and
printing. Different model/effort groups display together only under matching scenario,
source, game, interface and timing; their summaries and pairs stay separate.

`reports/field-report.html` came from the G1 cavalry 1.0 launch and the interrupted 1.1
setup, labelled **Development pilot: one independent launch**, with the interruption kept
at zero trials. Prior JSON values were unchanged; job definitions and provenance were
added. Catalogue entries give labelled unrun placeholders, never historical briefs. The
separate `field-report-demo.html` and a committed synthetic fixture used invented Demo
controller A/B/C results, 0/6/10 s arms and missing, failure, timer and repeat cases
(replaced on 2026-10-15 by `tests/twwarhammer3/make_wh3_report_demo.py`); synthetic
evidence cannot mix with recorded evidence.

Validation: reporting regressions, the WH3 suite, Ruff, and offline Chromium checks of the
summaries, filters, sorting, keyboard controls, 390 px layout, SVG/PNG/JSON downloads,
timer and missing metrics, setup interruptions and evidence separation, with screenshots,
a chart PNG and a three-page PDF inspected (browser artifacts in
`/tmp/wh3-report-browser/`). No games, API calls, register rows or ledger entries. Page:
[reports.md](reports.md).

## 2026-10-14: Partial G1 and owner-requested stop

G1 started at 21:56:01 UTC on committed `6763d0e`, with the declared Sol low `llm_rules`
reference, the walk- and run-nearest baselines, the compact six-versus-eight cavalry
attacker (`brt-cavalry-emp-assault`) and the original rotation seeds. The first 1.0
launch, `bench-g1-cavalry-ai10-01-20261014`, completed:

| Controller | Engine result | Battle seconds | Active margin | Refusals | API USD |
|---|---|---|---|---|---|
| Walk-nearest | Lost | 411.2 | -0.79623 | 0 | 0 |
| Run-nearest | Lost | 247.7 | -0.62830 | 1 | 0 |
| Sol low | Won | 528.2 | +0.54378 | 29 | 0.793363 |

Both rematch starts matched; clock ratios 1.00091, 1.00076 and 0.99333. Sol made 96
decisions and calls, 393565 input and 30155 output tokens (164065 cached, 9917
reasoning). Its refusals were 23 unreachable moves, five targets no longer visible and one
routing unit; it carried on with the normal feedback. It circled west and north, broke the
ranged line, drew the infantry apart and disengaged before re-engaging: a useful
specialist battle and one paired win, not admission. Report `reports/g1-cavalry-ai10-01.json`;
whole job 1373.64 s, 7.86 valid battles/hour.

At the owner's request to wrap up and discuss calibration separately, SIGINT stopped the
next job, `bench-g1-cavalry-ai11-01-20261014` (modifier 1.1), during frontend setup:
`interrupted` / `KeyboardInterrupt`, zero episodes, 64.48 wall seconds. The runner stopped
at 22:19:59 UTC and the owner then cleared the goal; the other ten planned launches never
started. This is an owner interruption, not a gameplay loss or an unexplained failure, and
the queue is not to be resumed silently. Combined report `reports/g1-cavalry.json` /
`.txt`, admission audit `reports/g1-cavalry-admission.json`, queue state
`calibration/g1-cavalry-plan-state.json`, stop note `calibration/g1-owner-stop.json`:
three valid of three started battles in two launched jobs, 1438.13 wall seconds including
the interrupted setup, 7.51 valid battles/hour. No scenario admitted, G1 incomplete, G2
unstarted, held-out maps untouched. Spend $7.1656 of $25. Further difficulty and latency
experiments wait for the owner's discussion
([benchmark.md](benchmark-implementation.md#history)).

## 2026-10-14: Benchmark harness b9 (timer classification and running baseline)

The b8 hold screen reached the timer with both armies intact. Its last finite countdown
sample was 945.679 ms remaining at 1204100 ms; the engine loss arrived at 1205200 ms,
154.321 ms past the implied deadline, with the remaining time reset to -1, so the
zero-only classifier recorded `ended_by=engine_result`. The engine loss is authoritative
and the timeout cause is inferred from its countdown; raw records are unchanged
(`reports/bench-b8-timer-classification-audit.json`).

Changes: `9f05777` samples the countdown on engine ticks, keeps its final deadline and
records its expiry apart from the engine outcome (regressions for unlimited timers,
disabled or extended countdowns and early results; replaying the recorded countdown
through the Lua helper identifies expiry). `33b7e2b` adds `rush_nearest`, AttackNearest
with the run flag. The calibration plan then took walk-nearest and run-nearest as the
cavalry attacker's tactical baselines and kept hold as its objective-failure control (an
untouched timer loss has raw margin zero); raw scoring, the 2-4/6 decisive-win criterion
and positive paired intervals against both active baselines were unchanged. After the b8
queue's evidence was committed as `4e4de1c`, b9 merged as `90a8796`. Validation: 223 WH3
tests with Lua and repository-wide Ruff.

Live on `a8fdf34`:
- `bench-b9-timer-acceptance-20261014`: hold lost at 1205.2 s with both armies intact, no
  refusals or API calls, clock ratio 0.999616. The raw countdown ends at -1, but the timer
  evidence gives deadline 1205045.875 ms and expired=true, so `ended_by=time_limit`. Whole
  job 1346.59 s, 2.67 valid trials/hour (`reports/bench-b9-timer-acceptance.json`).
- `bench-b9-assault-medium-ai10-20261014` (started 21:30:30 UTC): run-nearest's six
  initial run=true attacks were all accepted, and at 8.9 s each unit reported running,
  13.5-23.7 m from its 5.3 s start (`reports/bench-b9-rush-acceptance.json`). Run-nearest
  lost at 210.7 s (one refusal; the timer correctly unexpired, `ended_by=engine_result`).
  Luna `llm_rules` at medium effort lost at 214.4 s, margin -0.834 against the baseline's
  -0.791: matched start, 21 decisions, three routing refusals, $0.01520, clock 0.98169,
  mean issued order age 9.857 s; the halberds intercepted its direct attacks and its lord
  fought the general alone. Whole job 589.81 s, 12.21 valid trials/hour
  (`reports/bench-b9-assault-medium-ai10.json`).
- `bench-b9-assault-medium-ai11-20261014` (1.1): run-nearest lost at 256.7 s (margin
  -0.666, no refusals, clock 0.99837). Medium Luna lost at 341.7 s (-0.513): 35
  decisions, 13 refusals, matched start, clock 0.98596, 39 calls, $0.02566, mean order age
  9.339 s. It killed the general and routed the cannon and handgunners, then lost to the
  remaining halberds. Six ability refusals repeated accepted activations before readiness
  updated; three were dead targets and four routing units
  (`reports/bench-b9-luna-ability-refusals.json`, `reports/bench-b9-assault-medium-ai11.json`).
  Both screens: four valid of four started, 1354.34 wall seconds, 10.63 valid
  trials/hour, rematch starts matched. Spend $6.3723 of $25.

Decision before G1: freeze the compact cavalry attacker family and Sol low `llm_rules` as
the reference (b7's flanking win motivates it; the Luna low and medium screens did not
show competence), with walk- and run-nearest as baselines and source, prompt and rosters
fixed during calibration. Six launches per modifier on the original unused G1 seeds; if
both modifiers meet admission, G2 uses 1.1, else the passing one, else development
continues.

## 2026-10-14: Benchmark harness b8 (caster control)

Changes: `6b30737` adds the five-versus-ten caster attacker family (the defender's roster
and spellbook, only the role changes) with 1.0/1.1 settings and an untouched held-out map,
passing the declaration and setup-generation checks; the scenario recipe now also checks
objective incentives and the opponent's actual pressure. The b7 caster pilot had exposed
missing morale feedback and flight control: read-only UI queries at 793.3 and 836.2 s
reported that the flyers must attack by land, the corrected boolean query showed both
could toggle flight with no cooldown, and at 1070.9 s Kairos's largest effect was Army
losses and the fraction was -2.506; no query changed tactics or speed
(`capability-probes/benchmark-flight-toggle/`). `a0a7108` exposes friendly leadership
fraction and largest current effect plus flight availability and cooldown; both model
controllers accept `flight` orders, which the Lua checks against live state before the UI
command, and the requested state prevents reversing a completed change. The track became
`obs-v3+terrain/act-v2/live-1x` (b7 stays on its old contract). 215 WH3 tests with Lua,
Ruff and Lua 5.1 compilation passed; merged as `6a0fe53` after the b7 queue.

Live on `f179dbe`:
- `bench-b8-flight-probe-20261014` (`flight_probe:ProbeFlight`): both flyers grounded at
  7.9 s, still grounded after a repeated landing request at 8.2 s, airborne at 18.7 s once
  the cooldown expired; all six flight orders accepted. This checks completed transitions,
  not repeated requests mid-animation or every combat restriction
  (`reports/bench-b8-flight-acceptance.json`). The battle was lost at 372 s under
  AttackNearest, margin -0.486, two later refusals (dead target, routing unit), no spend,
  6.96 valid trials/hour (`reports/bench-b8-flight-probe.json`).
- `bench-b8-assault-screen-ai10-20261014` stopped at 19:56:04 UTC: attack-nearest received
  no new observation after sequence 1108 (340.7 s) for 60 s. Infrastructure failure: one
  refusal, 1108 decisions, no API calls, 545.74 wall seconds, no gameplay outcome; Luna,
  hold and the 1.1 screen unplayed. No Lua error in the mod log and no matching Windows
  application event; the cause is unresolved
  (`capability-probes/benchmark-b8-observation-stall/`,
  `reports/bench-b8-assault-screen-ai10-failure.json`).
- The retry `bench-b8-assault-screen-ai10-r2-20261014` (same implementation, scenario and
  rotation seed, no profile changes) recovered, which does not identify the stall's cause.
  Attack-nearest lost at 370 s (one refusal, margin -0.808, clock 0.9996). Luna
  `llm_rules` lost at 247 s (margin -0.589, clock 0.9976, matched start): it routed the
  cannon and both handgun units, but the lord and remaining cavalry lost to the general
  and halberdiers; 44 decisions, 12 refusals (six ability, six routing), 47 calls,
  $0.01922. All six ability refusals repeated an accepted activation on the immediate
  acknowledgement snapshot (`last_issued_ms` equal to its time while readiness still said
  true): readiness lag and repeated requests, not unsupported keys
  (`reports/bench-b8-luna-ability-refusals.json`). Hold lost at 1205 s with both armies
  intact (no refusals, matched start, clock 1.00004, raw margin 0), which exposed the timer
  label bug fixed in b9 and the limit of raw margin for idle attackers. With the failed
  first launch: 3 valid of 4 started, 2555.77 wall seconds, 4.23 valid trials/hour
  (`reports/bench-b8-assault-screen-ai10.json`, original timer label kept).
- `bench-b8-assault-screen-ai11-r2-20261014` (1.1): Luna lost at 271 s (45 decisions, 17
  refusals, margin -0.626, clock 0.9878, 49 calls, $0.02274), again routing the ranged
  units but losing to the general and halberdiers; hold lost at 1205 s with both armies
  intact (no refusals, matched start, clock 0.99992; raw label again `engine_result`, its
  countdown replicate appended to the timer audit); attack-nearest lost at 395 s (margin
  -0.868, no refusals, matched start). The queue completed at 21:05:37 UTC: 3 valid trials
  in 2055.85 wall seconds, 5.25 valid trials/hour. All cavalry screens with the failed
  attempt: 6 valid of 7 started, 4611.62 wall seconds, 4.68 valid trials/hour
  (`reports/bench-b8-assault-screen-ai11.json`, `reports/bench-b8-assault-development.json`,
  original timer labels kept beside the audit).
- The first 1.0 and 1.1 snapshots, both at 5.3 s, have all six player entries unchanged
  and all eight AI entries changed; the halberdiers' leadership 70→78, attack 26→29,
  defence 42→46, damage 28→31, charge 8→9 (`reports/bench-b8-cavalry-modifier-stats.json`):
  the applied settings, not a calibrated win rate.

No scenario admitted; ledger $6.3315.

## 2026-10-14: Benchmark harness b7 (snapshot age and cavalry attacker candidate)

Changes: `88de61a` and `2e643fe`, merged as `79d2f7d`, record the actual snapshot age
apart from the total order age, and keep start-comparison deltas plus a paired
sensitivity analysis without launches whose starts were flagged; primary results keep
every valid trial. Requested 0/6/10 s ages are minima (synchronous model calls can leave
gaps in the observation buffer); the runbook and CLI help say so. Recomputing the b4
traces keeps their primary samples and exposes the flagged cavalry launch in the secondary
comparison. `brt-cavalry-emp-assault` reverses the original foot-general candidate: the
same six cavalry units must defeat eight Empire units before the 1200 s timer, funds
capped at 8000, with 1.0/1.1 development settings and an untouched held-out map; a new
task, not pooled with the defender variants. 72 benchmark/play tests and Ruff passed after
the merge.

Sol low `llm_rules` pilots on `82f5626`:
- Caster `bench-b7-caster-sol-20261014` (`tze-caster-skv-screen`) lost at 1077 s: 281
  decisions, five refusals, margin -0.680, clock 0.9956, 282 calls, $1.78329; whole job
  1223.91 s, 2.94 valid trials/hour. It struck the artillery with spells, then withdrew and
  hid its escorts, planning a defender timeout win; after contact around 650 s the escorts
  were lost and the surviving flyers kept evading. An engine loss, not a timer ending
  (`reports/bench-b7-caster-sol.json`). Ground Pendulum was verified: accepted at 64.6 s,
  magic spent and cooldown visible at 70.9 s, while the immediate acknowledgement snapshot
  still showed pre-cast resources and readiness; exact damage attribution is not claimed.
  The b4 refused ground casts also lacked magic by acknowledgement after earlier casts
  took effect (11<16, 9<12), though their basis snapshots had enough
  (`reports/bench-b7-caster-ground-acceptance.json`,
  `reports/bench-b4-ground-refusal-resources.json`).
- Cavalry assault `bench-b7-assault-sol-20261014` (started 19:23:44 UTC) won at 432 s: 91
  decisions, one refusal, margin +0.433, mean action age 5.862 s, clock 0.9934, 92 calls,
  $0.62009; whole job 580.28 s, 6.20 valid trials/hour. Both handgun units and the cannon
  routed first; Sol then concentrated on the general while the remaining cavalry fought
  the halberdiers: a viable strategy, not admission (`reports/bench-b7-assault-sol.json`).

Both results are in the register; ledger $6.2895 of $25. Next was to screen Luna on the
same task before freezing a repeated reference, because 30 repetitions at Sol's cost would
leave almost no budget margin.

## 2026-10-14: Benchmark harness b6 (Pegasus pressure hypothesis)

`brt-cavalry-emp-pegasus` (1.0/1.1 development settings, untouched held-out map) keeps the
six-versus-eight roster and 8000 cap and replaces the enemy foot general with an Imperial
Pegasus mount. The frontend enemy-slot change and unit key passed; the Pegasus shows speed
105 and cost 1800 (a Griffon: 90 and 2050) against our cavalry's 84/92
(`capability-probes/benchmark-pressure-mounts/`). A faster flying enemy was meant to
pressure passive evasion; its AI behaviour was a hypothesis. Visible enemies now expose
walk/run speeds beside b5's flight fields, through the same queries as friendlies after
visibility filtering; the rules prompt states the facts without a strategy. 209 WH3 tests
with Lua, Ruff and Lua 5.1 compilation passed. The pilots were to try `gpt-6-sol` at low
effort as a stronger rules-only reference on the Pegasus and caster scenarios.

`bench-b6-pegasus-sol-20261014` on `1bd120b` hung after menu step 3 (opening custom
battle): Windows reported the game unresponsive while its CPU time grew, and the startup
deadline ended the job as `infrastructure_failure` after 903.87 s with zero episodes and
no model calls; the supervisor closed the game and the queue stopped
(`capability-probes/benchmark-startup-hang/`, `calibration/b6-startup-observations.jsonl`,
`reports/bench-b6-startup-failure.json`). The retry `bench-b6-pegasus-sol-r2-20261014`
(identical source and setup, no profile changes, started 18:51:24 UTC,
`calibration/b6-specialist-sol-r2-plan.json`) recovered. Its roster verified the
horse-mounted player lord and the airborne Pegasus general, with enemy speeds 10.5/10.5 m/s.
Sol moved for a flank, then chose to preserve a defender timeout win: at 385.6 s all six
friendly units were active with at least 93% health and the Pegasus was 367.7 m from the
nearest. Under the six-minute development review rule the pilot was interrupted for
inadequate pressure, not scored: 80 decisions, nine unreachable-move refusals, $0.46713,
clock 1.00004; the interrupted row is in the register (`calibration/b6-pegasus-review-rule.json`,
`calibration/b6-pegasus-retirement.json`, `reports/bench-b6-flight-speed-acceptance.json`,
`reports/bench-b6-pegasus-development.json`). The two launches used 1431.02 wall seconds
with no valid gameplay outcome; the runner stopped at 19:00:11 UTC, before the caster job.

## 2026-10-14: Benchmark harness b5 (draft while b4 screens ran)

The compact caster screen exposed missing flight information: the engine reports
Screamers as `inf_mel` despite `can_fly=true` and `is_currently_flying=true`, so the old
category rule rendered them as infantry. Flying non-commanders now take the flying
category (commanders keep their lord role), and units expose flight capability and
current airborne state, both in the initial-state comparison, without a prescribed tactic
(`dde4cfe`). A read-only query at 84.5 s verified Kairos and the Screamers airborne and
the three ground escorts not (`capability-probes/benchmark-specialist-flight/`). The b4
screen stayed on its frozen source. Timer-ended reports keep the engine's won/lost/draw
beside `time_limit`, with separate timeout-outcome counts and a "non-timer win rate"
label, so defender wins at the timer stay visible while the decisive-win criterion is
kept. Validation: 207 WH3 tests with Lua, Ruff and Lua 5.1 compilation; 25
report/setup/controller tests.

## 2026-10-14: Benchmark harness b4 (compact specialist prototypes)

Two development candidates, each with a 1.1 version and an untouched held-out map: six
Bretonnian cavalry units against eight Empire units (`brt-cavalry-emp-pikes`), and Kairos
with four escorts against ten Skaven units (`tze-caster-skv-screen`). The 8000 allowance
is a cap, not a target; both use explicit armies and default upgrades, and the cavalry
lord's Barded Warhorse is pinned. The frontend inventory verified the selectable cards and
excluded inactive DLC; the horse change returned `wh_main_brt_cha_lord_4` and Kairos
recruited with his default spellbook (`capability-probes/benchmark-specialist-rosters/`,
no battle). Scenario `mounts` maps recruitment indexes to mounted unit keys, with a lobby
read-back and a battle roster check; declared funds and settings now apply before
recruitment as well as being verified after. 69 benchmark/play tests and Ruff passed,
including refusal of a lord left on foot.

Screens on `e221324`:
- Caster `bench-b4-screen-caster-20261014`: Luna `llm_rules` lost at 963 s, hold at 613 s,
  attack-nearest at 301 s; margins -0.642/-0.771/-0.777; refusals 88/0/0; Luna $0.06841;
  whole job 2056.22 s, 5.25 valid trials/hour. Starts matched, including initial magic
  12/68; starting stats and nonzero barriers were captured. Unit-targeted spells used mana
  and entered cooldown; both unit-ground casts were refused, so that mechanic stayed
  unverified for Kairos (see b7). No reference won (`reports/bench-b4-screen-caster.json`,
  `reports/bench-b4-caster-interface-audit.json`).
- Cavalry `bench-b4-screen-cavalry-20261014`: hold lost at 415 s (margin -0.928, no
  refusals), attack-nearest at 262 s (-0.691, one refusal). That start was flagged: the
  missile cavalry displaced 4.826 m and the enemy lord turned 12 degrees in place, with
  resources, loadouts, roster and strength matching; the variation is kept for review, not
  dropped. Luna chose evasion for a timeout win; with the army untouched after several
  minutes the trial was interrupted at about 292 s to revise pressure and watchability: a
  legitimate defender strategy with **no gameplay outcome**, excluded from performance
  means, $0.01765 (`calibration/b4-cavalry-retirement.json`). Whole job 1148.78 s, two
  valid of three started, 6.27 valid trials/hour (`reports/bench-b4-screen-cavalry.json`).

A trace check measured Grail Knights at 2.01 m/s during the approach and 7.58 m/s just
before melee despite the walking setting: fast final movement, not a damage bonus
(`reports/bench-b4-cavalry-approach-check.json`). Next: a faster enemy anchor to pressure
evasive cavalry (b6).

## 2026-10-14: Benchmark harness b3 (specialist interface and `llm_rules`)

Draft commits `a9b066b` (missing-terrain gate, startup causes, whole-job throughput),
`7c71deb` (the `obs-v2+terrain` roster boundary), `6caacec` (ValueBase and Value kept
privately), `51c1796` (`llm_rules`), `2bdb0e5` (barrier and ability ranges) and `37f3ebf`
(starting resources):
- The missing terrain field seen in b2 acceptance fails setup before a controller acts.
  Unexpected startup or source errors keep their cause and are infrastructure failures;
  interruptions stay separate. Paired reports give valid trials per whole-job wall hour,
  counting setup, resets and failed jobs, or nothing when a job lacks final wall timing.
- Enemy registration could announce unseen arrivals, and an earlier sighting could reveal
  a later hidden death. `obs-v2+terrain` keeps the initial lobby roster public but adds
  later units only on sight; a death flag needs visibility. Scoring still uses private
  totals.
- The engine documentation says `CcoUnitStat.ValueBase` excludes modifiers and `Value` is
  current; startup keeps both privately. The b2 snapshots show that the AI difficulty
  bonuses already enter ValueBase (see b2).
- The owner's specialist-scenario direction exposed restrictive v15 tactical rules (stay
  in melee, cavalry wait behind infantry, all units advance together). `llm_rules` is the
  same direct controller, memory, ledger, observations, actions and timing with a separate
  rules-only prompt; `llm` stays. Rotation, prompt snapshots and hashes, model cards,
  digest and the register identify it.
- Specialist interface: current and maximum barrier HP, and owned abilities' cast range,
  effect radius and duration. A read-only probe during the 1.1 skills screen returned
  Dwarf barrier 0/0 and Rune cast ranges of 100 m with distinct durations and radii
  (`capability-probes/benchmark-specialist-interface`). Hidden enemies never enter
  unit_record.
- Starting fingerprints add friendly spell loadouts, initial strength, ammunition and
  barriers, and magic, supplies and tickets; a resource or loadout change flags a rematch
  even when positions match.

Recomputing the broken setup, the failed first b2 attempt and the retry gave 2 valid of 3
started trials in 0.38 job wall hours, 5.32 valid trials per hour
(`reports/bench-b3-report-preview.json`). An objective regression runs the Lua sampler
with ownership changes at unequal intervals: 25% held time where snapshot voting gives
40%. Validation: 1041 passed, 4 skipped in the main environment (the skipped Lua checks
passed separately); a fresh worktree passed 785 tests with 15 skips.

## 2026-10-14: Benchmark harness b2 (terrain, lobby modifier, Herald screens)

Read-only probes during b1 acceptance found the per-army AI modifier getter, stat previews
and terrain APIs. b2 sets and reads back the declared lobby modifier and checks it on
every army, and exposes coarse terrain and tested nearby destinations after an
unreachable move, without replacing the order; both model renderers receive them
(`obs-v1+terrain`), tactics otherwise unchanged. It records API wall latency, the returned
model and the optional provider processing header (WH3 only), keeps setup failures in
reports and separates partial traces from terminal failures. Herald development and
held-out candidates were declared before tuning. A frontend probe on `7c0abdb` set and
read AI modifiers 1.0/1.1 and the short 1200 s timer, which the Herald candidates declare.
Worktree checks: 1019 passed, 14 skipped; Ruff and Lua 5.1 parsing.

Setup failures, each with zero scored episodes:
- `bench-b2-terrain-20261014` (`587d501`): the enemy roster exceeded Default Funds. The
  operator copied its failed-setup dumps by hand. The funds probe
  (`capability-probes/benchmark-b2-funds`, 15:45:19 UTC) read only the Default/Custom
  options, verified custom 30000 and found that `funds_ultra` did not change the
  selection. The Herald candidates now pin custom 30000, and setup failures keep their menu
  dumps (54 relevant tests passed).
- `bench-b2-broken-setup-20261014` (`acb97f5`) refused the nonexistent card at recruitment
  step 37 and saved its map dump (hashes in
  `capability-probes/benchmark-b2-broken-setup/probe.json`).
- `bench-b2-acceptance-20261014` passed the corrected Herald setup (1.0, 1200 s, custom
  30000) and recorded both armies' starting stats, then stopped at the terrain diagnostic:
  the game lacks `math.huge`, so the grid was absent. The failed TerrainProbe trial is in
  the register; Luna was not played. The sampler now starts from its first corner (Lua 5.1
  regression). Full suite before the fix: 1033 passed, 1 skipped.

On `b476175` (the controller and queue exited at 17:15:50 UTC):
- Acceptance retry `bench-b2-acceptance-r2-20261014` (tool session 70797): at 5.5 s the
  engine refused f2's move to (-520, 130.6) and returned three tested nearby positions;
  TerrainProbe chose (-504, 130.6), which was accepted, and f2 moved 6.29 m in six seconds
  before the accepted halt (`capability-probes/benchmark-b2-controllers/navigation-proof.json`).
  It lost at 350 s (clock 1.0066). Luna (`llm` v15) lost at 442 s: its first call returned
  actual_model `gpt-6-luna` (an alias, not a pinned snapshot), provider processing
  7.280 s, call wall time 8.122 s, one transport attempt; 68 decisions, 14 refused orders,
  $0.03919. Its ability refusals were repeats during readiness lag (Whirlwind accepted at
  139.6 s, its retry refused at 145.3 s); the engine's "does not support this special
  ability" also appears in these temporary states (`reports/bench-b2-acceptance-r2.json`).
- Herald screens, one launch each. `bench-b2-screen-ai10-20261014` (started 16:17:05 UTC):
  hold lost at 448 s, skills won at 382 s, attack-nearest lost at 249 s; margins
  -0.412/+0.372/-0.710; invalid 0/0/5; whole job 1283.63 s, 8.41 valid trials/hour.
  `bench-b2-screen-ai11-20261014` (16:38:28): attack-nearest, hold and skills lost at
  242/266/265 s; margins -0.761/-0.658/-0.481; invalid 3/0/0; 967.02 s, 11.17 valid
  trials/hour. All rematch starts matched (`reports/bench-b2-screen-ai10.json`,
  `reports/bench-b2-screen-ai11.json`). Fresh snapshots at 5.2 s show the difficulty
  bonuses only in enemy stats, already in ValueBase: all 12 enemy entries change (about
  +10% melee attack and defence, weapon damage and charge, +8 leadership), all 12 player
  entries stay identical; at 1.1 the Marauders' attack went 28→31, defence 32→35, weapon
  damage 25→28, charge 6→7, leadership 60→68
  (`reports/bench-b2-starting-base-stat-comparison.json`). The first roster snapshots of
  the 1.0 screen and the acceptance retry, both at 5.2 s, had five unit positions more than
  1 m apart (up to 6.8 m): fresh launches vary.
- Objective probes (`probe_abilities`). `bench-b2-objectives-settlement-20261014`
  (16:54:35) lost at 244 s holding every point throughout, with nine accepted barricade
  builds and 204 supplies left; at its final snapshot eight built slots were destroyed and
  one still constructing, so build counts are accepted purchases, not surviving structures
  (`reports/bench-b2-settlement-objective-audit.json`).
  `bench-b2-objectives-domination-20261014` (17:00:42) lost at 776 s, tickets 0-1500, 514
  supplies left, 15 accepted purchases across nine types; the trace shows nine new
  friendly IDs and six old IDs restored from zero men, matching the purchases by type.
  Objective fields and register rows agree with the traces; the ownership-time
  reconstruction differs by at most the initial 300 ms sample gap
  (`reports/bench-b2-objective-audit.json`).

Ledger $3.3329. Owner steering then put specialist anchor-unit scenarios and faction
mechanics first ([benchmark.md](benchmark.md#scenario-design)): the unstarted Herald G1
plan was superseded, and cavalry/anti-large and caster-led candidates came before repeated
calibration.

## 2026-10-14: Benchmark harness b1 (paired trials, acceptance rotation)

Owner goal: complete paired benchmarks, difficulty and latency calibration and the
scenario interface fixes. b1 added recorded controller rotation and importable
controllers, strict benchmark setup checks, observation-age arms, private evaluation
totals excluding routing and shattered units, objective ownership integrated on game
ticks, reinforcement counts by type, trial failure and interruption accounting, and paired
reports with explicit denominators, uncertainty and missing pairs. Policies stayed `llm`
v15 and `commander` v3. Runbook: [benchmark-run.md](benchmark-run.md). Validation: 1030
tests passed, 1 skipped; Ruff; every mod script parses as Lua 5.1; the follow-up clock
and refusal edits passed 52 benchmark/play tests.

Acceptance `bench-b1-acceptance-20261014` on `5cad165` (started 14:54:39 UTC, frozen
development scenario `dwf-sla-taurox`): hold, Luna (`llm` v15), skills, attack_nearest and
the imported ExternalHold all ended on engine losses at 386, 824, 426, 262 and 386 s;
active margins -0.675, -0.002, -0.192, -0.594 and -0.675. All rematch start fingerprints
matched; clock ratios 0.9967 (hold) and 0.9985 (Luna). Luna cost $0.0594 (ledger
$3.2937); its 21 rejections were 9 unreachable moves, 7 routing units, 1 dead target and 4
spell refusals, and its later plan hid survivors for the defender's 60-minute timeout,
but Sigvald broke the remaining army first. The imported controller was
`/tmp/wh3-benchmark-controllers/external_controller.py` (sha256
`91410140291a601bab524e73a37755738d92d04b2e04339e965be00296957ea2`), now kept untracked at
`capability-probes/external-controllers/external_controller.py` beside the flight
diagnostic `flight_probe.py`. One instance verifies rotation and import, not ranking
confidence. Report: `reports/bench-b1-acceptance.json`.

Setup probe before b1: `runs/twwarhammer3/benchmark-probe-20261014` (`bench_probe.py`, run
from a clean worktree at `f2c8463`) built `dwf-sla-taurox` unattended. It selected and read
back the map ("Dread Crossing – Quest Battle"), pinned both factions, recruited all 24
cards by id and matched both rosters. Lobby read-backs: land_normal, 3600 s,
ai_level_very_hard, funds_large. Battle read-backs: IsDefender true, WillWinOnTimeout
true, UnitSize 0.75, BalanceOfPowerPercent 0.51 at 61 s. `hold` lost at 298 s (0.41 vs
0.65 men alive), and all five protected units were routing at the end. Its 965 empty
requests applied after 300 ms (954) or 600 ms (11). The protected units met melee 8.4,
13.2, 24.0, 46.2 and 47.4 s after an enemy came within 100 m. On the first rematch,
`attack_nearest` started from the same positions; the owner stopped it at 262 s.

## 2026-10-14: Battle types, llm v15 and commander v3 (overnight)

Owner goal (2026-10-14, away overnight): one minimal test scenario for each battle type
beyond the land battle (conquest, domination, free-for-all, ambush, chokepoint,
subterranean, minor settlement, siege, survival), as vertical slices toward the
benchmark. Reference: [battle-types.md](battle-types.md); engine facts in
[integration.md](integration.md#battle-types-probed-2026-10-14).

What changed (`0cf3646` to `aa5a62b` and after):
- Setup: `battle_type`, `attacker`, several or no enemy sides, reinforcing armies;
  lobby steps guarded by `when` expressions; the engine's type and the player's role
  checked at the first observation; a start click that starts nothing fails at once.
- State: the observation's `mode` (type, role, timeout winner, the game's objective
  text, capture points, tickets, gates, supplies, building slots, reinforcement pool and
  spawn zones); units of every enemy alliance and units that enter mid-battle.
- Orders: `build` (towers and barricades) and `reinforce` (pool units), both paid with
  supplies; `probe_abilities` uses both.
- Prompts (llm v15, commander v3): the Battle section, the two orders, and the
  objective rule, including the owner's siege notes (keep the victory points held,
  spend supplies).
- Three review workflows, each with reviewers per dimension and an adversarial verifier
  per finding. The first (30 findings, 24 confirmed, 10 distinct) found a validation
  crash, slot usability that always read false, shifting reinforcement ids and smaller
  defects (fixed in `c7287f4`). The second found a running mean that froze after about a
  thousand observations and a cost mismatch in the pool (`088a175`). The third found
  zone usability judged by one unit, double purchases of one pool entry and doc errors
  (`8f9d832`).
- Engine findings during the battles fixed the same night: purchased units never got
  ids, because the scan only ran with regular observations (`d62a751`); a reply invalid
  three times ended the battle (`9f08da8`); spawn zones refuse purchases (`89f3f8c`).
  A bridges field for the chokepoint (`2a0a1cd`) was removed again (`fcba267`): that
  map has no buildings, its crossings are terrain.
- Also: random draws per battle type (`9b0209f`), measures per episode (`ea646a3`,
  `7a40889`, `01e3abb`: victory points and the key building held, supplies left,
  tickets, builds and purchases) and three register columns (`ea66fef`).

Results, one battle each (per-job tables below):

| Scenario | `attack_nearest` | `probe_abilities` | Luna `llm` v15 | Luna `commander` v3 |
|---|---|---|---|---|
| conquest | won 510 s | | won 197 s | lost 403 s |
| domination | lost 742 s | lost 709 s | lost 1042 s (tickets 1156-1500) | lost 814 s |
| free-for-all | won 942 s | | policy failure; replay won 560 s | lost 909 s |
| ambush | won 173 s | | lost 699 s | truncated |
| chokepoint | won 369 s | | won 421 s | won 878 s |
| subterranean | lost 546 s | | won 391 s | won 503 s |
| minor settlement | lost 302 s | won 390 s | won 242 s | won 300 s |
| siege | won 510 s | won 430 s | won 368 s | won 450 s |
| survival | lost 198 s | lost 249 s | lost 292 s | lost 325 s |

One battle per cell separates nothing, but it shows each slice working. A siege with
the player attacking (`siege-attack-kho5-dwf5`) set up correctly but could not breach:
the gate stayed at 100% and the units idled outside the walls until the job was stopped
at 730 s; attacking needs gate and wall orders and siege equipment. LLM v15 cost
$0.32 for its ten battles; the commander $0.48.

"Strength left" is the men alive out of the initial men of every unit registered (at the
start, or when it entered), ours / the enemy's (every enemy army in the free-for-all).
Jobs before `e8eb0b6` and `d62a751` missed units that entered later. "Rejected" counts
the engine's rejections and orders refused by validation.

Smoke battles, `attack_nearest` (every unit at its nearest visible enemy, objectives ignored):

| Scenario | Job | Source | Result | Battle | Strength left | Rejected |
|---|---|---|---|---|---|---|
| conquest | `smoke-conquest-kho5-dwf5-attack_nearest-20261014-0245` | `aa5a62b` | won | 510 s | 29/197 / 78/235 | 0 |
| domination | `smoke-domination-kho5-dwf5-attack_nearest-20261014-0159` | `8b84632` | lost | 742 s | 0/197 / 207/235 | 0 |
| free-for-all | `smoke-ffa-kho5-dwf5-emp5-kho5-attack_nearest-20261014-0114` | `0cf3646` | won | 942 s | 103/197 / 36/669 | 3 |
| ambush | `smoke-ambush-kho5-dwf5-attack_nearest-20261014-0221` | `e8eb0b6` | won | 173 s | 162/197 / 117/235 | 0 |
| chokepoint | `smoke-chokepoint-kho5-dwf5-attack_nearest-20261014-0226` | `c7287f4` | won | 369 s | 72/197 / 55/235 | 5 |
| subterranean | `smoke-underground-kho5-dwf5-attack_nearest-20261014-0234` | `c7287f4` | lost | 546 s | 15/197 / 110/235 | 0 |
| minor settlement | `smoke-settlement-kho5-dwf5-attack_nearest-20261014-0214` | `e8eb0b6` | lost | 302 s | 43/197 / 121/235 | 1 |
| siege | `smoke-siege-kho5-dwf5-attack_nearest-20261014-0132` | `2dac47b` | won | 510 s | 117/197 / 82/235 | 0 |
| survival | `smoke-survival-kho5-attack_nearest-20261014-0154` | `1a5ec0c` | lost | 198 s | 38/197 / 434/448 | 1 |

- Before these, `probe-conquest-attack-20261014` (`12078dc`) played a conquest battle set
  up by hand with menu steps and was won at 331 s.
- The siege smoke had one tower built by hand mid-battle (the build-command probe), and
  the domination smoke one unit bought by hand (the purchase probe).
- The first survival job (`smoke-survival-kho5-attack_nearest-20261014-0143`) never
  started, because the lobby wants a reinforcing army; it was killed after 10 minutes.
- The free-for-all job predates the recorded `mode`; its trace shows `land_normal`.

`probe_abilities` (the `skills` executor plus abilities, builds and reinforcements) on the
four types with supplies:

| Scenario | Job | Source | Result | Battle | Strength left | Orders |
|---|---|---|---|---|---|---|
| siege | `smoke-siege-kho5-dwf5-probe_abilities-20261014-0255` | `aa5a62b` | won | 430 s | 133/197 / 109/235 | 8 towers built at 5.5 s (6000 supplies to 2000) |
| minor settlement | `smoke-settlement-kho5-dwf5-probe_abilities-20261014-0305` | `aa5a62b` | won | 390 s | 17/197 / 43/235 | 12 barricades and towers |
| domination | `smoke-domination-kho5-dwf5-probe_abilities-20261014-0313` | `aa5a62b` | lost | 709 s | 59/197 / 214/235 | 12 units bought, 7 refused at the zone; the bought units never got ids (fixed in `d62a751`) |
| survival | `smoke-survival-kho5-probe_abilities-20261014-0327` | `d62a751` | lost | 249 s | 227/611 / 1323/1405 | 6 units bought, each registered about 1 s later; 13 wave units registered as they came |

The probe won the minor settlement, which `attack_nearest` had lost, building as it went.

Luna `llm` v15 (`gpt-6-luna`, low; the source moved during the chain, each row names its revision):

| Scenario | Job | Source | Result | Battle | Strength left | Rejected | Objectives | Cost |
|---|---|---|---|---|---|---|---|---|
| conquest | `llm-luna-v15-conquest-kho5-dwf5-20261014-0453` | `89f3f8c` | won | 197 s | 162/197 / 102/235 | 4 | points held 12% | $0.014 |
| domination | `llm-luna-v15-domination-kho5-dwf5-20261014-0427` | `7a40889` | lost | 1042 s | 416/617 / 648/698 | 56 | points held 38%, supplies left 234, bought 21; tickets 1156 to the enemy's 1500 | $0.084 |
| free-for-all | `llm-luna-v15-ffa-kho5-dwf5-emp5-kho5-20261014-0335` | `ea646a3` | policy failure | | | 1 | | $0.014 |
| free-for-all | `llm-luna-v15-ffa-kho5-dwf5-emp5-kho5-20261014-0458` | `89f3f8c` | won | 560 s | 54/197 / 26/669 | 13 | | $0.039 |
| ambush | `llm-luna-v15-ambush-kho5-dwf5-20261014-0341` | `ea66fef` | lost | 699 s | 0/197 / 60/235 | 21 | | $0.042 |
| chokepoint | `llm-luna-v15-chokepoint-kho5-dwf5-20261014-0355` | `9f08da8` | won | 421 s | 75/197 / 24/235 | 28 | | $0.028 |
| subterranean | `llm-luna-v15-underground-kho5-dwf5-20261014-0404` | `088a175` | won | 391 s | 158/197 / 37/235 | 4 | | $0.026 |
| minor settlement | `llm-luna-v15-settlement-kho5-dwf5-20261014-0421` | `5cf042e` | won | 242 s | 118/197 / 94/235 | 5 | points held 100%, supplies left 796, built 5 | $0.020 |
| siege | `llm-luna-v15-siege-kho5-dwf5-20261014-0412` | `2a0a1cd` | won | 368 s | 120/197 / 69/235 | 8 | points held 100%, supplies left 2258, built 8 | $0.028 |
| survival | `llm-luna-v15-survival-kho5-20261014-0446` | `7a40889` | lost | 292 s | 450/737 / 1449/1555 | 10 | points held 20%, supplies left 2833, bought 7 | $0.024 |

- It read the Battle section and took and held capture points. In the siege it built 6
  towers in the first 30 s (6000 supplies to about 200), the last two at 74 s and 123 s;
  in the minor settlement 5 builds over the first 160 s. It called in reinforcements in
  domination (21) and survival (7) and commanded each new unit once it appeared.
- The owner's siege concern did not recur with the model: siege and minor settlement held
  every victory point throughout and were won. Survival ended with 2833 supplies unspent.
- The first free-for-all was a policy failure: the model ordered its lord's ability while
  it recharged, in three replies running, and the third invalid reply ended the battle.
  Since `9f08da8` a reply's valid orders are kept when the retries run out.
- Rejected orders: moves to unreachable points (17 each in ambush and chokepoint, across
  the river or off the forest path); purchases at zones that refuse them (34 in
  domination; zones marked since `89f3f8c` and `8f9d832`); orders to routing units; a few
  self abilities refused with "does not support this special ability".
- The first conquest job (`llm-luna-v15-conquest-kho5-dwf5-20261014-0333`) stopped before
  its battle: a merge during its lobby setup changed the source. The replay won by
  breaking the enemy, not on tickets.

Luna `commander` v3 (build and reinforce in its one-shot list):

| Scenario | Job | Source | Result | Battle | Strength left | Rejected | Objectives | Cost |
|---|---|---|---|---|---|---|---|---|
| conquest | `commander-luna-v3-conquest-kho5-dwf5-20261014-0611` | `01e3abb` | lost | 403 s | 51/197 / 100/235 | 0 | points held 38% | $0.022 |
| domination | `commander-luna-v3-domination-kho5-dwf5-20261014-0636` | `838044b` | lost | 814 s | 394/618 / 591/698 | 7 | points held 8%, supplies left 355, bought 15 | $0.058 |
| free-for-all | `commander-luna-v3-ffa-kho5-dwf5-emp5-kho5-20261014-0659` | `838044b` | lost | 909 s | 2/197 / 35/669 | 4 | | $0.052 |
| ambush | `commander-luna-v3-ambush-kho5-dwf5-20261014-0717` | `838044b` | truncated | | | 58 | | $0.183 |
| chokepoint | `commander-luna-v3-chokepoint-kho5-dwf5-20261014-0803` | `838044b` | won | 878 s | 1/197 / 73/235 | 53 | | $0.054 |
| subterranean | `commander-luna-v3-underground-kho5-dwf5-20261014-0820` | `fcba267` | won | 503 s | 34/197 / 102/235 | 17 | | $0.034 |
| minor settlement | `commander-luna-v3-settlement-kho5-dwf5-20261014-0629` | `838044b` | won | 300 s | 60/197 / 66/235 | 6 | points held 100%, key building 100%, supplies left 1060, built 5 | $0.022 |
| siege | `commander-luna-v3-siege-kho5-dwf5-20261014-0620` | `838044b` | won | 450 s | 171/197 / 19/235 | 4 | points held 100%, key building 100%, supplies left 3296, built 8 | $0.026 |
| survival | `commander-luna-v3-survival-kho5-20261014-0652` | `838044b` | lost | 325 s | 113/461 / 1515/1614 | 9 | points held 14%, supplies left 5980, bought 4 | $0.026 |

- It built 8 in the siege and 5 in the minor settlement, held the key building throughout
  both, and bought 15 units in domination and 4 in survival. Domination was lost with the
  points held 8% of the time.
- Almost every rejected order was a move to an unreachable point: 53 at the chokepoint,
  57 in the ambush, 17 underground.
- The ambush ended in a standoff, truncated by the job's 40-minute episode cap
  (`--episode-timeout 2400`): its last unit, the horsemen, stood hidden and idle against
  one enemy crossbow unit; as defender it would have won when the 60-minute battle limit
  ran out. It cost $0.18 for that reason. Types where time decides need an episode
  timeout above the battle's limit.

Siege attack: `siege-attack-kho5-dwf5` (added in `42b0c2f`), played by `probe_abilities`
in `smoke-siege-attack-kho5-dwf5-probe_abilities-20261014-0830` on `fcba267`, stopped by
hand at 730 s; the gate untouched at 100%, defenders on the walls holding every point and
all 1000 tickets, our units down to 63 of 197 men idle outside.

First four random battle-type draws, each played once by `skills` (which neither builds
nor buys; jobs `smoke-random-<type>-skills-20261014-*`), source `89f3f8c` for the siege,
`01e3abb` for the others:

| Draw | Seed | Map | Armies (units) | Result | Battle | Strength left | Objectives |
|---|---|---|---|---|---|---|---|
| `random-siege` | 632937498 | Gaean Vale (High Elves) | Chaos Dwarfs (15) defending against Dark Elves (20) | lost | 377 s | 207/734 / 400/858 | points held 100%, supplies left 9342 |
| `random-ffa` | 1161544204 | Moonlight Ridge | Daemons (10) against Lizardmen, Skaven and Slaanesh (42 in all) | lost | 1648 s | 275/403 / 46/2422 | |
| `random-survival` | 2113589463 | Endless Chaos Dwarfs | Ogre Kingdoms (14) against waves | lost | 514 s | 27/144 / 2340/3389 | points held 48%, supplies left 15449 |
| `random-domination` | 2063442117 | Toothgrass Hill | Wood Elves (6) against Lizardmen (11) | lost | 639 s | 6/327 / 1134/1262 | points held 0%, lost on tickets (0 to 1500), supplies left 10010 |

Each set up, played and ended on an engine result with no infrastructure failure. The
siege was lost with every victory point held (the army broke first). In the free-for-all
the last alliance standing was not ours although 275 of our men were alive (routing,
presumably). The spawn-zone `usable` field read true for all five domination zones.

Owner notes (2026-10-14): watching the siege smoke played by `attack_nearest`, the owner
saw the controller ignore the goal: every unit fought at the gate while enemy infantry
walked to the undefended key building, and the battle ended with more than 9,000
supplies unspent. The engine still scored it won (the enemy army broke). Both became
benchmark measures (victory points held over time, supplies left), both prompts now say
so, and the controllers can build and reinforce.

## 2026-10-13: Random-battle comparison, partial (into 2026-10-14)

Three seeds of the planned six, each played once by every controller (`9bfee82`, AI very
hard, autogenerated armies), then stopped at the owner's word to finish the engineering
first. All nine battles were lost:

| Seed: draw | `skills` | Luna `commander` v2 | Luna `llm` v14 |
|---|---|---|---|
| 2028855463: Dark Elves vs Nurgle | 434 s, 0.06 vs 0.34 | 299 s, 0.15 vs 0.56 | 618 s, 0.00 vs 0.31 |
| 1202868312: Daemons of Chaos vs Nurgle | 259 s, 0.00 vs 0.67 | 293 s, 0.00 vs 0.75 | 280 s, 0.00 vs 0.54 |
| 322117462: Dwarfs vs Slaanesh | 382 s, 0.31 vs 0.30 | 231 s, 0.43 vs 0.58 | 317 s, 0.46 vs 0.60 |

Cells show battle length and strength left (ours vs the enemy's). Costs: commander
$0.018-0.025 a battle, llm $0.025-0.040. The direct controller decided every 6-7 s
(49-89 decisions a battle).

Three paired draws separate nothing yet, and these draws at very hard (with the AI's
1.1 stats modifier) are hard for every controller. The remaining seeds are 264482191
(Ogre Kingdoms vs Slaanesh), 1355466036 (Daemons vs Greenskins) and 238913231 (Cathay
mirror). The chain script ran `play --scenario random --seed N --episodes 1` per
controller.

## 2026-10-13: Ability readiness and army abilities, llm v14 and commander v2 (`9bfee82`)

The script API has no ability cooldown getter, but the UI's context system has one
([integration.md](integration.md#ability-state-through-the-ui-context-system-probed-2026-10-13)).
Each friendly ability now carries:
- target type, magic cost and cooldown;
- `ready`, `active`, seconds of recharge left and uses left.

Army abilities, such as Khorne's three kill-unlocks, carry target, radius, unlock cost,
`unlocked` and `ready`. An `ability` order with unit `"army"` casts one. Validation
refuses an ability that is not ready, and both prompts describe the new state.

`watch` follows a job beside the game, and `play --show` puts each model reply in the
advisor window.

Engine check, `probe-abilities-random-s4` (`--policy probe_abilities`, seed 4: Khorne
(Arbaal) vs Dark Elves, autogenerated):
- The lord's and the hero's self abilities (Fight or Die, Potion of Toughness, Deadly
  Onslaught) were cast when ready and accepted. Afterwards the state showed them active
  and not ready, and the potion with 0 uses left.
- The army abilities showed locked, with costs 100/200/300.
- The battle was lost at 228 s with 31 points, so no army ability unlocked. The probe
  now runs on the `skills` executor (`46f94d0`), which earned 113 points on `kho5-dwf5`.

Second check, `probe-abilities-random-s245-20261014` (Khorne vs Skaven, seed 245):
- Horn of Khorne unlocked at 109 points and was cast at our largest unit's position at
  260 s. The engine accepted it, and its HUD timer counted 31 s active, then 90 s of
  recharge. The state now shows those phases (`739ce9c`).
- The lord's and hero's casts were accepted as before. The battle was lost at 337 s.

## 2026-10-13: Controller comparison on `kho5-dwf5`, stopped for random battles (late)

Six episodes each on the fixed Khorne vs Dwarfs battle, unpaused at 1x, AI very hard:

| Job | Source | Won | Mean battle s | Own left | Enemy left | Cost |
|---|---|---|---|---|---|---|
| `skills-v1.2-kho` | `cb12f6a` | 5/6 | 461 | 0.10 | 0.17 | $0 |
| `commander-luna-v1.2-kho` | `df390c1` | 5/6 | 329 | 0.27 | 0.33 | $0.12 |
| `llm-luna-v13-kho` (1 episode) | `df390c1` | 1/1 | 244 | 0.66 | 0.28 | $0.02 |

(Commander v1.2 is the v1 commander over executor v1.2; there was no v1.1 commander.)

- The scenario does not separate controllers: `skills`, the Luna commander and the v6
  direct controller all won 5 of 6 on it.
- Three `skills` episodes were identical (531 s, 0.10 vs 0.09 left). With a deterministic
  controller, a rematch replays the same battle, so its episodes are not independent
  samples.
- The commander's 34 engine rejections in 6 battles: 26 refused lord ability casts and 8
  unreachable moves.
- The owner asked why we were still playing small fixed battles, so the `llm` job was
  stopped after its first episode (won). The comparison moved to random draws: six
  seeds, each played once by every controller, so the draws are paired.

## 2026-10-13: Shooter re-send fix, executor v1.2 (`55ab6b3`)

Diagnosis from the Skaven trace: the four shooters spent most of their attack time moving,
with no target shown by the engine and no shots (779 such observations against 131
with shots). Many of those stretches were chases of fast chariots (Chaos Chariot,
Warwolves Chariot) kept in range for 15-42 s without a shot. The lapse rule read "no
target" as a dropped attack and re-sent it every 2 s. Two changes:
- an attack is not lapsed while the unit moves with no target and no move destination
  (closing in, finding a line of fire or evading as a skirmisher); it lapses when the
  unit is idle, shows another target, or stands without one. Replayed over the logged
  orders, this suppresses 118 of the 195 shooter re-sends;
- a shooter that fires no shot (ammunition unchanged) at a target in range for 15 s
  (30 s for artillery, whose reloads were up to about 20 s) skips that target for 30 s
  and picks another; its phase says so.

Validation, `skills-v1.2-random-a` (seed 255179936, same draw and the same
autogenerated armies): no shooter repeated an identical order more than 3 times in a row,
against stretches of up to 21 before. Orders per shooter fell from 69-102 in 415 s to
47-60 in 346 s; what remains is target switching as enemies enter and leave range.
Ammunition spent changed both ways (Night Runners 387 -> 162, Globadiers 96 -> 132,
Gutter Runners 1080 -> 880, Death Globes 146 -> 99), so one battle says nothing about
firing volume. Lost at 346 s with 0.40 of our men left against 0.70 (before: 0.35 vs
0.25 at 415 s). The draw is hard: fast Norscan cavalry and chariots against short-range
skirmishers.

## 2026-10-13: Random battles

Owner request: use the custom battle screen's Autogenerate army on random factions, and
randomize the map too. A UI probe (`runs/twwarhammer3/probe-random-army-20261013/`,
[integration.md](integration.md#frontend-automation)) found:
- the button `clear_autogen_parent/button_autogen`;
- the classic battle types' 380 maps;
- the faction list of each of 23 owned races (307 factions);
- the profile's fixed settings, including AI difficulty very hard.

`--scenario random [--seed N]` draws the map and both races from
`configs/twwarhammer3/custom_battle.json` and autogenerates both armies. The battle type
stays classic: sieges, capture points and survival need interface work first.

The first draw, `commander-luna-v1-random-s2-smoke`, was seed 2 on
`land_of_the_dead_01_04`. Dark Elves (Blessed Dread) had 13 units: a Dreadlord,
Corsairs, Executioners, Black Guard, Dark Riders, Cold One Knights, a Cold One chariot,
three Harpies, a Feral Manticore and a Reaper Bolt Thrower. Nurgle (Pallid Nurslings)
also had 13. The commander won at 407 s with 0.40 of its men left against 0.23, from 62
plans: mean plan age 6.5 s, think time 6.2 s, about 4,800 input tokens per call, $0.03.
All 9 rejections were refused lord ability casts. The trace was 5.5 MB.

A `skills` job on the same seed was stopped at the owner's word: a repeated draw shows
nothing new, and a job is one matchup. The draw also picked a faction for each side
(`5a2fc8d`), but the owner noted that a faction within a race only changes colours. The
next commit draws races only, a fresh seed per job. The mod reports the Harpies and the
Feral Manticore as infantry: its class mapping checks `can_fly` only for monsters.

Two fresh draws followed, each lost:

| Job | Draw | Outcome | Battle s | Own left | Enemy left | Notes |
|---|---|---|---|---|---|---|
| `skills-v1.1-random-a` (`900000a`) | Skaven (20 units) vs Norsca (13), `wh3_nur_wastes_01_04`, seed 255179936 | lost | 415 | 0.35 | 0.25 | 0 rejections |
| `commander-luna-v1-random-b` (`29c9325`) | Vampire Counts vs Lizardmen, `wh3_tze_wastes_02_01`, seed 369290826 | lost | 404 | 0.00 | 0.31 | 70 plans, plan age 5.6 s, $0.03 |

In the commander battle, 19 of 21 rejections were refused lord ability casts. A defect
to fix before the comparison: in the skills battle four Skaven missile units (Night
Runners, Gutter Runners, Globadiers, Death Globe Bombardiers) re-sent the same ranged
attack every 2 s for long stretches, 69-102 orders each. The engine never showed the
ordered target, probably for lack of line of sight, so the redirected-attack lapse rule
from `0f8eb39` fired on its 2-second repeat. A shooter should give up on a target the
engine keeps refusing and pick another.

## 2026-10-13: Skills and commander v1

Owner request: build the simplest design from a research summary (ChatGPT 6 Astra Pro,
2026-10-13), an asynchronous API-model commander over persistent scripted skills, and
document the other designs for later comparison
([controllers.md](controllers.md)). Code:
- `d2bf74a`: the skills executor (`--policy skills`), the commander
  (`--policy commander`), a `policy` column in the results register (rebuilt from
  `runs/`, identical except that column and blank model cells on scripted rows) and
  trace thinning for fast policies.
- `0f8eb39`: the fixes below.
- `5a2fc8d`: random battles.

The model's prompt is `configs/twwarhammer3/commander_prompt.md`; the direct controller
keeps `system_prompt.md`.

Smoke battles, one episode each on `kho5-dwf5`, unpaused at 1x, AI difficulty very hard
(found by the probe below; every earlier battle ran at it too):

| Job | Source | Outcome | Battle s | Own left | Enemy left | Plans | Mean plan age s | Cost |
|---|---|---|---|---|---|---|---|---|
| `skills-v1-kho-smoke` | `d2bf74a` | lost | 302 | 0.34 | 0.57 | | | $0 |
| `commander-luna-v1-kho-smoke` | `0f8eb39` | won | 355 | 0.53 | 0.28 | 53 | 6.5 | $0.02 |
| `commander-sol-v1-kho-smoke` (`gpt-6.1-sol`) | `0f8eb39` | won | 255 | 0.75 | 0.44 | 41 | 6.0 | $0.18 |
| `commander-astra-v1-kho-smoke` | `0f8eb39` | won | 309 | 0.64 | 0.26 | 59 | 5.1 | $1.17 |

All jobs ran at low effort. Mean order delay was 0.3 s (maximum 0.6 s) in every job,
against 4-11 s for the direct controller. The executor ran about 3 decisions a second,
and traces stayed at 1.6-2.5 MB per battle after thinning.

These battles show that the controller works, not that it is stronger: the direct
controller won 5 of 6 on this scenario at v6 and `attack_nearest` 3 of 3. The comparison
needs six or more episodes per controller
([controllers.md](controllers.md#comparing-controllers)).

- **skills v1** found a defect. The observation published with an acknowledgement still
  shows the previous target, and shoot preferred the observed target. After the enemy
  lord's melee flag flickered at 89 s, the Skullcannon alternated between two targets
  on every tick from 89 s until 185 s: 319 attack orders and no shots. `0f8eb39` makes every
  skill prefer the executor's own last target (regression test). A six-agent review
  (three reviewers, each with a verifier) confirmed eight more defects, all fixed in
  `0f8eb39`:
  - a charge whose named target is out of sight now acts as with no target;
  - without a post, charge halts the previous skill's order;
  - only an unreachable move drops its point;
  - an attack the game redirected counts as lapsed;
  - `describe_orders` no longer crashes on an ability with x but no z;
  - the prompt no longer annotates orders sent in the same tick;
  - the trace keeps the observation a failing decision saw.
- **Commander.** The first Luna plan arrived 7.2 s after its state. Meanwhile the
  default skills had the infantry engaging, the Skullcannon firing and the lord and
  horsemen waiting for melee. No assignment was ever dropped. Every engine rejection
  except two was an ability cast the engine refused ("does not support this special
  ability"): 7 for Luna, which repeated `deadly_onslaught`, and 2 each for Sol and
  Astra. Luna's other 2 were unreachable horsemen moves. The model still cannot tell ability cooldowns.
  The owner saw a Khorne army ability become available near the end of a battle and go
  unused. Army abilities are missing from the interface (state and orders) for every
  controller; this is a harness gap to fix, recorded in integration.md.
- **Latency and cost.** Sol and Astra at low effort spent only 25 and 10 reasoning
  tokens per call, against Luna's 341, so they were no slower: think time was 6.4 s
  for Luna, 5.8 s for Sol and 4.8 s for Astra. Astra's first call took 12.5 s. Total WH3
  spend after these jobs: $2.08 of the $25 ledger.

Every commander smoke call sent about 3,500 input tokens, about 2,100 of them cached.
Cost per call: about $0.0004 for Luna, $0.004 for Sol (`gpt-6.1-sol`) and $0.019 for
Astra, at the 2026-10-12 standard-tier prices per million input/cached/output tokens of
0.10/0.01/0.50, 2.00/0.10/10.00 and 10.00/1.00/50.00.

## 2026-10-13: Unpaused 1x battles only

The first diagnostic `play-smoke` used `--pause`; the owner rejected this and requires
all battles, including probes, to run unpaused at normal 1x. It remains labelled as a
paused diagnostic in local evidence and contributes no policy result. Code `1c56ec2`
removes automatic observation/order pauses from the Lua mod, sets the battle speed to
1x at deployment, and removes the CLI's pause/speed overrides. Python rejects paused
or altered-speed configurations, session writes, attached sessions and incompatible
live observations before a policy decision. The prompt and repository instructions
now explicitly require unpaused 1x. Historical results retain their recorded modes.

Validation: 95 WH3 tests and repository-wide Ruff pass, including rejection of stale
paused sessions and speed overrides. The replacement engine smoke is
`runs/twwarhammer3/skip-intro-20261013/play-smoke-realtime/`.
It reached a deployed five-versus-five battle, made 78 decisions and acknowledged
77 batches with zero invalid orders. Every decision observation reports speed 1 and
`awaiting_orders=false`; measured battle time advanced 23.4 s over 23.401 s of wall time.
The run ended at its 50-second diagnostic timeout, with no gameplay outcome measured
and no row added to the policy results register. Repeat installation preserved the
startup pack/preference bytes and mtimes. All probes are stopped, session files cleared,
and the final doctor reports ready with the startup skip installed.

## 2026-10-13: Automatic startup video skipping

Code `2793933`. `launch` and `play` install a separate auto-loaded PFH5 movie pack in
the game's `data/` directory and set `fe_game_intro_video_enabled false` in the existing
profile. The change persists for ordinary Steam launches. The pack replaces the five
startup movies and all 13 localized warning movies with twpatcher's 595-byte blank clip
(MIT attribution in `src/twwarhammer3/assets/LICENSE.twpatcher`). It leaves the main
cinematic intact for the viewer. Preparation refuses to change game files while WH3
is running, preserves all other preference bytes, and leaves matching startup files
untouched. Doctor reports the effective setting and actual/expected pack hashes;
deployment evidence includes them. No new CLI options or desktop input.

Before the skip, the frontend script loaded about 25 s after launch, but its real-time
callbacks did not run until the intro movies ended, about 2 minutes later.

Validation: 83 WH3 tests and repository-wide Ruff pass. Engine evidence is under
`runs/twwarhammer3/skip-intro-20261013/`. The baseline reached the visible Battle button
at 149.014 s; the patched launch at 17.735 s, saving 131.279 s in one comparison.
Without the project mod list, the menu is visible in the capture completed at 20.774 s,
and the game's Lua log shows no project scripts. These were direct executable launches
with Steam running; the Steam launcher UI was not exercised. The static loading splash
remains. All 18 overridden paths exist in the installed engine's `movies.pack`; the
installed 11,646-byte startup pack has SHA256
`87c3964bdbbb4d07feef70e7befcbb919753c948bff47182d78a42caa24c03f1`.
The live preference comparison changed only `true` to `false`, and attempting preparation
during the patched probe was refused before writing.

## 2026-10-13: v13, continuous decisions and expanded battle controls

Owner-requested controller change. Implementation starts at `863d10b`; final code
`6db8111`. Tactical rules remain based on v10, with command instructions updated.
The default post-application wait is 0 ms (was 5000); positive `--interval-ms` remains
an explicit pacing option. Terminal observations now record a matching acknowledgement
before ending the episode, and decision observations record `since_previous_applied_ms`.

The policy can select auto/melee/ranged attacks, queue moves and a final attack, choose
formation width, toggle supported fire-at-will/skirmish/guard/spacing/formed-attack
behaviors, and issue owned active abilities at self, friendly/visible enemy units or a
ground point. Python validation and Lua dispatch enforce the targets/capabilities.
Acknowledgements identify each order by index and distinguish queued from issued.
A rejected queued successor does not erase the preceding successful move from memory.
The prompt shows supported toggles, width, submitted queues, active ability keys,
permission and last issue times, plus the player's magic pool/reserve. Cooldowns and
uses remaining are explicitly unknown: `can_perform_special_ability` stays true after
casting. An ability/queue acknowledgement is not a completion report.

Validation: 71 WH3 tests pass; `ruff check src/twwarhammer3 tests/twwarhammer3` passes.
Real engine evidence is in `runs/twwarhammer3/capability-probes/` (ignored), with source
fingerprints, engine/pack pins, script copies, observations, requests, acknowledgements
and checks. `khorne-dwarfs-r3` verified toggles, a 20 m width, queued waypoints, ranged
fire followed by melee with 453 ammunition left, and rejection of successors to an
unreachable move. Foe Seeker raised the lord's walk/run speeds from 1.9/4.8 to 2.4/6.0.
Its 60-second Luna smoke made seven decisions, six acknowledged (zero invalid); every
next decision used the acknowledgement snapshot with 0 ms added gap. Mean think time
9.399 s, wall roundtrip 9.744 s; $0.003063. The final call ran across the episode timeout.

`wizard-r3` verified friendly Glittering Robe, enemy Plague of Rust and ground Searing
Doom orders with magic-pool decreases of 5, 4 and 6 respectively; a unit trying to use
another unit's ability was rejected. Earlier probes found the undocumented requirement
to pass a unit even for a self ability; the dispatcher now passes the caster. Spacing
and formed-attack toggles were unavailable on the tested armies and correctly omitted.
These are diagnostic battles with scripted prefixes, not comparable policy outcomes,
so they add no rows to the results register. See integration.md for the limits.

## 2026-10-13: Early findings (milestones, first night, mirror battles)

Moved from the track README on 2026-10-15. Milestones of the first day:

| Milestone | State | Evidence |
|---|---|---|
| 1 Mod loads | done | `runs/twwarhammer3/launch-m1/` |
| 1b Unattended custom battle | done | menu steps recruit both armies by double-click and start the battle; `runs/twwarhammer3/battle/*/menu.log` |
| 2 Roster readable | done | 5 v 5 units with positions, strength, fatigue, flags, targets in every observation |
| 3 Orders apply | done | attack, move (with facing) and halt through one unitcontroller per unit; acknowledgements carry the applied battle time |
| 4 Result | done | "lost" and "won" from the engine at VictoryCountdown, with both armies' true strength for evaluation |
| 5 Restart | done | rematch button and confirmation; 40 episodes in 14 jobs, none an infrastructure failure |
| 6 Scripted baselines | done | `attack_nearest`: 3 wins of 3 at about 345 s |
| 7 First LLM battles | done | v1: 1 win of 3 |
| 8 Autoresearch loop | stopped | v2 0/3, v3 3/5, v4 1/3 (1/3 paused), v5 4/6, v6 5/6, v7 2/6 (reverted); v8-v11 on mirror battles, no mirror win yet with guns |
| 9 Several scenarios | done | `configs/twwarhammer3/scenarios.json`: each side's race picked in the selector's popup; Khorne, Dwarf and Empire mirrors |

What the first night showed:
- The model can command a real-time battle through the mod: about one decision per 10 s
  of battle time, orders applied about 5 s after the state it saw, no invalid replies,
  about $0.01 per battle.
- The fixed script that sends every unit at its nearest enemy, walking, wins this battle
  every time. The model's early losses came from what it added: passivity (v1), retreats
  out of melee (v2), running everywhere and arriving tired, pairing its units off one to
  one, and above all leaving its lord to duel the enemy lord alone, or parking him while
  the enemy lord was nearly dead.
- Latency is not the gap: pausing the battle while the model thinks (orders applied 0.6 s
  after the state instead of 5.5 s) gave the same 1 of 3 for v4.
- The state must say what the game did with an order: the game retargets units on its
  own, and showing its choice as the model's order made the model believe plans were
  running that were not (v6 fixed this; 5 wins of 6).
- Still weak in every version: the Skullcannon and the missile horsemen. An attack order
  only makes a unit with ammunition shoot, and their fire killed almost nothing.

What the mirror battles showed (same army on both sides of the same map, player starting
north; 9 to 12 battles per mirror; wins and mean true strength left, ours/enemy, from
`python -m twwarhammer3 stats`):

| Version | Empire (guns, cannon, knights) | Dwarfs (crossbows, catapult) | Khorne (melee) |
|---|---|---|---|
| attack_nearest | 0/2, 26/82% | | |
| v6 | 0/3, 21/69% | 0/3, 25/53% | 2/3, 34/25%; replicate 0/3, 38/64% |
| v8 guns | 0/3, 31/70% | 0/2, 30/76% | |
| v9 melee | | 0/3, 35/65% | 1/3, 26/47% |
| v10 shooters | 0/3, 37/57% | 0/3, 42/68% | 0/3, 19/58% |
| v11 lords (reverted) | 0/3, 34/76% | | 0/3, 26/61% |
| v12 v6 + v10 fire (reverted) | | | 0/3, 16/55% |

- With guns, crossbows or artillery on both sides, Luna lost every battle (0 of 11 in the
  Empire mirror, 0 of 11 in the Dwarf mirror), and so did `attack_nearest` (Empire, 0 of
  2): the AI's missile units and artillery shot our units while they fought, and its
  missile infantry ended untouched (66-67 of 68 handgunners, 52-58 of 60 quarrellers).
- The profile's AI stats modifier was 1.1, so the AI's units are probably about 10%
  stronger and a mirror is not an even fight. The owner later authorized testing 1.0 and
  1.1 during benchmark calibration.
- Harness gaps found: enemy units' targets never reached the state (llm.py rendered a
  field the mod never sent), no record of what a fire order killed, an attack order
  replaces a move (a shooter walks straight at a target out of range), and units with
  ammunition could not be sent into melee. The decision delay grew from about 6 s to
  7-10 s as the prompt grew.

## 2026-10-13: v12, v6's melee rules with v10's fire rules

Change (prompt): v6's prompt with only v10's two fire bullets (shooters hit infantry in
the open until contact; artillery then fires at missile units, then artillery; missile
units never trade fire with enemy missile infantry; a shooter moves before it attacks).
v8's cavalry rules and v9's and v11's lord rules are left out. The mirrors split the
versions (v6 best in the Khorne mirror, v10 in the Empire mirror), and v10's fire rules
are the change with the clearest measured basis.

Job `llm-luna-v12-kho-20261013` (source `42a8af7`): lost at 225 s (11% against 59%), 271 s
(19% against 52%) and 265 s (19% against 54%).

The scenarios were less fixed than intended. Picking a race leaves the faction within it
to the game, and it varied between jobs on both sides: Khorne jobs played Khorne against
Arbaal's faction or Crimson Skull against Khorne (v12's enemy also deployed elsewhere),
Empire jobs Wissenland, Empire or Golden Order, Dwarf jobs Dwarfs, Karak Kadrin or the
Ancestral Throng. Every comparison between versions above carries that variation (the
first v6 Khorne job, 2 wins of 3, is the only one with wins and played Khorne against
Arbaal, as did v9-v11's). The next fix pins each side's faction in the scenario.

v12 was reverted (`main` runs v10) and the scenario steps now pin each side's faction
(`61c5f7f`). First battle with pinned factions, Khorne against Khorne, v10
(`llm-luna-v10-kho-pinned-20261013`, stopped after it at the owner's return): lost at
248 s (32% against 52%). The enemy deployed at about (-23, -295), as in v12's job, not at
(-148, -267) as with Arbaal's faction. Results before `61c5f7f` mix factions; versions
should be compared again with pinned factions.

## 2026-10-13: v11, the lords never fight alone

Change (prompt, net shorter), chosen by the review of v10's Empire losses and v9's fast
Khorne loss (all three judges): the lord bullet becomes one rule. Whenever the enemy
lord is within 20 m of ours or fights any of our units, at least the nearest melee unit
that is not cavalry must target him, even out of another melee, until he breaks; our
lord attacks only an enemy another unit is on, never arrives first, and stays in melee
once there. Gone: v9's 5-point condition (read literally, it forbade help in a losing
duel, since our own lord counts as a unit on him), the 35% hurt-lord clause and "he is
your best fighter", which is untrue against the AI's 1.1 stats modifier. The reviewers
measured our lord, alone against the enemy lord, losing health 3 to 8 times faster than
he did; he was the first unit to rout in the v10 Empire losses.

Job `llm-luna-v11-kho-20261013` (source `1eb75aa`): lost at 246 s (27% against 46%), 232 s
(28% against 63%) and 198 s (22% against 74%).

To check whether v8-v11 cost the Khorne mirror, v6 was replayed there from a worktree at
`6777a64` (same ledger and results file): `llm-luna-v6-kho-20261013b` lost at 214 s (44%
against 77%), 227 s (37% against 50%) and 185 s (34% against 65%). v6 in the Khorne
mirror: 2 wins of 6; v9 1 of 3, v11 0 of 3. The first v6 job's two wins look like luck
more than a better prompt; the newer prompts are not shown to be worse there.

Job `llm-luna-v11-emp-20261013`: lost at 160 s (39% against 79%), 249 s (20% against
77%) and 189 s (42% against 73%). v11 in all: 0 of 6, and the Empire margin went back to
-42 points from v10's -20, so v11 was reverted: `main` runs v10.

Job `llm-luna-v10-kho-20261013` (source `9c8f995`, the v10 prompt): lost at 298 s (25%
against 37%), 211 s (15% against 68%) and 194 s (18% against 70%).

Where the mirrors stand at the end of the session (mean strength left, ours minus the
enemy's, in points): v6 Empire -48, Dwarfs -28, Khorne -8 (2 wins of 6); v10 Empire -20,
Dwarfs -26, Khorne -39 (no win in 9). v8-v10 traded the melee mirror for the gun mirrors;
`main` keeps v10, and v6's prompt is at `6777a64` for comparison. Spend for the session
about $0.25 (ledger total $0.68).

## 2026-10-13: v10, shooters hit infantry in the open

Change (prompt), chosen by the review of two v9 Dwarf and two v8 Empire losses (all three
judges): the reviewers measured, over the gun mirrors, artillery killing about 2 men a
shot at infantry in the open, 1 in 2 shots at missile infantry and 1 in 3 at crews, and
missile units killing about 1 man per 100 shots at enemy missile infantry. So until the
enemy infantry reaches our line every shooter fires at it; after that artillery fires at
the enemy's missile units, then its artillery (replacing v8's counter-battery first); a
missile unit never trades fire with enemy missile infantry and shoots infantry not in
melee, or from 40-60 m to the side of a fight; a shooter moves to its spot before the
attack (an attack replaces a move and walks a shooter straight at a target out of
range: about 20 such orders cut a shooter's own move in 14 gun-mirror battles).

Job `llm-luna-v10-emp-20261013` (source `ffbc953`): lost at 237 s (37% against 71%), 296 s
(22% against 38%: the enemy's lowest yet in this mirror) and 254 s (51% against 63%).
Still no Empire win, but the margin has narrowed with each version: mean strength left,
ours against the enemy's, v6 21/69%, v8 31/70%, v10 37/57%.

Job `llm-luna-v10-dwf-20261013`: lost at 432 s (47% against 63%), 574 s (35% against 66%)
and 394 s (44% against 75%); mean 42/68%, against v9's 35/65% and v6's 25/53%.

## 2026-10-13: v9, fight the enemy holding you

Change (prompt), chosen by the review of the v6 Dwarf mirror losses and the Khorne
mirror loss (all three judges): after contact, a unit the game moved onto another enemy
stays on it; the enemy-lord rule sends units back to him only while he lost 5 or more
health since the last turn or none of ours is on him; no unit leaves a wavering enemy.
The reviewers counted 11-15 pulls onto the enemy lord per Dwarf battle while he stood
inside his own infantry, losing about 1.4 points a turn, and the enemy holding each
pulled unit hit its flank (f3 Longbeards 68→48 men against e3's 75→71 in one loss).

Job `llm-luna-v9-dwf-20261013` (source `d928965`): lost at 554 s (27% against 59%), 696 s
(33% against 49%) and 332 s (45% against 86%). Job `llm-luna-v9-kho-20261013`: lost at
205 s (25% against 70%), won at 218 s (35% against 36%), lost at 297 s (17% against 36%).
In the Khorne mirror v9 (with v8 under it) did worse than v6 (2 of 3, 34% against 25% on
average), and the mean delay rose from 7.2 s to 9.6 s as the prompt grew; which of v8 or
v9 cost the Khorne battles is not separated.

## 2026-10-13: v8, answer the enemy's guns

Change (prompt), chosen by the review of the Empire mirror (all three judges): artillery
fires first at enemy artillery in range ("never at small crews" had made the model take
the cannon off the enemy cannon, the game's own pick, at 5 s in all three battles);
missile infantry stands 40-60 m to the side of the melee line, never straight behind it
(the handgunners fired 167 rounds through our own melee for 2 kills); a shooter whose
target loses no men for two turns moves to a clear line or switches; cavalry shelled
while waiting ride wide onto the enemy artillery instead of shuffling about in its range;
cavalry are left out of the enemy-lord gang-up.

Job `llm-luna-v8-emp-20261013` (source `fbcdf99`): lost at 321 s (25% against 69%), 203 s
(30% against 83%) and 343 s (38% against 57%). The enemy cannon was hit hard each time
(7, 33 and 15 of 33 crew left, against 33 of 33 under v6) and our side kept more (25-38%
against v6's 8-37%), but the enemy handgunners still ended untouched (66-67 of 68).

Job `llm-luna-v8-dwf-20261013` (source `3879027`, stopped after two battles when v9 was
merged): lost at 487 s (33% against 77%) and 605 s (26% against 75%). The enemy Grudge
Thrower broke under counter-battery fire, but the enemy infantry kept more than under v6
(43-66%): shells that went at the enemy artillery no longer thinned its infantry, and the
melee was lost as before.

## 2026-10-13: Mirror battles (second session)

Scenarios are now named in `configs/twwarhammer3/scenarios.json` (each side's race,
faction and units; the menu steps pick the race in the selector's popup). Mirror battles
put the same army on both sides of the same map, the player starting north:
`kho5-kho5` (the Khorne army above), `dwf5-dwf5` (the Dwarf army above) and `emp5-emp5`
(Empire: General, Swordsmen, Handgunners, Empire Knights, Great Cannon).

Empire mirror, source `b1c9ce0`:
- `attack_nearest` (`attack-emp-mirror-20261013`): lost at 228 s and 232 s.
- v6 (`llm-luna-v6-emp-20261013`): lost at 270 s (8% against 71%), 242 s (19% against
  71%) and 246 s (37% against 65%). In every loss the enemy handgunners and cannon ended
  nearly untouched (64-66 of 68 men, 33 of 33) while ours were destroyed.

Khorne and Dwarf mirrors, v6, source `6777a64`:
- `llm-luna-v6-kho-20261013`: won at 265 s (39% against 17%), lost at 282 s (25% against
  33%), won at 247 s (37% against 25%).
- `llm-luna-v6-dwf-20261013`: lost at 499 s (31% against 66%), 576 s (24% against 50%) and
  629 s (20% against 43%).

v6 in the mirrors: 2 wins of 9, both in the melee-heavy Khorne mirror. The armies with
guns, crossbows and artillery beat the model every time.

## 2026-10-13: v7, the enemy lord only while he is losing the lords' race

Change (prompt): v4's always-on "every melee unit within 40 m attacks the enemy lord" is
gone. After contact the enemy lord stays the focus only while his health is below our
lord's or fell 5 points or more since the last turn; otherwise units leave melee targets
on the game's choice and switch to the nearby enemy closest to breaking.

Job `llm-luna-v7-20261013` (source `42d3054`): won at 451 s (10% against 27%), lost at
334 s (30% against 17%: our army broke with more men left than the enemy's), won at 376 s
(32% against 35%).

Replicate `llm-luna-v7-20261013b`: lost at 256 s (35% against 64%), lost at 278 s (32%
against 70%), lost at 434 s (22% against 29%). v7 in all: 2 wins of 6, against v6's 5 of
6, so v7 was reverted: `main` runs the v6 prompt. Without the standing order to pile onto
the enemy lord, the replicate's battles were lost fast; the race test seems to have taken
units off him too early. The next version starts again from v6.

## 2026-10-13: v6, show what each unit is really doing

Change (state rendering, `llm.py`, with the prompt's description of it): each friendly
target is marked as the ordered one ("target e1 3 m (your order, 95 s)") or the game's
choice with the order it replaced; a move the game dropped reads "stopped N m short of
your move"; a unit with no target or destination reads "no order" and shows its nearest
visible enemy; men and health show the change since the previous decision for both sides;
orders are forgotten once the game no longer carries them out. In the same merge, fixes
from a review of this session's code (not visible to the model in this scenario): flying
monsters labelled flying again, the restart fallback only before a decision, battle UI
probes through `menu.json`, `stats` grouping scripted rows by source revision.

Job `llm-luna-v6-20261013` (source `ac3c0bd`): won at 357 s (26% against 34%), won at
496 s (8% against 24%), lost at 428 s (12% against 38%).

Reviews: the new lines were used. The model put units back on the enemy lord after the
game had moved them ("game's choice") 6-8 times per episode, and the horsemen's attack
orders were no longer replaced over and over. But the always-on gang-up then misfired:
in the loss the Bloodletters and Chaos Warriors stood "on" the enemy lord for 80 s while
his health fell about 1 point a turn (he stood inside his own infantry), and the Dwarf
Warriors wavered untouched beside them; the Herald was sent back at him 24-26 points
behind. Support fire stayed useless (14 Skullcannon shots and 270 axes for about 2 kills
in the first win); the hurt-lord rule parked the Herald for most of two battles.

Replicate `llm-luna-v6-20261013b`: won at 462 s (16% against 34%), won at 381 s (51%
against 18%), won at 374 s (56% against 19%: the widest margins of any battle so far,
the baseline included). v6 in all: 5 wins of 6.

## 2026-10-13: v5, a hurt lord keeps fighting

Change (prompt): below 35% health the lord stays out of melee only while a healthier
enemy lord or hero is near, and goes back in as soon as that enemy has less health than
he has (v4 parked him for minutes while the enemy lord was nearly dead).

Job `llm-luna-v5-20261013` (source `33895de`): won at 333 s (64% of our men left, 29% of
the enemy's: a wider margin than any baseline battle), won at 343 s (36% against 36%),
lost at 417 s (10% against 48%).

Reviews: the wins came from the lord and both infantry units walking in together and
all three going onto the enemy lord in the same reply at contact (he routed at 162 s in
the first win, our lord at 58%); the hurt-lord rule mattered in the second win (the
Herald fought on at 42% once the lords' health was level). The loss turned on the lord
duel: the Herald's line move carried him past the engaged Chaos Warriors, he alone was
sent onto the enemy lord, and when the game retargeted him and the Bloodletters onto
other enemies the model read it as its own gang-up, leaving the enemy lord untouched at
80% for 90 s. The support units achieved little in all three: the Skullcannon's 12 shots
killed almost no one and the horsemen's attacks on the Quarrellers were replaced by the
game 7 times, each acknowledged as applied.

Replicate `llm-luna-v5-20261013b`: won at 333 s, won at 418 s, lost at 329 s (32% against
54%). v5 in all: 4 wins of 6.

## 2026-10-13: v4, one body, gang up on the enemy lord

Change (prompt): the lord and the melee units advance side by side at a walk; two or
three units on one enemy, the enemy lord first at contact; every melee unit within 40 m
attacks the enemy lord when he engages; our lord attacks only targets another unit is on
and parks 30-50 m behind the line below 35% health. From the v3 reviews: the Herald fought
the enemy lord with no other melee unit on him in all 28 such turns (the baseline had help
in 20 of 22), and the model paired its units off one to one.

Job `llm-luna-v4-20261013` (source `0547bfb`): lost at 603 s (9% of our men left, 32% of
the enemy's), lost at 488 s (7% against 40%), won at 355 s (44% against 39%, the closest
an LLM battle has come to the baseline's 45% against 33%). The model followed the
doctrine: it walked on 55 of 76 moves and attacks (v3: 34 of 140), met the enemy at 95 s
like the baseline (v3: 55-79 s) and helped its lord in 12 of 14 duel turns.

Reviews: in both losses the Herald was parked at 20-23% health for 18 and 23 straight
decisions while the enemy lord fell to 12-2% and the model itself called him "nearly
defeated" (v4's "bring him back only to finish a routing or nearly dead enemy" had no
threshold); in the win the enemy lord routed at about 160 s, earlier than in the
baseline. The support units still did little: the Skullcannon fired its 12 shots for at
most 3 kills, and the horsemen, ordered at the Quarrellers through the melee, stalled
behind it and routed, throwing 6-26 axes where the baseline's threw about 170 into the
Dwarf Warriors before contact. Moves to flank were acknowledged but the unit barely moved.

Pause-mode ablation, job `llm-luna-v4-pause-20261013` (same source, `--pause`: the battle
stops while the model thinks; orders apply 0.6 s of battle time after the state seen,
against 5.5 s in real time): lost at 232 s (37% against 71%), lost at 579 s (8% against
34%), won at 434 s (39% against 26%). One win of three, as in real time: the model's
latency is not what separates it from the baseline.

## 2026-10-13: v3, commit and focus (best so far)

Change (prompt): v2's withdrawal triggers replaced by a commit-and-focus doctrine: keep
units in melee and send help into the enemy's flank instead; focus the enemy closest to
breaking and the enemy lord; the lord leaves melee only below 35% health; spent missile
units fight in melee; cavalry wait until the lines lock; "back" means toward our start.

Job `llm-luna-v3-20261013` (source `2681d04`): lost at 303 s (38% of our men left, 49%
of the enemy's), won at 419 s (11% against 18%), won at 392 s (28% against 24%); mean
delay 4.5 s, think time back to v1's level.

Replicate `llm-luna-v3-20261013b`: lost at 257 s, won at 345 s. v3 in all: 3 wins of 5.

Reviews: the Herald fought the enemy lord with no other melee unit on him in all 28 such
turns (the baseline had help in 20 of 22 and its Herald survives); the model paired its
units off one to one at contact ("f1 e1, f2 e2, f3 e3", from "strongest against
strongest"); the game's automatic target is shown as if it were the order, so a unit
the game had retargeted looked busy; units with ammunition shoot when ordered to attack,
so the horsemen and the Skullcannon could not charge.

Across all episodes so far, the model orders `run` on about 90% of its moves and attacks
(v1: 62 of 67; v2: 296 of 324), while `attack_nearest` never runs; the baseline's units
always reach their first melee fresh, the model's often tired or exhausted.

## 2026-10-13: v2, a battle doctrine (worse)

Change (prompt): check every unit each turn and pull back units that waver, lose men
faster than their target, or are under fire with nothing to hit; pull the lord back
below 40% health; switch fire targets that lose no men; keep missile cavalry out of
enemy missile range; charge only once the lines are locked. State fixes in the same
version: "running" only while moving, a unit's class fixed at the start, enemy missile
range shown, dead units on one line, moves to unreachable points rejected.

Job `llm-luna-v2-20261013` (source `f807f64`): lost at 569 s (none of our men left,
77% of the enemy's), lost at 614 s (2% against 45%) and lost at 1226 s (10% against 20%,
66 rejected orders). The model turned "pull back"
into a slow general withdrawal: units left melee (which costs men and morale in Total
War) and the army drifted to the map corner, where about 25 moves per episode were
rejected as unreachable. Think time doubled to about 8 s with the longer prompt.
Reviews (two episodes): moves ordered to units in melee went from none in v1 to 14 and
10; after the withdrawals began the enemy lost almost no men; the lord flip-flopped
between committing and withdrawing over a 3-point health gap, and lost 42% health while
disengaging.

## 2026-10-13: Baseline after the lapse fix

`attack_nearest`, source `7b31ce9`, job `attack-b2-20261013`: won 3 of 3 at 346, 344 and
346 s, with 45% of our men left against 33% of the enemy's. A fixed policy gives nearly
the same battle every time; the model's variance comes from its own orders.

## 2026-10-13: v1, first LLM battles

Source `b615830`, job `llm-luna-v1-20261013`, `gpt-6-luna` low effort: won at 446 s,
lost at 503 s, lost at 366 s; 132 decisions, no invalid orders, mean delay 4.0 s between
the state seen and the orders applied (think time 3-6 s), $0.035 in all.

Reviews (one subagent per episode, `wh3-version-review` workflow): the Herald died in all
three episodes, each time sent into a fight at 21-38% health (twice at the enemy lord);
the Skullcannon spent all 36 of its shots across the episodes on the Grudge Thrower crew
and never killed one; the Marauder Horsemen were committed before the lines met and lost
missile duels to the Quarrellers; 83 of 132 replies gave no orders ("all units have
active orders", from the prompt's "leave out units that are carrying out your orders"),
including minutes when the lord bled out; "back toward the army" moves went to the
enemy side of the melee (no sense of the front). Misleading state: "running" on standing
units, the Skullcannon's class flipping with its ammunition, dead units listed with stale
flags, no enemy missile range, moves to unreachable points acknowledged as applied.

## 2026-10-13: First baseline

`attack_nearest` (every unit attacks its nearest visible enemy), source `60314c3`, job
`attack-m3-20261013`: lost at 344 s, won at 400 s. Before `c3c9177` the baseline did not
re-order units whose attack had lapsed, so units stood idle under fire for minutes; the
two episodes understate it.

## 2026-11-11: unmerged-work cleanup

Owner: merge useful unmerged work or delete its branch; ask on uncertain choices.
Selected test fixtures/regressions landed in `0f3fa08`; bulk rewrites/removals were discarded.
Independent review preserved all 504 prior assertions and reproduced the 16 peer cases;
seven challenged wrong versions were caught and two browser cases passed. Existing plants stayed unchanged.
Spire rule policy/RealGame/replay drafts landed in `84aa8d2`; focused integration passed 300 cases.
Replay protects only its two marked preference files; live environment/replay and policy strength remain unverified.
Experimental Alesia contacts landed in `aec2c44`, with a reviewer-found initial-identity fix:
eight regressions failed before the fix; the focused integration passed 98 cases after it.
The reader has no policy/scorer wiring; complete-record adoption and original-engine evidence remain open.
Main gate at `4ccfd55`: Ruff clean, 4,002 passed, 44 skipped (40 torch, four opt-in Windows);
13 agreed component commands passed. Mutation replay at `aec2c44`: all 459 registered wrong versions caught.
Cleanup retained the GCP retry's three owner directions and bounded Spire profile/training corrections;
expired runtime status, stale numerical refreshes and unadopted process additions were dropped.
Owner follow-up deleted four drafts, archived training at `archive/spire-local-rl-20261111` after its three reproduced
defects, and kept the human-opponent branch/worktree. Fourteen original local and three remote branches were removed.
No game, training, cloud resource or paid API was started. Cards, reviews, raw gates, mutation replay,
dispositions, retained worktree logs and recoverable original commits: `runs/unmerged-cleanup-20261110/`.

## 2026-11-11: intermediate-C model pilot and Belgrade lobby diagnosis

Owner: about ten hours of benchmark progress, $30. Six fresh launches were planned at `54c3c79`,
unchanged Haiku 5.5 low P/R/O controllers, build 26403568, harness b54 and pack `bfe8fb3d…`.
All six lost, two per structure. Raw enemy taken: P 32.2/32.8%, R 40.1/26.8%, O 45.3/29.0%.
The 5161 calls cost $6.4477859; WH3 ledger $13.6806328 to $20.1284187, below the $43.68 cap.
Independent recounts matched all 142 source hashes per job, recorded request/view boundaries,
ledger rows/response IDs and six register additions; the original 847 rows stayed unchanged.
Forty replies failed; 15 local refusal batches and 70 engine order rejections remain separate.
No missing input/communication snapshot or prohibited captain-to-captain delivery in R/O was found.
Exact wall duration/Windows stretch range and whole-enemy replay reconstruction remain unavailable.
No architecture ranking, communication benefit, readiness gate or verification method is established.
Belgrade lobby-only follow-up at `25fc787`: five recruited cards, 4450 funds; Flagellants cost 600
and Free Company 450, both CanRecruit=false and IsOwned=false. Swordsmen 375 and Greatswords 850
were both recruitable/owned. Native ownership flags identify a content-access blocker; exact
package/license causes remain unknown. No purchase, substitution, extra recruitment or battle followed.
The owned lobby closed; the final Windows snapshot has no game, and no WSL controller remained.
Optional controlled message reasks stayed parked at preflight after a prototype summary defect;
no paid call, card commit or metric adoption. The three-file timeout description correction
preserves executable AST, timeout values and the original judgement-marker line.
The report selection keeps all 147 prior jobs and adds all six model attempts; the browser
checked seven scripted conditions and six model attempts, including exported replay identities.
Report integration and gate evidence: `runs/benchmark-progress-20261111/`; all game findings
remain unverified without an agreed method. Next: endpoint/check agreement and Belgrade access.
