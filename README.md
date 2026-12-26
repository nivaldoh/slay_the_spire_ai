# Game agents: Slay the Spire & Total War: WARHAMMER III

Language models playing the original games: building a deck and choosing a path through
**Slay the Spire**, or commanding cavalry, spellcasters and entire armies in
**Total War: WARHAMMER III**. The games run on Windows; Python controllers in WSL read
public game state and send actions through mods. Every decision leaves a trace you can inspect.

The goal is to better understand AI models: how they perform, how they make decisions,
and how they compare with one another. This is why the project focuses on benchmarks
and evaluations. Games provide a visual, concrete way to pursue that goal, making model
decisions and their consequences easier to inspect
([owner direction, 2026-11-04](docs/owner-direction.md)).

In Slay the Spire, a bad choice can end a run an hour later. In WARHAMMER III, the battle
keeps moving while the model thinks. This project explores both: how agents plan, how
their interfaces help or hinder them, and what actually happens when their decisions
reach the game.

[![Recorded WH3 cavalry battle: unit positions, model orders and the age of its information](docs/images/wh3-replay.gif)](docs/twwarhammer3/reports.md)

*A recorded cavalry flank from the WH3 report, replayed at 4×. Blue circles are the
model's units; gold diamonds are the game AI. Outlines show the older positions the model
saw. Actual battles always run unpaused at 1×. [Still image](docs/images/wh3-replay.png)
· [Report guide](docs/twwarhammer3/reports.md)*

