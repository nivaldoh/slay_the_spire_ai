# Repository Guidelines

AI policies for original Windows games, run from WSL. Current work is Total War: WARHAMMER III (WH3).
Codex loads this file; Claude Code imports it through `CLAUDE.md`. Hard rules and routes only, at most
200 lines; details belong in the page they govern.

**Legacy (owner, 2026-12-26):** Slay the Spire (`src/spire`, `docs/spire`) and WH3 battle checkpoints
(`src/twwarhammer3/checkpoint`). Keep the code. Do not extend it, port it to a new game build, run its
live checks, or write status or questions about it. If a shared change breaks one of its offline
tests, make the smallest fix or skip the test and say so.

## Start a goal

- Read the goal's named file or handoff. Otherwise read [state.md](docs/state.md) (one short page),
  then the page it points to. [docs/README.md](docs/README.md) says where each task is explained.
- Check Git and the running processes before relying on a claim about a branch or job.
- Cloud work: [cloud.md](docs/cloud.md). Changes to behaviour start with a
  [card](docs/workflow.md#before-a-change-the-card): what should happen and how that is known.
- Before editing code, read the matching sections of [development.md](docs/development.md); before
  Spire or shared code that affects it, [docs/spire/AGENTS.md](docs/spire/AGENTS.md).
- Search [owner-direction.md](docs/owner-direction.md) by topic for what the owner has authorized.
  `docs/archive/` is history: search it for evidence, never for current rules.

## Verification (hard rule)

The owner's rule (2026-10-18): **if the owner has not explicitly discussed with the
assistant how to verify (repeatably test) whether a feature is correct, assume it might
have issues.** Be careful making claims about, or building on top of, unverified things.

- Passing tests, smoke runs and single battles are evidence, not verification. Say "unverified"
  without an agreed method. A summary never says more than its log entry.
- Propose a repeatable check when a feature matters; add it to [agreed-checks.md](docs/agreed-checks.md)
  only after the owner agrees. It holds only at revisions where it passed.
- For a bug, show that the new test fails before the fix. Try an important check on a plausible wrong
  version. Test what matters; add no slop tests.
- Before **every commit** run `uv run --locked python scripts/check.py`. Report what passed, failed and
  was skipped. Offline checks show nothing about a live battle or about strength.

## Judgement calls

The owner's rule (2026-10-23): agents execute; the owner decides. When you make or find a choice that
fixes what a benchmark measures, how something is verified or what comes next, and no owner direction
made it, mark it where it is made: `JUDGEMENT:` (or `JUDGEMENT?:` when unsure it counts), what was
chosen, who and when, and the alternative that would change results. A marker is not permission to
decide. Write "rests on JUDGEMENT <file> <name>" on anything built on it, and copy a marked value
nowhere without its marker. Only the owner removes or weakens one. Format:
[judgement.md](docs/judgement.md).

## Working habits

- Reduce the owner's attention and review work first, then bookkeeping and tokens.
- Write a fact once. A finished task gets one [log](docs/twwarhammer3/log.md) entry of at most 20 lines;
  `docs/state.md` (at most 800 words) changes only when what is running, next or waiting changes.
- Edit tracked files only in your own worktree and branch, never in the shared main checkout
  ([how](docs/workflow.md#several-sessions-at-once), owner 2026-11-02), and delete both once merged.
  Never link `.venv` or `runs/` between checkouts.
- Game jobs run from the main checkout (rests on JUDGEMENT? docs/workflow.md Worktree details). While
  one runs, commit or merge nothing there: a queue stops when HEAD moves and a play job stops when its
  source scope changes.
- Scratch, logs and task scripts go in ignored `runs/`, never the home root.
- Normal changes get the [reviewer](docs/workflow.md#agent-checks-and-the-reviewer). Use multi-agent
  workflows only for independent verification, the WH3 loop's review step, or when the owner asks.
- For benchmarks, evaluation, environments, tests and infrastructure, follow a well-known research repo
  and name its file in a comment or commit (owner, 2026-10-28; [references.md](docs/references.md)).
- When a game build differs from its pin, tell the owner; re-pin only with approval.
- When the owner is away, follow [autonomy.md](docs/autonomy.md).

<a id="architecture"></a>

## Evidence

- Never run two game controllers at once, even for different games. WH3 always runs unpaused at 1x,
  probes included (a restore may rebuild faster before handover). Only the owner may pause, while
  showing by hand that a battle can be won (2026-11-04).
- Keep hidden game state out of policies: friendly units in full, visible enemies and the custom-battle
  roster only; no `evaluation`, `final`, `setup`, replay frames or stills
  ([Architecture](docs/development.md#architecture)).
- `src/gameai` never imports a game package.
- Evidence stays out of Git ([runs/README.md](runs/README.md)). Never move or reset a ledger, and
  create one only on purpose; `--budget-usd` caps its total, earlier jobs included. The $50 OpenRouter
  allowance and the Anthropic key's $200 each cover both games.
- `play` appends to `docs/twwarhammer3/results.csv`: commit it with the log entry. Count infrastructure
  failures apart from losses.

## Commits and writing

Use concise imperative subjects. The owner authorizes commits and pushes to `main`. Never commit game
files, mod jars, game packs, saves, bulky trajectories, checkpoints, API keys or `*:Zone.Identifier`.

Write simply and concretely (owner, 2026-10-20): no inflated wording or unexplained terms. No punchlines
in public or owner-voiced text (2026-11-04): connected sentences, no tagline headings, closers for
effect or "X, not Y"; see `runs/portfolio/AGENTS.md`, Writing.
