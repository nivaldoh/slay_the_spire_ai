# Battle checkpoints

Legacy since 2026-12-26 (owner: "We can drop the checkpoint restoration feature until further
notice. Let's leave it as legacy for now to make the next build updates easier."). The code is
kept and nobody maintains it. The native hooks work only on 9.0.5 / Steam build 26403568,
whatever the runtime [pin](integration.md#pins) says: `checkpoint.py` refuses any other
executable by its hash, including the one Steam has installed since. Its tests are outside the
gate and CI; one command runs them all:

```bash
uv run --locked pytest -ra tests/wh3_checkpoint
uv run --locked python scripts/check.py --plants tests/wh3_checkpoint/plants.toml  # their plants
```

On 2026-12-26 the tests gave 262 passed and 27 skipped in the main checkout (about 25 seconds),
250 and 39 in a linked worktree, which has no saved evidence. The 27 need torch: add
`--extra llm`. All 44 plants were caught.

To bring checkpoints back on another build, port the agent's addresses (the last port's scripts
and the old executable are in `runs/wh3-checkpoint-905/`), then pass the
[agreed checks](#agreed-checks) there.

## What it does

Save a running battle at a tick and later continue it from exactly that tick, as often as
needed: for benchmarks and training that start several attempts from one battle state.
The agent also checks the game's code bytes. The agreed Land live-value check and all four
declared siege states passed at `210e356` on build 26403568; historical passes below cover
build 25961564. Compatibility with old-build replay files is unverified, and checkpoint-RL
library records retain their original executable/agent hashes.
The public release of the same tool for players and modders is
[github.com/nivaldoh/wh3-battle-checkpoints](https://github.com/nivaldoh/wh3-battle-checkpoints)
(v0.1.0, owner-approved 2026-10-25).
That public release still targets build 25961564; the 9.0.5 port here is not a public release.

## How it works

The battle simulation is deterministic: the same setup and inputs, tick by tick, give the
same battle (the game's replays rely on this). A checkpoint is the game's replay file
written mid-battle (setup and every input so far) plus the Lua random seed at tick 1.

A restore opens that replay from the Replays menu. `checkpoint/checkpoint_agent.js` then:

- recognises it (the replay's last recorded checksum matches the checkpoint record) and
  clears the battle's replay flag right after the input session is built, so the interface
  and battle scripts start as in a live battle (countdown clock, unit cards, our battle
  mod). The game's `debug_replay` switch, which makes the interface's replay test answer
  "live", is set for that battle too;
- sets the tick-1 Lua seed, so scripts draw the same random numbers;
- rebuilds fast with inline ticks (the engine's own fast-forward path) until 50 ticks before
  the checkpoint, checking every tick's native checksum against the replay's stored one;
- at the checkpoint tick, replaces the replay input with live input and makes the loaded
  replay the battle's recording, so the restored battle can be saved again.

The owner allowed the rebuild to run faster than 1x before the handover (2026-10-25); from
the handover on the battle runs at 1x.

`checkpoint/checkpoint.py` runs a source battle or a restore through the normal harness, with
saves, Lua (orders, a battle script) and readings at exact completed ticks, and compares a
restore with its source. A restore opens the first entry of the Replays list, so for its run
the other replays wait in `replays/checkpoint-aside/` and are put back afterwards; the
check then moves its own checkpoint replay into its output folder. Frida runs under a Windows Python with `frida==17.*` installed
(`checkpoint.FRIDA_PYTHON`, `C:/wh3-agent/checkpoint-frida-venv`).

## The check

`tests/wh3_checkpoint/check_wh3_checkpoint.py` (agreed by the owner, 2026-10-25): a source
battle with a tick-1 battle script and orders before and after a checkpoint at tick 1200;
two restores with the same later orders; one restore with a changed order at tick 1300.
It passes when both restores match the source on every tick's checksum and every reading
(positions, men, hit points, ammunition, morale, abilities, clock, the script's timers,
orders and random draws), and the changed restore diverges after its changed order.

Owner extension, 2026-11-03: use the same live-value rule as siege. Living units must supply
finite numeric morale percent and slow/fast movement capabilities. Only the cached
`units[*].stats` panel is excluded from exact comparison; all other fields and every native
checksum still match exactly. The full raw comparison and panel differences remain in
`checks.json` and the native logs. Movement capabilities do not establish fatigue-adjusted
effective speed. Earlier logs without these getters cannot pass the extended method; the
first strict 9.0.5 attempt stays failed ([log](log.md)). The extended method passed at
`210e356`: `runs/twwarhammer3/checkpoint-check-905-live-values-20261103/`, four completed
and closed launches. Both identical restores match all 2,000 planned native ticks and all
nine live readings each; every required numeric getter is present. The changed control
diverges at tick 1303. Recount and independent review agree; raw panels also match in this
fresh attempt. This establishes the declared Land case, not other scenarios or builds.

Historical recordings can still be recounted under their original exact raw-reading rule:
`--recount OLD_OUTPUT --legacy-raw-recount`. The result is labelled `raw-v1`; it does not
establish a live-value pass. New runs and default recounts always require the live getters.
The legacy option is accepted only with `--recount` and cannot launch a game.

Passed at `7b1e2ed` (`runs/twwarhammer3/checkpoint-check-20261025b/`) and, after the merge
and the Replays-list fix, at `6fdb271` (`checkpoint-check-20261025c/`): 0 checksum
mismatches over 2,001 ticks and 9/9 equal readings per restore; the changed restore diverged
from tick 1303; a replay already in the list was set aside and returned unchanged.

## This repository and the public release

The public repository is a separate project with its own history: changes do not flow
between them through git, and a merge, pull or push between the two does not apply.

| Piece | This repository | Public repository |
|---|---|---|
| In-game agent | `checkpoint/checkpoint_agent.js`, with test hooks (off unless a config is passed) | `checkpoint_agent.js`, build-25961564 version without the test hooks |
| Player command line (`save NAME`, restore from Replays) | not here | `wh3_checkpoints.py` |
| Harness runs, comparison, agreed check | `checkpoint/checkpoint.py`, `check_wh3_checkpoint.py` | not there |

A fix to the agent made here must be copied there by hand, leaving out the test hooks; the
command-line tool can only be changed there. Before a new public release, run the agreed
check here and a manual save-and-restore with the command-line tool; publishing is the
owner's decision each time.

## Limits

- Real-time (wall-clock) script timers are not reproduced; our bridge mod starts fresh
  after a restore. The loading screen shows the starting armies (parked by the owner).
- Readings through Lua lag the simulation while it runs faster than 1x; compare them at 1x.
- Native checksums alone do not cover field construction/supplies: manual tower builds
  changed those readings without changing the checksums. Independent field readings are
  required alongside them.
- The Land and declared siege checks passed at their recorded revisions; their results
  do not extend to other maps, armies or equipment combinations.

## Siege check

`tests/wh3_checkpoint/check_wh3_checkpoint_siege.py` runs three declared cases: Helmgart
defender with one ram/one siege tower, capital attacker with two rams/no towers, and
Helmgart defender with one ram/two siege towers plus field construction and ownership
changes. Each saved state receives two identical restores and one changed-order control.
The field case saves an intact open gate during construction and a late state with a
destroyed gate and changed Key Building/Minor Supply Location owners. Climbing ladders,
mixed units, ammunition, damage and a spell's armour effect and expiry require positive
witnesses. Tower builds are source-only inputs and are not reissued during restores.
Ownership changes are recreated by the same tick-1 script in source and restores. This
tests those scripted ownership states, not storage of arbitrary owner changes as separate
replay inputs or normal capturing.

The owner agreed numeric live morale/speed readings and armour/spell witnesses on
2026-10-25, with cached infocard differences reported separately. The spell target's
armour/effect must match at handover; identical active-effect restores must also witness
expiry and baseline armour. Other units' cached armour stays diagnostic. All live readings
and every planned native checksum must match exactly. The speed getters describe movement
capability; the probe did not establish fatigue-adjusted effective speed. Raw cached
stats remain in the evidence: an earlier open-gate restore failed the original strict
comparison at four of 38 readings despite matching every native checksum and every
other reading field. The native stat-list getter has a refresh cache exceeding two seconds;
this supports a cache-age explanation without proving every stat difference harmless.

Passed on 9.0.5 / build 26403568 at `210e356`:
`runs/twwarhammer3/siege-905-20261103/`, 15 fresh completed/closed launches. All eight
identical restores match 2,400 planned native ticks each and all 194 live readings total;
all four changed-order controls diverge after their orders. Required siege, field,
ownership and spell/expiry witnesses pass. Cached panels differ in some restores and
remain recorded separately. Standalone recount and independent evidence review agree.
The battles were configured unpaused at 1x. Capital post-handover native-message receipt
windows measure about 0.981–0.984 simulation seconds per Windows second; these are receipt
timings, not continuous speed instrumentation. This establishes the declared cases only
and rests on JUDGEMENT `tests/wh3_checkpoint/check_wh3_checkpoint_siege.py` `CASES` and
`tests/wh3_checkpoint/checkpoint_siege/ground_fire.lua` ground aim. The separate source-only
manual-tower supplement below has not been rerun on 9.0.5.

Passed at `2e2acbe`: `runs/twwarhammer3/siege-final-20261025b/`, 15 distinct completed
logs (11 fresh launches plus four reused logs with identical runtime, agent and input
bytes). Eight identical restores match all 2,400 planned native ticks each and all 194 live
readings; four changed-order controls diverge after their orders. The standalone
`--recount` command also passes. Coverage rests on JUDGEMENT
`tests/wh3_checkpoint/check_wh3_checkpoint_siege.py` `CASES` and
`tests/wh3_checkpoint/checkpoint_siege/ground_fire.lua` ground aim; this establishes these
declared cases only.

The owner's manually selected tower options were recreated as source-only inputs and
saved during construction and after completion: `manual-towers-20261025/`, at `fbdba3b`.
Seven launches, four identical restores match 3,300 planned ticks each and 66 live
readings; both changed controls diverge afterward. The restored runs do not reissue the
builds. The original timed run ended without saving after the owner's clicks; the
recreated choices, balances and construction timers match its recorded samples.

Earlier evidence and retained failures: `runs/twwarhammer3/checkpoint-siege-20261025/`,
`siege-check-20261025*/`; [log](log.md). No paid model calls were used.

## Agreed checks

Moved word for word from [agreed-checks.md](../agreed-checks.md) on 2026-12-26; only the test
paths and one link changed. A pass holds only at its recorded revision and build.

An edit to these entries, the files they name or `tests/wh3_checkpoint/plants.toml` still needs
the owner's yes, but `scripts/check.py` no longer asks for it: it reads only
`docs/agreed-checks.md` and `tests/plants.toml`. It still lists changed asserts, added skips and
edited JUDGEMENT lines in `tests/wh3_checkpoint/`.

- WH3 battle checkpoints restore exactly: a source battle (tick-1 battle script, orders
  before and after a checkpoint at tick 1200), two restores with the same later orders and
  one with a changed order; per-tick native checksums and Lua readings:
  `uv run --locked python tests/wh3_checkpoint/check_wh3_checkpoint.py --output
  runs/twwarhammer3/checkpoint-check-<new-name>` (pass rule offline:
  `uv run --locked pytest -ra tests/wh3_checkpoint/test_wh3_checkpoint.py
  tests/wh3_checkpoint/test_wh3_land_live_values.py`); agreed
  2026-10-25; passed at `7b1e2ed` (`checkpoint-check-20261025b/`) and at `6fdb271` on main
  (`runs/twwarhammer3/checkpoint-check-20261025c/`, 4 launches: 0 mismatches over 2,001
  ticks and 9/9 readings per restore, the changed one diverged at 1303; a bystander replay
  was set aside and returned unchanged), and at `dcb8b5a` on main with the script as of
  `6cd5fbe`, which adds completeness checks (`runs/twwarhammer3/checkpoint-check-20261028/`,
  same counts; changed diverged at 1303; recorded 2026-10-28 under the owner's "use common
  sense for now, I'll review later"), and at `d3ba6aa` on the checkpoint-RL branch, merged
  into main on 2026-10-28, with the same script bytes as main on 2026-10-30
  (`runs/twwarhammer3/checkpoint-check-20261026-rl/`, 4 launches: 0 mismatches and 9/9
  readings per restore, changed diverged at 1303; recorded 2026-10-30 at the owner's yes,
  "About the quick items, yes to all"). Custom land battle, build 25961564; no claim for
  real-time script timers, our bridge mod's state, the loading screen, other battle types
  or builds.
  Owner extension 2026-11-03: use the siege live-value rule in Land too. Living units
  require finite numeric `morale_percent`, `slow_speed` and `fast_speed`; only
  `units[*].stats` is excluded from exact reading comparison. All other fields,
  every planned native checksum and the changed-order control remain exact. Raw strict
  comparisons and cached-panel differences are retained. Speed getters describe movement
  capability, not witnessed fatigue-adjusted effective speed. Earlier passes above use
  the original raw-reading rule; logs without the new getters do not pass this method.
  Extended method passed at `210e356`, build 26403568:
  `runs/twwarhammer3/checkpoint-check-905-live-values-20261103/` (four completed/closed
  launches; both identical restores match 2,000 planned native ticks and all nine live
  readings each; required numeric getters present; changed control first differs at 1303).
  Independent recount/review agrees. The preceding strict attempt remains failed at
  `runs/twwarhammer3/checkpoint-check-905-20261103/`; it is not reclassified.
  Original-rule historical recounts use `--recount OLD_OUTPUT --legacy-raw-recount`
  and are labelled `raw-v1`; this cannot run a live job or give a new-method pass.
- WH3 siege checkpoints: a source, two restores with identical later orders and one with a
  changed order; require every planned native checksum and live reading, witnessed tested
  unit states and a spell taking effect and expiring. Agreed 2026-10-25; owner then chose
  "Use live engine values (Recommended)": numeric morale/speed readings, armour and spell
  witnesses, with cached infocard-stat differences reported separately. Command:
  `uv run --locked python tests/wh3_checkpoint/check_wh3_checkpoint_siege.py --output
  runs/twwarhammer3/siege-<new-name>` (15 launches, three declared cases/four saved states).
  Passed at `2e2acbe` (`runs/twwarhammer3/siege-final-20261025b/`): 15 completed logs
  (11 new, four reused with identical runtime/agent/input bytes), eight identical restores
  with zero mismatches over 2,400 planned ticks each and 194 live readings total; all four
  changed controls diverged after their orders. Three declared cases, two maps, build
  25961564 only. Source-only manual-tower supplement passed at `fbdba3b`: seven launches,
  construction/completed checkpoints, four exact restores (3,300 ticks each/66 readings).
  Passed on build 26403568 at `210e356`: `runs/twwarhammer3/siege-905-20261103/`,
  15 fresh completed/closed launches; eight identical restores match 2,400 planned native
  ticks each and 194 live readings total; four changed controls diverge after their orders.
  Siege/field/ownership/spell witnesses pass; saved-evidence recount and independent review
  agree. Configured unpaused at 1x; capital receipt-timing ratios are about 0.981–0.984.
  The separate manual-tower supplement has not been rerun on this build.
  [Scope and limits](#siege-check); other cases unverified.
- WH3 checkpoint-RL step run (restore to the engine ending, exact-tick injection, attribution,
  identical attempts): `uv run --locked python tests/wh3_checkpoint/check_wh3_restored_episode.py
  --output runs/twwarhammer3/rl/stage1-<new-name>` (7 launches; `--recount`); agreed 2026-10-26.
  Ran at `9c11bc6`, passed on recount at `d3ba6aa` after the result-collapse gap rule was
  added on seeing the run (`runs/twwarhammer3/rl/stage1-20261026/`). Land scenario only.
  Recorded on the branch; moved here with its merge to main (2026-10-28).
- WH3 checkpoint-RL closed loop (overfit check, then the trained choice executed and compared
  with its audit attempt, with a deranged control): `twwarhammer3 rl confirm PLAN`; agreed
  2026-10-26. Passed at `b07ad3b` on one rung (`runs/twwarhammer3/rl/confirms/hard-late*`);
  the first-order pre-launch gate came later (`c1f7894`), and the control would have failed it.
