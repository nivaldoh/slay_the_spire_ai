# Plan

The order of work since 2026-12-26. What is running now is in [state.md](state.md#active-work); what
happened is in the [WH3 log](twwarhammer3/log.md).

The owner's goal, 2026-12-26: “We can drop the checkpoint restoration feature until further notice.
Let's leave it as legacy for now to make the next build updates easier. Same for Slay the Spire in
general. For the questions, I think I'd have to build custom battles myself eventually, so we can
wait on that for now. Go around the repo and prepare and improvement plan. Clean up garbage, get rid
of slop code, and see how we can make it as good as possible. Don't run the game for now. Look for
opportunities to make it easier for me to set up the custom battles that we will use for the
evals/benchmarks, as well as to improve our existing visuals.”

## Without the game

| Step | Result | Not yet known |
|---|---|---|
| Legacy | Checkpoints and Slay the Spire keep their code and tests, outside the everyday gate. A game update is [one edit and a short list](twwarhammer3/integration.md#when-steam-updates-the-game). | |
| Custom battles | A [battle editor](twwarhammer3/battle-editor.md), and a way to import a start placed by hand in the game | Whether a battle starts in the game as drawn |
| Visuals | In progress on `visuals-20261226`: [reports](twwarhammer3/reports.md) that draw hills, ordered width, facing and unit type, name the captain of each unit and show what captains send | The owner's opinion |
| Clean-up | Dead code, retired battles and finished pages removed or archived; result files are written even when a later step fails | |

## Next, in order

1. **Move the game pin.** The owner says yes to build 27229048; then the
   [update steps](twwarhammer3/integration.md#when-steam-updates-the-game), which end with one scripted
   battle in the game.
2. **Try the editor once in the game.** The [proposed check](twwarhammer3/battle-editor.md#proposed-check-not-agreed):
   one battle drawn in the editor and one placed by hand. If the owner agrees the method, it becomes
   the agreed check for battle set-up.
3. **The owner builds the first evaluation battles.** For each: what it tests, and one win by the
   owner or a script to show it can be won ([guidelines](archive/scenario-guidelines.md)).
4. **Agree how a battle is scored and when it joins a benchmark**, then run the controllers on it,
   one paid plan at a time.
5. **Reopen the parked questions those battles answer** ([review queue](review-queue.md#decisions)).

## Parked

- Checkpoint restore, checkpoint RL and all Slay the Spire work, until the owner asks for it.
- Izmail, Haengju, the camp and lines battles, the Cannae comparisons and model-team design, until
  the owner has built or picked a battle.
- Native multiplayer, campaign and cloud hosts.
