# Working while the owner is away

The [standing menu](#standing-work) and small interviews were agreed on 2026-10-28. The other sections
are a proposal (2026-10-21, shortened 2026-12-26). [AGENTS.md](../AGENTS.md) applies throughout.

## Standing work

Asked to make progress, pick one bounded task from this list, not all of it:

- Thesis: a sourced comparison or an answered feasibility question in [directions](thesis/directions.md).
- Decisions: accurate [JUDGEMENT markers](judgement.md); at most three questions at a time, each with
  what happens now, the options, the recommendation and what each answer changes.
- Correctness: a regression or a named gap ([testing](testing.md), [agreed checks](agreed-checks.md)).
- Upkeep: simpler code, corrected references, a clean-up with its evidence kept.
- Agent workflow: less repeated reading and fewer duplicated notes.

A useful result is a finished change, or evidence that makes a waiting decision easier. When nothing
allowed would do either, write one resume condition and stop.

<a id="the-test"></a>

## Limits

- **Stop and leave for the owner:** spending or game time not already authorized, new external writes,
  publishing, profile or achievement changes, deleting evidence, re-pinning a build, changing a ledger,
  loading a campaign map.
- **Park, with the smallest comparison that would settle it:** anything that changes what a benchmark
  means: scenarios, scores, gates, failure rules, held-out sets, prompts or observations a model reads,
  agreed checks, register rows, training data.
- **Decide yourself:** everything else. Put the default and how to undo it in the commit message.
- At most three changes wait for the owner at once. Finish or drop one before starting a fourth.
- Spending is $0 unless the owner names a cap. No training or heavy CPU/GPU work while a game runs or
  the owner may be using the PC.
- Never rephrase or switch tools to get around a refusal. Record it once and do other work.

<a id="when-it-applies"></a>

## Game time

Only while the owner is away and has freed the PC, and only for a plan the owner named for that window
or a rerun of an [agreed check](agreed-checks.md). Every job's `--run-timeout`, including shutdown and
any restore, must end at least 60 minutes before the owner returns. Stop on an unexpected close, a
changed owner file, two failed launches in a row or a WSL restart. A message from the owner stops game
work unless they say to go on. Say in [Active work](state.md#active-work) that the game is in use.

## On return

One report of at most 20 lines in the game's log: what finished, what is ready to merge, what was
dropped and why, checks with their revision and counts, spending, and defaults with how to undo them.
Questions go in the [review queue](review-queue.md#decisions). Silence approves nothing.

<a id="wh3-campaign-infrastructure"></a>
Campaign work stays offline until the owner has answered separately about harness saves and Steam
achievements. The longer 2026-10-21 rules are in Git: `git show 201e06b:docs/autonomy.md`.
