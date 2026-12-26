# Owner review queue

What waits for the owner's answer. Current work is in [state.md](state.md#active-work). Numbers are
kept, because code and older pages cite them. A listed choice is not approval. The full items as they
stood on 2026-12-26 are in the [archived queue](archive/2026-11/review-queue.md).

## Decisions

**From the clean-up of 2026-12-26**

- **18. Move the game pin** to the installed 9.0.6, build 27229048
  ([steps](twwarhammer3/integration.md#when-steam-updates-the-game)). Recommended. It needs one scripted
  battle in the game; checkpoints and native multiplayer stay on the old build.
- **19. Agree the battle editor's check** ([proposal](twwarhammer3/battle-editor.md#proposed-check-not-agreed)):
  one battle drawn in the editor and one placed by hand, each read back from the game. About two
  launches, no paid calls. Recommended before building the evaluation battles.
- **20. Edits only you approve**, made with the clean-up: the tests of the deleted features, one
  graph-author plant pointed at new code, 44 checkpoint plants and four agreed checkpoint checks moved by
  path, the state page's limit in words. Every line is in `runs/cleanup-20261226/needs-your-yes.txt`.
  Also: the comment on the two torch CI jobs (`.github/workflows/check.yml`, JUDGEMENT? Optional CI)
  says they run on pull requests; they now start by hand.
- **21. A battle whose recording was lost.** After a Ctrl-C before the recording is copied, the battle
  still counts by its ending; a moment later it is skipped (your 2026-11-13 answer). Recommended: skip
  both. And a battle whose deployment failed but that reached an ending counts as a win today;
  recommended: a set-up failure.
- **22. What else to delete.** Recommended: the stopped support-timing study (about 1,000 lines) and
  Cannae's first message channels (about 500). The four battles from history (about 8,400 lines) only
  if Izmail and Haengju will not resume. Native multiplayer (about 5,300) stays parked otherwise.
- **23. Disk.** `runs/cleanup-20261226/cleanup.py` can still compress 8.1 GB of old text without loss and
  delete 594 intermediate training checkpoints of 2026-10-11 (16.6 GB, not recoverable; the final adapters
  stay). `runs/` has no backup.
- **24. The suite battle `coord-siege`** does not say which rams and towers the attacker brings, so it
  gets those of the last siege played. Naming them changes a suite battle.
- **25. The new report pages.** Agree their check: `check_wh3_report_browser.cjs` on three cavalry jobs, a
  team job with a commander, one without, and the benchmark page, plus the three suite checks. Say if
  the "Model's view" outlines should again be on when the key moment plays (now off). New pictures for
  the README wait in `runs/visuals-20261226/readme/`; the caption to go with them is in its `caption.md`.

**Older, none urgent**

- **3. Away rules.** Accept the shorter [autonomy.md](autonomy.md), or say what to change. Until then
  only the 2026-10-28 standing menu and the hard limits are agreed.
- **10. Thesis.** The research question is open ([directions](thesis/directions.md)).
- **17. Checker and plant edits of the 2026-11-19 move.** 224 of 232 plants changed by path only;
  eight changed their text and were caught again at `4a8837f`. Accept them, or name the ones to read
  (`runs/next-steps-20261123/restructure-*-inventory.txt`).

**Parked until the owner builds or picks a battle** (owner, 2026-12-26: "we can wait on that for now").
Agents ask nothing about these and build nothing on them.

| Number | What it is | Page |
|---|---|---|
| 1, 2, 16a | Suite choices, repeating the comparison, a difficulty threshold as the score | [benchmark.md](twwarhammer3/benchmark.md#the-coordination-suite-suite-v1) |
| 4, 14 | Model team design; which measure decides the communication battle | [communication-structure.md](twwarhammer3/communication-structure.md#questions-for-the-owner) |
| 13 | Cannae: does one script win clear harder A, and are three repeats wanted | [cannae-eval.md](twwarhammer3/cannae-eval.md#proposed-deciding-checks-2026-11-05) |
| 15 | Haengju version 2, Izmail stage 2, Alesia's first-rout clause, Belgrade's units, Malta | [historical-evals.md](twwarhammer3/historical-evals.md) |

**Parked until the named work starts**

- **5. Campaign:** saves and Steam achievements each need permission before any campaign launch.
- **6. Controllers:** further commander work and the attack-route comparison.
- **7. Backend and sampling:** review the pins and how serving failures count, before the next paid job
  ([backend pins](twwarhammer3/controllers.md#openrouter)).
- **8. Training:** host, serving route, teacher and dataset ([plan](posttraining.md)).
- **16b. Questions without a recommended option** ([workflow.md](workflow.md#before-a-change-the-card)).
- "Decide later" answers of 2026-11-15: the [change-levels table](twwarhammer3/benchmark.md#which-change-invalidates-which-results),
  what a controller's source hash covers, and where four witness markers belong.

**Closed by the owner on 2026-12-26**

- **9. Slay the Spire** and **11. checkpoint RL** are legacy: kept, not maintained, no question open.

## Completed work and handoffs

Finished work is in the [WH3 log](twwarhammer3/log.md); each entry names its `runs/` folder. Two pages
still wait for the owner's look: [how-code-works.html](how-code-works.html) and the
[suite report](twwarhammer3/reports.md#coordination-suite).
