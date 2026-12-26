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
  ([benchmark.md](reports.md#what-the-current-code-reports)).
- A new entry goes at the top, and "On main" is updated with it.

## On main

| Piece | Version | Defined in | Latest results |
|---|---|---|---|
| `llm` | v23 (2026-11-09: [siege orders](#2026-11-09-prompt-v23-siege-orders-for-the-llm-controller)) | `configs/twwarhammer3/system_prompt.md`, `controllers/llm.py` | v23 unplayed; outside `siege_assault` battles its requests equal v22's, which played in the [coordination suite](#2026-11-04-first-comparison-of-control-methods). Tactical prompt's last mode campaign was v15 |
| `llm_rules` | shares `llm` v23 input; added in b3 (`51c1796`) | `configs/twwarhammer3/rules_prompt.md`, `controllers/llm.py` | v21 chariot cohort: [b40 round](../archive/2026-10/log.md#2026-10-19-witness-v2-and-prompt-v21-harness-b40). v20 GLM/OpenRouter caster check won at 575 s; spell refusals after a pending spell 7 → 3 (v19 lost). M1 used v18 |
| `commander` | v8 (2026-10-21) | `configs/twwarhammer3/commander_prompt.md`, `controllers/commander.py` | v8 played in the [coordination suite](#2026-11-04-first-comparison-of-control-methods); comparisons with single also differ in tactics advice |
| `skills` executor | v1.2 (`55ab6b3`, 2026-10-13) | `controllers/skills.py` (also `probe_abilities`) | `bench-b2-screen-ai10-20261014` won at 382 s; `bench-b2-screen-ai11-20261014` lost at 265 s |
| scripted baselines | `attack_nearest`, `rush_nearest` (b9), `hold` | `controllers/scripted.py` | The [starting-set screen](../archive/2026-10/log.md#2026-10-22-the-starting-set-screen) (30 floor launches, 2026-10-22); first: `bench-g1-cavalry-ai10-01-20261014` |
| scripted team | v1 (`45fe7b0`, b49; input `team-v3` since b50) | `controllers/team.py` | Agreed $0 movement/cleanup probes 4/4 at `3adbaa4` ([b50](../archive/2026-10/log.md#2026-10-28-model-team-reviewed-cleaned-and-checked-live-harness-b50)); messages unimplemented; [native multiplayer](native-multiplayer.md) is a separate track |
| `team_llm_rules` | v23+t2 (2026-11-09; t2 2026-10-27): `llm_rules` per member plus the teammate's units and condition; a siege attack's fort as facts, without the siege orders | `controllers/team.py` (`ModelTeam` and `TeamLLM`), `controllers/llm.py` | Agreed direct-model smoke passed one case at `c1ad84d`; initial team/single comparison both lost, no strength claim |
| graph controllers | `wh3-graph-v1`, `wh3-skills-v1`, author v4 | `controllers/graph.py`, `controllers/skill_contracts.py`, `controllers/configured.py`, `controllers/graph_author.py` | [Initial delivery](#2026-11-01-complete-the-initial-gap-author-battle-revision-smoke): 91 component cases; 3/3 live effect probes; authored and revised whole battles both lost. No strength/learning claim |
| Cannae development adapters | A `Envelop`; B reserve v1/v2 and briefing v1; C `local-command-v1` plus v2 communication arms | `scenarios/cannae.py`, `battle/reserve.py`, `controllers/local_command.py`, `controllers/local_team.py`, `scenarios/local_scripts.py` | [Communication mechanics recheck](#2026-11-10-communication-mechanics-recheck-and-an-intermediate-force-candidate); [B passive control](#2026-11-05-passive-hold-won-every-b-v2-development-case); [interfaces](#2026-11-05-cannae-witness-and-model-information-interfaces). Unverified candidates outside existing suites |
| Historical siege evaluation scripts | `camp`, `lines`, `wall_defence`, `escalade` witnesses and controls; reserve v3 waves; `ReplaySchedule` | `scenarios/camp.py`, `scenarios/lines.py`, `scenarios/wall_defence.py`, `scenarios/escalade.py`, `battle/reserve.py`, `controllers/replay_schedule.py` (shared values in sibling `*_facts.py` files) | Built offline in [b54](#2026-11-09-historical-siege-evaluations-built-offline-harness-b54); reserve v3 waves played once in [Haengju 1a](#2026-11-14-first-haengju-and-izmail-construction-holds); the witnesses and controls are unplayed |
| benchmark harness | b56 (2026-12-26: [a result file whatever clean-up does](#2026-12-26-clean-up-legacy-parts-and-a-result-file-in-every-case-harness-b56)); b55 (2026-11-12: [deployment handover failures and siege replay](#2026-11-12-battle-review-deployment-handover-and-siege-replay-b55)); b54 (2026-11-09: private all-unit record, reserve v3 divisions in turn, siege-attack interface and siege_equipment, [entry](#2026-11-09-historical-siege-evaluations-built-offline-harness-b54)); b53 (2026-11-05: a team poll that wrote rows keeps its global frame; private bearing and ordered width at deployment; `manual_demo record --scenario`; `Evade`); b52 (2026-10-31: observations carry the engine's game speed, `battle:current_battle_speed()`; team members' records say `running_at_close`; the card board leaves team episodes off; `cards.benchmark_outcome` v1 beside `cards.outcome`, unused); b51 (2026-10-29: 1x measured by the Windows clock from observation write times, in `result.json` and `digest`); b50 (2026-10-28: team cleanup statuses, member delays in digest, watch spend from model exchanges); b49 (2026-10-21: scripted-team timing, events and fault handling; b48 a scenario's `scoring` reaches the controller's `mode`; b47 the engine's ending kept through a late controller failure; b46 LineTeam kept targets and the reason cap; b45 the rank-5 line step; b44 LineTeam arms and the Orc Boyz knights step; b43 three Empire scenarios; b42 context setup, declared settings, correlated UI requests and session cleanup; b41 saved armies/XP), evaluator v2, track `obs-v4+terrain/act-v2/live-1x`, export schema 2 | `scope.py`, `engine/mailbox.py`, `protocol.py`, `battle/play.py`, `battle/setup.py`, `controllers/factory.py`, `controllers/calibration.py`, `benchmarks/profile.py`, `results/report.py`, `results/export.py` | [The Empire set](../archive/2026-10/log.md#2026-10-20-the-empire-set-harness-b43) (45 launches; the rank-5 line battle is the first candidate team card); [integration verification](../archive/2026-10/log.md#2026-10-20-ui-and-lobby-integration-harness-b42) |
| replay recorder | v1, on by default (`--no-record-replay`) | `battle/capture.py` | `visual-sol-low-20261015` |
| battle checkpoints | v1 (2026-10-25) | `checkpoint/checkpoint.py`, `checkpoint/checkpoint_agent.js` | Land check at `6fdb271` and [`dcb8b5a`](../archive/2026-10/log.md#2026-10-28-overnight-restore-pauses-were-wsl-clock-steps-land-check-passes-at-dcb8b5a); [declared siege cases](../archive/2026-10/log.md#2026-10-25-siege-checkpoint-checks-pass-for-declared-cases) at `2e2acbe`; public tool v0.1.0 |
| checkpoint RL | merged 2026-10-28 (`6b942a3`) | `checkpoint/rl.py`, `checkpoint/candidates.py`, `checkpoint/audit.py`, `checkpoint/confirm.py`, `checkpoint/checkpoint.py`, `src/gameai/lm.py`, mod export `twwarhammer3_inject` | Stage 1 and closed-loop checks agreed 2026-10-26 ([agreed-checks.md](../agreed-checks.md)); learning collapsed, held-out 0.76 ([2026-10-26](../archive/2026-10/log.md#2026-10-26-checkpoint-rl-implemented-and-run-stage-3-fails-the-policy-collapses); decision 11) |
| stills | imagery v3, opt-in (`--stills`) | `battle/capture.py`, `mod/script/_lib/mod/twwarhammer3_imagery.lua` | `visual-probes/close-imagery-r2-20261015` |
| report | core scenario index and battle development (2026-10-16) | `results/report_html.py`, `results/report_assets/`, `results/replay.py`, `results/report_assets/report_notes.json` | The 2026-10-17 suite build from `benchmark_jobs.json` covered 140 jobs, 231 trials, 220 valid ([overnight tranche](../archive/2026-10/log.md#2026-10-17-overnight-tranche-harness-b18-b23)); the page shows the core scenarios only, the JSON and text every one |

## 2026-12-26 Replays and report pages redrawn

The owner asked for better visuals. In a replay each friendly unit is now a line as long as its
ordered width, with the front marked and the battle editor's unit sign; enemies show a pointer and no
width. Fighting units are filled, fleeing ones dashed, and the view can zoom to the fight. The
installed game's hills lie behind the map where the edge and steep ground agree with the recording.
Team battles colour and number each captain's units and show their messages. The suite page uses the
same maps, each model has one colour on every page, and the main page's map starts at
878 px instead of 1,056 in a 1440x900 window. [Guide](reports.md).

A report stores each prompt once and stills at 960x600, so the benchmark page is 55.7 MB (137.4
before). The downloaded replay leaves out the raw request and output of each call; `trace.jsonl` has
them.

An independent review found nine faults, all fixed. The worst: a talkative commander's messages hid
the decision panel, and unreadable game files stopped the whole report. The browser checks pass on three
cavalry jobs, three team jobs, the benchmark page, the suite page (32 battles) and the first
benchmark's page (8 battles); eleven planted wrong versions each failed. The scripted-screen check
fails on the benchmark page, as before: it expects only scripts there, and Haiku has played some of
those battles. No display check is agreed, so the pages are unverified.

## 2026-12-26 Clean-up, legacy parts and a result file in every case (harness b56)

The owner made battle checkpoints and Slay the Spire legacy and asked for a clean-up without
running the game ([direction](../owner-direction.md), [plan](../plan.md)).

- **Lost battle records.** An error or a Ctrl-C while an episode was being closed could leave a
  finished battle without `result.json`. The file is now always written: an error keeps the engine's
  ending and adds `cleanup_error`, a Ctrl-C reads `interrupted`, and a team's counts stay blank if they
  were not collected (JUDGEMENT? `src/twwarhammer3/battle/play.py` Cleanup error). The six test cases
  fail on the old code. A second Ctrl-C can still lose the record.
- **Removed** (`git show 201e06b` has them): the battery-evacuation objective, 16 retired scenarios,
  the deferred enemy release in the battle Lua, unused names, and the readers of two old formats. The
  five saved plan files of 2026-11-02 can only be reported from `201e06b`.
- `manual_demo record` needs `--scenario`; it used to record a support-timing battle by default.
- **Legacy.** The gate no longer runs the Slay the Spire and checkpoint tests; both sets passed on
  2026-12-26 and run by name. The pinned build is written in one place, and a game update has
  [six steps](integration.md#when-steam-updates-the-game). Native multiplayer is marked parked.
- **Pages.** 23 finished or unadopted pages and the records of October 2026 moved to
  [the archive](../archive/README.md); `state.md` and `AGENTS.md` were shortened.

Offline evidence: 3,299 tests passed and 4 skipped in the main checkout; all 494 planted wrong versions
were caught before the merge. The gate takes about 2 minutes, 2.5 before. The mod pack and the `llm`
controller's source hash change. No game ran, so the Lua is unverified live.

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

All seven [restructure steps](../archive/restructure-plan.md#implementation-notes) landed from `b5e2537`.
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

- Saved [research-focus.md](../archive/research-focus.md): evals, multi-agent systems and LLMs;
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

- Plan only: [two scenarios in sequence](../archive/scenario-guidelines.md#first-two-scenarios), simpler
  then more complex once the first is ready; exact setups and readiness checks remain open.
- Tentative winnability route: owner manual win, with pause allowed only for the owner.
  Human evidence stays distinct from automated interface/timing feasibility and reliability.
- Health/morale and cost/latency remain priorities; work toward one ranking, without selecting
  weights. Reservation is undecided, scripting deferred, update rechecks expected but unspecified.
- [Judge research](../archive/tactic-judges.md): six primary sources independently fetched; narrow event
  annotations are a candidate, not a validated tactic/benefit score. Earlier text-only guidance
  reconciled; no judge adopted. Source audit, document review and final gate/merge evidence:
  `runs/scenario-plan-update/` and its `handoff.md`.
- No runtime, scenario configuration, scoring or agreed-check changes; no game, policy or
  judge evaluation. All proposed gameplay/measurement checks remain unverified.

## 2026-11-04: scenario design and validation guidelines

- Owner requested diverse, winnable scenarios that measure their intended decisions, with
  game/engine and multi-agent specifics; keep evaluation stopped.
- [Guidelines](../archive/scenario-guidelines.md): coverage matrix, per-configuration public-interface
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
  ended it. Earlier notes warned of this cascade in lordless armies ([empire.md](../archive/empire.md)).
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
  `tests/wh3_checkpoint/check_wh3_checkpoint_siege.py` `CASES` and
  `tests/wh3_checkpoint/checkpoint_siege/ground_fire.lua` ground aim. Separate manual-tower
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

- Added [26 battle proposals](../archive/boris-scenarios.md): 16 Empire-pool cases, 3 with Bretonnia,
  7 requiring a licensed cross-faction opponent. Each gives armies, terrain, team roles,
  a decision/failure contrast and evidence to collect; source excerpts are [registered](../archive/boris-scenarios-sources.md).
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
marked [starter plan](benchmark-initial.md#first-version-follow-up-2026-11-02).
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
- Recorded [directions](../archive/benchmark-implementation.md#owner-directions-2026-11-01): tentative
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
- Added [evaluation designs](../archive/tactics-evaluation.md): eight proposed comparison cards,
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
