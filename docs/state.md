# Project state

Updated 2026-12-26. Status only, at most 800 words. Finished work goes in the
[WH3 log](twwarhammer3/log.md), directions in [owner-direction.md](owner-direction.md),
open questions in the [review queue](review-queue.md). How to do things: [docs index](README.md).
Only [agreed checks](agreed-checks.md) at their recorded revisions are verified.

## Active work

- **Now:** the clean-up without running the game (owner, 2026-12-26) is on `main`, with a
  [battle editor](twwarhammer3/battle-editor.md). Better replays and report pages are on branch
  `visuals-20261226`, not merged.
- **Next:** the steps in the [plan](plan.md#next-in-order). The first two need the owner's yes.
- **Waiting for those battles:** every open question about the Cannae, siege and communication
  battles. Nothing is asked until the owner has built or chosen a battle.
- Nothing is running: no game, paid job, training, VM or cloud disk.

<a id="total-war-warhammer-iii"></a>

## Total War: WARHAMMER III

- Versions on `main`: `llm`/`llm_rules` v23, `commander` v8, `team_llm_rules` v23+t2, `skills`
  v1.2, harness b56, track `obs-v4+terrain/act-v2/live-1x`, game
  [9.0.5, build 26403568](twwarhammer3/integration.md#pins).
- Built: the [Empire mirror](twwarhammer3/benchmark-initial.md) (recording and arithmetic checked
  at `b1136e8`) and the exploratory [coordination suite](twwarhammer3/benchmark.md#the-coordination-suite-suite-v1).
  No controller ranking is claimed; strength and winnability are unverified.
- Three [Cannae battles](twwarhammer3/cannae-eval.md) and four
  [battles from history](twwarhammer3/historical-evals.md) are declared and unverified. Izmail's
  next version is on branch `izmail-staged-integration-20261123` (`7f4cd65`).
- Scripted-team mechanics last passed their live check at `7b8b9bf`.

<a id="slay-the-spire"></a>

## Legacy

Kept in the repository, not maintained and not updated for new game builds (owner, 2026-12-26).

- **Battle checkpoints** and checkpoint RL: last passed at `210e356` on build 26403568.
  [Limits](twwarhammer3/checkpoints.md#limits).
- **Slay the Spire**: best recorded run reached Act 4, floor 54. [Guide](spire/AGENTS.md).
  `STSUnlockProgress` is still the wiped copy; `runs/local-rl-20261106/handoff.md` has the
  restore commands.

## Owner decisions waiting

The [review queue](review-queue.md#decisions) lists them. First: move the game pin to build 27229048,
and agree how the battle editor is checked in the game. Battle questions are parked.

## Money

| Ledger | Spent | Cap |
|---|---|---|
| OpenAI, WH3 | $51.47 | $52; $100 of credit is set aside for live runs, no new cap named yet |
| OpenRouter, WH3 and Spire | $21.33 and $3.46 | $50 for both games |
| Anthropic, WH3 and Spire | $20.25 and $0.21 (2026-11-12) | $200 for both games |
| OpenAI, Spire | $2.52 | $25 |

Run `uv run python -m twwarhammer3 spend --provider P` before a paid job. Cloud: about $2.06 of $10.

## Known issues

- `runs/` has no backup (30 GB on 2026-10-31; the owner said not now).
- WSL's clock ran 6-8% slow against Windows, so WSL-timed delays are off; battles run at 1x
  ([clocks](twwarhammer3/integration.md#clocks-measured-2026-10-28)).
- A second Ctrl-C while a job closes can still lose the record. The spend ledger misses a call that
  Ctrl-C interrupts.
- A battle whose deployment failed but that reached an engine ending can count as a win.
- The battle Lua labels enemy siege towers as ours; the fix is parked on `tower-owner-20261114`.
- `report` and `stats` count timer endings differently outside the two benchmark profiles
  ([outcome table](twwarhammer3/benchmark.md#outcome-and-score)).
- No test shows whether a game patch changes results; `stats` pools builds.

## Runtime and ownership

- Both games run on this PC and one controller runs at a time. A WH3 launch leaves its mod list and
  the startup-video skip in place for ordinary play ([how to reverse](twwarhammer3/README.md#commands)).
- No game runs for now (owner, 2026-12-26). Still allowed without asking: local GPU work, commits and
  pushes to `main`, and paid calls within a ledger's cap.
- Branches kept on purpose: `wh3-human-opponent` (`de37005`), `tower-owner-20261114` (`d6b4d76`)
  and `izmail-staged-integration-20261123`. Archived drafts are tags: `git tag --list 'archive/*'`.
