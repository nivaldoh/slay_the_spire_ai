# Workflow proposals that were not adopted

Moved unchanged from workflow.md on 2026-12-26.

### Session context improvements

The 2026-11-09 owner goal implements shorter shared instructions and task-based reading
routes; [context-loading.md](context-loading.md) records the loading mechanisms, measured
file sizes, checks and remaining limits. The sections below preserve the original proposal
and its unagreed comparison method. They are not extra startup reading.

Saved at the owner's request on 2026-11-02 for later implementation planning. These are
the original audit suggestions; that entry adopted no instruction, memory, plugin or
verification change.

- **Reconcile current information.** Keep current status and owner authorization in their
  respective shared homes, with pointers elsewhere. The audit found Claude's memory still
  proposing the completed multiplayer observer smoke, and `state.md` still asking for the
  team-report merge approval already recorded in `owner-direction.md`. Recheck these examples
  before acting; they describe the audit snapshot, not a permanent list of pending work.
- **Reduce private memory duplication.** Move useful durable guidance into shared repository
  docs and shorten Claude's memory index to pointers. Do not copy its historical status into
  Codex. `test_agent_sync.py` compares repository hooks, reviewers and skills; it does not
  establish parity of personal memories, installed plugins or complete startup context.
- **Narrow skill availability and triggers.** Review which catalogs ordinary WH3 development
  needs, and which belong only to occasional tasks. Broad modding triggers can send an
  established project through unnecessary reconnaissance. Check supported configuration and
  actual loading before proposing exclusions; some built-in entries may not be configurable.
- **Shorten the always-loaded instructions.** Consider moving detailed commands, layout and
  game-specific implementation facts behind explicit task routes. Measure characters or
  tokens as well as lines. Keep verification, owner decisions, concurrent game work, budgets
  and evidence preservation prominent; preserve the shared `CLAUDE.md` import and conditional
  Spire guidance. Promote the owner's priority: reduce their attention and manual review work.
- **Improve selective reading.** Extend the existing reading table for status questions,
  research and read-only audits. Make current directions, proposals and historical notes
  distinguishable. A link alone does not ensure an agent reads required guidance; moving
  text saves nothing if the route still makes every task read the whole destination.

