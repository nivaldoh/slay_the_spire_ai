# WH3 benchmark reports

The [initial mirror benchmark](benchmark-initial.md) uses this existing visual report for
its maps, replays, decisions and scores. Its engine outcome and own-army condition replace
the legacy enemy-broken score for these battles. Historical scenarios keep their earlier
scores and presentation. Broader [Land Battle report requirements](benchmark.md#measurements)
remain separate from this first profile.

JUDGEMENT: Report notes — Codex, 2026-11-19. Ship the reader text beside the HTML assets.
Keeping it in repository config would require a second installed-resource lookup for wheel users.

## Main report and retained example

The main entry point is `runs/twwarhammer3/reports/benchmark.html`: the earlier suite plus
the current mirror plans, the communication development screen and model pilot, and the
first Alesia hold construction reading, with
their scenario definitions and scoring kept separate. The communication development
scenarios state that both muted controls won and the proposed construction prerequisite failed; they establish
no model comparison or communication benefit.
Owner, 2026-11-02: retain the earlier GPT Sol cavalry-flanking result until a better
replacement is agreed. Its recordings and previous reports were never removed; the
mirror-only page linked earlier simply did not include them.

The main report keeps the annotated Sol battle
`bench-c1-cavalry-ai11-02-20261015/episode-0000` selected in **Cavalry assault, stronger enemy**.
Choose **Play key moment** for **The guns break first**. This is the earlier scenario and
score, not a result on the new Empire mirror profile. Its original comparison battles
and other earlier scenarios remain available, so the selected win is not the whole result.
The curated selection/highlight notes remain unchanged. Rebuild with the [suite command](#suite-report)
below; keep this historical example when updating the main report until a replacement is agreed.

On Windows, open:
`\\wsl.localhost\Ubuntu\home\niv\repos\slay_the_spire_ai\runs\twwarhammer3\reports\benchmark.html`.
The dedicated historical cavalry report remains at `runs/twwarhammer3/reports/c1-cavalry-ai11.html`.

## Coordination suite

`benchmark report PLAN --also PLAN` writes `.html`, `.json` and `.txt`. Plans must share battle
versions. The page leads with who won each battle and a small picture of who controls what in each
method. Picking a battle states its question and a designer's suggested tactic, then shows every
method's army on one clock, one small map each. Two selected battles can be overlaid on a big map
(filled signs for one, outlined for the other) or shown side by side at the same scale, each
unit's path drawn.
Each contains its own responding enemy army: equal elapsed time does not mean equal tactical
states. The clock opens when the first of those battles ended, where
they have already diverged; Play starts from 0:00. "Watch the replay" opens one method's full
replay. Every other measure and battle sits behind "Every measure and every battle", under the
same method and scenario names.

One line above the small maps says that each shows its latest recorded second. A small map names a
time only when that is not so: before its recording starts, when its units and strength bar are
hidden, and after its end, when it holds the final sample. The two compared battles always name
their recorded sample time. No positions are
interpolated. The unchanged initial pair rests on JUDGEMENT? `suite.js` Initial pair.

Colour is the controller everywhere: pink for one model holding the whole army, blue, green and
violet for the infantry, guns and knights models or rule sets, grey for scripts alone, orange for
the enemy. Who controlled a unit comes from the battle's own partition record (`suite.owners`);
scripts inside "Model over scripts" are shown as the bar in its picture, since the model chooses
them. Units carry the replay's signs, over the same hills and blocked ground, and keep their size
on any screen; the sign says what a unit is, so a split army stays readable when colours overlap. A
filled sign on these maps marks one of the two compared battles; in the replay it marks melee. On a
phone the maps are taller and the results table scrolls sideways beside the scenario names. Paths
are per unit: an average over a kind would put an army split over two fronts where nobody stood.
The question, plan and "seen" lines are hand-written in `report_notes.json`: no controller sees
them. The map frame uses units still fighting, so a rout's run off the map does not shrink the
fight.
Large maps also show controller tags: `T1–T3` for the three models, `R1–R3` for the
written rule sets, `M` for one model, `M+` with tips, `C` for model over scripts, `S`
for scripts alone, and `Co`, `Ch` and `H` for the Concentrate, Charge nearest and Hold position
scripted arms. The named keys show each tag's meaning; select a key to highlight its
units and paths, then select it again to clear. The same tag follows a controller into
Watch, where a selected unit names its controller. Tags follow recorded ownership, not
unit kind or geographic wing. Overview maps retain colour without extra tag text.
Older reports are unchanged. Browser check:
`NODE_PATH=~/.cache/wh3-playwright/node_modules node tests/twwarhammer3/check_wh3_suite_browser.cjs
runs/twwarhammer3/reports/suite.html`. It checks what the page shows, not that the numbers are
right; it is proposed, not agreed. The first comparison:

```bash
uv run --locked python -m twwarhammer3 benchmark report runs/coord-suite-20261104/round-4.json \
  --also runs/coord-suite-20261104/round-5.json --also runs/coord-suite-20261104/round-6.json \
  --output runs/twwarhammer3/reports/suite
```

Open `runs/twwarhammer3/reports/suite.html`. On Windows:
`\\wsl.localhost\Ubuntu\home\niv\repos\slay_the_spire_ai\runs\twwarhammer3\reports\suite.html`.

The proposed comparison check also requires the companion JSON and original recording folders:
`NODE_PATH=~/.cache/wh3-playwright/node_modules node tests/twwarhammer3/check_wh3_suite_comparison_browser.cjs
runs/twwarhammer3/reports/suite.html runs/cooperation-reader-pass/browser`.
It checks recorded identities, positions and sample times against the cited raw rows, plus
shared scale, mode/pair switching and phone layout. It does not establish useful coordination;
display fidelity remains unverified under the owner's rule until a check is agreed.
Ownership check: `NODE_PATH=~/.cache/wh3-playwright/node_modules node
tests/twwarhammer3/check_wh3_owner_tags_browser.cjs runs/twwarhammer3/reports/suite.html
runs/ownership-indicators/browser`. It requires raw trace partitions and the companion JSON;
coverage rests on JUDGEMENT? Owner display coverage in that file. It is proposed, not agreed;
reader clarity still needs feedback.

## Cooperation evidence proposal

The offline animated figure `runs/cooperation-evidence/cooperation.html` illustrates the
[research proposal](benchmark-references.md#make-cooperation-inspectable-before-scoring-it):
select an actual agent, inspect its older view, and follow source observation → engine receipt
beside the recorded unit positions. Start/first melee/last sample buttons and the time slider
navigate the battle; coloured intervals select member calls. Hollow endpoints are empty
batches; calls without receipt remain visible. The example is the class team in
`coord-pincer--team--1`, selected to show ownership crossing geographic wings, not performance.

Open on Windows:
`\\wsl.localhost\Ubuntu\home\niv\repos\slay_the_spire_ai\runs\cooperation-evidence\cooperation.html`.
Build: `python runs/cooperation-evidence/build.py`. Template, JSON with source hashes, source
audit and independent checks live beside it. This is a reviewable sketch for the existing
report, not an adopted measure or another reporting system. Fidelity checks are proposed,
not agreed; useful coordination and cross-domain transfer remain unverified. The current suite
already colours actual owners; the figure's remaining proposal is each member's own source
clock and calls, which the existing replay's dispatcher-based decision view does not supply.

## Initial benchmark visuals

`benchmark report PLAN` writes the visual page alongside the original planned-attempt
JSON and text. To combine the free pilots and model screen in one standalone HTML file:

```bash
uv run --locked python -m twwarhammer3 report \
  --benchmark-plan runs/benchmark-initial-20261102/pilot-v5-r2.json \
  --benchmark-plan runs/benchmark-initial-20261102/model-v5.json \
  --output runs/twwarhammer3/reports/initial-benchmark
```

Open `runs/twwarhammer3/reports/initial-benchmark.html` locally. On Windows, paste
`\\wsl.localhost\Ubuntu\home\niv\repos\slay_the_spire_ai\runs\twwarhammer3\reports\initial-benchmark.html`
into File Explorer's address bar. The HTML, JSON and text companions live in the standard
WH3 reports folder; implementation/review scratch stays in `runs/benchmark-visual-20261102/`.
Each planned attempt
shows its engine outcome, first-ending condition, errors and raw per-unit score inputs;
its Watch button opens the existing map, timeline and decision viewer when a completed
matching recording exists. Missing/foreign evidence and never-started attempts remain
visible without invented outcomes. Combined plans retain separate, unambiguous identities.
Each plan is headed by its scenarios and controllers; its results come first, then its counts and
file name in small print. The page describes the condition score in one sentence there and gives
the exact rule once, in Method.
Different mirror profiles/test setups stay in separate scenario views, even alongside
historical core scenarios. Condition values are shown individually, without a controller
ranking or a legacy enemy-broken fallback. These choices follow the current benchmark
contract; its score weights still rest on JUDGEMENT `benchmark-implementation.md` Simple
condition score.

The ordinary `report JOB ...` command also shows mirror scores and replays. Supply plans
to establish planned/never-started counts and the complete error-event accounting; without
plans these counts are explicitly unavailable. Failed still captures remain evidence;
every mirror battle's successful automatic stills can be inspected in its replay. The
separate passive ending PNGs retained by the measurement review are not automatically
embedded. The page does not depend on any neighbouring evidence directory after generation.

The dedicated offline browser check recomputes conditions from raw unit records, checks
every completed attempt's score and replay link, desktop/phone layouts, JSON download,
the copied standalone file and never-started-plan visibility. It is proposed, not a newly
agreed verification method:

```bash
NODE_PATH=~/.cache/wh3-playwright/node_modules node \
  tests/twwarhammer3/check_wh3_benchmark_report_browser.cjs \
  runs/twwarhammer3/reports/initial-benchmark runs/benchmark-visual-20261102/browser
```

## Historical reports

`twwarhammer3 report` turns saved job directories into a text report, the collector's full
JSON and an HTML page that opens offline and holds its own CSS, scripts, evidence and
images. It runs no game and makes no API call. The page follows the owner's redesign brief
([WH3_report_redesign_guide_for_Codex.md](../archive/WH3_report_redesign_guide_for_Codex.md)): watch
the battle, understand the decisions, compare the results. The 2026-10-15 redesigns aim it
at an AI researcher who knows nothing about the game and has a minute to spare: a paper
report around one live replay, one score per commander rather than every attempt, three
numbered figures, latency on the map and beside each score, and bookkeeping in Run settings
and the JSON. The 2026-10-16 revision (the owner's report notes) shows only the core
scenarios and their completed battles, opens on a visual index of them, gives each model
one hue and replaces the plans maps with battle development. Statistics come from
`results/report.py` ([definitions](#what-the-current-code-reports)), the
replay from `results/replay.py`, the presentation from `results/report_html.py` and
`results/report_assets/`, curated text from `src/twwarhammer3/results/report_assets/report_notes.json`, and
frames and stills from `battle/capture.py` during play ([integration.md](integration.md)).

## README visuals

The [main README](../../README.md) embeds a compact snapshot of the local suite report,
captured on 2026-10-16 with offline Chromium. The source was
`runs/twwarhammer3/reports/benchmark.html` (SHA-256
`7bc06d4820dc5ece11ba3b4f56978a66b1e1bed7e3a3c59f42dd8f9a75be6e6b`),
showing 99 completed battles across six provisional core scenarios. These images are
historical illustrations, not a live leaderboard. No game or paid model call was run to
produce them.

- [Replay animation](../images/wh3-replay.gif) and [still](../images/wh3-replay.png):
  `bench-c1-cavalry-ai11-02-20261015/episode-0000`, gpt-6-sol / low, rules-only prompt.
  The clip samples the recorded battle from 166.2 to 229.2 s at one frame per battle
  second, displayed at four frames per second (4× replay). The still is its opening
  frame. The “Model's view” overlay is enabled. This winning battle was selected for
  its annotated flank; it is not a typical-result claim.
- [Scenario index](../images/wh3-scenarios.png): the report's six core cards, including
  their starting positions, terrain and miniature comparison bars.
- [Model comparison](../images/wh3-comparison.png): the cavalry scenario's Figure 2,
  with the three original panels arranged in one row for the README. Values and labels
  are unchanged. Loss curves and order strips use shared axes; route maps trace the
  centre of each army's units still fighting (thin per battle, thick for the mean).
  † marks pooled settings; these in-sample development results do not isolate model
  quality from prompt, harness and setting differences.

The captures use a 1200 × 620 browser viewport. To refresh them, rebuild the
[suite report](#suite-report) from its saved jobs, capture `#index`, `#plans` and
`#viewer`, and update the date and provenance here. Hide the map's hills first
(`.hills { display: none }`): pictures derived from game files stay out of git. The full
report, raw traces and intermediate capture frames stay under ignored `runs/`; only the small
README previews are committed.

## Pending report notes

The provider-support request (owner note 11) is complete:
[OpenRouter transport and model selection](controllers.md#openrouter), gateway/routing
metadata, readable model names, backend snapshots and limits in Run settings. GLM's
caster battles appear on the core page; Kimi's harder-siege trial remains in JSON/text
as a scenario variant. Step 5 Preview has two S1 launches in the suite report (2026-10-17:
a loss and a policy failure), in the JSON/text only because S1 is not core; its two chariot
losses (2026-10-18) are outside the report. The other implemented notes of 2026-10-16 are
described below.

Remaining presentation notes:

- The paper page has no dark colour scheme; the model hues have a light and a dark step
  (paper figures, dark map and run card). Not every pair of the seven hues separates under
  simulated colour blindness, so a model's name stands beside its marks and the index has a key.
- An ambush battle would show the generic flag icon until ambush battles get their own.
- Ability rings follow accepted ability orders; the recorder's `abilities[].active` flags
  are not drawn (they stay in the job's `replay.jsonl` and feed "what happened next").

## Suite report

The introduction labels the collection provisional. Scenario notes distinguish M1
findings from hypotheses; Kislev is described as reinforcement defence because the
evidence has not established a budgeting tradeoff. The six candidates remain displayed.

The canonical entry point is `runs/twwarhammer3/reports/benchmark.html`, with `.json`
and `.txt` companions. Rebuild it from the explicit, versioned historical selection and
the current mirror plans (run at the repository root):

```bash
uv run python -m twwarhammer3 report --jobs-file configs/twwarhammer3/benchmark_jobs.json \
  --benchmark-plan runs/benchmark-initial-20261102/pilot-v5-r2.json \
  --benchmark-plan runs/benchmark-initial-20261102/model-v5.json \
  --output runs/twwarhammer3/reports/benchmark
```

The selection retains the cavalry/G1/C1 and swarm evidence, specialist screens, battle-type
pilots and their failed/interrupted setup attempts. It excludes unrelated controller
tuning and presentation-camera probes. Add new jobs to that list as the suite grows;
never glob all local runs or select by outcome. The report JSON records every input job.
Existing scenario reports remain historical artifacts.

JUDGEMENT?: Construction display — Codex, 2026-11-12, under the standing whole-report request:
append the sole planned Alesia case-a hold and set its report-note `core_candidate` to show it.
Leaving it outside the page changes coverage; this controls presentation, not admission.
Its text records the single-launch premise issue and adopts no score, gate or comparison.

JUDGEMENT?: Recent development selection — Codex, 2026-11-10, under the owner's latest-runs request:
append all seven intermediate-C jobs and display their six variants through `core_candidate`.
Leaving them on a separate page changes coverage; the main page's coverage rests on this selection.

This selection does not admit the candidate or change a score, gate or benchmark definition.
The scenario text states the failed prerequisite and single-launch limits. The results
matrix keeps every scripted row in a scenario with no models, including on a page that
also contains historical model battles. The index retains its compact best-rule summary.
The offline browser regression takes the frozen screen list and checks its visible rows,
engine outcomes and embedded replays against the original records:

```bash
NODE_PATH=~/.cache/wh3-playwright/node_modules node tests/twwarhammer3/check_wh3_scripted_screen_browser.cjs \
  runs/twwarhammer3/reports/benchmark.html runs/comm-next-20261110/screen-report-jobs.json \
  runs/benchmark-window-20261110/browser
```

This is a proposed display check, with no agreed verification or performance claim.

JUDGEMENT?: Report job list — assistant, 2026-10-15 to 10-17 (flagged by Claude, 2026-10-28):
`benchmark_jobs.json` holds 140 jobs ending at b23; no chariot, Empire or starting-set job was
added. Which jobs belong changes every figure on the page.

JUDGEMENT?: Core set — assistant, 2026-10-16 under delegation (flagged by Claude, 2026-10-28):
the owner approved a compact core of distinct decision problems; which scenarios are core, and
the caster swap and Conquest demotion, are the assistant's. The whole page shows only these.

**The page shows the core scenarios** (`core_candidate: true` in the notes, one per
decision family, [scenario design](benchmark.md#scenario-design)) and only their
completed battles (an engine-reported win, loss or draw). Variants, historical pilots,
demoted scenarios (Conquest), diagnostic probes, setup failures and incomplete attempts
stay in the JSON and text and in the page's report download, not on the page, and their
replays are not embedded; the Method counts them in one line. A core scenario without a
completed battle is absent. A report whose notes mark no scenario as core (an ad hoc
report of other jobs, the synthetic demo) shows every scenario. Game modes come from
`report_html.MODES` (the game's custom battle types, sieges split by the player's role).
Historical pilots use their saved configuration's scenario name when their declaration
predates names. No current catalogue is substituted for historical setup. There is no
aggregate score across different armies or objectives.

The named calibration controllers, `CentralDefence`, `CoordinatedRush` and `CasterSkirmish`, are
shown as scripted **scenario diagnostics**, with their assumptions in Run settings.
Their completed battles and replays help inspect the proposed tactics; a scenario-aware
script is not a general model policy. Interface/mechanics probes remain omitted.

Run settings includes the reported backend model snapshots and the number of model
replies that failed validation, including retries and replies from which some orders
were recovered. This is separate from refused engine orders; the JSON retains the
reply rejection reasons. Unrecorded attempts are not counted as successful replies.

Progress is the share of the enemy's registered soldiers dead or out of the fight (fleeing,
shattered, leaving or undeployed) when the battle ended: `1 - active/registered` from the
evaluation, unknown when either is missing. A win breaks the whole army in attack
scenarios; a defence can win with less. Failures keep their last observed progress. The
run card adds own soldiers left and, where recorded, units still fighting, objective time
and supplies, builds and purchases; absent measures are left out, never shown as zero.

Each challenge's question and notes should explain its potential plays: the army's useful
advantages, its disadvantages and consequential choices available to the controller.
Use the replay to distinguish opportunities it recognized, exploited or missed, and label
untested tactical ideas as hypotheses. Scenarios with no credible room for playmaking
should be redesigned or dropped from the active collection; retain their historical
results and explain the decision. Difficulty and spectacle alone do not establish value.

Evaluator v2 adds whole-unit counters; historical counts remain unavailable. Alive routed
units remain survivors; active units exclude routing, shattered, leaving and undeployed
units. The subsidiary states can overlap. Objective time uses engine-tick integrals only;
old snapshot-voting shares are not relabelled as time. Evaluator and controller versions
are in Run settings alongside the source revision, test-setup (harness) version and game build.
Evaluation data stays in the report, outside policy inputs and replay exports.

The HTML embeds its assets and compressed replays and opens directly from disk without a server.
Share or copy that file; the JSON/text companions retain the full collector output. Each prompt
and reply is stored once: the page and its downloaded replay JSON leave out the raw request of
every attempt (the prompt again, the system prompt and the call's settings) and its raw output
(the reply again). Any reasoning text the provider returned in that output stays in the data as
the attempt's `reasoning`; the page does not show it. The job's `trace.jsonl` keeps both in full.
On 2026-12-26 this and the smaller stills took the main page from 137 to 56 MB, the suite page
from 25 to 8 MB and a page of three team battles from 25 to 6 MB. The browser check also opens a
copied file offline, switches every scenario from the index, checks the page's battle selection,
figures, measures, replays and ability rings, and checks desktop and phone layouts:

```bash
NODE_PATH=~/.cache/wh3-playwright/node_modules node tests/twwarhammer3/check_wh3_report_browser.cjs \
  runs/twwarhammer3/report-checks/benchmark --report runs/twwarhammer3/reports/benchmark
```

It checks the captains, their messages and the height left for the decision only when the page
opens on a team battle, so run it on a page of one such job too, with a commander (as in
`runs/comm-build-20261108/s3-relay-01`) and without (`s3-peer-01`).

Its screenshots include `desktop.png`, `phone.png`, `index.png`, `siege.png`,
`plans-siege.png`, `compare.png`, `suite.png` and `suite-phone.png`.

## Making a report

```bash
uv run python -m twwarhammer3 report runs/twwarhammer3/battle/JOB [JOB ...] \
  --output runs/twwarhammer3/reports/NAME
```

It prints the text report and writes `NAME.html`, `NAME.json` and `NAME.txt` (a stem:
`--output x.html` writes `x.html.html`). Pass every launch of a comparison: one job is one
instance, and paired intervals need several. Embedding stills needs Pillow (`uv sync
--locked`); without it nothing is written. Rebuild after editing the notes file. Share the
HTML file, not the evidence directory. Margin, throughput, the strict per-version groups,
paired intervals, detailed setup flags and statistical limitations remain in the text and
JSON. Failures and progress are also visible in the HTML.

Outside benchmark profiles, the text report lists completed timer endings as the fourth number
in `W/L/D/time` and shows their engine wins, losses and draws below the table. Its non-timer win
rate divides non-timer wins by all complete engine endings. Trials without a completed status
belong in Other, including interruptions during the final copy. Their saved ending cause remains
in the JSON. `stats` summarizes the statuses recorded in the register.

## The page

A paper page around one dark replay panel. Titles and prose use a book serif with lining
figures (Charter, Sitka or Cambria, Iowan, Noto Serif, Liberation Serif), labels and numbers
a sans (Bahnschrift or Segoe UI, the Apple system font, Roboto, Noto Sans, Ubuntu,
Liberation Sans); no fonts are embedded and no stack falls back to DejaVu. There are no
all-caps labels, badges, cards or middle-dot strings, and only Play carries an icon. Each model
has one fixed hue on every page (`HUES` in `report.js`, a light and a dark step; a model that is
not listed takes a hue no other model in the report uses), scripted rules are grey, the armies
keep their sky blue and orange, and a magenta ring marks an ordered ability on the map. Dek,
finding and scenario text share one measure (68ch). Plain words replace jargon: "rules-only
prompt" or "prompt with tactical tips", "test-setup version" (the harness fingerprint below),
"endless waves"; the reasoning effort is defined once, under Figure 1.

- **Masthead**: the title, one short paragraph on what the benchmark is and why it is
  small (battles take minutes of real time, so every scenario asks a different question),
  then the **scenario index**: one small dark map per scenario, cropped to its featured
  battle's starting positions (the units of the first frame) over the passability grid, its
  game-mode icon (land battle, siege defence, survival; a flag for other modes), short name
  (`short` in the notes) and a 4 px bar per model and one for the best rule on the scenario's
  scale, so the row itself compares. One line under the index names the bars. A thumbnail
  underlines its name on hover and focus; clicking opens the scenario and scrolls smoothly to the
  replay; the selected one is underlined. On a phone the index wraps to three columns.
  The finding stands beside the title on a wide screen and under the index on a narrow one:
  dates, battles and scenarios; the wins of each model, from its largest group of battles under
  one test setup, in every scenario where each model that played has at least three such
  battles ("gpt-6-sol won 1 of 6 cavalry assaults, 2 of 3 swarm assaults, …; gpt-6-luna won
  0, 0, 1 and 0", a later model's wins alone when its scenarios and battle counts match the
  first's, else named; scenarios nobody won close it: "Neither won any swarm defence or
  Kislev survival battle", with `noun` in the notes naming one battle); how many battles
  per model the other scenarios a model played have (a page model absent there counts 0),
  and how many have no model battle (scripted controls); how old the models' and the rules' views were when
  their orders landed; and that prompts were developed on these scenarios (in-sample),
  said only here.
- **The battle**: a short declarative heading (`heading` in the notes), then the replay
  panel with large scenario and battle selects (battles by commander, outcome first; on a
  phone only the battle select, as the index picks scenarios), "Play key moment (3:06)" and
  "Play full battle". At 1440 × 900 the map's top is on the first screen; the paragraph
  naming the game mode, the enemy AI's difficulty and the scenario's challenge follows the
  replay. The page opens on Figure 1's scenario, so the replay and Figure 1 show the same
  battle. Unless the reader prefers less motion, the replay opens on the key moment and
  plays it once, zoomed to the fight, when a quarter of the map is in view. The run card
  names the commander (its hue, model, then reasoning effort and prompt, or the scripted
  rule), the engine outcome with its duration, the commander's record here and the battle's
  score with its outcome ("score 92 in a lost battle") and measures; a curated pick adds
  that it was selected for its analyst notes, not as a typical result. The analyst notes
  follow as a row of numbered titles with their times, the playing one's sentence under
  them, labelled once as written after the battle with AI assistance. Then the two armies
  (open; unit codes as plain bold text) and up to four game stills.
- **Results**, **Figure 1**: the largest controlled comparison (the commanders shared by
  two launches of one test setup, in the most such launches; C1 today), one row per
  commander: its score as a bar in its hue on the shared 0–100 scale with a line from its
  worst to its best battle and, on model rows, a tick at the best scripted rule's score; its
  record ("won 1 of 6"), median order age and the mean API cost per completed battle. The
  caption names the mode, says "once per launch" only when that holds, names the enemy AI's
  difficulty and says that Figure 3 pools every completed battle in the scenario (so its
  numbers can differ). Its footnotes are the only place the page defines the scenario's
  variant, the score (for the kinds of battle on the page only), the reasoning effort, order
  age and cost. Under it, one line gives each model's total API spend over every attempt in
  the report's input, incomplete ones included. The section is left out when it would be empty, and
  the next one when the report has no model battles.
- **Same battle, different plans** (**Figure 2**), for the scenario in the replay: one
  panel per model (its settings pooled, † with what is pooled in its tooltip), two to a row,
  drawn at their width with labels of at least 12 px; scripted rules stay in Figures 1 and 3.
  On shared axes: the soldiers its army lost and the soldiers the enemy lost (only units its
  army saw, last count; a seen unit the roster marks dead loses all) over battle time, thin
  per battle and thick for the mean (`development` in the battle data, from the recorded
  frames), and strips of the orders the game accepted per 5 s by kind (move, attack,
  ability, build, reinforce, other), darker for more, with the mean count per battle. Where
  the models' routes part (some pair's mean positions at least 50 m apart at the median
  shared moment), each panel adds a map of its army's track in every battle and the mean in
  its hue (□ start, ● end) with the enemy where first seen; in the siege the routes overlap
  and the maps are left out. A panel opens the model's earliest battle here.
- **Every scenario** (**Figure 3**): a section per game mode with scenarios on the page,
  headed by its icon; per scenario, its armies by race and role ("9 Chaos Dwarf units
  defending against 16 Greenskin units"), a bar per model that played it (its mean score over its
  completed battles there, then its record) and a grey bar for the best scripted rule ("no
  scripted baseline yet" where none ran), on one 0–100 scale per section, or a seconds axis for
  survival. One line names the models that have not played it. A mirror battle lists its records
  and conditions instead of bars. The caption explains † once. A whole row opens
  its scenario; its name underlines on hover. On a phone the record sits under the bar.
- **Method**, one column: verbatim lines of one message (the first reply with orders that
  reports its previous delay, in the first scenario's featured battle), abridged by
  section, and its reply one order per line, with the size of the fixed system prompt;
  then what a model sees, real time, opponent and baselines, what counts as a scenario and
  one line on what is not shown (further battles and setup-only launches, kept in the JSON
  and text); Run settings, the report and replay JSON, and a link here.

**Score**: per completed battle, 100 for a win, else the share of the enemy's soldiers
dead, fleeing or otherwise out of the fight when it ended, in percent, in land battles and
siege defences (siege attacks and settlements score objective ownership time, conquest
and domination ticket progress, survival seconds survived); a commander's score is the
mean over its completed battles (battles without the measure are left out). Siege
defences scored ownership time until 2026-10-16, when lost defences scored 92–99 and the
score did not tell the commanders apart; the run card still shows the time each point
was held (key building and supply points by name), supplies left and builds. A
win is 100 even when a defender wins at the timer with the enemy largely intact. Printed
scores never round a loss up to 100 (a 99.8% loss reads 99). Battles that recorded
casualties only (older pilots, none of them on the page today) count the enemy killed,
not those who fled, a lower bound for those lost; Figure 3's caption says how many losses
when there are any.

A commander's figures hold all its battles (model, effort, prompt or scripted rule, added
age) in a scenario. When battles ran under different harnesses its name carries a † (the
tooltip says how many versions, a footnote explains it once), and Run settings names each
battle's. A harness fingerprint covers the source
files in the job's scope except presentation (`report*`, `replay.py`, `digest.py`,
`watch.py`, `stats.py`, the notes, the suite's job list and the scenario catalogue), the
scenario declaration
without its prose, the game build, interface track and timing, and whether the recorder or
stills ran; jobs without file hashes use their source revision. The collector's JSON and
text keep the strict groups that never pool across any of these. Diagnostic probes
(`terrain_probe`, `flight_probe`, `probe_abilities`, external test controllers) test
tooling, not commanding: they stay in the data and the JSON, not on the page.

Outcomes are always the engine's; a battle that reached the scenario's timer reads "at the
time limit", whatever its job recorded as `ended_by` (b8 recorded those as
`engine_result`). Enemy army broken is printed rounded down
below 100%, so a loss never reads as a win.

The footer opens **Run settings** for the battle in the viewer (scenario and its status,
commander and its timing in plain words, test-setup version, interface, recording and provenance;
collapsed, the declared brief and, for model runs only, the prompt the model received,
named by policy) and offers the report JSON and this replay JSON.

### The replay viewer

Map and moment panel stack below 1080 px; at 390 px nothing scrolls sideways and the map
starts within two screens, after the three-column index. The map draws the passability
grid (north up), over the hills when the game is installed, in a fixed frame where the fighting happened: the 5th to 95th percentile of
every recorded position of a unit neither fleeing nor destroyed and the units' starting
positions (those seen in the first 30 s), with a 50 m margin, so a unit straying far off does
not shrink the rest; "Show the whole map" frames the terrain. **Zoom to the fight** frames the
units in melee now and over the next 15 s, with a playing note's units that still stand, at
least 160 m across; it moves only when one of them leaves the frame or the frame is 1.8 times
wider than needed. "Play key moment" and the opening playback turn it on, "Play full battle"
turns it off.

The **hills** are the battle editor's shaded picture of the installed game's height data
(`engine/relief.py`), darkened so that the units stand out. `results/hills.py` places it by the
battlefield edge the battle recorded and leaves it out when that edge or the steep ground differs
from the battle's own terrain. A map with fewer than 10 steep cells has only its edge to compare.
The page holds one WebP picture per map (7 to 25 KB) and draws the recorded blocked cells over it.
The heights are the installed build's, which can be newer than the battle's. Without the game,
with game files it cannot read, or before `scenario edit` has fetched the table layout once, the
report says so on stderr and draws the grid alone; it downloads nothing itself. The pictures are
derived from game files, so a report that has them stays out of git.

A unit's marker is the battle editor's sign for what it is (`battle/editor_assets/units.js`, built
into the page), at one size at every zoom: in a box for the model's army, in a pointed frame for
the enemy, dashed while it flees and filled while it is recorded in melee (a dashed frame with a
paler fill for both at once), with a strength bar. The sign comes from the unit's `glyph` in the
notes or its recorded class; the map key names them all, and a unit with neither gets a round
marker or a diamond. The marker stands behind the unit's recorded place, so the front stays clear.
At that place a friendly unit has a
line across its facing, as long in metres as the width it was last ordered to form, with a
small pointer ahead. The ordered width is not the frontage the men take up (rests on JUDGEMENT?
`battle/setup.py` Formation readback). No enemy width is recorded, so an enemy has the pointer
alone. In a mirror battle the enemy's units are called "enemy Empire Knights 1".

In a team battle each captain (a member that commands its own units) has a number and a colour, on
its units and in the list beside the map. The colours differ from each other and from the enemy's
orange also when red-green colour blindness is simulated (smallest difference 13 in OKLab x100).
The list gives each captain's units and quotes the messages it last sent, word for word, with
their receivers and time. It says when a message was refused, was muted by the test or did not
arrive, and it never says that a message was read or followed. On desktop it takes at most 40% of
the side column and scrolls, so that the decision below it stays in view. During playback the
words change at most every 2 s. A dotted line from the sender's units to the receiver's marks a
delivered message for 6 s from its arrival; a commander without units has no line. The decision
panel names the captain whose reply it shows. The coordination suite's pages use their own tags
and colours for the same members.

The map also draws hollow last sightings of unseen enemies, 20 s trails and, faintly, the
waypoints a unit was ordered to and has not yet come within 30 m of, drawn from where it is.
Objectives are
small diamonds filled by their holder's colour (larger for victory points; name and holder
in the tooltip). A unit that a reply ordered to use an ability or spell, accepted by the
game, gets a magenta ring that fades over 5 s of battle time (static when paused), and its
line in the moment panel carries the same mark with the ability's name; a selected unit
adds its observed path, standing orders (numbered waypoints, attack rings, rejected steps
red) and a card with role, state, orders and base stats. Controls: 1×, 4× or 16× playback
(the battle ran at 1×), decision (←/→) and event ([ ]) steps, scrubber, timeline strip.

On desktop the replay panel is wider than the text column (up to 1640 px) and the map up to
the window's height less 150 px (at most 980 px). The analyst note's title on the map is
unboxed text. The controls row, under the map, holds Play (the one icon), the clock, Back
and Next for decisions and events, the replay speed, then the legend naming the two armies
("gpt-6-sol's army", "Game AI"), Zoom to the fight and **Model's view**, which outlines every
unit where it stood in the observation behind the latest reply that reached the game (for the asynchronous commander, the latest adopted plan's older
view), joined by a line to where the unit is now, with "Outlines: where units stood N s
ago" under the controls; live markers recede meanwhile. It is off until turned on. The
timeline labels its rows (notes, replies, events) and its lowest band is the same view
age, second by second, on a fixed 0–15 s scale with a dashed 5 s line. The waiting line
("Waiting 6.5 s for the model's next reply"; "Asking for..." at the moment of asking), plain
text, counts how long ago the model was asked. Unit labels ("KR1") appear for every unit only when at
most 12 markers are in the frame; otherwise only for the selected and hovered units and a
watched note's units. Labels that would overlap another are dropped, except the selected
unit's; the roster and tooltips name every unit.

The moment panel shows the latest decision applied by the replay time, never a reply
before it was applied ("Waiting for the model's next reply" until then): the stated
reason, quoted and attributed; the orders in plain words ("Lord: run 320 m north-west,
then attack Great Cannons in melee") or "orders refused by validation" (a reply with no
orders says so in its heading, whose tooltip adds that queued steps continue); then,
folded, up to six "what happened next" facts from the recorded frames with their causation
caveat. After the orders, one sentence says how old the information was when the game
accepted them, with the seen and accepted times and the reply's wall-clock time (for the
commander, its plan's age or the unit skills following it). Folds stay as the reader left
them from one decision to the next, and while playing only the waiting counter updates
between decisions, so the panel stays usable. In commander battles, the unit skills' ticks
show no explanation section and no waiting line, and neither "See what moved" control is
offered (Model's view shows the plan's view). Message, reply, timing detail
and cost stay collapsed. "See what moved while it waited" pins the reply: the ordered units,
their targets and every unit that moved 5 m or more, as outlines in the basis observation
and solid in the first frame after application, joined by straight lines. On wide screens
the panel is as tall as the map column and scrolls.

More than 1.5 × the sample interval past the last frame, the map says "No observation
recorded during this interval". A run without the 1 Hz recorder shows one notice instead:
positions update only when the controller observed the battle (about every N s). Its
sample interval is the median spacing of those observations (at least `observe_ms`), so
only unusually long gaps are flagged.

## Curated notes: `src/twwarhammer3/results/report_assets/report_notes.json`

Reader-facing text that is neither policy input nor recorded evidence. It is committed and
inside `twwarhammer3 play`'s source scope: editing it stops a running job, so draft it in
a worktree while one runs. Three maps:

- **`scenarios`**, by scenario name, in page order within each game mode (the first one
  opens the page): `title` names it, `heading` heads the page (short and declarative),
  `challenge` states the
  task and its real objective, `footnote` defines a variant once (under Figure 1), `short`
  names it in the masthead index, `noun` names one of its battles in the finding ("siege
  defence"), and `core_candidate: true` puts it on the page (the caster family's is
  `tze-caster-skv-assault` since 2026-10-16). The
  game mode comes from the declaration (`battle_type` and `attacker`). Only the core
  scenarios, the suite's and Cannae version 2 (the communication-structure report's) have an
  entry. Without one: the scenario's `family` or name and its declared `brief`.
- **`units`**, by unit type key: `name` is the game's onscreen name (checked against its
  English localisation), `short` the map label (numbered for duplicates), `role` a few
  words, `about` one sentence on how the unit differs, `glyph` one of `general`,
  `cavalry`, `missile_cavalry`, `infantry`, `polearm_infantry`, `missile_infantry`,
  `artillery`, `monster`, `unknown`, or another sign's name in `units.js` (`general` is drawn
  as the lord, both special kinds of infantry as infantry and missile). Every comparison in
  `about` must hold in the recorded
  base stats (`setup.unit_base_stats` in `result.json`), and every attribute (bonus
  against large, armour-piercing damage, fear immunity, firing on the move) in the game's
  database (`scripts/wh3_db.py`, [integration.md](integration.md#packs-and-loading)).
  Without an entry: the recorded name, initials as the label, role and glyph by class (the
  game records trolls, ogres and war beasts as infantry; a type key with `_mon_` corrects that).
- **`runs`**, by `<job directory name>/<episode>`: `selected: true` features the run;
  `highlights` are its analyst notes:

  | Field | Meaning |
  |---|---|
  | `time_ms` | the moment on the battle clock; for orders, their issue time (`applied_ms`), where the panel shows them |
  | `lead_in_s` | seconds of replay before it, to see the situation develop |
  | `end_ms` | where "Watch" pauses (null: it plays on; the caption lasts 20 s) |
  | `title`, `text` | a short title and one sentence on why the moment matters |
  | `units` | roster ids (`f1`..., `e1`...), shown as chips |
  | `kind` | `plan`, `maneuver`, `turning_point`, `trouble` or `outcome` |
  | `feature` | true for the moment "Play key moment" plays (else the first note, "Play note 1") |
  | `refs` | backing records (`trace.jsonl:LINE`, `replay.jsonl:LINE`), never printed |

Analyst notes are curated after reviewing the records and labelled so (the current ones
were drafted by agents, checked against the records by two independent reviewers, and
await the owner's review): a few
per featured battle (a plan, a maneuver, trouble or a recovery when the records show it,
the outcome), with no manufactured balance. Check every time, name, distance and
quotation against the lines in `refs` (`digest JOB/episode-NNNN --at SECONDS` helps);
state no cause that timing alone suggests; quote the model only as its stated reason.

**Featured run**, per scenario: a battle with `selected: true`; else the earliest completed
model battle by job start, then episode; else the first battle. The chronological rules
never look at outcomes. A curated selection may be chosen for its moments, so the run card
states the commander's record in the scenario beside it and that it is not a typical
result.

## Timing

- **Durations** come from each battle's `battle_ms`, the engine's battle clock
  (`battle_s` only where it is missing).
- **Order age** (Figure 1 and the finding): the battle-clock age of the observation behind
  each acknowledged batch of new orders when the game accepted it (`age_s` of replay
  decisions with orders), pooled over a commander's battles; the median is shown. For the
  asynchronous commander it is its plans' age at adoption (`plan_age_s`), since its
  executor's 0.3 s says nothing about the model.
- **View age** (the timeline's lowest band, Model's view): at each
  moment, how old the observation behind the latest applied reply is (empty replies
  included; a commander's plan view for the commander). It drops when a reply lands and
  grows by one second per second until the next (view and application times, battle
  clock). On a team page only members' replies count, each dated from the member's own state;
  the dispatcher's empty polls do not (owner, 2026-11-13: "Count member replies only
  (Recommended)"). Before that they counted as replies dated at the poll, so the band and the
  Model's view outlines read younger than the members' views. The collector's `order_age_median_s` (the median of per-battle medians) stays in
  the JSON. `visual-sol-low-20261015`: 4.2 s over 45 batches; 3.9 s over all 91 applied
  replies, empty ones included.
- **Per decision** (moment panel): that reply's observation age when applied (battle
  clock) and the model's reply time (`think_s`, wall clock; median 3.41 s in that battle).
- **Technical detail only**: provider processing, call minus provider and round trip
  minus reply; the two differences are wall-clock residuals, never called network time.

## Rules the page keeps

Owner decisions: no unit art from the game's packs; exact prompts included but collapsed;
scripted camera moves allowed during unattended jobs (2026-10-14); closer, low oblique
action views within the four-still cap, and the redesign brief, which keeps unrun
development candidates out of the report (2026-10-15). Honesty rules:
- positions come only from recorded frames, never interpolated; enemies only while
  visible to the player, then as timestamped last sightings;
- issued routes stay distinct from observed movement, and issued, queued, acknowledged,
  rejected and refused orders from each other; acknowledged is not carried out;
- no reply is shown before it was applied; unknown reads "not recorded", never zero;
- the model's words appear only as attributed quotations, analyst notes carry their
  label, "what happened next" makes no causal claim, and no model writes narration;
- stills are never policy input; synthetic evidence is labelled everywhere, never mixed.

## Recording and stills

`play --record-replay` (default on) makes the battle script write one frame of public unit
and army state per battle second, copied into the episode as `replay.jsonl`; it keeps its
own sighting memory and reads no hidden state. Cost (one off/on pair, 2026-10-15):
2.851 ms of CPU per frame, battle/wall clock ratios 0.998213 off and 0.997703 on, 1.56 MB
per 260 frames. Without it only `trace.jsonl`'s decision-basis observations remain.

`play --stills` adds readable unit names (`unit_names.json`) and up to four images per
battle (`stills.json`, `still-<battle>-<trigger>.png`): the opening (overhead), one early
action (visible opposing units closing within 100 m before observed melee, else incoming
fire or first melee), the first rout and the ending, 30 battle seconds apart except the
ending (an early action inside that spacing is deferred, keeping its trigger time). The
battle script moves only the camera; a controller thread grabs the screen through Windows
Python with Pillow, outside the order loop, in about 40-75 ms, and records a failure when
the game is not in the foreground. The report embeds them as WebP, at most 960 x 600 at quality
65, for each featured battle and the earliest completed battle of each commander in each
scenario; the rest stay as metadata. The page shows a still about 320 px wide, and 960 px wide
when it is opened. On 2026-12-26 five stills were compared side by side at 1200 px, and the
page's 139 stills measured as embedded: 1600 x 1000 at quality 78 with the earlier 256 KiB limit
took 39.9 MB, 1280 x 800 at 65 took 22.3 MB, 960 x 600 at 78 took 17.2 MB and at 65 13.1 MB. The
last is slightly softer: men, banners and menu text stay readable, the men counts on the unit
cards barely, and those are in the replay's data. A G1 replay payload is about 140-165 KB
compressed, nine fit well under 20 MiB (a test checks it), and a page of one launch with four
battles is about 0.9 MB.

## Synthetic demo and checks

```bash
uv run python tests/twwarhammer3/make_wh3_report_demo.py runs/twwarhammer3/reports/report-demo.html
```

writes a page from invented jobs through `report.collect`: Demo controllers A, B and C,
two launches each at 0, 6 and 10 s added age, with a time-limit loss, a repeated rematch,
a missing metric, a policy failure, a setup-only interruption, and one replay with a
rejected order and a refused batch. It is labelled SYNTHETIC DEMO in the page, the viewer
and every download, and is never benchmark evidence.

Tests: `uv run pytest tests/twwarhammer3`. The optional browser check needs Playwright
installed outside the project, once:

```bash
npm install --prefix ~/.cache/wh3-playwright playwright@1.61.1
~/.cache/wh3-playwright/node_modules/.bin/playwright install chromium
NODE_PATH=~/.cache/wh3-playwright/node_modules node tests/twwarhammer3/check_wh3_report_browser.cjs \
  OUTPUT_DIR runs/twwarhammer3/battle/JOB [JOB ...]
```

A team battle's job adds the captains' numbers, colours and quoted messages to what it checks.
With the three jobs of `visual-report` it builds `recorded.{html,json,txt}`, `demo.html`
and `pair.html` in OUTPUT_DIR (outside the evidence directories), checks all three offline
in headless Chromium against the collector's JSON and the generator's invented values, and
leaves screenshots there.

## Known limits

- Stills are not registered to world coordinates. The map's hills are a picture: slopes,
  water and buildings that stop units show only as the recorded blocked cells.
- Routes and target rings show submissions and acknowledgements, not execution.
- Without the recorder (the G1 jobs) positions update only at the controller's
  observations (about every 5 s in the G1 Sol battle), so "what happened next" rests on
  sparse samples; its distances add straight lines between them.
- The records hold no unit attributes. The cavalry-assault roster's attribute claims were
  checked in the game's database on 2026-10-15; other rosters need the same check before
  their notes describe attributes.
- Analyst notes exist only for runs in the notes file; the owner has not reviewed them yet.
- A capture fails when another window is in the foreground or Windows Python lacks Pillow.

## Battle C version 2 arms on the page

A composed controller on a scenario with a `communication` declaration of version 2 is a compared
method, named by its arm: Peer captains, Relay commander, Overview commander, No links, Muted peers
or Muted overview. Model teams and scripted teams of one arm get separate rows (the detail names the
member model or the scripted classes). Version 1 model teams and delivery probes stay
diagnostic, off the page. Silent teams whose members are all `ThinkingRush` or all
`CentralConcentration` are scripted controls, with separate rows and replays; the channel
version must not hide those conditions from a construction screen. A page containing only
scripted non-benchmark battles identifies itself as scripted development evidence. Its
results matrix keeps every scripted row, including both silent controls; the compact index
keeps its best-rule summary. Reports with model rows retain the existing model/best-rule
comparison.
See [communication-structure.md](communication-structure.md).

## Communication follow-up report

`runs/comm-next-20261110/screen-report.{html,json,txt}` retains the seven scripted
intermediate-force launches of 2026-11-10, at source `9d84cf3`. The [track page](communication-structure.md#intermediate-force-development-results)
records the failed proposed gate and the limits of these single runs. The same seven jobs
now also appear on the main benchmark page beside its retained historical example. The
dedicated report remains available. Rebuild it from the exact job list:

```bash
uv run python -m twwarhammer3 report --jobs-file runs/comm-next-20261110/screen-report-jobs.json --output runs/comm-next-20261110/screen-report
```

JUDGEMENT?: Pilot display selection — Codex, 2026-11-11: `benchmark_jobs.json` appends
every launched attempt from the frozen exploratory P/R/O pilot. Keeping a separate
page changes coverage; this selection admits no scenario, score or architecture ranking.

The 2026-11-11 model pilot uses the existing intermediate-C candidate and keeps the
scripted screen alongside its model rows. Its frozen plan, every planned attempt,
raw readings and independent recounts are under `runs/benchmark-progress-20261111/`.
The historical scripted screen's failed proposed prerequisite remains visible. The
pilot establishes no architecture ranking or communication benefit.

The task-local display check opens each of the seven original scripted conditions
and six model attempts, compares native outcomes, and downloads each replay to match
its portable instance, episode and timestamps to the original manifest/result. It
also checks typed controller rows and desktop/phone layout:

```bash
NODE_PATH=~/.cache/wh3-playwright/node_modules node runs/benchmark-progress-20261111/check-pilot-browser.cjs \
  runs/twwarhammer3/reports/benchmark.html runs/comm-next-20261110/screen-report-jobs.json \
  runs/benchmark-progress-20261111/pilot-model-jobs.json runs/benchmark-progress-20261111/browser-final
```

This checks the recorded display and exports; the method has no verification agreement.

## Saved reports

Under `runs/twwarhammer3/reports/` (local, not in Git), read from each JSON's `jobs`:

| Artifact | Jobs under `runs/twwarhammer3/` |
|---|---|
| `field-report.{html,json,txt}`, `g1-cavalry.{json,txt}`, `g1-cavalry-admission.json` | `battle/bench-g1-cavalry-ai10-01-20261014`, `battle/bench-g1-cavalry-ai11-01-20261014` |
| `g1-cavalry-ai10-01.{json,txt}` | `battle/bench-g1-cavalry-ai10-01-20261014` |
| `cavalry-assault.{html,json,txt}` | the redesigned page: `battle/visual-sol-low-20261015` and the two G1 jobs |
| `c1-cavalry-ai11.{html,json,txt}` | All six C1 launches: `battle/bench-c1-cavalry-ai11-0{1,2,3,4,5,6}-20261015` |
| `swarm-screens.{html,json,txt}` | `battle/bench-b10-screen-skv-swarm-r2-20261015`, `battle/bench-b10-screen-dwf-line-20261015`, and the setup-only first attempt |
| `visual-report.{html,json,txt}` | `battle/visual-sol-low-20261015` and the two G1 jobs |
| `visual-report-g1.{html,json}` | the two G1 jobs |
| `close-camera.{html,json,txt}`, `close-camera.png` | `visual-probes/close-imagery-r2-20261015` |
| `close-camera-first.{html,json,txt}` | `visual-probes/close-imagery-20261015` |
| `field-report-demo.html`, `visual-report-demo.html` | synthetic (the deleted fixture; `make-wh3-replay-demo.py` beside them) |
| `bench-b*.{json,txt,md}` | the b1-b9 screens and audits named in [log.md](log.md) |
| `visual-browser/` | browser check screenshots and exports |
| `comm-structure-20261108.{html,json,txt}` | the communication-structure night: the stage-3 pilot, witness development and stage-2 jobs under `runs/comm-build-20261108/` (paths outside `runs/twwarhammer3/`); its 26 jobs are listed in `runs/comm-build-20261108/report-build2.log`; the rebuild command is not in that folder |

All but `cavalry-assault`, `c1-cavalry-ai11` and `swarm-screens` predate the 2026-10-15 redesign: their HTML is the old page (verdict, margin chart,
evidence and definitions, unrun placeholders), and their JSON lacks `order_age_median_s`,
`battle_ms` and the jobs' `created_at`. Rebuilding one from the jobs listed overwrites it
unless given another stem.

## What the current code reports

This is what `battle/play.py` and `results/report.py` do today, not the new score. The report and the card code (deleted on 2026-11-15) disagreed on timer wins and failed trials; the [audit](../archive/2026-10/log.md#wh3-evaluations-and-tests-2026-10-23) lists the differences. Use the definition's [outcome table](benchmark.md#outcome-and-score) only after its evaluator is built and checked.

Trial statuses (`battle/play.py`):
- `won`, `lost`, `draw`: the engine's result, the only gameplay outcomes. `ended_by` is `time_limit` when the countdown ran out (inferred from the last ticked deadline; see [integration.md](integration.md)). The report shows `time_limit` and keeps the engine result, so a defender's timer win isn't hidden.
- `truncated` (episode wall cap), `policy_failure` (the controller failed for good, or failed to build or close), `budget_exhausted` (the job's ledger cap or its safety stop, or the account's key or credit: HTTP 401/402), `infrastructure_failure`, `unsupported_or_invalid` (a protocol or setup check failed) and `interrupted` (operator stop).

Every started trial goes into `result.json`, the manifest and the register. Any ending other than an engine result stops the job, leaving unplayed controllers unpaired. Show planned, started and scored counts per controller, with the reason each missing partner is missing, and don't discard a failure to balance pairs. Comparing only complete pairs keeps the battles both controllers finished, which can favour easier ones. If that blocks the planned comparison, stop it or freeze a new set with one controller per launch, interleaved over time; don't keep replacing only the incomplete pairs.

`results/report.py` groups evidence by resolved scenario, source revision, game build, track, recorder and imagery settings, observe/tick/interval, model and effort, and never pools groups. For each group it computes:
- outcomes per controller and added age: valid trials (engine results) over started ones, with the failures listed;
- the non-timer win rate (non-timer wins over all valid trials) with a 95% Wilson interval, withheld when a controller has repeats within one launch;
- the active-strength margin: own men neither routing nor shattered over own starting men, minus the same for the enemy, from hidden totals. Reinforcements and summons join the denominator, and unit value isn't weighted (the register's `own_left` and `enemy_left` count routing men as alive);
- paired differences: for each pair of controllers, the margin difference per launch (rematch repeats averaged within it), a Student-t 95% interval over launches, an approximate 80%-power detectable difference, the unpaired launches, and the result without launches whose starts were flagged;
- per trial: order age at application (non-empty batches), snapshot age at decision, plan age, model call seconds and provider processing time, returned model names, decisions per battle second, refusals by validation or engine code, protected-unit survival, objective shares held (integrated on engine ticks), supplies left, accepted builds and reinforcements by type, tokens, USD, wall seconds and clock ratio;
- per controller, the median of its trials' median order ages; the HTML pools order batches (adopted plans, for `commander`) to show its typical delay;
- throughput: valid trials per job wall hour, counting setup, resets and failed jobs.

The text and JSON reports end with the limitations from `report.collect`. The HTML page shows outcomes, the typical order delay and the cost per battle, and leaves the margin, paired differences and limitations to those files ([reports.md](reports.md)). The report's engine-completed rate and the old tactic-card rate use different denominators; neither is the new score. Other battle types need their own declared objectives; a point-capture objective shouldn't require destroying the enemy.
