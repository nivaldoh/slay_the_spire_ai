# How work is done here

Agents do most of the work; the owner decides what to build, what "correct" means and what a result
means, and reads short cards and reports, not code. The aim is less review and intervention by the
owner; machine time is a separate cost (owner, 2026-10-31). Nearly all of this codebase has never
been reviewed by hand, and the process and its checks may be wrong too.

Apart from the gate with its plant replay, [agreed](agreed-checks.md) 2026-11-02, every check on this
page is still "proposed, not agreed" under the [hard rule](../AGENTS.md#verification-hard-rule).

## Start here

Read the goal's named file, or [state.md](state.md). Then read only the sections the task needs, and
stop once the goal, what is authorized, the files and the check are clear.
[docs/README.md](README.md) says which page holds what.

| Task | Sections to read |
|---|---|
| Status question or research | The page it is about, and [references](references.md); no change, card or gate sections |
| Any change | [Your own worktree](#several-sessions-at-once), [size](#sizes-of-change), the matching [loop](#loops-what-runs-when) and [report](#reports) |
| Code, config, test or script | Also [Layout](development.md#layout) and [Coding style and tests](development.md#coding-style-and-tests), and [Architecture](development.md#architecture) for game, protocol or policy work |
| Normal change | Also the [card](#before-a-change-the-card), [checks in layers](#checks-in-layers) and [reviewer](#agent-checks-and-the-reviewer) |
| Commit | [The exit gate](#the-exit-gate-scriptscheckpy) |
| Game command | [Commands](development.md#commands), the running processes, and queue or source conflicts before any merge in the main checkout |
| Check, hook or process change | [Keeping the process working](#keeping-the-process-working) and [Claude Code and Codex](#claude-code-and-codex) |
| Unattended work | [Long runs](#long-runs-while-the-owner-is-away) and [autonomy](autonomy.md) |

## Several sessions at once

Owner, 2026-11-02, after five tasks' uncommitted edits shared the main checkout and one task's
`src/` edits made every WH3 `play` refuse to start: "Own worktree (Recommended)".

JUDGEMENT?: Worktree details — Claude, 2026-11-02, under the owner's "Own worktree (Recommended)":
game jobs stay in the main checkout, a worktree is a task's claim, landing is a fast-forward
there; an integrating session or `state.md` claims would differ. The bullets below rest on it.

- A session that edits tracked files works in its own worktree and branch, both named after
  the task: `git worktree add ../slay_the_spire_ai-<task> -b <task>`, or
  `runs/<task>/worktree` (ignored), never `/tmp` (a WSL restart wipes it); then
  `uv sync --locked` inside it. Never link `.venv` (it repointed the main checkout's install,
  2026-10-29) or `runs/` (commands run there would write into the main checkout's evidence).
  The worktree is the claim: check `git worktree list` before taking a task. Read-only
  sessions and the owner use the main checkout.
- Game jobs (`play`, `launch`, the queue, live checks) still run from the main checkout,
  which holds the ledgers and evidence. Their session claims Active work and commits there
  before the launch, and commits the job's register rows and log entry there after it ends.
- Run `check.py` and commit in the worktree: the commit hook works there, the Stop hook does
  not ([hooks](#claude-code-and-codex)).
- To land: rebase on `main`; in the main checkout run `git merge --ff-only <task>`, then
  `check.py` (tests of saved evidence skip in worktrees), then push. A fast-forward refuses
  to overwrite another session's uncommitted file. Land nothing while a WH3 queue runs: any
  HEAD move stops it, and the Bash hook refuses that merge only in a session started in the
  main checkout.
- Before stopping, commit on your branch if `check.py` passes; otherwise leave the work in
  your worktree. Either way, the handoff names the worktree, the branch and what still fails.
  Write handoffs and evidence to the main checkout's `runs/<task>/` (a worktree's own `runs/`
  goes with it). Remove the worktree and branch once merged.

## Sizes of change

What the owner sees depends on the kind of change, not on who made it ("The change sets the
tier, not the author",
[claude.dev](https://claude.dev/blog/solving-code-review-at-anthropic/)).

JUDGEMENT?: Sizes — Claude, 2026-10-29, answering the owner's "what does normal mean": the
plan's rows plus prompt, protocol and `export` as normal, and "when unsure, normal".

| Size | What counts | What the owner sees |
|---|---|---|
| Trivial | A typo, a broken link, a comment (not a JUDGEMENT line), a refactor that existing tests cover | Nothing; the commit quotes `check.py` |
| Normal | Anything else that changes behaviour: a feature, a bug fix, a new or changed test or check, a prompt, the protocol, anything a scorer or results reader (`stats`, `report`, `digest`, `export`) uses | A card before, a report after |
| Experiment | A benchmark run, an RL run, a paid model screen | An experiment card, committed before the first run |
| Live check | An [agreed](agreed-checks.md) game check | Its procedure, then a report |

When unsure, a change is normal.

## Before a change: the card

JUDGEMENT: Slice contract — Codex, 2026-10-28, proposes the brief below before feature work.

The agent writes a card of about ten lines; the owner answers agree, change or not now.
Without an agreed card a feature counts as unverified.

JUDGEMENT: Away cards — Claude, 2026-10-29, under the owner's "Implement": when the owner is
away, the agent writes the card, builds, and the report says the card was not agreed; waiting
for agreement first would stop away work.

```text
Change:         test that src/gameai never imports a game package
Behaviour:      WHEN a module under src/gameai imports spire or twwarhammer3 (`import x`,
                `from x import y`, at any depth) THE TEST SHALL fail and name the file,
                the line and the rule.
                WHEN a docstring or comment only mentions them THE TEST SHALL pass.
Must not break: the rest of the suite; no new dependency.
Reference:      AGENTS.md Layout: "it never imports a game package"
Check:          uv run --locked pytest -ra tests/test_repo_rules.py
                Must fail on: `from twwarhammer3 import protocol` planted in a scratch copy.
Not checked:    imports made through strings (importlib).
You:            agree / change / not now
```

- **Behaviour**: one `WHEN ... SHALL` line per case ([EARS](https://kiro.dev/docs/specs/feature-specs/)
  style). Each line becomes a test.
- **Reference**: where the right answer comes from: the owner's words, the protocol, the game
  or a named research repo. Never the code itself.
- **Check**: the command, plus a plausible wrong version it must catch. For WH3 work it names
  the step it tests on engine → Lua → mailbox → policy → order → Lua → engine. An
  acknowledgement shows that an order arrived; only the engine shows that the unit acted.
- A card covers its own change only (owner, decision 1: "No"); a later fix in the same area
  gets its own card, which can be three lines.
- Task cards go in the commit message or `runs/<task>/`; the few lasting ones go in the
  docstring or page they govern.

An **experiment card** gives the question and the comparison; the main measure and the number
of runs; the stop rule and how failures count; the budget (a named ledger cap if paid) and
the analysis command. Committing it first is [pre-registration](https://neurips.cc/virtual/2020/workshop/16158);
the report then says "planned at `<rev>`" or "exploratory".

**Questions** to the owner: at most three, multiple choice, the recommendation first. Each
says what happens now, what each answer changes and the best case for the other option. In
one Anthropic study, analysts took the option their agent leaned toward 86% of the time
([judgement calls](https://www.anthropic.com/research/agents-judgment-calls)).

A yes to a run does not make its result correct. A passing check never permits a launch,
spending or a change to what a benchmark measures.

## The exit gate: `scripts/check.py`

Before every commit, both agents run one command and quote its first five lines. A passing run
records a hash of the files it checked (`runs/checks/last-pass.json`); the git hook
`scripts/githooks/pre-commit` refuses every `git commit`, however typed, until the files match
it again (owner approved 2026-10-30; `git config core.hooksPath scripts/githooks` enables it, one
setting shared by all worktrees, and a checkout without the file runs no hook). Merges, cherry-picks, reverts, rebases and `am` run
other hooks and are not covered; `--no-verify` skips it. Two normal runs in one checkout take turns (`runs/checks/gate.lock`).
The exact rules for a pass, the record and the lock are in the docstring of `scripts/check.py`;
they rest on JUDGEMENT? `scripts/check.py` Completion evidence, Checked tree, Concurrent
passes and Gate serialization.

- It runs `ruff check .` and the everyday offline suite (`testpaths` in `pyproject.toml`: Lua,
  image, repo-rule and link tests among them, the [legacy](../AGENTS.md) Spire and checkpoint
  tests not) and exits 1 if anything fails or pytest cannot show a completed run. It never
  launches a game, spends money, commits or rewrites prompt snapshots. A pass does not
  establish full collection or correct test expectations.
- "needs your yes" lists edits only the owner approves, in everything not yet on
  `origin/main` (or since `--base REV`): lines removed or changed in a file an agreed check
  names or in [agreed-checks.md](agreed-checks.md); an edited or removed JUDGEMENT line; an
  assert removed or changed under `tests/`; a skip or xfail added; a changed prompt snapshot;
  a plant removed or changed; a package added or a version changed in `uv.lock`. A line moved
  verbatim is not flagged.
  Warnings never fail the run: they go in the report for the owner.
- "agreed" counts the [agreed checks](agreed-checks.md) whose pytest command passed in this
  run, appended to `runs/checks/agreed-passes.jsonl` (owner, 2026-10-29); a line counts for
  its revision only on an unchanged tree (`at_revision`).
- "markers" counts format problems in JUDGEMENT markers (misspelt, in a file that cannot
  carry one, in log history, no date, a "rests on" pointing nowhere), listed in the log; the
  untracked `docs/thesis/` notes are skipped (owner, 2026-10-29). Only the owner changes
  markers, so they never fail the run.
- "diagram" counts the views of [how-code-works.html](how-code-works.html) that need a
  refresh (owner's yes to the [plan](how-code-works-plan.md), 2026-11-01).
- Optional extras (`--extra train`, `--extra llm`), the legacy tests, browser checks and live game
  checks run by name when a change touches what they cover. CI runs `check.py` on every main push
  and pull request; its two torch jobs start by hand ([configuration](../.github/workflows/check.yml)).
  The everyday suite always runs whole (owner, decision 3: "Yes").
- In a linked worktree, tests that read the main checkout's `runs/` evidence skip and the
  "worktree" line says so: after merging, run `check.py` in the main checkout before counting
  a pass. A run in a linked worktree writes its log to the main checkout's `runs/checks/` (its
  own, if a sandbox refuses that folder), so logs survive the worktree; `gate.lock`,
  `last-pass.json` and `agreed-passes.jsonl` stay per checkout.

## Checks in layers

Treat inherited implementations, tests, fixtures and graders as fallible. For consequential
behaviour a change relies on, trace the assumption to a contract or an independently checked
example, then challenge the relevant check with a plausible wrong result. Two readers of
the same fixture can share its mistake. If a reference or a needed check is unavailable,
state that limit and keep the dependent claim unverified. Scope this work to the current
change; manual review of the entire repository is not a prerequisite for useful progress.

Nothing counts as correct because of who made it: code, tests, agent summaries, a reviewer's
"looks good", a `/goal` "met" or a green run of a check the owner never agreed. "The critical
failure mode across all layers is using the same method that wrote the code to verify it"
([Sonar](https://www.sonarsource.com/resources/library/zero-trust-verification-in-software-delivery/)).
Agents do rig checks: METR saw frontier models edit tests and scoring code
([2025](https://metr.org/blog/2025-06-05-recent-reward-hacking/),
[2026](https://metr.org/blog/2026-05-19-frontier-risk-report/)). Layers must fail in
different ways: two agents sharing one wrong assumption are one check. Script checks decide
pass or fail; agent checks only point at a problem, which then becomes a test, a fix or a
question. Layer names follow Sonar's
([Shaukat](https://ai.engineer/talks/in-the-land-of-ai-agents-the-verifiers-are-king)).

| Script layer | Here |
|---|---|
| Syntax and style | Ruff (E, F, I) |
| Supply chain | `uv.lock` with `--locked`; `check.py` flags added or changed packages |
| Secrets | Keys live outside the repo; a repo rule fails on a tracked or untracked key, `runs/` or game file |
| Data flow | Planted hidden values never reach controller input, the checkpoint-RL projection, candidates, replays or exports; the stills director gets visible units only (Lua test) |
| Control flow and state | Mailbox, protocol, Lua and lifecycle tests. Next time the mailbox changes: a [Hypothesis](https://hypothesis.readthedocs.io/en/latest/stateful.html) test of random valid, old and foreign requests |
| Structure | Repo rules: `gameai` imports no game; AGENTS.md at most 200 lines; links resolve |
| Regression | The whole offline suite before every commit |
| Environment | `doctor`, the build pin, the source-scope refusal, `RuntimeLock`, ledger caps |
| Checks of checks | Planted wrong versions in a scratch copy, by hand, kept in `tests/plants.toml` and replayed by `check.py --plants` (decay), or with the refusal sweep that removes each `raise`/`error()` in turn (`scripts/refusal_sweep.py`, the `refusal-sweep` skill; 2026-10-29 results in the WH3 log); proposed: [mutmut](https://mutmut.readthedocs.io/en/latest/) (not installed) on 2-3 files when an agreed check is made or changed |

A check counts only after it has failed on a planted wrong version (in a scratch copy) and
passed on the real code: [mutation testing](https://sqlite.org/testing.html#mutation_testing)
on a small scale.

**WH3 needs its own rows** (owner's question, 2026-10-29). Three of its meanings are not
covered by any generic layer:

| WH3 layer | Today | Gap |
|---|---|---|
| Battle time | Delays, ages and the clock rule use engine battle time ([clocks](twwarhammer3/integration.md#clocks-measured-2026-10-28)). Since b51 each episode records battle time per Windows second from its observation files' NTFS write times, and `digest` warns outside 0.99-1.01 (owner, 2026-10-29) | Built and tested offline; one live scripted battle read 1.0000 over 413 s (2026-10-29), no agreed general check yet. Since b52 the mod reads engine speed; a slowed battle remains untested ([runtime fields](twwarhammer3/integration.md#loading-phases-and-control)) |
| Order effect | Acknowledgements and engine refusals are recorded; tests cover identity | An accepted order is not an effect. The [proposed correctness checks](archive/benchmark-implementation.md#correctness-checks-to-agree) wait on the benchmark definition |
| Outcome source | Only an engine won, lost or draw is a gameplay outcome; a late failure keeps the engine ending (agreed) | Readers still differ on timer wins and failures (state.md Known issues) |

Spire's equivalents (game state restored with the same RNG; the shared profile's unlocks)
are in its [state-restore plan](spire/state-restore.md).

Rules against rigged checks ([Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), METR):
- Never special-case test inputs, scenario names or seeds.
- If a test seems wrong, report it; don't change it in the change that makes it pass.
- Don't edit an existing test, check, scorer or expected output in the same change as the
  code it judges. New tests for new behaviour go in with that behaviour.
- List every test, snapshot, skip or scorer edit in the report (`check.py` lists most).

### Agent checks and the reviewer

| Layer | The question | Who and when |
|---|---|---|
| Intent | Does the change do what the card says, and nothing else? | Reviewer, normal changes |
| Research logic | Does each number mean what its sentence says: right denominator, failures counted, no peeking at test scenarios, same conditions? | Rerun reviewer, before any number reaches the owner's pages |
| Deep semantics | Does it break a meaning used elsewhere: an acknowledgement matched to the wrong request, which outcomes count, battle time vs WSL time, two scripts reading the same files? | Reviewer, when shared code, scorers, result readers or the protocol change |
| Emergent anomalies | Is a run surprising: a win faster than the scripted reference, zero invalid orders where they are usual? | A script flags runs; an agent reads only those |
| Performance | Only a named question: think time at 1x, restore speed, suite time | On demand, same inputs before and after |
| State and environment | Game build, running jobs and locks, branch, ledgers, clock source | Session start and before any launch |

The reviewer is [.claude/agents/reviewer.md](../.claude/agents/reviewer.md); Codex runs the
same text as its custom agent `reviewer` ([.codex/agents/reviewer.toml](../.codex/agents/reviewer.toml)). Where it is used (owner, decision 2: "Yes"):
on every normal change, as the rerun reviewer on every number for the owner's pages, and not
on trivial edits. Its rules (rest on JUDGEMENT `docs/testing.md` Agent review workflow):
- It gets the card, the diff, the raw output and the code that reads the changed data, never
  the author's explanation. In Codex, spawn it with `fork_turns` `none`: the default, `all`,
  inherits the author's whole thread, and 26 of 46 reviewer sessions were forks (2026-11-06).
- Each finding gives a file, a line and a concrete failure case, or it is only a note
  ("Noise costs more when the author is an agent", claude.dev). A sentence stronger than its
  evidence is a finding, and it lists every live copy (owner, 2026-11-06).
- After three rounds, the author rethinks or parks the change.
- No answer, or garbage, means the review is incomplete, not approved.
- An agent's reason for a lost fight is a guess until a trace or replay shows it.
- The reviewer is tested too: on saved past bugs and a clean diff, counting misses and
  false alarms ([first run](archive/2026-10/log.md#2026-10-29-light-factory-stages-1-3)).

## Loops: what runs when

JUDGEMENT: Work loops — Codex, 2026-10-28, proposes the transitions and stop conditions below.

Each kind of run has a script check and an agent check sized to it. When a mistake gets past
a review, the fix adds a test or a rule, so the same mistake is caught earlier next time. If
a check still fails after the attempts its card allows, park the change with what blocks it.
Never loosen the check.

| Run | Script check | Agent check | Owner | Stops when |
|---|---|---|---|---|
| Docs edit | `check.py` | Rerun reviewer, only if the text states numbers | Nothing for factual fixes | `check.py` passes |
| Code change | Nearby tests, then `check.py` | Reviewer against the card | Card; report | `check.py` passes; findings fixed or parked |
| Bug fix | A test that fails first, then `check.py` | Reviewer: does it fail for the right reason? | Card (three lines will do); report | Fails before the fix, passes after |
| Test or check change | `check.py` and its warnings | Reviewer: real code passes, planted bug fails | Yes if an agreed check changes | `check.py` passes, plus the yes if needed |
| Live game check | Preflight, then the agreed pass rule; recount from saved files | Agent reads the digest for anomalies | Game window and the named check | Pass rule, cutoff, unexpected closure, two failed launches |
| Experiment | Experiment card; summaries recomputed from raw files | Rerun reviewer on every number; reads flagged runs | Card and budget before; log entry after | Planned runs, budget or stop rule |
| RL or environment | Environment checks, then `check.py` | Reviewer compares with the named reference repo | Card | Checks pass on a fake game, then once on the real one |
| Research | Each claim has a URL and an exact quote | A second agent re-fetches each quote | Nothing until a thesis decision | Question answered, or search limits written down |
| JUDGEMENT work | `check.py`'s marker list | A second agent checks each marker against `git log -S` | At most three questions | Marker matches its site |
| Long run | `check.py` first, on the tree the last session left | A second agent checks every claim in the handoff | Run brief before; one report after | Cutoff, budget, capacity, or nothing useful left |
| Cleanup | `check.py` | Agent compares `state.md` and track pages with code and logs | One small fix branch | Done by hand first; nothing scheduled |
| Process change | `check.py` | Does each step still catch something? | A rule change only after the same failure twice, and the owner's yes | Kept, simplified or dropped |

Spire uses the same rows with its own commands ([Spire guide](spire/AGENTS.md)).

- **Corrections.** A sentence proved false or weakened, by a run or a review, is fixed in every
  live copy in that change, or the report lists the copies it cannot or may not edit: memory,
  `runs/`, marker lines, agreed-check files, the mod (owner, 2026-11-06: "Reviewer and copy rule
  only"). A sentence a review had noted as too strong
  still landed on `state.md` and stayed five days (`04ff47b` to `db0f1ad`), and a false report
  line stayed four days (`223a964` to `da2ed43`).
- **Live game check.** Preflight is `doctor`, committed code, no other controller, and a
  cutoff that fits the whole procedure including cleanup. Durations use battle time. WH3
  stays unpaused at 1x.
- **Experiment.** A 0/N score means a weak model only if a scripted or human player has won
  that scenario: with frontier models, "a 0% pass rate across many trials ... is most often a
  signal of a broken task" ([Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)).
  Each log entry ends with what the evidence covers, its limits, the interval (unit and
  method) and the spend, failed jobs included
  ([NeurIPS checklist](https://neurips.cc/public/guides/PaperChecklist)). `digest`
  warnings never stop a queue (owner, 2026-10-29); the agent reads them in the report.
- **RL or environment.** Copy [Gymnasium](https://gymnasium.farama.org/_modules/gymnasium/utils/env_checker/)'s
  checker (two resets with one seed give the same observation; each observation is a fresh
  object; here, two restores of one checkpoint give the same first observation) and
  [PettingZoo](https://pettingzoo.farama.org/content/environment_tests/)'s tests (seeded runs
  agree; an episode ends at its limit; each agent sees only its share). Test a
  [CleanRL](https://jmlr.org/papers/v23/21-1342.html) learner on a standard environment first.
  When a policy games its reward, fix the environment or scorer (METR).

## Long runs while the owner is away

Before a run goes unattended, its `runs/<task>/brief.md` answers five questions
([Claude Code](https://code.claude.com/docs/en/best-practices)): **Done** (the outcome and its
card); **Check** (commands or agreed check); **May touch** (worktree, branch, files, game
window, spend cap); **Stops** (cutoff in Windows or engine time, budget, attempts,
[autonomy limits](autonomy.md#limits)); **Result** (where the report goes; the owner decides).

A `/goal` condition names the check command, forbids edits to existing tests and agreed
checks the brief does not list, and states the cutoff. "Met" only means stop: in Claude Code
a small model judges it from the transcript ([/goal](https://code.claude.com/docs/en/goal));
in Codex the working model marks its own goal done
([Codex goals](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)).
Each writing session works in [its own worktree](#several-sessions-at-once), which is its
claim; a long run that uses the game also claims [Active work](state.md#active-work) first.

The handoff note (`runs/<task>/handoff.md`) has five headings, after OpenAI's
[ExecPlans](https://developers.openai.com/cookbook/articles/codex_exec_plans): Progress,
Surprises, Decisions (and who made them), Not checked, Next. The next session checks it
against `git`, running processes and files on disk.

## Reports

```text
Change:      add tests/test_repo_rules.py (card agreed <date>, or "not agreed: owner away")
Checks:      scripts/check.py at <rev>, clean: <n> passed, <n> skipped (no torch); log <path>
Review:      1 finding, fixed; none open
Not checked: imports made through strings
Undo:        git revert <rev>
Status:      passed at <rev>; the check is proposed, not agreed
```

A check's status is proposed, agreed but not run here, passed at `<rev>`, failed, skipped or
unavailable. It "passed" only if it ran and someone saw the result. "If you can't say what
the checks would miss, ask for a real review rather than a quick approval" (claude.dev).

## Keeping the process working

The owner asked (2026-10-29) how to stop this workflow decaying and keep it easy to change.

- **Rules a test can decide are tests.** Imports, committed files, AGENTS.md's length and
  links fail `check.py`; marker problems are listed in every run, and so is `state.md` when it
  is over 800 words (owner, 2026-10-30: a warning, not a failure). A written rule nothing
  checks drifts first, so a repeated slip gets a test before more text.
- **One home per rule.** AGENTS.md holds the hard rules and pointers; each process rule lives
  here once, test how-to in [testing.md](testing.md), away rules in [autonomy.md](autonomy.md).
  The 200-line cap on AGENTS.md stops it regrowing.
- **Every slip becomes a check, slowly.** A fix adds a test or a rule; a new process rule
  waits for the same failure twice and the owner's yes.
- **Replay what the tests once caught.** `tests/plants.toml` keeps planted wrong versions,
  each with the tests that must fail on it (owner, 2026-10-29: "Seems fine"). `uv run --locked
  python scripts/check.py --plants` replays them at HEAD (408 plants took 17 minutes on
  2026-11-06): a MISSED line is a test that decayed.
  Name a file to replay others, as in `--plants tests/wh3_checkpoint/plants.toml`. Run it before an agreed check or a guarded file changes and after a model upgrade. A plant whose text the code no longer has fails the normal suite until it is updated
  to the same wrong version of the new code; removing or changing plants needs the owner's yes.
  Add a plant when a review finds a wrong version the tests missed and a new test catches it.
  A plant whose tests read saved evidence names it (`evidence`); the replay copies it from the
  main checkout into its scratch worktree, never linking it.
- **Drop steps that catch nothing.** After about five changes, or a model upgrade, keep, simplify or
  drop each step. `runs/checks/` keeps one log per gate run, and `stop-hook.log` and
  `commit-guard.log` one line per decision.
- **Changing the process** is a normal change with a card: edit this page, `check.py` or the
  reviewer file, and the report names what the change should catch.

JUDGEMENT?: Hook details — Claude, 2026-10-29: the HEAD-moving git subcommands (commit, merge,
rebase, reset, checkout, switch, pull, cherry-pick, revert, am), `ruff format` refused everywhere,
never two blocks in a row, no check beside a game job, and a stop let through when `check.py`
cannot run or timed out; a narrower list, more blocks or failing closed would block differently.
How hard the exit gate is enforced rests on these.

What the Stop hook does when the tree changes during its check, on a timeout or signal, or beside a
game job is in the docstring of `scripts/hooks/stop_check.py`; taking an earlier pass rests on
JUDGEMENT? `scripts/check.py` Checked tree and Concurrent passes.

## Claude Code and Codex

The owner alternates between the two (2026-10-29), so each gets the same pieces;
[test_agent_sync.py](../tests/test_agent_sync.py) fails when a pair differs.

| Piece | Claude Code | Codex |
|---|---|---|
| Instructions | `CLAUDE.md`, which imports `AGENTS.md` | `AGENTS.md` |
| Hooks | `.claude/settings.json` | `.codex/hooks.json`; the owner trusts them once with `/hooks`, and again after each change |
| Reviewer | `.claude/agents/reviewer.md` | `.codex/agents/reviewer.toml`, the same text |
| Skills | `.claude/skills/<name>`, a link to `.agents/skills/<name>` | `.agents/skills/` |
| Light agent | `.claude/agents/helper.md`, with only Read, Bash, Edit and Write: give a Workflow stage `agentType: 'helper'` unless it reviews (use `reviewer`) or needs the web, a skill, MCP or a nested agent; it starts with about a third of a default agent's tokens | `.codex/agents/helper.toml`, the same text |
| WH3 version review | `.claude/workflows/wh3-version-review.js` (the Workflow tool) | None: one `reviewer` per episode, by hand |
| Personal settings | `.claude/settings.local.json` (plugins, permissions; ignored) | `~/.codex/config.toml` |

Both tools' hooks have been seen to run (2026-10-31 to 11-06); no agreed check covers them.

Run the gate outside the Codex sandbox (`sandbox_permissions: "require_escalated"`) as a plain command
without an output redirect, which its saved approval rule does not match. A sandbox that refuses
sockets fails about 100 tests with `PermissionError`; those errors say nothing about the code.

Claude Code's Bash wraps `grep` in ugrep with `--ignore-files`, so `grep -r` from the repo root
silently skips the ignored `runs/` (measured 2026-11-06): name a path under `runs/` or use
`/usr/bin/grep -a`.
Claude Code's Write tool refuses a subagent's Markdown file whose name starts with report, summary,
findings or analysis ("Subagents should return findings as text, not write report files"; 6 of 9
audit agents on 2026-11-06, the other 3 wrote theirs through Bash), so a workflow prompt asks for the
result in its return value or schema.

Hooks must handle: exit code 1 does not block (a wrapper turns a `check.py`
failure into 2); Claude Code overrides a `Stop` hook after eight blocks in a row with no tool call between them
(so `stop_check.py` lets an unchanged failing tree through after one block); a Codex
`Stop` hook that exits 0 prints nothing or JSON, never plain text, and Codex loads project hooks
only from a trusted `.codex/`, each trusted once with `/hooks` ([Claude Code](https://code.claude.com/docs/en/hooks), [Codex](https://learn.chatgpt.com/docs/hooks)).
Hooks are "a useful guardrail, not a complete enforcement boundary" (OpenAI); games,
spending and ledgers stay guarded by refusals in the CLI. The Stop hook checks only the
checkout the session started in (`$CLAUDE_PROJECT_DIR`): commits made in a linked worktree
get no Stop-hook check, so run `check.py` there before each one (seen 2026-10-30).

Not building: Sonar's products, dashboards or coverage targets; repo-wide mutation testing;
spec frameworks such as Kiro; an Inspect port, a type-checker migration or an orchestration
framework; Anthropic's scale machinery. A new tool needs a gap we have seen, a named use and
a check that it helps.