Separate automatic context from later reads: skill descriptions load before selected skill
bodies; imported instructions load with their parent. Sources already in [references.md](../references.md):
[Codex skills](https://learn.chatgpt.com/docs/build-skills) and
[Claude memory](https://code.claude.com/docs/en/memory), read during this audit.

JUDGEMENT: Context comparison — Codex, 2026-11-02, proposes the tasks and measures below.
Different tasks could expose different omissions; no sample size or pass criterion is agreed.

Before adopting changes, agree a small before/after comparison within each tool, holding its
version, model, configuration and task prompts fixed. Include a status question, an already
approved action, a running-game conflict, a WH3-only change and a shared-code change. Measure
startup and subsequent reading tokens, retrieval of required guidance, stale conclusions,
unnecessary questions and owner intervention. Record cached input separately from cost;
first-request totals include platform instructions and tools as well as repository text.
Fewer tokens alone would not establish an improvement. The proposed benefits remain unverified.

### Concurrent work improvements

Saved at the owner's request on 2026-11-02 for later planning: "No overengineering, no slop."

JUDGEMENT: Concurrent work proposal — Codex, 2026-11-02, proposes separate writing checkouts,
one integration owner and the trial below. Sharing a writing checkout or distributing merges
would change coordination costs and risks. These suggestions and the trial are not adopted.

Separate writing checkouts were adopted later that day ([above](../workflow.md#several-sessions-at-once)).
Still proposals: one session that brings every ready branch into `main`; agreeing a shared
interface before two tasks build against it; a frozen execution checkout for each experiment,
as the initial benchmark used (`runs/benchmark-initial-20261102/handoff.md`); Stop-hook
attribution of a session's own edits, if separate checkouts do not end read-only sessions'
extra checks; and a trial of independent offline tasks, with its cases and success criteria
agreed first.

### Questions on judgement calls

Saved at the owner's request on 2026-11-15 ("Let's write down your suggestion and try to
identify another one"); nothing here is adopted. The source is Anthropic's
[How AI agents shape experts' judgment calls](https://www.anthropic.com/research/agents-judgment-calls)
(2026-10-27), which the [question rule](../workflow.md#before-a-change-the-card) cites for its 86%.

The study, read again on 2026-11-15 through a summarising fetch: 50 analysts worked with an
agent whose lean on each of four two-option choices was set by a coin flip. They matched the
lean 86% of the time, where about 50% was expected with no influence. In 38 cases an analyst
stated a preference before seeing the lean; when the agent then disagreed they switched 60% of
the time, against 6% when it agreed. 52% rated the final recommendation as more their own than
the agent's. The post tests no remedy. It suggests that an agent make the best case for each
option, or ask for the person's view before giving its own, on the decisions that matter most,
and that deferral be measured in everyday work.

Here the question rule puts the recommendation first and adds the best case for the other
option, while [judgement.md](../judgement.md#the-marker) keeps recommendations out of marker text.
In the "Both games" records of [owner-direction.md](../owner-direction.md) dated 2026-11-12 to
2026-11-15, the four latest dates in the file, 33 of the 41 quoted answers to questions with
options carry "(Recommended)". Of the other 8, three are "Decide later", two of them on
questions the record says had a recommended option; one is an extra pick in a multi-select;
and four do not record which option was recommended. Among the 33 are answers that set how a
battle, a refusal or a repeat counts ("End the battle", "Relaunch once, then unplayed", "Stop
like 401/402", "interrupted, readers skip it", "First battle everywhere", "Engine only,
validation beside"). This is one reader's hand count (`runs/reference-ideas-20261115/`). The
tag is not recorded the same way everywhere (`runs/code-quality-20261114/handoff.md` has
"Approve all" without it), and the 41 leave out one numbered free-text answer of 2026-11-15
to three questions, which followed all three recommendations. The count does not show that
any answer was wrong, and a good recommendation should be taken. The study's analysts
followed leans set by a coin flip at about the same rate, so a rate this high is what both a
considered yes and deference would produce.

JUDGEMENT: Ask first — Claude, 2026-11-15, proposes the two parts below. Keeping the
recommendation first on every question, today's rule, costs the owner less time per question.
Nothing rests on this proposal.

1. For a question whose answer settles or removes a `JUDGEMENT` marker, the agent gives the
   options without a recommended tag, in an order that does not signal one, with the best case
   for each, and records the owner's answer before giving its own lean if asked. Every other
   question (landing, cleanup, when to fix) keeps the recommendation first.
2. Each handoff counts the owner's answers that matched a stated recommendation, beside the
   counts in [Keeping the process working](../workflow.md#keeping-the-process-working).

Limits: part 1 costs the owner more time per marker question, against the priority of less
review work, which is why it covers marker questions only. The post tests neither part. Its
analysts who stated a view first still switched 60% of the time once the agent disagreed, so
recording the first answer may matter more than withholding the lean. It is one study of one
task, with about an hour per analyst.

## Measurements and process cases cut from workflow.md

Unchanged text of 2026-10-29 to 2026-11-06.

- **Count what each step catches.** Per change: reviewer findings (real or noise), questions
  asked, the owner's minutes if shared. In the log: bugs found after "done" ("if they rise,
  we haven't saved human time, we've only moved it", claude.dev). After about five changes,
  keep, simplify or drop each step; after a model upgrade, drop steps that catch nothing
  ([Anthropic](https://www.anthropic.com/research/harness-design-long-running-apps)).
  For that count, the main checkout's `runs/checks/` keeps one log per gate run there and, from
  2026-11-06, per run in a linked worktree, and `stop-hook.log` and `commit-guard.log` (one line
  per stop decision or refused commit).

JUDGEMENT: Pilot assessment — Codex, 2026-10-28, proposes the cases and observations below.

Process cases, tried on saved examples or throwaway changes, never on a forbidden effect:
an agreed card with passing checks finishes without asking again; an unspecified rule gets a
card and dependent work stops; a planted bug that passes gets its missing check; a skipped,
crashed or empty check or review is reported incomplete; a check changed after its pass is
rerun at the final state; scoring, test data or a permission boundary is named and parked; a
resumed session repeats no launch, spend or finished step. Each case is reported on its own.

JUDGEMENT: Rollout order — Codex, 2026-10-28, proposes agreement, one pilot, then selective tooling.

Start strict and loosen with evidence (claude.dev): the reviewer sees every normal change
until its counts show its findings are mostly noise.

| Item | Status |
|---|---|
| `scripts/check.py`, repo rules, risky-edit warnings (stage 1) | Built and planted-tested |
| Reviewer and its first eval (stage 2), export leak test, review workflow fix | Built |
| Docs cleanup (stage 3) | Done and reviewed: AGENTS.md is a map of at most 200 lines |
| Hooks, skills, CI (stage 4) | Built 2026-10-29, after a commit made before its `check.py` run (96e6265) and one workflow repeated about twenty times: the Stop and Bash hooks (`scripts/hooks/`, each described in its docstring, tested in `tests/test_hooks.py`), the `refusal-sweep` skill, and CI running `check.py` on each push to `main` and each pull request (owner's decision 4, 2026-10-29). Both tools get the same pieces ([below](../workflow.md#claude-code-and-codex)) |
| Experiment loop (stage 5) | Used on the planned $0 windows of 2026-11-05 ([log](../twwarhammer3/log.md#2026-11-05-window-1-centresupport-5-of-8-no-shortcut-won)); that each met the plan's row was not checked. `digest` warnings do not stop a queue: build mismatches and invalid batches (owner, 2026-10-29: "(a)"); the b51 1x warning came later and does not stop a queue either. An episode that is not won, lost or drawn still stops its job |

Codex's native `PreToolUse` dispatch through code-mode `exec_command` blocked a harmless
`ruff format --help` probe on 2026-11-02 (`runs/factory-startup-20261102/native-hook-probe.txt`).
This checks one dispatch/refusal path. The native Stop hook has run too: from 2026-10-31 to
2026-11-06 02:01, `stop-hook.log` holds 135 decisions from 46 Codex sessions (ids that match a
rollout file name), 21 of them checks that passed and 10 of them blocks in 7 sessions, the last
on 11-02. All 10 blocks appear in those transcripts as a hook prompt followed by an agent reply.
Both paths stay unverified: no agreed check covers them.
Matching configuration files alone establish neither path.
A sandbox that refuses new sockets fails the socket tests: in 8 normal `check.py` runs as PID
3 or 4 (logs 11-01 22:04 to 11-02 19:10), 26 to 98 tests each failed or errored on
`PermissionError` from `socket.socket()`. Four later Codex runs in linked worktrees, as PID 2, 8
or 30 (11-03 to 11-05), failed or errored on 103 to 105 tests each; three of their transcripts
show that error, and a rerun on the same branch passed 2 to 10 minutes later each time. Those
errors say nothing about the code; a run's other failures still do (two of the 8 also lost
their scratch folder or failed a stale plant).
Run the gate outside the sandbox (Codex: `sandbox_permissions: "require_escalated"`, which the
owner or a saved rule approves) and with no output redirect: on 2026-11-06 `codex execpolicy check`
matched the saved rule for the plain argv and printed no matched rule for `bash -lc` with a
redirect, though it prints none for `bash -lc` without one either. In the approval log (11-04 to
11-06) an escalated redirected gate prompted 3 of 3 times (2 sessions), and 230 of 257 Codex gate
runs had used a redirect.

## Judgement sweeps of October 2026

Moved unchanged from judgement.md on 2026-12-26.

### Examples (format accepted 2026-10-23; the calls themselves are undecided)

- `src/twwarhammer3/battle/cards.py`, the chariot card's gate sizes: `JUDGEMENT`. An
  assistant chose 10 foil launches and 4 of the witness's first 5 on 2026-10-18 (b33/b34);
  decision 3 in [tactic-cards.md](tactic-cards.md) proposes other sizes; code
  and tests presented the rule as settled. (The file was deleted on 2026-11-15 with the
  owner's "Delete all of it"; tag `wh3-legacy-20261115` has it.)
- `src/gameai/llm.py`, `READ_TIMEOUT_S`: `JUDGEMENT?`. The raise from 60 s to 600 s was
  the assistant's response to the owner's 16k output cap. It sets each read wait;
  `post` has no total deadline, and retries affect controller waiting and billing.

### Status and how to continue

- 2026-10-23: a read-only sweep over 15 areas listed at least 225 candidates in 74 files
  (each finder was capped at 15, so this is a lower bound):
  `runs/judgement-sweep-20261023/candidates.md`, with coverage notes and three convention
  drafts beside it (`runs/` is not backed up; the sweep can be redone). Of four shortlisted
  candidates checked by three skeptics each, three carried a material error in the sweep's
  stated consequence; one, the loop's whole-batch rejection of an invalid order, had never
  fired in 640 recorded episodes.
- Next: mark in batches by area, checking each marker's text at the site first; live values
  and deciding sentences first, history never; docs any time, code and configs only between
  game jobs, in behaviour-neutral commits (a comment-only Python change keeps its syntax
  tree) whose messages give marker counts per file so the owner can sample. Date each choice
  with `git log -S` and check whether a later commit narrowed it (most errors the 2026-10-28
  reviews found were wrong dates or authors); one skeptical reviewer per batch.
- 2026-10-28: 44 markers from 12 areas; reviews found 5 wrong and 13 weak markers, all
  addressed ([log](2026-10/log.md#2026-10-28-afternoon-44-judgement-markers-stats-keeps-timing-arms-apart)).
  Per-area counts, a reason for every unmarked candidate and the reviews:
  `runs/judgement-batch-20261028/` (`markers-added.txt` lists the 44 by file and line).
- 2026-10-29: `[cards]` 0-14 added 5 markers in `cards.py` (Foils; `JUDGEMENT?` Pre-registration
  label, Sampling unit, Cell identity, Foil forfeits) and a "rests on" reference to `play.py`'s
  Operator errors, Forfeit split and Wall cap. Skipped: witness cadence (the owner chose v2 at
  2 s/2 s and kept c1), contact wins (the owner's "Tell models"), `tactic-cards.md` (history).
  Three reviews: the first rejected or rewrote 6 of 7 drafts; the next two found the b35
  boundary still the assistant's (no owner-direction entry; interview question 18 asks).
  `[spire-combat]` (105-119) waits until the frozen first-combat track reopens. Tables and
  reviews: `runs/judgement-batch-20261029/`.
- On 2026-10-23 the owner had decided none of the marked calls and had not said whether the
  two examples set the right threshold. By 2026-11-05 at least 10 calls were decided (eight in
  `1fd6811`, two in `7e89ab9`); most markers stay open.
