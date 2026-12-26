# WH3 benchmark implementation

Current planning direction, 2026-11-04: [two scenarios developed sequentially](scenario-guidelines.md#first-two-scenarios),
tentative owner-manual wins with owner-only pause, and [tactic-judge research](tactic-judges.md).
Concrete setups, validation and ranking rules remain open. This updates the next-work plan;
the earlier phases and implemented mirror below retain their history. No implementation or
evaluation is scheduled by the new reply.

How we get from the [definition](benchmark.md) to a working benchmark: the phases, the open questions, the checks, what the code does today, and the earlier plans. This page changes as the work moves; the definition should not. Status on 2026-10-23: planning only. The owner asked for the definition and plan, not for code changes, game runs or spending.

Update, 2026-10-28: health and morale are the owner's tentative primary measures. The
intended scope includes Siege, Survival, Ambush and Conquest as well as Land; other types
await confirmation. The phases below remain the earlier Land proposal. Mode order,
profiles, scoring and correctness checks need later discussion; the interview need not
be settled now. No new run is scheduled by this update.

## Owner directions 2026-11-01

The [2026-11-02 follow-up](#first-version-follow-up-2026-11-02) narrows these earlier
directions. Its single Empire mirror battle replaces the earlier starter proposal.

**Plan update only; no implementation yet.** These replies address the five areas in
the remaining-decisions summary, not questions 1–5 of the older interview below.
“Probably” remains tentative; the detailed questions are narrowed where answered,
not all settled.

| Area | Owner's direction | Details still open |
|---|---|---|
| Battle score | Tentatively score mostly on unit health: a healthier army scores better. Lower morale reduces the score, with routed units penalised more strongly | Health aggregation and unit weighting; when to measure; own versus enemy condition; morale/routing penalty size; recovered routs, healing, barriers and summons; relationship to the engine winner |
| Battle conditions | Research later | Armies, loadouts, deployment, map, role, opponent settings and mode-specific objectives remain candidates |
| Comparison conditions | Owner will examine the options and think further later | Models versus whole controllers, knowledge, helpers and resource limits remain deferred |
| Failures and repetition | Tentatively count failures separately as errors, instead of awarding a partial battle score | Error categories, denominator and retry/replacement rules; repeat counts, reserved variants and uncertainty remain open. This reply did not select a sampling plan |
| Measurement correctness | Use a related benchmark as the initial method reference, then adjust the method and details as the work develops | Which reference and which parts to adopt; WH3-specific measurement checks and tolerances |

For the reference choice, use the existing [BEHAVIOR, CARLA and SMACv2 profiles](benchmark-references.md)
as the researched candidates. None is selected by this update. A borrowed evaluation
procedure still needs checks against WH3's own health, morale, outcomes and live clock;
an external benchmark's results do not validate our recorder.

The error direction concerns a separate error count and no partial battle score for failed
attempts. It does not yet decide whether errors enter a comparison denominator, how the
earlier agreed forfeit convention changes, or when to replace an attempt. Reconcile those
points before evaluator work. Keep a known engine result when an error occurs after the
ending, and keep transient errors alongside the eventual result when play continues,
under the existing agreed rules in the [outcome table](benchmark.md#outcome-and-score).

Next planning work, when resumed: research battle conditions and a suitable benchmark
method, receive the owner's comparison choices, then specify the remaining score and
error details. The phases below describe later work; this update starts no implementation,
measurement probe, pilot or paid comparison. Historical results and agreed checks stay intact.

## First version follow-up 2026-11-02

Implementation now authorized by the owner's subsequent request: "Implement the initial
version ... Use a cheap model from the Anthropic API. Keep this initial version simple."
The [initial runbook](benchmark-initial.md) gives the implementation, commands and limits.
The planning-only paragraphs below record the earlier scope; they no longer prohibit
this requested implementation/pilot. Existing JUDGEMENT defaults remain marked.

Status, 2026-11-02: initial implementation and recording/arithmetic check completed at
`b1136e8`, profile version5. Three free scripts and five Haiku attempts completed; all
lost. Health is read from the game API. The [first screen and limits](benchmark-initial.md#first-screen-2026-11-02)
include errors, estimated timeout billing and the unverified winnability/strength limits.

Planning only. The owner supplied enough direction for a small first implementation,
with documented starting choices that can change later. No code, scenario, game run or
paid comparison is authorized by this discussion. The older interview is a catalogue of
later questions, not a requirement to answer all 32 before building this version.

Owner decisions: use health at the tactical-unit level (a regiment's health bar, not each
soldier); simple calculations; engine wins above losses; one Empire mirror battle with
three melee and one ranged unit on both sides, plus our cavalry versus a weaker
non-cavalry unit; reasonable documented public inputs and limits; no retries. Other
battles and more elaborate calculations can wait. Defaults below are Codex's proposals
under that delegation, not owner-selected values or verified measurements.

JUDGEMENT: Mirror profile — Codex, 2026-11-02: start with the roster and settings below.
Different infantry, role, map or difficulty changes the cavalry opportunity;
the first development battle rests on this profile, whose advantage is unverified.

- Our army: three Swordsmen, one Crossbowmen and one Empire Knights unit. Enemy (version5,
  owner below): six Swordsmen and one Great Cannon. No lords, heroes,
  spells, summons or reinforcements.
- Owner, 2026-11-02, after the `hold` pilot stood 20 minutes with neither army moving
  (we attacked, so the AI defended): "We should give the opponent an artillery then", then
  chose "Cannon and AI attacks" from the offered options. Version3: a Great Cannon (450 m
  range) replaces the enemy's fourth Swordsmen, and the enemy attacks. Earlier versions'
  pilots stay attributed to their frozen profiles.
- Later owner confirmation in the implementation thread, 2026-11-02: "Use that roster
  and role", answering the explicit proposal to replace enemy Crossbowmen with a Great
  Cannon, keep four enemy Swordsmen and make the enemy attack our unchanged army. Version4
  supersedes the version3 composition above; old plans/results keep their original profiles.
- Later owner direction, 2026-11-02: "We should add 2 swordsmen to the enemy side to
  make it more challenging." Version5 adds two to version4: six enemy Swordsmen plus
  Great Cannon, same attacking role and unchanged friendly army. A harder intended task
  is not a measured difficulty or balance claim.
- Taurox map, enemy attacks (version3; we attacked in versions 1-2), normal AI, stats
  modifier 1.0, rank zero, large unit size (0.75), realism off, 1200 battle-second timer, unpaused 1x. Explicit custom funds 6000
  cap recruitment, not army strength. Use the existing automatic deployment and record
  the realised start; matching settings do not promise identical starts across launches.
- Owner follow-up, 2026-11-02: "Allow and record enemy AI toggles". For
  `scenarios.json` (now `scenarios/mirror.json`) `emp-mirror-cavalry-v1` scenario_version2, set fire-at-will on for our
  ranged units, skirmish and guard off for our army; record both armies' supported toggles.
  The original both-armies-off proposal failed three setup pilots and is superseded by
  this owner choice. Leave enemy control with the built-in AI. Check lobby/initial state before
  scoring. No formation tuning or prescribed cavalry manoeuvre in the task prompt.
  The intended *small* advantage needs a pilot; unit counts alone do not establish it.

JUDGEMENT: Simple condition score — Codex, 2026-11-02: outcome first, own final health second,
with equal unit weights and state factors below. Enemy damage, cost weights or time averages
could reverse ties; this first score measures preservation, not total combat strength.

Rank individual completed battles by win, draw, loss, then by own army condition within
the same outcome. At the first engine ending, average the five original units' health
fractions multiplied by: 1 normally, 0.8 if wavering, 0.5 if routing, 0 if shattered,
confirmed dead or confirmed to have left the field. Apply only the strongest penalty;
multiply the average by 100. A rallied unit uses its current state, with no lasting rout
penalty. This uses existing health precision and flags, not numeric leadership or entity
HP. Retain the raw values. A missing/failed read makes the condition score unavailable,
not zero; the known engine outcome remains valid. No hidden-enemy histories are needed
for this first score. An absent record alone does not establish death or departure.

JUDGEMENT: Starter limits and inputs — Codex, 2026-11-02: retain the current public interface
and use the bounds below for initial model screens. More knowledge or compute changes the
comparison; these limits apply to a complete controller, including all its model members.

Use the current visibility-filtered structured state and public lobby roster, with the
order documentation and identical supplied game facts for compared controllers. Private
evaluation/setup data, replays and screenshots stay outside policy inputs. Record the
prompt, memory, helpers, model, effort and provider; initially compare frozen complete
controllers, not intrinsic model knowledge. Preserve the existing 16000-token response
cap; propose 60 seconds per decision call, 200 calls and $2 per battle across all members.
No added observation delay or fixed wait between decisions. Retain the existing 900 s
setup and 1320 s battle wall caps; score the engine timer ending, not a wall-cap stop.
These per-battle model limits need implementation; paid jobs still need a named ledger
cap within the shared allowances, and separately declared pre-battle preparation costs.

JUDGEMENT: No-retry scope and accounting — Codex, 2026-11-02: interpret "No retries" as no
replacement battles, transport resends or model repair calls. A battle-only interpretation
would allow more model attempts; error counts and cost depend on this interpretation.

Every planned attempt keeps its place in the report. A failed decision sends no orders;
a later decision from new state is ordinary continued play, not a resend or repair.
Record that error even if the battle finishes. Terminal failures without an engine ending
get no condition score or invented loss. Preserve endings followed by cleanup errors.
Show wins/draws/losses over engine-completed attempts, completion over planned attempts,
and error counts/categories alongside both; show never-started attempts too. No automatic
replacement or aggregate ranking that hides incomplete attempts. Current model code has
transport, failed-response and invalid-reply retries; all must be disabled for this profile.

JUDGEMENT: Starter repetition — Codex, 2026-11-02: one free pilot per existing simple script,
then five planned attempts per selected controller for an exploratory screen. Larger samples
change precision and cost; these counts establish neither reliable ranking nor generalisation.

Pilot with hold, walk-nearest and run-nearest: three fresh launches, one battle each in
the declared role. Stop on setup or measurement failure. For a later model screen, freeze
controllers and interleave five fresh launches per controller; no replacements. Show raw
counts and condition values. This is one development battle; no held-out claim. Select
models and a total budget before scheduling that screen. Keep pilot failures visible if
a fix leads to a newly versioned pilot.

JUDGEMENT: Minimal correctness check — Codex, 2026-11-02: propose the concrete check below.
An offline-only check cannot establish agreement with the game; exact live cases still
need the owner's agreement before this can be entered in agreed-checks.md.

"Correctness" means that the recorder and arithmetic describe the battle the game ran:
check both rosters/settings at the start; compare timestamped health bars and wavering,
routing and recovery flags with the UI/independent engine evidence; match the engine
ending; hand-recompute the simple score and failure counts from saved records. Check
that changing private data cannot change policy inputs. Use missing-read and routing-as-
death examples to make sure the check catches those mistakes, and count requests to
detect an accidental retry. Agree cases and health-display tolerance before the live
check. This establishes measurement correctness, not controller strength or a proven
cavalry advantage. Existing reference profiles can inform implementation without another
broad research phase; no external benchmark's pass verifies our WH3 measurements.

Owner follow-up, 2026-11-02: do not rely on screenshots to check unit health; get the
values from the game, extending the mod if needed. This withdraws the screenshot health
and one-percentage-point step agreed earlier. The existing mod already reads
[`unit:unary_hitpoints()`](https://chadvandy.github.io/tw_modding_resources/WH3/battle/battle_unit.html#function:unit:unary_hitpoints),
the engine's current regiment HP divided by its initial HP. It records two-decimal health,
headcount and state at the first ending. Check the API binding, unit identity, missing-read
handling and first-ending serialization; independently recompute from those unit records.
Saved UI stills may check rosters/settings/ending, and never supply health to the score.
No numeric-tooltip or desktop-input step is required.

## Milestones

The first milestone is a working evaluation of the single mirror battle above, with a
checked report and commands anyone can rerun. A reusable release also freezes reference
controllers, makes evidence accessible, lists its limits, and records an independent
recount and rerun. A pilot alone gives neither a reliable win rate nor results on other
armies or maps. The earlier two-role milestone is deferred.

## Phases

Each phase ends with something the owner can review. A new correctness check needs the owner's agreement.
The table and marked pilot size below preserve the older two-role proposal; for the first
version, use the single profile, end-state score and pilot above. Full private histories,
a reserved map and answers to the whole interview are not first-version prerequisites.

| Phase | Work | Done when |
|---|---|---|
| 1. Settle the battle | The owner answers the [interview](#owner-interview-one-land-battle); review the marked roster, settings, roles, score and comparison; settle the outcome edge cases and the measurement and check definitions | One resolved battle profile and outcome table, with no inherited settings or unnamed exclusions |
| 2. Check what can be measured | Read representative existing battles; draft an example report with the missing fields marked; probe only the missing engine readbacks, with free scripts | Comparing the game UI with the engine readings shows which health, leadership and state histories can actually be recorded |
| 3. Build the minimum | Version the evaluator; record the agreed histories; use one outcome calculation in every benchmark reader; align the scenario text and prompt with the definition | Focused regressions and the agreed live checks pass at recorded sources; c1 and the raw results are unchanged |
| 4. Free pilot | Run the battle in both roles with the simple scripts; check setup, endings, the clock, recordings and cleanup | Complete evidence and a recounted report; no win-rate claim |
| 5. Compare frozen controllers | Fix the contrast, sample plan and budget; collect and report every planned battle; play the reserved map only after freezing | Counts, uncertainty, timing, cost and replay examples answer the question, or show that it can't be answered yet |
| 6. Make it reusable | Commands, configuration, versions and accessible non-proprietary evidence; someone else recounts and follows the runbook | A recorded recount and rerun on the supported installation; other machines remain untested |

JUDGEMENT: Pilot size — Codex, 2026-10-23: propose one fresh launch for each of the three
simple scripts in each role, six battles total. More repeats add rate evidence and cost;
this bounded pilot establishes feasibility only and stops on a setup/measurement fault.

The pilot rests on JUDGEMENT `benchmark.md` Starter settings and Role coverage, and on Pilot size above. Its exact commands and time cap come after those choices and after the checks are agreed. Phases 2 and 4 need no model calls. A paid study needs its own ledger budget; the old chariot and Empire estimates don't authorize one.

Build on what exists: the mod and mailbox, the play loop, the reports and the outside-controller boundary. Before new jobs, remove the contact-only objective from the new scenario and its prompt, and make every benchmark view use the new evaluator. Today's `scoring: contact` and report denominators don't implement the definition (`cards.outcome`, which did not either, was deleted on 2026-11-15) ([current code](#what-the-current-code-reports)). Don't rewrite old scenario evidence or rescore old cards. No general reward framework, new controller architecture or exhaustive event detector is needed.

## Owner interview: one Land Battle

The owner asked for these questions on 2026-10-23, all at once, to settle the definition of one Land Battle. They remain useful for that battle within the broader scope named above. Answer by number, here or in conversation; a short answer or "undecided" is enough. The options are not defaults, and the JUDGEMENT proposals in the definition stay open until answered.

The [2026-11-01 directions](#owner-directions-2026-11-01) narrow the score, error handling
and method questions. Battle-condition research and comparison choices are deferred;
the owner need not answer the remaining interview now.

Already decided: small mixed armies first; the engine picks the winner, timer wins included; battles run unpaused at 1x. The aim (owner, 2026-10-23): compare models on the knowledge needed to win **and** on acting well despite API latency. Reading health or a routing flag is objective; how much it is worth in a score is a separate choice. A win alone doesn't show which knowledge the model used.

### A. What the comparison should tell us

1. **What decision should the result help you make?** Which model plays this battle best as served today, which has better tactical knowledge, or which best balances winning against time and API cost? Rank them if several matter. Should diagnosing failures, or tracking improvement after training, shape this first definition, or wait?

2. **What are we ranking?** Models swapped into one shared prompt, memory, action interface and budget; each model with its own best-tuned controller; or both, reported separately? The first measures model differences within one interface; the second measures whole systems, helpers and tuning included. Neither isolates a model's intrinsic skill.

3. **What does "one Land Battle" mean?** One fixed matchup, map, role and starting deployment repeated across models, or a scoring contract meant for later matchups, starting with one example? Should the second role and the reserved map wait until the single battle works?

4. **What should the score be?** The engine result plus separate health, morale, knowledge and timing measures; a ranking where victory always comes first and other measures break ties; or one number with explicit weights? Must every win outrank every loss? For example, does a costly win beat a loss that leaves the enemy nearly destroyed? One battle gives one score; comparing models reliably still needs repeated battles.

### B. The battle and the decisions it should require

5. **Which knowledge should this battle let a model show?** Pick the essentials: unit matchups and target priority; protecting ranged units and their lines of fire; positioning and flanking; charging and disengaging; leadership and rallying; fatigue and ammunition; spells and abilities; terrain; coordinating several units. Give an example of good and bad play for each essential. Which can wait?

6. **Which armies and opponent create those chances?** Keep, simplify or replace the [proposed armies](benchmark.md#the-first-battle)? Do lords, casters, cavalry and ranged units all belong in the first battle? Keep the built-in AI as the opponent? Should the armies cost the same, mirror each other, or be deliberately unequal? Equal cost equalizes resources, not strength.

7. **Which starting conditions are part of the task?** Pick the role, map, difficulty and AI stats modifier, timer and unit size; set ranks, mounts, equipment and spells, funds and the starting behaviour toggles. Should the model deploy its army, or get a fixed deployment? May it plan before the battle clock starts, and with what information and time? Today the mod ends deployment automatically and sends the first observation afterwards; model deployment would need new work.

8. **What would show that the battle really tests knowledge?** If holding, or attacking the nearest enemy, wins as often as a model does, is the battle still useful? Would one competent winning example plus contrasting bad decisions be enough to keep it for development? Can several different winning plans count equally? This decides what makes the battle informative; the engine outcome is already agreed.

   Evidence (2026-10-30, not an answer; engine results where `hold`, walk- or run-nearest and a model
   controller played one scenario definition, track and timing): at one bench revision (20 scenarios,
   10-14 to 10-20; 71 of 90 arms played once) scripts won 3/68, models 23/92, 14 of these in two b12
   scenarios (Sol 12/13; elsewhere 3/64 against 9/72); models alone won in 8 of 24 pairs (6 on one
   win), scripts alone in 2. On 10-13's `kho5-dwf5` walk-nearest won 4/5, Luna 16/32. Seven models and
   several prompts; 15 jobs rotated both in one launch (0/26, 2/21) (`runs/overnight-20261030/interview-evidence/`).

### C. Evidence of knowledge and its execution

9. **What counts as showing knowledge?** Observed choices and their effects only; a short declared plan linked to the orders that follow; separate questions about recorded public situations; or a mix? Explanations cost tokens and time, and offline answers don't show live execution. A stated tactic that isn't carried out supports a different claim than one carried out successfully.

10. **What is the independent reference for a good decision?** Your annotated examples, the game's rules and unit stats, a competent reference controller, or the measured outcomes of alternative plays? Who settles ambiguous cases and acceptable alternatives? Should knowledge labels be correct/incorrect/unknown, or graded? An LLM judge's impression, or the model's own explanation, doesn't establish correctness.

11. **How do we separate knowing, choosing and executing?** Do you want a record of the opportunity the model could see → the order it chose → the engine accepting it → the observed effect? For example, telling apart "never ordered a withdrawal", "ordered it too late" and "ordered it, but the unit stayed stuck". May an explanation stay "cause unknown" when the trace can't tell a bad plan from stale state or game behaviour?

12. **How far should the first version go in attributing causes?** Is an observed effective action enough, or must we show it improved health, morale or the chance of winning compared with another action? That needs its own comparison; damage that follows an order isn't enough. Since this question was written, [checkpoint restoration](checkpoints.md) has passed its agreed checks for declared cases at recorded revisions. Those restores make comparisons possible, but do not by themselves establish credit for an action. Should credit for specific actions, spell damage included, wait?

### D. Health, wavering/routing and battle scoring

13. **When should army condition be scored?** At the engine ending, at fixed battle times, over the whole battle, or several of these separately? The final state describes the finish; time spent ahead also rewards when it happened, and can reward dragging a battle out. If a battle ends early, what does a later checkpoint mean? Do you also want the state just before the decisive collapse? Does "ending" mean the first engine result or the later results screen? The two can give different readings.

   Evidence (2026-10-28, not an answer; recorded engine endings): of 457 battles with a declared
   timer, 2.2% of wins and 2.8% of losses ended at it; median length about 6 min (won 6.5, lost
   5.7). The saved final reading is taken at
   the result tick, so the two endings cannot be compared from records
   (`runs/interview-evidence-20261028/`).

14. **How should health be valued across units?** Keep each unit separate; sum absolute HP, if we can read it; average each unit's remaining fraction equally; or weight each fraction by a fixed declared value such as recruitment cost? These rank a damaged lord and damaged infantry very differently. Should the summary reward enemy losses, your own preservation, the difference, or show both? Should the denominator be the starting army, or include later summons too? A headcount or a sum of fractions doesn't measure combat strength.

   Evidence (2026-10-28, not an answer; friendly men in 441 recorded battles, mostly one- or
   two-unit armies): pooled and unit-equal losses differ by more than 0.10 in 32% of armies with
   two or more units, and order 4% of same-scenario battle pairs differently; cost weighting and
   eight-unit armies untested (`runs/interview-evidence-20261028/`).

15. **What should healing and temporary resources mean?** Net remaining health; total damage and healing separately, if observable; or both? How should barriers, resurrection and summoned units count if the roster has them, and should summons stay separate from the original army? Repeated damage and healing could inflate a cumulative score without improving the result. These cases can stay out of the first roster instead of needing general support now.

   Evidence (2026-10-28, not an answer; friendly units in 441 recorded battles): no unit gained
   men, and the only hp-fraction rises were 5 artillery units losing crew (likely how the
   fraction counts guns, not healing); the proposed casters are untested
   (`runs/interview-evidence-20261028/`).

16. **What is each leadership state worth?** Do wavering, routing, rallied, shattered, leaving the battlefield and destroyed need distinct outcomes? The options are the final state, the time spent in each state, or how often units change state: which matches what you want to reward? Does a rout that recovers keep credit? Repeated routs and time spent routing answer different questions. Numeric leadership is another measure, not automatically a common scale across unit types.

17. **How should health and morale combine?** Keep them separate, combine them with explicit weights, or use one only to break ties? How do we avoid counting a damaged unit's later rout as a second, independent loss? Does a healthy routed unit count as temporarily out, lost, or partly valuable? How are units that don't rout normally treated? End-state flags alone can't show which order caused a collapse, and the flags can overlap.

   Evidence for 16-17 (2026-10-28, not an answer; friendly units in 441 recorded battles, older
   scenarios): 42% of 1,867 routs recovered (median 43 s out) but only 144 stayed in action; half
   began with more than half the men; 37% of living units routing at the end were above half
   strength; living units spent about 13% of their recorded time routing; routs began at a
   leadership fraction near 0 in every class with 20+ routs, though most frames that low were
   not followed by a rout (`runs/interview-evidence-20261028/`).

18. **How should non-wins and failures count?** A draw as zero, a half point, or its own category? The controller-failure rule is agreed ([outcome table](benchmark.md#outcome-and-score)); decide the rest: provider outage, exhausted credits, wall-time or budget cap, unknown failure and voluntary surrender. Which count against the model as served, which get a replacement battle, and which stay unresolved? Can a failed battle keep partial health or morale credit? The engine timer and the controller's wall-time limit are different endings.
   Answered in part on 2026-11-13: a provider's quota or credit refusal stops the job like HTTP
   401/402 and is never the model's forfeit ("Stop like 401/402 (Recommended)"; `protocol.py`
   ACCOUNT_LIMITS). How readers count such battles stays open with the rest.

   Evidence (2026-10-30, not an answer; 642 register episodes): 623 engine results, 195 won, 428 lost, no
   draw; 12 of 472 with `ended_by` hit the timer, all scripts. The 19 others, 10-14 to 10-18: 6 decisions
   with no valid reply (5 with a reply cut at the output cap), 1 failed provider response, 1 HTTP 402, 1
   ledger cap, 1 wall cap (40 min; battle limit 60), 4 planned probe cutoffs, 2 operator stops, 1
   unexplained stall, 1 mod bug, 1 setup check; 17 kept a last army reading. Since b35 a failed decision
   skips its turn: 5 (HTTP 429) in 2 battles. No order surrenders (`runs/overnight-20261030/interview-evidence-2/`).

### E. Model inputs, permitted help and real-time execution

19. **What knowledge do we give the model, and what must it bring?** Only the current structured state and the order rules; also unit stats and ability descriptions; or tactical guidance and worked examples too? Which facts visible in the game's UI should our interface expose? Today it gives unit type, class, range and visible state, but not every unit-card stat or a full terrain and line-of-fire map. Missing facts can make a battle test memorized game data or interface gaps instead of the intended skill, and added tactical advice changes what prior knowledge is tested.

20. **Which helpers are allowed?** Direct orders only, the game's queued orders, scripted tactical skills, or several cooperating model calls? The game already does pathfinding and ordinary combat, and behaviour toggles change what units do automatically. Should every model get the same memory, history, observation detail and helpers? Which choices belong in separate controller comparisons?

21. **How much can a model act while a decision is pending?** One request at a time while existing orders keep running, or asynchronous planning with faster helpers? What happens to a stale reply: issue it, discard it, or check it against newer public state? What can cancel or replace queued orders? These rules decide whether a slow model can commit to actions that keep working through its next API call.

   Evidence (2026-10-30, not an answer; a 2026-10-28 note, corrected after an independent review:
   180 recorded episodes (179 `llm`/`llm_rules`, 1 `commander`), 8,614 decisions): in 12% something the
   order did not cause changed during the call (an attack target went out of sight or broke, an ordered
   unit broke, an ordered unit got into melee without having been ordered to attack), rising with the
   decision's age (battle time from its observation to the order's application): 1.5% under 2 s, 5% at
   2-4 s, 12% at 4-6 s, 16% at 6-10 s, 25% beyond 10 s. Observational: slow replies may come in busier
   moments (`runs/overnight-20261028/direction3/`).

22. **Which latency claim comes first?** Performance at each model's natural serving latency, sensitivity to added delay for a fixed controller, or both, reported separately? Natural latency answers the practical question but doesn't isolate reasoning quality. Older observations, longer waits between calls and slower inference are different interventions. No option pauses or slows the battle, and a delay sweep can't prove that faster serving would have saved a particular loss.

23. **Which time measurements should explain performance?** API request and response time, the age of the observed state when an order is issued, gaps between decisions, and time to the observed effect answer different questions. Do you want typical and slowest behaviour, including retries, failed calls and calls still pending at the ending? Is issue time enough at first, with execution time marked unknown for queued orders, or is per-order effect timing needed before this battle can be a benchmark?

   Evidence (2026-10-28, not an answer; recorded battles, battle time): direct model replies
   applied a median 5.5 s after their snapshot (per-battle means over all replies, empty ones
   included; 5.0 s at the current 0 s interval; 3-6 s by model, tails to about 20 s), scripted
   ones about 0.3 s (`runs/interview-evidence-20261028/`).

24. **What resources are equal, and does efficiency change the rank?** The same money cap, token cap, call limit or effort setting; each model's declared best setting; or several operating points reported separately? What happens at a cap? Should latency and cost lower the score, or be reported beside it? Delay already hurts live play, so an extra latency penalty would count speed twice. Which provider, model version, sampling settings and retry rules must be fixed or disclosed?

   Evidence (2026-10-30, not an answer; 168 engine-result `llm_rules` battles, pooled over scenarios and
   revisions): median price-table cost per battle Qwen3.6 none $0.021 (10), Luna low $0.039 (34), GLM-5.3
   low $0.19 (54), Kimi K3 low $0.59 (6), Sol low $0.88 (31), Sol 6.1 $0.85 (20). Matched conditions:
   Luna 0.04x Sol's cost (8) at 0.76x the calls, Kimi 2.3x GLM's (4) at 1.1x. No per-battle cap; per-call
   output cap 4,000 tokens to b27 (nearly all OpenAI battles), then 16,000. Backends varied within 30 of
   the 32 unpinned OpenRouter battles (`runs/overnight-20261030/interview-evidence-2/`).

### F. Information gaps and the minimum implementation

What the code records today and what is missing: [measurement gaps](#measurement-gaps).

25. **Which missing measurements does the first usable version need?** Choose among private per-unit HP and state histories, explicit unknown/read-error values, finer or absolute HP, enemy numeric leadership, unit-card facts, richer terrain and line of fire, and order-effect evidence. Which can be marked unavailable without blocking a useful result? We will find out what the game API allows; you don't need to pick a method.

   Evidence (2026-10-30, not an answer; the checkpoint checks' saved logs): the API already
   returns enemy morale and unrounded HP over time. All 25 `native.jsonl` logs under
   `runs/twwarhammer3/checkpoint-check-*` (18) and `rl/stage1-20261026` (7) read every enemy
   unit through the checkpoint reading (today's `checkpoint.READING_LUA` in 15; an earlier
   version with the same morale and HP lines in 10): morale as `MoralePercent` with its largest
   effect, HP as `unary_hitpoints`. In `checkpoint-check-20261028/source`, the Savage Orcs read 1.08 morale
   and HP 1 at tick 1000, 0.92 and 0.9627 at 1300, 0.70 and 0.6022 at 1900. One scenario, one
   enemy unit type, and no visibility recorded per reading. Still unknown: values while the
   enemy is hidden, absolute or maximum HP, and `DamageDealt` against the results screen.

26. **Which new fields reach the model, and which are for scoring only?** Hidden enemy health, for example, could help the evaluator but would leak forbidden information to a controller. Should new visible unit facts go to every controller equally? Scoring data stays out of prompts, memory, helpers and feedback unless the public information rules change.

27. **What accuracy and missing-data policy is enough?** What is the shortest wavering or routing episode, or the smallest HP change, you care about? That sets the recording interval and precision, independently of how often a model calls. Should a recording gap make only that measure unknown, require bounded estimates, or void the attempt for that comparison? A known engine result can stand even when a diagnostic can't be computed.

   Evidence (2026-10-28, not an answer; same recorded battles): at 1 Hz, 42% of 3,255 wavering
   episodes last five frames or fewer, most of them three (almost none shorter); no rout
   that ended during the battle was that short; no friendly unit record lacked a field, but a
   failed read shows as 0, and 23,542 records pair 0 men with nonzero hp
   (`runs/interview-evidence-20261028/`).

### G. Repetition, checks and when the definition is done

28. **Which references make the scores meaningful?** Hold, walking or running at the nearest enemy, a stronger script, your own play, or a particular model? What difference would you care about: more wins, fewer own losses for the same outcomes, better use of a tactical opportunity, or lower cost? A human reference would need its different information and controls disclosed.

29. **What repeatability and uncertainty are acceptable?** Fresh launches, rematches after an agreed reset check, or both during development? Which starting conditions must match, and what uncontrolled variation is acceptable? Should the first comparison be exploratory, or large enough to detect a stated gap? Set the game-time and money bound and the stopping and replacement rule before choosing a sample count. A seed or a matching start doesn't make the battle's randomness identical. May prompts and controllers be tuned on this battle, or must they be frozen before seeing it? The answer limits what we can claim beyond this matchup.

   Evidence (2026-10-30, not an answer; engine results of one scenario definition, controller and
   timing played 2+ times): the three baseline scripts, 94 battles (22 groups), 230 of 235 pairs across
   launches: outcomes matched in 92%, but 15 groups always lost; with a win, 51% of 39 pairs; the 10-22
   screen split 5 of 10 arms (3 launches each). Same-outcome battle times differed by a median 25 s (90th
   pct. 66 s), enemy share left in lost pairs by 0.05 (0.16). Models (201 battles): 77% (rematches 76%),
   60 s (about 280 s), 0.13 (0.37). Agreement tracks the win rate (`runs/overnight-20261030/interview-evidence/`).

30. **What should the report let you inspect?** Candidates: a result table, both armies' per-unit health and state timelines, knowledge judgements linked to decisions, latency, cost and failure summaries, and representative events. Which are essential for comparing models? Should different strengths stay visible instead of forcing one winner when the evidence or the tradeoffs don't support one?

31. **Which repeatable checks would convince you the implementation is correct?** Candidates: lobby and start settings checked against the actual battle; unit HP and flags checked against timestamped UI or independent engine evidence through damage, rout and recovery; hand-classified endings and failures; changes to hidden data that must not alter public inputs; and clock and order-effect checks. Which cases, tolerances and independent references? Include plausible wrong implementations (a rout treated as a death, a failed read treated as zero, a queued order counted as executed). The [proposed checks](#correctness-checks-to-agree) are material to refine, not agreed methods.

   Evidence (2026-10-30, not an answer; [agreed-checks.md](../agreed-checks.md)): of the five candidates,
   only the start settings have an agreed live check made for them (saved armies and experience, on its
   own two diagnostic scenarios: unit types, counts, ranks, mounts and reserves in the lobby and at battle
   start, funds in the lobby and a funds refusal; passed with `e32b1b5` sources; its checker also compared
   the lobby map and the battle-start role, but its entry names neither, and equipment is not in it).
   Endings have one offline check (the engine ending kept after a late controller failure). Nothing agreed
   checks unit HP and flags against the UI. Hidden data, the clock and order effects have only narrow
   agreed versions, none for this battle: the scripted-team check keeps a member's inputs identical when
   hidden fields change (offline), and live it sees the ordered unit move toward its waypoint after its
   acknowledgement, with battle time against the WSL clock within 0.85-1.15 (rests on JUDGEMENT?
   `check_wh3_team.py` team_clock_band); the checkpoint-RL step run sees an order injected into a restore
   apply at its planned tick and its unit move. b51's Windows-clock 1x reading is built and read 1.0000 in
   one scripted live battle, but is not agreed.

32. **When is the definition complete enough to build?** One fixed battle with an agreed objective, score and diagnostics, inputs and orders, timing, failure rules and correctness checks? Which open items may be deferred explicitly? Once you have answered, we replace the affected proposals with your decisions and list only the work they need. This interview picks no roster, formula, threshold, sample count or new experiment.

## Correctness checks to agree

Owner direction, 2026-11-01: begin with a related benchmark's evaluation method and refine
it as the work develops. The [reference profiles](benchmark-references.md) are candidates;
the checks below remain earlier proposals, not a selected or agreed method.

JUDGEMENT: Land Battle checks — Codex, 2026-10-23: propose the case set below, using live
UI/engine observations and independently classified outcomes. Offline readers alone would
support narrower claims; release readiness rests on agreement and execution of these checks.

| Claim | Independent reference and repeatable check | Wrong behaviour it must catch |
|---|---|---|
| The battle starts as declared | Reuse the agreed army and settings check; compare this battle's rosters, ranks, equipment, role, funds and map before scoring | Leftover lobby settings, wrong character equipment, the wrong map or role |
| Results and denominators are right | Hand-classify engine win, loss and draw, timer win and loss, construction failure, retry, terminal failure, late cleanup error, setup failure and operator stop; compare every benchmark reader with that | A timer win dropped, a failed controller missing, a late error replacing a win |
| Unit measurements mean what they say | Compare timestamped unit records with the game UI and engine through damage, recovery, rout and rally, shattering, leaving the field, and hidden or unavailable units | A fraction treated as absolute HP, a rout counted as a death, overlapping states counted twice, missing data filled with zero |
| Hidden information stays hidden | Change only evaluation data and check that the controller's inputs stay identical; separately check visible and hidden units in game | Hidden enemy health or leadership reaching prompts, memory or feedback |
| The clock runs and orders take effect | Compare battle-clock progress with independently measured elapsed time; follow an order through to movement or contact, including orders accepted without effect | Trusting the constant speed field, calling a queued order executed, a controller's call rate changing how much a measurement weighs |
| The report matches the evidence | Recompute a saved set of battles from raw evidence; compare text, JSON and HTML, and look at the page in a browser; keep input hashes | Lost failures, pooled conditions, a misleading curve where data is missing, a changed historical verdict |

Agree the exact cases, tolerances and stopping conditions before these become release checks. Reuse existing evidence where it answers the same question; add focused tests for observed failures, and try important checks against a plausible wrong implementation. Run focused `uv run --locked pytest -ra <tests>` with scratch files under `runs/`, and `uv run --locked ruff check .`. Passing component tests don't show live effects or playing strength. The agreed checks in [agreed-checks.md](../agreed-checks.md) keep their scope; this page adds none.

## The failure rule in code

The owner agreed the controller-failure rule on 2026-10-21 (the agreed rows of the [outcome table](benchmark.md#outcome-and-score)). Since harness b47 (`b536ae6`), a late acknowledgement or `close()` failure keeps the engine's ending (`engine_ending`), but the episode still scores as a policy failure. A controller is built before a battle id is recorded, so the card reader leaves construction failures out. Scoring both cases by the rule is a later evaluator change; c1's historical scoring stays as it is.

How often it matters (recount 2026-10-21, `runs/twwarhammer3/away-20261021/failures.txt`; rerun with `uv run --locked python runs/twwarhammer3/away-20261021/failures.py`): of 595 recorded episodes, none failed at construction, at the acknowledgement of an ending or at `close()`, so the rule changes no recorded result. All 9 policy failures happened during battle, and the rule scores them as today's reader does: 8 forfeits, plus an HTTP 402 credit stop at b30 excluded as an operator stop. The register still lists that stop and a harness-probe `KeyError` at b2 as policy failures; fixing those rows is a separate decision. 18 jobs ended before any episode (10 of them setup failures), none in the c1 cohort.

The agreed check ([agreed-checks.md](../agreed-checks.md), 2026-10-21): `uv run --locked pytest -ra tests/twwarhammer3/test_wh3_play.py::test_a_controller_failure_after_the_ending_keeps_the_engine_result`, which fails on the parent of `b536ae6`. It makes no claim about the game itself.

## Measurement gaps

What the code records today, from the [mailbox contract](../../src/twwarhammer3/engine/mailbox.py), the [Lua recorder](../../src/twwarhammer3/mod/script/battle/mod/twwarhammer3_battle.lua), the [integration notes](integration.md#battle), the [timing limits](latency.md#measurements) and the [trace capture limits](../posttraining.md#beyond-supervised-fine-tuning). This reads the code and past records; none of it is a new live measurement.

| Quantity | Recorded now | Missing |
|---|---|---|
| Health and entities | Each unit's `hp` fraction (rounded to 0.01) and living entity count, for friendly and visible enemy units; barrier HP separately where available | Hidden enemies' health over time; absolute and maximum HP; gross damage and healing, which net changes can't recover |
| Wavering and routing | Public flags for wavering, routing and shattered; private totals for routed, leaving, absent and alive | Per-unit private histories, recoveries and durations. The private `routed` total merges routing and shattered, and the categories overlap |
| Numeric leadership | Friendly units' UI fraction and the text of the largest effect | Enemy leadership; the full modifiers, the precision, and whether values compare across units. The fraction can be below 0 or above 1 |
| Coverage | The private evaluation holds both armies' headcounts and unit totals; public enemy records follow visibility | Hidden totals are kept only at the start and end, not as unit histories. The replay is visibility-filtered and observations follow the controller's timing, so neither gives a complete private unit timeline, and old traces can't rebuild hidden health or enemy leadership |
| Missing values | A failed unit record becomes `{id, error}`; the evaluator has an unknown living-count category | A single failed Lua getter can fall back to HP 0 or a false flag; that must never be read as a death or as "not routing" |
| Contacts and spells | Observed contacts and accepted casts | Flank contacts and spell effects need their own checks |
| Time and order effects | Basis timestamps, issue acknowledgements and later observations | A queued acknowledgement means submitted, not executed, and execution can come later; `speed: 1` is a constant, not a measurement; the engine ending is authoritative, but a timer cause is inferred |

The results screen's `DamageDealt`, `DamageDealtCost` and friendly-kill counters are documented candidates ([capability notes](integration.md#finding-another-capability)). Nobody has checked them, and they aren't scoring inputs; comparing them with the results screen would show whether they can fill a damage gap.

Full enemy leadership would help. Until we can read it, it stays missing: never invent values, and don't hold back a correctly labelled outcome benchmark waiting for it.

## What the current code reports

This is what `battle/play.py` and `results/report.py` do today, not the new score. The report and the card code (deleted on 2026-11-15) disagreed on timer wins and failed trials; the [audit](log.md#wh3-evaluations-and-tests-2026-10-23) lists the differences. Use the definition's [outcome table](benchmark.md#outcome-and-score) only after its evaluator is built and checked.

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

## Measured facts behind the design

Measured on 2026-10-13/14 from the register and runs; the full analysis is Part 1 of `git show d606d39:docs/twwarhammer3/benchmark.md`.
- **A rematch restarts the same battle**: 30 of 32 jobs matched to 0.1 m and 1°, and the two exceptions ended deployment 100 ms later. **A new launch doesn't**: starts were up to 5 m and 48° apart over 14 `kho5-dwf5` launches. So launches are the sampling unit.
- **The engine replays a battle exactly when orders land on the same ticks.** Three of six `skills-v1.2-kho` episodes were identical to 530 s; one batch applied a tick later made the rest diverge. Repeats of a controller on one battle are correlated.
- **`kho5-dwf5` changed maps**: it named none, and the lobby kept a random draw's map.
- **WSL's monotonic clock ran 0-11% slow**, so wall durations use the system clock.
- **The raw margin contradicted the outcome** in 16 of 108 battles (routing men counted as alive), hence the active margin.
- **Throughput**: about 8 episodes an hour; a one-episode job took a median 409 s for a 317 s battle.
- **Information age**: `llm` v14 median 6.0 s (90th percentile 9.2 s); scripts one tick; commander plans 6.0 s old when adopted. Pausing during inference (`llm` v4, 3 battles per arm) showed no effect, but could only have detected a large one.
- **The setup probe** (`runs/twwarhammer3/benchmark-probe-20261014`, source `f2c8463`, `dwf-sla-taurox`) recruited 24 cards by id and read the lobby and battle settings back. `hold` lost at 298 s; its 965 empty requests applied after 0.3 s (954) or 0.6 s (11). Its protected units met melee 8.4, 13.2, 24.0, 46.2 and 47.4 s after an enemy came within 100 m; the shortest of these is less than a slow model's information age plus its decision period.
- **The AI stats modifier** changed only the AI units' stats in the b2 and b8 startup snapshots. Lobby options, modifier getters and terrain sampling are in [integration.md](integration.md).

## Related research

For scenario construction and evaluation code, start with the
[three reference benchmarks](benchmark-references.md): BEHAVIOR, CARLA Leaderboard and
SMACv2. Their short profiles keep task authorship, measurements, pinned source entry points
and WH3 transfer limits together; they introduce no new benchmark rules.

A selective review of primary sources on 2026-10-20. It shaped the earlier tactic-card work; the WH3 uses below are our proposals.

| Source | Lesson for WH3 | Limit |
|---|---|---|
| [Realtime-Bench](https://arxiv.org/html/2610.22155v2), October 2026 | Keep the natural timing of a deployment apart from assigned timing conditions, and consistency apart from one lucky run | Its paused and token clocks aren't WH3 conditions; WH3 stays live at 1x |
| [The World Won't Wait / TORSI](https://arxiv.org/html/2610.20665), October 2026 | Keep feedback, choosing between revisions, and final evaluation apart; account for actions that keep running during inference | A different paper from Realtime-Bench; its pausing and saved states aren't available here |
| [GameWorld](https://arxiv.org/html/2604.07429), April 2026 | Check state-based outcome rules, and freeze the whole interface and budget before rerunning | Its live variant already studies inference during play; saved state alone doesn't validate a WH3 tactic signature |
| [SMACv2](https://arxiv.org/abs/2212.07489) | Try a fixed schedule before claiming that feedback or recovery is needed | Random StarCraft teams don't give useful or reproducible WH3 variants |
| [LatencySensitiveBench](https://arxiv.org/html/2505.19481v1) | Faster calls stop helping once carrying out the actions is the bottleneck | Its Street Fighter timing threshold isn't a WH3 threshold |
| [Gaia2, §B.2.4](https://arxiv.org/html/2602.11964v1), February 2026 | Check the scorer both with perturbations of known validity and with labelled real agent runs | Its 450-run verifier study doesn't validate WH3 signatures; uncertain labels and independent review here are our proposals |
| [Statistical Precipice](https://arxiv.org/html/2108.13264v4), NeurIPS 2021 | Match the uncertainty to the comparison: repeated runs on fixed tasks differ from sampling more tasks | Neither the bootstrap nor an aggregate score makes a small, chosen WH3 suite representative |

What WH3 adds is the combination: tactics you can inspect, morale, orders that persist, and units whose support can fall apart while the model is thinking. Live clocks and hierarchical control already have prior work. [Robot-team research](robot-team-research.md) develops the recovery comparisons and transfer limits; any benefit to physical robots is untested.

**A possible research contribution, a hypothesis for the team branch:** a reproducible set of tactical cases where a controller must keep or restore support between units while its observations age, with evidence that separates the plan, the orders and their effects. "The reserve was ordered forward" is different from "it arrived before the gun was caught". That would diagnose something a win rate misses. It isn't an established novelty claim, and single-unit cards such as the chariot don't need it.

Before a research release, compare the retained tasks with the closest work on five points: what keeps happening during inference; which decisions the game's own unit AI makes; whether support can fail and be restored; what action and effect evidence exists; and what an outside user can reproduce. Include Realtime-Bench and GameWorld for live timing, SMACv2 for coordination and shortcut tests, and [DPT-Agent](https://arxiv.org/abs/2502.11882) for asynchronous hierarchical game control. Record overlaps and open questions as well as differences, and search again at release. A different game, or a mix of familiar mechanics, doesn't prove novelty. If fixed jobs or a timed reserve solve the line battle, narrow its recovery claim; other tactic cards can still be useful.

## Owner goals

Earlier owner directions that still guide which battles and models come next ([owner-direction.md](../owner-direction.md)):
- **Difficulty:** hard but shown to be winnable, with meaningful choices. One win shows a battle is possible, not that it is reliably winnable.
- **Scenario mix:** mostly small battles testing one or two distinct decisions, plus a few larger coordination or scale problems. A different faction or difficulty step doesn't automatically add coverage.
- **Model coverage:** eventually compare every supported reasoning mode of each selected model. Recheck the provider's real modes before freezing a round; a provider accepting the setting doesn't mean the effort levels behave differently.
- **Budget:** choose the number of repeats per question, and don't start with a broad paid matrix. Declare API and game-time caps, allow long losing battles and keep failures. Old cost estimates and ledger balances are history, not current allowances.

## Experiments for later

Definitions only; nothing here is scheduled. To compare a model with itself, fix its exact model id, effort, controller and prompt version, game build, map, settings and everything other than the treatment. Use matched battles, rotate the order of conditions, reset controller memory every battle and keep every attempt, failures included. Record input, output and cached tokens, response latency, observation age, cost, actions and objective progress.

| Axis | Change | What it means and what to control |
|---|---|---|
| Army size and control workload | The number of independently commanded units, with declared composition ratios | Also changes the number of orders, unit density, pathing, contact timing, combat balance and tokens: end-to-end scaling, not a pure context-length effect |
| Neutral prompt text | Extra non-tactical text, with the same battle, state and orders | Vary the token count while holding facts and history fixed, and record where the text goes. Check that it adds no advice and doesn't change the task |
| Useful history | Relevant earlier observations and orders at set lengths | Tests whether memory helps or interferes; it changes information as well as length. Keep the rule for choosing history fixed |
| Fact formatting | The same facts written compactly or verbosely | Tests representation apart from new information; check that the facts are really equivalent |
| Added observation age | Buffered observations at declared minimum ages | Already supported; different from slower generation or a longer prompt. Natural model latency stays measured, not assigned |

Larger armies and longer prompts can be crossed later to separate their effects. First check feasibility and freeze the treatments; use objective measures that fit the battle, and don't infer reasoning limits from slower real-time play alone.

### Difficulty threshold as a score

Proposal saved on 2026-11-15 at the owner's request ("Let's write down your suggestion"); nothing here is adopted, scheduled or verified. It comes from [METR's time horizons](https://metr.org/time-horizons/) ([references](../references.md#frontier-benchmark-survey-2026-11-15)). As read on 2026-11-15 through a summarising fetch, for each agent METR fits a logistic curve of success against the time a task takes a human expert, and reports the task length where the curve crosses 50% and 80%, from 6 runs per task on over a hundred tasks. Its score is a position on the difficulty axis, so an agent that fails every hard task or passes every easy one still gets a usable number.

JUDGEMENT: Difficulty threshold — Claude, 2026-11-15, proposes scoring a controller by the ladder
step where it wins half its battles. Today a scenario has one difficulty and arms compare by wins
there, then by the suite's tie-break, which can order them differently. Nothing rests on this.

**The WH3 version.** A scenario declares a ladder: a few steps that differ in one setting, fixed before any battle and never moved after a result. Every controller and reference script plays the steps. The report gives the wins on each step with their counts, and the two neighbouring steps between which each controller's win rate crosses one half. `hold`, `rush_nearest` and the witness get rows on the same axis.

**Why it may help.** In the register's rows dated 2026-11-01 or later that ended in a win or a loss, the direct model controllers (`llm` and `llm_rules`, Haiku 5.5) won 0 of 24, over 10 scenarios. The other 37 rows with API spend won 6: `commander` 4 of 6, `team_llm_rules` 1 of 8 and `configured` 1 of 23. Each of the 61 is the first episode of its launch. They mix scenarios and harness versions, so they support no ranking. They do show that the direct controllers were played where they did not win. There the win count orders nothing, and the suite orders arms that all lost by `own + taken` ([comparison](benchmark.md#the-coordination-suite-suite-v1), which rests on JUDGEMENT `benchmarks/suite.py` Scenario tie-break). A ladder would order the same controllers by where they start to win. The suite's difficulty was also set by hand between rounds on 2026-11-04 (rank 5, enemy men 1.09 to 1.20 times ours, [log](log.md#2026-11-04-first-comparison-of-control-methods)); a ladder fixed in advance leaves no single point to tune.

**What exists.** A declaration pins `expect.ai_stats_modifier`, which setup applies in the lobby and reads back in the lobby and in the battle; the 23 entries that state it use 1.0 (21) or 1.1 (2, both in `retired.json`). The [Haengju](haengju-eval.md#development-stages), [camp](camp-eval.md#live-stages) and [lines](lines-eval.md#live-stages) pages already plan one-factor ladders to find the hardest step their witness still wins, and then freeze that step. This proposal would keep the easier steps and play every controller on them.

**A first trial, as an example of size only.** `emp-mirror-cavalry-v1` has one such step in its history: on 2026-11-02 `hold` won its one battle on version 4 and lost its one battle on version 5, after the owner added two enemy Swordsmen ([log](log.md#2026-11-02-add-two-enemy-swordsmen-obtain-health-from-the-engine)). That is one battle each at different revisions, and shows nothing about a rate. On version 5 (`b1136e8`) `llm_rules` lost 5 of 5, and `hold`, `attack_nearest` and `rush_nearest` lost one battle each. Two scripts on four steps with three launches each is 24 battles at $0. At the guidelines' about 8 episodes an hour ([11](evaluation-guidelines.md#11-common-advice-that-does-not-apply-or-works-differently-here)) that is three hours of game time, and more if `hold` is one of the scripts: its three completed battles here lasted 573, 1028 and 1205 s. The trial would show whether the win rate falls from step to step at all. One `llm_rules` row would add 12 battles, about $1.25 at its mean of $0.104 a battle on this scenario.

**The owner's to decide.** Which setting forms the ladder: the AI stats modifier, enemy men, rank, or one tactical factor per step, which the [2026-10-16 ladder](log.md#2026-10-16-difficulty-ladder-first-step-v1) preferred "rather than inflating stats". Also the number of steps and launches, whether steps are variants of one scenario or scenarios of their own, whether a threshold would sit beside the suite's `own + taken` tie-break or replace it, and how the threshold sits beside the engine-win outcome and the owner's difficulty target of 2026-10-16 ("maximally difficult while still demonstrably winnable", [owner direction](../owner-direction.md)); the top step can stay that step.

**Unverified and limits.** No battle was run for this. Whether any setting lowers the win rate step by step is unknown, and so is which modifier values the lobby accepts beyond 1.0 and 1.1. A stats ladder measures how much advantage a controller needs, which is a different question from the tactical one a scenario was built to ask. At three launches per step the result is a pair of steps; a fitted curve needs more, and METR's rests on many more runs. More launches per scenario also mean fewer scenarios in the same game time. Counts and their scripts: `runs/reference-ideas-20261115/`.

## Later

Built only when a result or the owner calls for it:
- **A visual track and robotics models** (owner, 2026-10-14): a game image with each observation, for vision models and VLAs, as its own track. Today's stills are only for presentation ([reports.md](reports.md)); the track needs per-decision capture, camera and timing rules, an adapter from robot actions to orders, and hardware cards.
- **Model against model, possibly in teams** (owner idea, 2026-10-14): the battle script drives both armies with a view per side (try this first), or local multiplayer with one client per side (risk of desync). Results become relative ratings.
- **RL rewards.** The benchmark defines tasks, conditions, outcomes and evidence; an RL reward defines what training optimizes. They can share the engine outcome and the measurements without sharing every scoring rule. Start training from the final outcome; health or leadership shaping is a later, separately versioned experiment. Don't reward every morale drop, rout or flank as its own achievement: temporary effects reverse, damage and routing can describe the same fight, and useful sacrifices win battles. A shaped reward is better only if it improves results on frozen, unseen evaluation battles.
- An equal-tempo `age-D/P` track (fixed application age and decision period) to separate reasoning from speed; per-controller USD caps; an `exec:` adapter for controllers not written in Python; a reduced observation track if matching what a player sees becomes a goal; a value-weighted margin; a reaction-window screen with a pass mark.
- Records not kept yet: the basis of each hybrid executor order, when the mod read a request, and when an order's effect first showed.
- In-game checks still open: `teleport_to_location` starting arrangements; restarting an undecided battle (play never does: such an ending stops the job); whether a launch reseeds the engine; whether the visibility filter matches the player's view; whether the HUD's balance-of-power bar (kept out of observations) counts as player information.

## History

Earlier benchmark plans, all superseded by the Land Battle definition. Their full text is in `git show b0ac9e3:docs/twwarhammer3/benchmark.md`, and older revisions are named below; results and findings are in [log.md](log.md).

Their code was deleted on 2026-11-15 (owner: "Delete all of it"): `battle/cards.py` and the `card` command, 20 of `controllers/calibration.py`'s 25 classes, their tests and 47 scenario entries. The tag `wh3-legacy-20261115` is the last commit that has them. Five classes stay: `SmallDiagnostic` and `CornerHold`, which `lines.py` extends; `PriorityStrike`, the air relief's selected optional witness; and `LineTeam` and `LineTeamReserve`, which the parked team-structures plan builds on. Thirty entries of these designs stayed then, with status `retired`. On 2026-12-26, 16 that no current battle, live check or `base` used were deleted (owner: "Clean up garbage"; commit `201e06b` still has them): `dwf-sla-taurox`, `dwf-sla-herald`, `dwf-sla-herald-hard`, `brt-cavalry-emp-pikes-hard`, `brt-cavalry-emp-pegasus`, `emp-battery-wef-evacuation`, `emp-battery-skv-evacuation`, `emp-pitched-grn-20`, `ksl-ffa-grn-dwf-12`, `dwf-longbeards-emp-swordsmen`, `dwf-thunderers-grn-trolls`, `grn-giant-ksl-streltsi`, `grn-giant-ksl-streltsi-trolls`, `skv-spears-sla-hellstriders`, `dwf-cannon-grn-lobbers` and `emp-handgunners-grn-wolves-boyz`; 14 remain. The 47 entries deleted in November: `dwf-sla-herald-heldout-wastes`, `brt-cavalry-emp-pikes-heldout-wastes`, `tze-caster-skv-screen-hard`, `tze-caster-skv-screen-heldout-wastes`, `brt-cavalry-emp-pegasus-hard`, `brt-cavalry-emp-pegasus-heldout-wastes`, `brt-cavalry-emp-assault-hard`, `brt-cavalry-emp-assault-heldout-wastes`, `tze-caster-skv-assault-hard`, `tze-caster-skv-assault-heldout-wastes`, `dwf-line-skv-swarm`, `sla-detachments-dwf-conquest`, `chd-reserve-grn-siege-flankers`, `skv-swarm-dwf-line-gyrocopters`, `chd-reserve-grn-siege-flankers-2`, `tze-caster-skv-assault-cannon-2`, `skv-swarm-dwf-line-gyrocopters-4`, `tze-caster-skv-assault-cannon`, `ksl-archers-dwf-slayers`, `emp-helblaster-brt-raiders`, `emp-helblaster-brt-raiders-2`, `chd-reserve-grn-siege-flankers-3`, `skv-swarm-dwf-line-slayers`, `tze-caster-skv-assault-cannon-3`, `brt-archers-dwf-slayers`, `brt-archers-dwf-slayers-hard`, `brt-archers-dwf-slayers-decoy`, `emp-handgunners-dwf-warriors`, `emp-handgunners-dwf-warriors-3`, `emp-wizard-emp-swordsmen`, `emp-knights-emp-swordsmen-2`, `dwf-longbeards-emp-swordsmen-6`, `dwf-longbeards-emp-greatswords-2`, `dwf-thunderers-grn-trolls-2`, `skv-spears-sla-hellstriders-3`, `dwf-cannon-grn-lobbers-1`, `tze-screamers-skv-cannon`, `skv-ogres-slaves-emp-halberds`, `grn-giant-emp-halberds-handgunners`, `emp-wizard-emp-swordsmen-hard`, `tze-screamers-skv-cannon-1`, `skv-ogres-slaves-emp-halberds-1`, `emp-handgunners-grn-savage-orcs-hard`, `grn-giant-emp-spearmen-handgunners`, `grn-chariot-emp-swordsmen-hard`, `emp-knights-grn-arrers-spears`, `emp-knights-grn-arrers-boyz`.

- **Tactic cards (2026-10-18 to 10-22).** A card was a tactical question with a scenario, a witness (an example winning play), wrong plays and an evidence rule: [definition and gates](tactic-cards.md#a-card), [chariot rule](tactic-cards.md#the-chariot-card-the-first-benchmark-card), [starting-set screen](tactic-cards.md#the-starting-set-proposal-2026-10-21). Their verdicts stay attached to their own evidence and don't admit or reject Land Battle scenarios. Labels such as `prototype_not_admitted` were legacy metadata; on 2026-11-15 the four statuses (`current`, `candidate`, `held_out`, `retired`) replaced them on every declared entry.
- **Small scenarios S1-S11 (2026-10-16/17).** Battles testing one or two skills each: feint and flank, kiting, lines of fire, protecting a gun, spell timing, hammer and anvil, terrain defence, focus fire, monster targeting, receiving a charge and counter-battery. Each was tried with a naive script that should lose and a scripted play of the intended tactic at 0 and 5 s added age. None was admitted, and no model won one. Still relevant: on Taurox, posts and waypoints often fell inside the central rock and the engine refused the moves (since b23 scripted moves step to open ground); characters cost more in the lobby than in the database; in S7 a defender won on the timer by hiding in a corner without any contact. Records: [first checkpoint](log.md#2026-10-17-harness-b17-small-scenario-checkpoint-work-stopped), [overnight tranche](log.md#2026-10-17-overnight-tranche-harness-b18-b23), [second batch](small-scenarios-2.md). Superseded on 2026-10-18 by the tactic cards.
- **Owner decisions, 2026-10-16 night.** Try small scenarios; use GLM-5.3 low through OpenRouter as the cheap reference model; write a trace exporter that stores reasoning text (built as harness b14, [traces.md](traces.md)).
- **Calibration cards (2026-10-16).** A review of 54 M1 battles proposed six families as hypotheses: siege defence, swarm command, caster assault, cavalry assault, defensive swarm and Kislev survival ([M1 review](log.md#2026-10-16-matched-round-m1-on-the-retained-core-plan)). A free scripted tranche lost all three tries ([log](log.md#2026-10-16-free-siegeswarm-calibration-checks)).
- **Declared families (b12).** Ranged protection (`dwf-sla-taurox`, `dwf-sla-herald`), cavalry against anti-large (`brt-cavalry-emp-pikes`, `-pegasus`, `-assault`) and a caster-led force (`tze-caster-skv-screen`, `-assault`). All but `dwf-sla-taurox` have a `-hard` variant (AI modifier 1.1) and a `-heldout-wastes` map. Two Skaven swarm prototypes (`skv-swarm-dwf-line`, `dwf-line-skv-swarm`) were screened on 2026-10-15. None passed the admission rule then in force. Audits and rosters: `git show e75cba5:docs/twwarhammer3/benchmark.md` and the [b12 log](log.md#2026-10-16-harness-b12-and-distinct-scenario-families).
- **Other battle types.** The old Conquest pilot had one central point, so it didn't test holding several; the survival screen never made supplies scarce; custom evacuation was deferred after a placement failure and deleted on 2026-12-26 ([log](log.md#2026-10-16-evacuation-deferred-controller-version-labels-fixed)).
- **Admission rule retired (2026-10-15).** The owner retired the 30-70% reference win-rate gate and the paired-margin admission test. Difficulty isn't adjusted automatically to a reference model's win rate.
- **C1 (2026-10-15).** Six launches of `brt-cavalry-emp-assault-hard` (`llm` v16, harness b10, no added age, rotation seeds 2026101501-06), each rotating `llm_rules` on Sol low and on Luna low with the run-nearest and walk-nearest scripts. Sol won 1 of 6; Luna and both scripts won 0 of 6, all engine outcomes. Report: `runs/twwarhammer3/reports/c1-cavalry-ai11.html`. Records: [decisions](log.md#2026-10-15-harness-b10-llm-v16-and-the-calibration-decisions), [launches 1-2](log.md#2026-10-15-calibration-c1-launches-1-and-2), [launches 3-6](log.md#2026-10-15-calibration-c1-launches-3-to-6).
- **G1 (stopped 2026-10-14).** Six launches at each AI modifier (1.0 and 1.1), rotating Sol low `llm_rules` with walk-nearest and run-nearest. The owner stopped it partway, and G2 (added ages 0, 6 and 10 s) never ran ([log](log.md#2026-10-14-partial-g1-and-owner-requested-stop)). Design: `git show ae7ca31:docs/twwarhammer3/benchmark.md`.

Plans, state files, audits and runners under `runs/twwarhammer3/calibration/` stay as evidence; `scripts/wh3_queue.py` runs future jobs.