[WH3 benchmark](docs/twwarhammer3/benchmark.md) ·
[Slay the Spire full runs](docs/spire/fullrun/README.md) ·
[Current work](docs/state.md) · [Setup](#setup)

## Two games, two kinds of decisions

| | Slay the Spire 1 | Total War: WARHAMMER III |
| --- | --- | --- |
| Task | Complete Ironclad runs at Ascension 0 | Command custom battles against the game AI |
| Decisions | Cards, targets, potions, rewards, shops, events and map routes | Movement, attacks, formations, spells, abilities and supported battle objectives |
| Interface | Labeled legal choices through CommunicationMod | Structured observations and orders through a custom Lua mod |
| Time | Turn-based decisions with memory across a run | Continuous battle; observation-to-order delay is measured |
| Investigation | Which prompt and memory changes fix observed mistakes? | How often does a controller win a declared battle, and what explains its successes and failures? |

## Code structure

```mermaid
flowchart LR
    wh3["twwarhammer3/<br/>Battles, controllers and results"] -->|imports| shared["gameai/<br/>Windows processes, model calls and provenance"]
    spire["spire/<br/>Full runs, combat and training"] -->|imports| shared
```

Open the [code walkthrough and interview rehearsal](docs/code-structure.html) in a browser from a clone.
Follow one WH3 cavalry order through the code to the battle result. Expand the repository map to see which package owns each step.

## WARHAMMER III: watch the decisions unfold

The benchmark built so far is **one small Empire-versus-Empire Land Battle** against the game AI.
A coordination suite, a proposal in use, compares control methods and has been played without a
ranking. The next two scenarios, one simpler and one more complex, are still open. The engine decides the winner, including timer
endings; health, leadership, timing and cost explain performance. The
[definition](docs/twwarhammer3/benchmark.md) and [first version](docs/twwarhammer3/benchmark-initial.md) remain under review,
and no controller ranking is claimed. The figures below show earlier development studies
across cavalry, spellcasting, swarm, siege and reinforcement battles.

[![Six provisional WH3 scenarios, with terrain and starting army positions](docs/images/wh3-scenarios.png)](docs/twwarhammer3/benchmark.md#scenario-design)

Models can issue orders directly (`llm` / `llm_rules`), or act as an asynchronous
`commander` that assigns tasks to a scripted skill executor. Scripted baselines provide
reference points. Controllers can rotate over rematches of the same battle, and the
harness supports OpenAI, OpenRouter and Anthropic models as well as
[external Python controllers](docs/twwarhammer3/benchmark-run.md).

The **offline HTML report** is the best way to explore a saved experiment:

- **Replay the battle.** Scrub through recorded unit positions, routes, spells and
  objectives; jump between decisions and analyst notes.
- **Inspect a decision.** Read the model's exact message and reply, accepted or refused
  orders, and what moved while it waited. The “Model's view” overlay makes latency visible.
- **Compare behaviour.** See casualties, order patterns and army routes alongside outcomes,
  order age and API cost. Inspect game stills where recorded.

[![Three models on the cavalry scenario: soldier losses, accepted orders and army routes](docs/images/wh3-comparison.png)](docs/twwarhammer3/reports.md)

*Same scenario, different plans. Lines show soldiers lost; strips show accepted orders;
maps trace army movement. These are development results from the report snapshot of
16 October 2026. Settings are pooled where marked †, and prompts were developed on these
scenarios. The six candidates remain provisional. [Figure details and provenance](docs/twwarhammer3/reports.md#readme-visuals)*

The report opens locally with its replay data, figures and images embedded—no server
needed. The full report and raw runs are local artifacts, so a clone includes these
previews and the tooling. With the saved jobs available, rebuild the suite report with:

```bash
uv run python -m twwarhammer3 report --jobs-file configs/twwarhammer3/benchmark_jobs.json \
  --benchmark-plan runs/benchmark-initial-20261102/pilot-v5-r2.json \
  --benchmark-plan runs/benchmark-initial-20261102/model-v5.json \
  --output runs/twwarhammer3/reports/benchmark
# Open runs/twwarhammer3/reports/benchmark.html in a browser.
```

The main report retains the earlier annotated Sol cavalry flank alongside the current
Empire mirror results. Each scenario keeps its scoring; the earlier example stays until
a better replacement is agreed. [Open the report on Windows](docs/twwarhammer3/reports.md#main-report-and-retained-example).

**Battle checkpoints.** A running battle can be saved at any tick and restored exactly, as
often as needed: the battle is rebuilt from the game's own replay, checked tick by tick, and
handed back to live control at the saved moment ([how and what is verified](docs/twwarhammer3/checkpoints.md)).
This repository's copy is no longer maintained (since December 2026) and works only on game build 26403568.
The same tool is public for players and modders:
[wh3-battle-checkpoints](https://github.com/nivaldoh/wh3-battle-checkpoints).

The [WH3 execution map](docs/how-code-works.html) follows observations, orders and model calls through a recorded battle.

[![The map of the WH3 code: one box per part, teal dots moving along the links at their rates](docs/images/code-map.gif)](docs/how-code-works.html)

<a href="docs/how-code-works.html#methods"><img src="docs/images/code-methods.png" width="49%" alt="Basic vs GaP: when each control method asks a model, on one battle clock"></a>
<a href="docs/how-code-works.html#graph"><img src="docs/images/code-graph-replay.png" width="49%" alt="One graph battle replayed: each member's current step, the step lanes and the units' positions"></a>

*Left: when each control method asks a model. Basic asks at every decision (92 calls during a
335 s battle); in a graph (GaP) battle, models write the graphs before it and revise them after
(3 calls each), and none was asked during it (its optional target hints were unused). Right:
that graph battle replayed whole, with each member's current step lit. GitHub shows the page's
source: open `docs/how-code-works.html` in a browser from a clone.*

[How the mod works](docs/twwarhammer3/README.md#how-it-works) ·
[How the WH3 code works](docs/how-code-works.html) ·
[Battle checkpoints](docs/twwarhammer3/checkpoints.md) ·
[Benchmark design](docs/twwarhammer3/benchmark.md) ·
[Results and experiment log](docs/twwarhammer3/log.md) ·
[Trace exports for future training](docs/twwarhammer3/traces.md)

## Slay the Spire: a whole run of consequences

The model makes decisions from Neow's opening offer onward: what to play, what to buy,
which cards to take, when to rest, and which path to risk. It receives a public state
summary, labeled choices, recent decisions and its own persistent notes. Saved traces
show the choice, its stated reason, and the consequences on later floors.

The development loop starts with an observed mistake, changes one part of the prompt,
memory or interface, then compares another set of runs. **The furthest recorded run
reached Act 4, floor 54; no run has won yet.** The current v10 scaffolding still awaits a
completed evaluation: its one `gpt-6-luna` job was interrupted, and its 46 Qwen3.6 rows in
the results register (2026-10-17 and 2026-10-23) are three smoke runs and 43 data-collection
runs, which form no baseline.

Earlier work built a reproducible first-combat benchmark with scripted policies, PPO and
a local Qwen LoRA. The LoRA matched the heuristic's average remaining HP on a small
three-encounter development catalog; PPO changed its weights without improving play.
Those experiments are paused, and remote open-weight training is planned.

[Full-run loop and findings](docs/spire/fullrun/README.md) ·
[Run history](docs/spire/fullrun/log.md) ·
[First-combat experiments](docs/spire/first-combat/README.md) ·
[Open-weight plan](docs/spire/open-weight/README.md)

## What makes a run inspectable

- **Public information only.** Spire policies get legal choices and an unordered draw
  pile unless the game reveals its order; no seed or RNG state. WH3 policies see enemy
  units only while visible to their army, plus the roster shown before battle. Replay
  imagery and evaluation-only state never enter their prompts.
- **Results from the engine.** Wins, deaths, losses and draws come from the game.
  Infrastructure failures, invalid replies and interrupted jobs are recorded separately.
- **Reproducible evidence.** Jobs record source revision, configuration, game/mod pins,
  observations, actions and model usage. Recorded play requires a clean source scope and
  a fresh output directory.
- **Budgeted model calls.** Spend is recorded in append-only ledgers, with a worst-case
  reservation before each paid request. `--budget-usd` caps the selected ledger's total,
  including earlier jobs.

Shared transport, spend accounting, provenance and Windows process supervision live in
[`src/gameai/`](src/gameai/). Each game owns its interface and episode loop. Code layout
and contribution rules: [AGENTS.md](AGENTS.md). Evidence layout: [runs/README.md](runs/README.md).

## Setup

Running games requires **WSL, the installed Windows Steam games, and Windows Python 3.13
at `C:/Python313/python.exe`**. The repository pins game/mod versions and local install
paths; check the integration guides for [Spire](docs/spire/integration.md) and
[WH3](docs/twwarhammer3/integration.md). Game binaries, mod jars, saves and API keys are
not included. Offline tests and report generation do not launch a game.

See the [test guide](tests/README.md) for suite boundaries and commands, and the
[draft testing guidelines](docs/testing.md) for practices and reference projects.
The commands in this README need the `uv` package manager.

```bash
uv sync --locked
uv run --locked python scripts/check.py  # Ruff and the everyday offline tests
uv run python -m spire doctor         # read-only runtime check
uv run python -m twwarhammer3 doctor  # read-only runtime check
```

Spire uses the Steam Workshop versions of ModTheSpire, BaseMod and CommunicationMod.
WH3's Lua pack is built from this repository at launch; launching also installs a
persistent startup-video skip ([details and reversal](docs/twwarhammer3/README.md#commands)).
Run one game controller at a time across both games.

### Play a battle

Start with a scripted controller, which needs no API key:

```bash
uv run python -m twwarhammer3 play --policy attack_nearest --scenario kho5-dwf5 \
  --output runs/twwarhammer3/battle/example
uv run python -m twwarhammer3 digest runs/twwarhammer3/battle/example
uv run python -m twwarhammer3 report runs/twwarhammer3/battle/example \
  --output runs/twwarhammer3/reports/example
```

For a model controller, use `--policy llm_rules --model gpt-6-luna --effort low
--budget-usd 25` in place of `--policy attack_nearest`, with credentials configured below.
`--scenario random --seed 2` draws a map and both races and autogenerates the armies.
See the [WH3 commands](docs/twwarhammer3/README.md#commands) for rotations, live watching
and other scenarios. `uv run python -m twwarhammer3 scenario edit` opens a
[battle editor](docs/twwarhammer3/battle-editor.md) in the browser, for drawing a battle on the game's own map.

### Play a full run

Both games accept `OPENAI_API_KEY` or a key file named by `SPIRE_OPENAI_KEY_FILE`, and both
take `--provider openrouter` and `--provider anthropic`. The WH3 controller page covers
[OpenRouter](docs/twwarhammer3/controllers.md#openrouter) and
[Anthropic](docs/twwarhammer3/controllers.md#anthropic) credentials and models.

```bash
export SPIRE_OPENAI_KEY_FILE=~/.config/robocasa/openai_api_key
uv run python -m spire play --model gpt-6-luna --effort low --seed RUNDEV1 \
  --budget-usd 25 --output runs/fullrun/example
uv run python -m spire digest runs/fullrun/example
uv run python -m spire digest runs/fullrun/example/run-0000 --picks
```

The example budget is a ledger ceiling, not an extra $25 allowance. Each game keeps one
ledger per provider. Current runs, budgets and next experiments are tracked in
[docs/state.md](docs/state.md).
