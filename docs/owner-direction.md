# Owner direction

The owner's dated directions recorded so far, newest first within each heading;
superseded ones are marked. New directions are added here; older memory notes and pages
may repeat some. Status lives on [state.md](state.md).

Entries of October 2026 are in the [archive](archive/2026-10/owner-direction.md). They still hold
unless a later entry or the owner changed them.

Both games:
- 2026-12-26 (legacy, custom battles, clean-up), goal verbatim: “We can drop the checkpoint
  restoration feature until further notice. Let's leave it as legacy for now to make the next build
  updates easier. Same for Slay the Spire in general. For the questions, I think I'd have to build
  custom battles myself eventually, so we can wait on that for now. Go around the repo and prepare and
  improvement plan. Clean up garbage, get rid of slop code, and see how we can make it as good as
  possible. Don't run the game for now. Look for opportunities to make it easier for me to set up the
  custom battles that we will use for the evals/benchmarks, as well as to improve our existing
  visuals. You can commit and push the work as you go.” Applied: the [plan](plan.md); Slay the Spire
  and checkpoint tests left the everyday gate, and the two torch CI jobs start by hand. Read as “the
  questions”: the battle ones, parked in the [review queue](review-queue.md#decisions).
- 2026-11-29 (OpenAI API credit), the owner reported $100 available and directed its use:
  “We should use it for live runs, including multi-agent.”
- 2026-11-19 (implementation), the owner requested the full restructure and delegated
  judgement calls: “use common sense and try to choose what I would've likely chosen, taking
  notes of these decisions for me to review later.” The owner allowed live checks and up to
  $10 in paid calls, Anthropic first and OpenAI if it has no credits.
- 2026-11-19 (restructuring, legacy code), the owner decided: “we should not worry about keeping
  legacy parts in the code. We can aggressively restructure anything if we see an opportunity to
  improve it”. This applies across the codebase. When an interface improves, migrate current
  callers and retire the old path. See the [current plan](archive/restructure-plan.md#decisions-for-the-owner).
- 2026-11-18 (long-term code structure), the owner asked for the full destination across the
  repository, using earlier sessions and concrete examples from the collected research code.
  Keep the design lean enough for agents to maintain, highlight judgement calls for later
  review and clean up earlier plans. The [current proposal](archive/restructure-plan.md) includes the
  interrupted Claude Code work and supersedes the narrower review at `3378ce4`.
- 2026-11-18 (earlier review), the owner asked to check Claude Code's interrupted proposal and
  make it concrete enough for another model to implement under owner direction. The instruction
  to merge the first proposal applied to `e453429`. No implementation or new verification
  method has been approved.
- 2026-11-15 (restructuring plan), goal verbatim: "You are the long-term owner of this codebase.
  Without implementing anything yet, write a detailed, concrete plan to completely restructure
  the code to make it better. We need to identify the architecture that will make it as readable,
  maintainable, clean and organized as possible. Let's try to make it as easy as possible for you
  to work with. Refer to best practices on code architecture. Use some of our collected "research
  material" codebases as references on how to structure our code. Carefully explain what changes
  and why." While the work ran: "Let's be open to any type of structure for now, without
  restricting ourselves to previous decisions. Use JUDGEMENT calls in the document so I can decide
  whether we will move forward with relevant changes or not." On 2026-11-16, after a usage limit
  had stopped the page's checks: "Let's proceed with the goal". The first proposal is in Git at
  `e453429:docs/restructure-plan.md`. Its [original decisions](archive/restructure-decisions.md#first-proposal)
  retain markers J1 to J36. See [review-queue](review-queue.md#decisions) item 17. No code changed and
  nothing is adopted. Earlier answers the page reopens ("Decide later" on the witness hash and the
  change-levels table, "Leave as is" on trace readers, the 2026-11-15 report's "Do not move
  existing battles") stand until the owner answers the matching marker.
- 2026-11-15 (ideas from the references), goals verbatim: "Read docs/references.md and identify
  one good idea that we can take from one of our listed research materials to improve our
  project. It could be in any sense: code practices, evaluation guidelines, benchmarking task
  ideas, etc", then "Let's write down your suggestion and try to identify another one."
  Applied: two proposals, neither adopted, a
  [difficulty threshold as a score](archive/benchmark-implementation.md#difficulty-threshold-as-a-score)
  and [questions on judgement calls](archive/workflow-proposals.md#questions-on-judgement-calls), listed as
  [review-queue](review-queue.md#decisions) item 16. No game or paid call.
  Asked how the commit (`a03a804`, branch `reference-ideas-20261115`) should land: "Merge and
  push (Recommended)".
- 2026-11-15 (frontier benchmark survey), goal verbatim: "Read the series of tweets in
  tmp/benchmark_tweets.md and add the benchmarks there to our list of research materials, which
  we will use as additional references in the future for best practices, ideas, etc. After
  you're done, delete the temp file with the tweets." Applied:
  [references](references.md#frontier-benchmark-survey-2026-11-15); the temp file was deleted.
- 2026-11-15 (Terminal-Bench structure comparison), goal verbatim: "Read
  https://github.com/harbor-framework/terminal-bench/tree/main and add it to our list of
  reference repositories for AI benchmarks. Then, compare its high-level structure in the
  codebase to ours, and see if it gives us any good ideas on how we could improve the structure
  of our code (to decrease the odds of errors, to improve organization, to simplify, to cut
  bloat, to reduce overengineering, etc). Write a detailed, concrete report with your findings
  and conclusions." Applied: [profile](twwarhammer3/benchmark-references/terminal-bench.md)
  and report `runs/terminal-bench-review-20261115/report.md`; no code changed.
  Answers the same day to the report's three questions, verbatim: "Let's update the plan with
  my decisions as follows, without implementing anything yet: 1. Unresolved battles can be
  kept out of the counts 2. Your four suggested scenario statuses are fine. 3. We can delete
  the "legacy" files." The questions as put: how to count `unresolved` episodes (recommended:
  out of the win-rate denominator, their count printed beside every rate); the list of
  scenario statuses (recommended: current, held out, candidate, retired, written on each entry
  rather than inherited); and which benchmark designs are over (recommended: delete the
  October tactic cards and small scenarios at a tagged commit, with no legacy directory, after
  splitting out what the lines witness still uses). Read as (Claude's reading, for each
  change's card to confirm): the count of unresolved episodes stays visible beside each rate;
  the other outcome labels are not covered; statuses are no longer inherited through `base`;
  the deletion covers tracked code, tests and scenario entries, with its exact list shown to
  the owner first, and leaves `runs/` evidence, register rows, the log and history pages.
  Nothing implemented; the plan is the report's "Plan after the owner's decisions".
  Then, the same day, goal verbatim: "Implement the plan". Answers to its three questions:
  on the deletion list (`runs/terminal-bench-review-20261115/impl/deletion-list.md`: cards.py
  and the `card` command, 23 of calibration.py's 25 classes, their tests, 14 plants, 8
  JUDGEMENT lines in cards.py and 47 of 165 scenario entries): "Delete all of it
  (Recommended)"; on whether ReplaySchedule's identity hash should leave `status` out, since a
  new status word would otherwise refuse every win recorded before it: "Leave status out
  (Recommended)"; on the status of each of the 118 remaining entries (`impl/status-mapping.md`:
  the mirror current, 63 under development candidate, 30 kept October entries retired, none
  held out, the 24 harness entries without `expect` no status): "Approve this mapping
  (Recommended)". Built on branch `tb-plan-impl-20261115`; three of the 23 classes on the
  approved list (PriorityStrike, LineTeam, LineTeamReserve) were kept after a review found
  current pages still name them, which the list had not said. Asked about those three: "Keep
  the three (Recommended)". Asked about landing the six commits (head `d1742a3`): "Merge and
  push (Recommended)", with the tag `wh3-legacy-20261115`
  ([log](twwarhammer3/log.md#2026-11-15-october-designs-deleted-one-outcome-label-a-status-on-each-scenario)).
  Asked which of the plan's remaining items to build now (one question, several answers
  allowed), the owner chose all four: "F1: readings off witnesses (Recommended)", "F6: replay /
  re-read / keep table (Recommended)", "F8: evaluation page headers (Recommended)" and "Split
  the scenario file". Built on branch `tb-plan-rest-20261115`
  ([log](twwarhammer3/log.md#2026-11-15-readings-off-the-witness-modules-scenario-files-by-family-change-levels-page-headers)). The F6
  table is a proposal marked `JUDGEMENT?`; choosing to have it written did not approve its rows.
  Asked how that branch should land (seven commits with this record, head `b5381d6` when
  asked; the question listed 11 path-only edits to JUDGEMENT lines, comment or loader-call
  lines in 7 agreed-check test files and 2 new `JUDGEMENT?` markers): "Merge and push
  (Recommended)". Asked what a controller's source hash should cover now that a witness's
  shared values are in its `*_facts.py` (hash the facts file too, leave it with the marker, or
  decide later): "Decide later". The marker Witness hash in `controllers.py` and the
  review-queue question stay open; nothing is built on either reading.
  After it landed at `5696274`, three more questions, each with a recommended option. Which
  rule the change-levels table in `benchmark.md` should state (the readers' rules stand, the
  table as proposed, or later): "Decide later". Where the four markers whose values partly
  moved to the facts files should be (leave them, move them to the facts files, or later):
  "Decide later". What to do about the two wrong sentences in the commit messages of `1821b30`
  and `a61164f` (leave them with the log's record, or add git notes): "Leave them
  (Recommended)". So the table stays a proposal marked `JUDGEMENT?`, the four markers stay in
  the witness files with their pointer lines, and history is not rewritten.
- 2026-11-14 (code-quality review), goal verbatim: "Review and address the issues identified.
  Let's improve our codebase." Answers: which controller files the cleanup may edit, since
  `controllers.card()` hashes each policy's source file into its card identity: "Team files only
  (Recommended)" (team.py, commander.py and graph_goals.py, no behaviour change; scripted,
  calibration, llm, skills, local_team and the witness modules wait for a version bump); one
  rule for trace readers' truncated or invalid lines: "Leave as is (Recommended)"; fixture-only
  edits to tests the agreed check `pytest -ra tests/twwarhammer3` names: "Yes, fixtures only
  (Recommended)". Branch `code-quality-20261114`. Then, on the branch's five retargeted plants
  and three path-only JUDGEMENT edits (rests-on now names protocol.py): "Approve all
  (Recommended)"; on landing it with this morning's 7 unpushed commits: "Merge and push all".
  Asked again after the first landing: the controller-file findings (3 identical copies only,
  5, 7, 8, llm.py's ticket line, cannae.py/lines.py comments, the Lua apply_order): "Everything
  now" (new source and pack hashes from that revision); the check.py and benchmark.py splits:
  "Do both now"; landing that round: "Merge and push". For the controller-file round: "Merge
  and push (Recommended)"; its 22 diagram plants (file field now scripts/diagram_files.py) and
  local-v2-witness-rejection-not-retried (on forget_refused): "Approve all (Recommended)".
  Then, on what the agent had left by its own choice: finding 7, a controller base class (only
  three no-op methods; play must keep probing optional methods for external controllers): "Skip
  it (Recommended)"; the witnesses' differing `_send` resend rules and `inside`: "Leave as is
  (Recommended)"; LLMPolicy's `benchmark=True` option: "Keep the option (Recommended)".
  Asked about the rest of findings 4, 5 and 10 and the review's lower-priority items: "Let's
  wrap this up for now. Low-priority suggestions can be discared" (read as: leave the rest of
  4, 5 and 10 as they are; drop the lower-priority items).
- 2026-11-14 (away window from 03:18), goal verbatim: "Make progress and improve the repo. Do live
  game runs as needed. $20 budget if needed. I won't be around to answer questions." Brief:
  `runs/haengju-20261114/brief.md`.
- 2026-11-13 (four more choices from the 2026-11-08 audit), answers: checkpoint Lua with a
  non-ASCII character, which the agent would cut short: "Refuse non-ASCII Lua (Recommended)"
  (checkpoint.py refuses it; agent unchanged); suite scenarios without a page question:
  "A row for every scenario (Recommended)"; repeats of one pair on the suite page: "First battle
  everywhere (Recommended)"; BQ4 (authoring stops on one provider error) and P4 (watch's spend
  misses uncertain charges): "Fix both now (Recommended)". Asked again for P4 once its fix was
  found to edit src/gameai/llm.py, which moves Spire's source fingerprint too: "Fix in gameai now
  (Recommended)".
- 2026-11-13 (three choices from the 2026-11-08 audit), answers: the suite's refused share:
  "Engine only, validation beside (Recommended)"; the commander dropping a stop from its last
  call: "Fix now (Recommended)"; team pages' view age counting the dispatcher's empty polls:
  "Count member replies only (Recommended)" (with comm-structure-20261108.html rebuilt).
- 2026-11-13 (quota refusals and Ctrl-C), answers to two questions: for a provider's quota or
  credit refusal, which play counted as the model's forfeit: "Stop like 401/402 (Recommended)";
  for what a job stopped by Ctrl-C during its final copying records: "interrupted, readers skip
  it (Recommended)" (status interrupted; benchmark readers skip a copy-interrupted trial, while a
  Ctrl-C during controller close keeps today's count). Interview question 18 and the Ctrl-C
  known issue.
- 2026-11-13 (witness refusals and push), answers to two questions: for the Cannae witnesses'
  (cannae.py, 7) and the Alesia lines witness's (lines.py, 4) bare PolicyFailures, which
  `play.is_forfeit` counted as forfeits: "End the battle (Recommended)"; for pushing main's 14
  local commits, including `49a6d44`: "Push all 14 (Recommended)". Pushed at `685b409`. Then, on the agreed check "WH3 Cannae
  fixed rule on harder B", where a CentreSupport refusal now ends a launch with no engine
  outcome: "Relaunch once, then unplayed (Recommended)" (one relaunch; a second refusal leaves
  the case unplayed and reported, never a win or a loss). Recorded in agreed-checks.md.
- 2026-11-13 (goal re-armed at 10:28): "Goal set: again", read as continuing the overnight goal.
- 2026-11-13 (overnight window), goal verbatim: "keep trying to make progress overnight autonomously".
  Names no budget, game window or return time: offline only at $0 under docs/autonomy.md.
  Brief: `runs/overnight-20261113/brief.md`.
- 2026-11-12 (battle report missing data): "Show the comparison as unavailable (recommended); keep all known outcomes and flag the missing data." Applies when arms have equal win rates but either lacks the suite tie-break data. Evidence: `runs/battle-review/report-review/`.
- 2026-11-12 (battle review), goal verbatim: "Let's review our battles carefully and ensure that they're working as intended. Take the opportunity to see if we can improve the code to better organize it, simplify it, remove bloat, de-slopify it, etc". Work and evidence: `runs/battle-review/`.
- 2026-11-12 (two-hour autonomous window), goal verbatim: "Continue to make progress on the project while I'm away for ~2h. You are free to run game sessions as needed. Budget $20."
  Brief: `runs/comm-feedback-20261112/brief.md`. Unanswered benchmark choices remain open.
- 2026-11-11 (one-army diagnosis window), goal verbatim: "Keep making progress autonomously.
  You are free to run games. Budget $20. I'll be back in a few hours."
  Continues the one-army next-steps discussion. Brief: `runs/comm-diagnosis-20261111/brief.md`.
  New exploratory work is authorized; unanswered scoring, verification and design questions
  remain open.
- 2026-11-11 (benchmark progress window), goal verbatim: "Let's make progress. $30 budget.
  I'll be back in like 10 hours." Follows the three-way single-army Cannae next-steps
  discussion. Brief: `runs/benchmark-progress-20261111/brief.md`. Resumes progress and
  exploratory pilot work within that window; adopts no verification method, score,
  readiness gate or architecture ranking.
- 2026-11-11 (cleanup answers): "Delete all four (Recommended)" applies to `v11-keys`,
  `wh3-rules-v21-attack-path`, `gate-xdist` and `team-check-battle-time`, including remote
  branches where present. For `wh3-human-opponent`: "Keep branch and worktree".
  For training, the owner first chose "Merge as experimental (Recommended)", then answered
  the replacement question "Archive branch (Recommended)" after the three reproduced
  defects. The later archive answer supersedes the earlier merge answer. Preserve training
  code/results under `archive/spire-local-rl-20261111`; start no runs.
- 2026-11-10 (unmerged-work cleanup), goal verbatim: "Let's clean up our unmerged work by either merging it if it makes sense or deleting the branch if it doesn't. You can ask me if you're not sure. Probably we've been accumulating a lot of garbage."
- 2026-11-10 (communication-study choices and test-cleanup review), owner answers:
  "Communication won't be necessary to win for every single version of our benchmark. It's just
  one type of experiment that we will do, to see how it performs and compare to other approaches."
  For the cleanup drafts: "Review and see what's worth combining, if anything." For team structures:
  "Compare all 3." For forced messages: "Not sure I get it. Use a reasonable baseline for now."
  For runs: "Let's leave the runs for later". Compare peer messages, an inbox-only commander
  and a commander with the army's visible battlefield. Codex retains the existing one-or-two
  messages per captain reply as the provisional baseline, including rejection of invalid replies;
  commanders may send none. This choice rests on JUDGEMENT
  `docs/twwarhammer3/communication-structure.md` Forcing rule. This delegates a baseline,
  approves review of the cleanup drafts,
  and defers runs; it adopts no run count, scoring rule, verification method or cleanup merge.
  Review evidence: `runs/cleanup-review-20261110/`.
- 2026-11-10 (four-hour single-army window), goal verbatim: "Continue to make progress towards our multi-agent benchmarks (single-army) and improving the repo in general (for instance, we probably have some trash to clean up). I'll be back in like 4 hours. We can set an API budget of $20 if needed". Brief: `runs/single-army-20261110/brief.md`; existing pending benchmark choices remain open.
- 2026-11-10 (two-hour autonomous window), goal verbatim: "Proceed for the next ~2 hours with any goals that don't depend on me, including live battles as needed. We can set a $20 budget for this session. Also, if there's anything interesting in our latest runs to add to our main benchark HTML, we should do so." Brief: `runs/benchmark-window-20261110/brief.md`. Existing pending benchmark decisions remain open.
- 2026-11-10 (one-army communication benchmark follow-up), goal verbatim: "Proceed with the
  next planned steps. Use live games freely. We can set a budget of $20 if needed. If you finish
  before I return, take your time to review the code and tests, clean up any leftover garbage,
  etc." Continues the communication-study handoff's construction and testing steps; brief
  `runs/comm-next-20261110/brief.md`. No exact verification method was separately agreed.
- 2026-11-09 (test reliability), goal verbatim: "Let's improve our tests. Address clear gaps,
  simplify what you can, remove redundancy. Let's make our tests more reliable and
  trustworthy." Follows the review that identified ineffective mailbox fault hooks and
  ad hoc coverage reporting. No new benchmark rule or verification threshold was adopted.
- 2026-11-09 (historical siege evaluations, after the offline build), `/goal` verbatim: "I approve
  models using siege orders. I aprove point 3 too. The rest I'll check later. For now let's just
  review the tests, design, etc from a different perspective to see if we catch any different issues
  and try to improve these battles". Point 3 was the two exit-check items of 050020e: the five
  Haengju page markers stating the built values (for example releases at 150, 300 and 450 s) and the
  re-anchored plant `recording-copies-before-identity-check`. The siege orders are the llm.py change
  parked on branch `izmail-llm-orders`. The rest of decision 15 waits; no game window is named.
- 2026-11-09 (agent context loading), goal verbatim: "Investigate the context-loading proceess
  as you start working on a goal. Let's try to optimize this proceed to load the correct
  information when needed, avoid loading unneeded context and make the start of each session
  for Codex and Claude Code as efficient as possible. Refer to Anthropic and OpenAI documentations
  for best practices". [Audit and changes](archive/context-loading.md); no verification method agreed.
- 2026-11-08 (more evaluation battles, after the Haengju plan), verbatim: "Well if we have multiple
  good ideas for battles, we should implement them! We just need to make sure that their eval
  methodology is good (in a concrete, legitimate way)". Answers to two questions: game time "Build
  now, game when I say (Recommended)"; battle set: "We can try to build those sieges but let's make
  sure we're adapting them well to WH3's game modes" (Haengju, Malta 1565, Belgrade 1456, Alesia and
  Izmail). Offline building only until the owner names a game window.
- 2026-11-08 (WH3 second evaluation battle), `/goal` verbatim: "Research and identify one good battle
  that we can use as our second eval battle for WH3. It should be a real-life siege battle where one
  side had a clear disadvantage compared to the other side but still managed to win through
  tactical superiority. Consider our eval/benchmark guidelines and research materials carefully.
  Don't implement it yet, just write a careful, detailed, concrete plan for it."
  [Haengju plan](twwarhammer3/haengju-eval.md); planning only, nothing built, run or measured.
- 2026-11-08 (night window for the communication-structure study), verbatim: "Implement up to stage
  3. I'll let you run overnight and will be back in ~10 hours. We'll set a budget of $10 here. Let's
  ensure that the evals are working properly. Verify that the metodology is good (we have collected
  some research material and guidelines to help with this). See if you can make things more
  interesting (in terms of relevance, uniqueness, novelty, and whatever else) along the way if you
  spot a good opportunity to change anything Since we have plenty of time available until I return,
  you can also do additional useful things such as updating our visual benchmark HTML with the
  results here. If you're done with all this and still have free time, you can start researching,
  designing and implementing more battles (without raising the budget though)." Brief:
  `runs/comm-build-20261108/brief.md`.
- 2026-11-08 (WH3 peer messaging against a commander in one army), verbatim: "I think one
  interesting thing that we can study is battle performance for one-army multi-agent when the
  army's agents are allowed (and forced) to communicate directly with each other vs some kind of
  "captain" agents being forced to communicate exclusively with a commander that might
  potentially have access different information compared to them. We can test this initially
  with the Cannae battle, and later we can think about expanding the idea. Write a detailed spec
  for this." [Spec](twwarhammer3/communication-structure.md); planning only, no run, check or
  spending selected.
- 2026-11-06 (CLAIM statements): asked on 11-05 how to add a CLAIM statement for unverified
  claims, "to see if it helps agents avoid working from assumptions and overall incorrect
  information". After the study (`runs/claim-markers-20261105/proposal.md`): "Reviewer and copy
  rule only" (the proposed AGENTS.md edit stays out), "Test first (Recommended)" for the mark
  itself, and "Correct both (Recommended)" for two false doc sentences.
- 2026-11-06 (WH3 research focus): write a simple, concise spec to keep the project focused.
  Include AI evals/benchmarking (possibly primary, undecided), multi-agent systems and LLMs;
  consider RL, LLM post-training and robot learning, including throughput/resource limits.
  Use the collected research and other papers if needed; include closely related subtopics
  and mark judgement calls for later review. [Spec](archive/research-focus.md).
- 2026-11-05 (game disk and Steam terms): "We should delete the game disk. It's not being used
  right now." Disk `wh3-mp-20261103d` (250 GB, project `wh3-benchmark`, us-west1-c) was deleted at
  16:29 UTC, unattached, with no snapshot or image, so any later VM session starts from a new game
  install and Steam login. "The Steam terms are fine here." This answers the question raised that
  day about Steam Subscriber Agreement section 4.C (updated 2026-09-10) for this project.
- 2026-11-05 (after window 1, four answers): second $0 screen "Yes, start now (Recommended)"; trying
  for a timer win "No"; deciding checks "Accept rows 3 and 4, win stands (Recommended)"; the goal
  "Yes, once the choices above are done (Recommended)".
- 2026-11-05 (Cannae window, answers to three questions): game window "Yes, start now (Recommended)";
  harder force for A and C "Yes, before the window (Recommended)"; deciding checks "Review after the
  window (Recommended)". Nothing is agreed in `agreed-checks.md`.
- 2026-11-05 (benchmark improvement): `/goal` "Read runs/cannae-build/handoff.md and improve the
  benchmarks." Named no game plan or spend; carried out offline ([proposed deciding checks](twwarhammer3/cannae-eval.md#proposed-deciding-checks-2026-11-05)).
- 2026-11-05 (harder Cannae construction): selected "Screen the harder Cannae candidate
  (Recommended)": replace the four front enemy Swordsmen with Greatswords and screen
  passive hold, nearest-enemy and the existing witness as a separate unverified candidate.
- 2026-11-05 (C model-interface smoke budget): selected "Up to $5 from the existing
  Anthropic allowance (Recommended)" for one C interface smoke checking real model
  replies and latency, without a model-strength claim.
- 2026-11-05 (Cannae implementation window): "Implement the 3 planned versions for the
  battle of Cannae eval in WH3. Test them and make sure they work well. Battle C is having
  its plan finished by Codex in a parallel session as we speak. I'll be away for like 10
  hours. If you finish early, research and implement different battles (historical or
  otherwise) that would prove interesting, highly challenging tactical settings. These
  battles should be diverse to test many different aspects of tactics, and we should
  take advantage of WH3's unique setting whenever possible. Take note of the repo's goal
  overall: I'm trying to better understand these models, test their capabilities, etc,
  while building a portfolio and potentially publishable research project along the way."
  Implementation/evidence: [Cannae construction](twwarhammer3/cannae-eval.md#construction-in-progress-2026-11-05).
- 2026-11-05 (Cannae limited communication): add a third separate battle studying a complex
  plan executed through synchronized manoeuvres by multiple agents sharing one army, with
  limited communication inspired by ancient methods. [Battle C](twwarhammer3/cannae-communication.md)
  separates prebattle agreement, local initiative and signals/couriers from recognition (A)
  and adaptation (B). Exact historical channels are not established; the proposed partition,
  sensing, transport rules and deciding checks await selection. Planning only; no run scheduled.
- 2026-11-05 (Cannae recognition and improvisation): distinguish tactics an LLM might
  recognize or have memorized from a situation requiring decisions on the spot; use
  separate eval battles to compare them. [Two-battle design](twwarhammer3/cannae-comparison.md)
  proposes fresh commitments and controls. The direction is selected; exact mechanisms,
  checks and runs remain unselected, and no claim about training provenance is established.
- 2026-11-05 (eval content scope): "For this we can consider any faction as well as lords.
  Those restrictions were just for multiplayer battles on a VM, which you should adjust
  in our notes." General local evals and single-client model teams are unrestricted by
  those VM fixtures. [Scenario scope](archive/scenario-guidelines.md#the-scenario-specification)
  and [VM plan](archive/vm-team-plan.md) distinguish the contexts.
- 2026-11-05 (historical tactical eval plan): identify one well-known, difficult situation
  reasonably adaptable to WH3; write a detailed repo plan following the eval guidelines,
  with judgement calls left for the owner. Research direction stays open, including
  decisions, anticipation and multi-agent harnesses. [Cannae proposal](twwarhammer3/cannae-eval.md);
  planning only, no implementation, live run or measurement method selected.
- 2026-11-05 (stop timing investigation): "I actually don't think the problem of studying
  timing is that interesting for now. Let's wrap it up and take note of next steps."
  This supersedes continuing the 18-attempt comparison: stop the queue, retain completed,
  interrupted and unstarted attempts, record the findings and leave further timing work
  unscheduled. [Wrap-up and next steps](twwarhammer3/support-timing.md#stopped-comparison-and-next-steps).
- 2026-11-04 (first pilot placement repair): "Use the proposed translation (Recommended)"
  after a failed setup check and a video showing a cliff edge. Shift all three starts by
  z = −160 m: Swordsmen `(0,-160)`, Knights `(-100,-100)`, Greatswords `(0,-320)`.
  Preserve spacing, facing, armies and timing treatments; version and recheck setup/routes
  before the 18 attempts. Original failed pilot/plan remain in the evidence.
- 2026-11-04 (support-timing verification): "Let's carefully verify the new scenario.
  Ensure it is working properly and measuring things correcly. We have to ensure that it
  is useful and reliable." Then "Use the proposed exploratory rule": the 18-attempt
  procedure, 3/3 versus 0/3 wins or the stated HP contrast, and independently confirmed
  later contact. Check setup and action effects first. This authorizes this scenario's
  live checks; three attempts per arm do not establish a reliable effect size or ranking.
  [Agreed procedure](twwarhammer3/support-timing.md#repeatable-live-check).
- 2026-11-04 (first-scenario implementation): "Implement the plan in a fresh context."
  Build the supplied infantry-support/cavalry-timing candidate, diagnostics, separate
  owner-demonstration recorder and event annotations. This supersedes the earlier
  planning-only boundary for that implementation. Numerical choices remain proposed
  judgments; the exact live procedure must be agreed before game work. See
  [the implementation and proposed check](twwarhammer3/support-timing.md).
- 2026-11-04 (scenario-plan replies): "Update the plan accordingly, without implementing
  anything yet." Start with two scenarios, simpler then more complex, adding the next only
  when the previous seems complete, reliable, trustworthy and validated. Eventual scope is
  open. Winnability: "Probably a human win by me, manually, with me (and only me) being able
  to pause a battle to make it easier for me." This is tentative human evidence; only the
  owner gets the pause exception, never agents or models. Help determine measurement validity
  and research LLM judges for tactics. Easy scripting may be useful later, not an initial
  priority. Consider health/morale plus cost, latency and other metrics; details later.
  Reservation remains undecided. "We can try to have one overall ranking." Probably recheck
  after game updates; exact triggers/checks remain open. [Updated plan](archive/scenario-guidelines.md#current-plan-and-owner-decisions),
  [judge research](archive/tactic-judges.md). No new scenario, scorer or check adopted.
- 2026-11-04 (writing in the owner's voice): on portfolio copy, "The text reads like AI slop
  though. For instance, everything is a punchline. A bit painful to see. Make it read more
  like me and take note of that to avoid repeating this mistake in the future." Applies to
  public and owner-voiced text: plain connected sentences, facts without commentary, headings
  that describe the section. Their earlier rules still hold: American spelling, no semicolons
  or em dashes in visible text (portfolio `f1c66e0`).
- 2026-11-04 (scenario guidelines): write strong WH3 evaluation-scenario guidelines using
  the research collection, with diverse complexity, duration, maps and likely tactics;
  address winnability, intended measurement, game mechanics, engine quirks and multi-agent
  specifics. Mark judgement calls for later review. The preceding direction remains:
  "Let's think about this without evaluating anything yet."
  [Guidelines and choices](archive/scenario-guidelines.md); no game run or new check agreed.
- 2026-11-04 (suite page, wrapping up): on whether the page is clear: "It seems ok for now. Another
  model has been making changes to it in parallel. Let's wrap up here without interrupting it".
  Small maps or overlap: "Keep both for now, I'll review later". More battles: "Stop here for now".
  Then: "Let's commit and wrap it up". This is not a verdict that the page is clear.
- 2026-11-04 (unit ownership): "Can we add some kind of indicator to clearly show which
  units belong to which agent? Maybe we can slightly vary their colors, maybe we can add
  a tag. See if you can figure out what works best."
- 2026-11-04 (follow-up cooperation pass): "Let's do another pass from a different
  perspective and see if we can continue to improve it."
- 2026-11-04 (cooperation research goal): "Use our collected research materials to identify
  ways to improve our WH3 benchmark. Don't overcomplicate. Don't overengineer. No bloat,
  no slop. Let's improve the ways we measure and visualize real-time agent cooperation
  and potentially coordination. Consider carefully how the WH3 setting relates to robotics,
  multi-agent systems, and other topics in these different domains. Also consider carefully
  how our setting differs from them to avoid making wrong comparisons. Let's get simpler,
  more fundamental points right before thinking about details. I prefer visuals and
  animations to words whenever possible. Pay attention to what's unique about the WH3
  setting. Take inspiration from the paper's ideas as well as their code. Think about how
  we might convey information more easily and cleanly to a human reader."
- 2026-11-04 (suite page, second direction): page "Not clear yet"; too much to read, and the replay
  map, timelines, start maps and the battles themselves all fall short. "Saying "west group" or
  "east group" doesn't help. We should name the models instead and the colors should highlight
  who is controlling what. We should also experiment with overlapping the visuals for different
  methods and models (seeing if we can avoid visual clutter) to see if that helps demonstrate
  coordination and compare differences in decisions by each team". Tips test: "Yes, run it", once
  the page work is settled: one model given battle tips like commander's, about 6 battles and $1.
- 2026-11-04 (suite page, after the overnight run): "Make sure the suite is visually clear. For a
  coordination task, it's not visibile who is supposed to be coordinating with who and how or why.
  There's somehow too much info on the screen and yet the most important ideas are missing. Let's
  improve how the most interesting pieces of information are conveyed in the benchmark, and reduce
  visual clutter and confusion."
- 2026-11-04 (during the overnight run): "Let's test the graph approach btw". The `gap` arm, graphs
  a model writes before each scenario, is in the running comparison.
- 2026-11-04 (overnight benchmark goal): "Work on improving our benchmark, focusing on
  multi-agents. I'll leave you running overnight and won't be around to answer questions.
  Use the research materials we collected as references. We should come up with a decent
  number of challenging, interesting scenarios, think about how to improve the benchmark's
  metrics being measured. We should think about how to best compare control methods such as
  single LLM, GaP, and others, to see which approach performs best across different
  dimensions. Overall, let's make good use of this time by improving our benchmark as much
  as we can. No slop, no overengineering, no bloat. Verifiability is crucial. Let's try to
  create an interesting, useful benchmark. You are free to spend money, although we should
  try to minimize costs. Use a cheap Anthropic model." (Spelling corrected.) Game time and
  paid calls authorized; brief and cap: `runs/coord-suite-20261104/brief.md`.
- 2026-11-04 (future portfolio, record only): "this ... will be an important aspect to
  highlight in my portfolio website. Let's write it down without changing the portfolio yet".
  Preserve these examples of the owner's research direction and experimental judgement:
  - Framed the question of knowing a tactic versus executing it under variable response
    latency, with battles continuing at normal speed (owner, 2026-10-18 evening):
    [latency question](archive/latency.md#the-question).
  - Required agreed, repeatable checks before calling features verified, and visible
    `JUDGEMENT` markers for agents' decisions about benchmark meaning and verification:
    [verification rule](../AGENTS.md#verification-hard-rule), [decision tracking](judgement.md).
  - Drove the checkpoint-restoration goal and expanded siege checks; personally built
    towers during testing. The subsequent checks exposed construction state that native
    checksums alone did not cover: [checkpoint method](twwarhammer3/checkpoints.md#the-check),
    [checksum limits](twwarhammer3/checkpoints.md#limits),
    [manual-tower record](archive/2026-10/log.md#2026-10-25-recreated-manual-towers-restore-during-construction-and-after-completion).
  Future framing: directed and tested agent-built experimental infrastructure, supplying
  research questions, requirements and judgement; Codex and Claude Code did much of the
  implementation. Git author names alone do not establish personally written code.
  These examples support an engineering case study; model rankings, general learning gains
  and a claim of a research breakthrough remain unverified. No portfolio edit is requested.
- 2026-11-04 (project purpose): "my goal is to better understand how AI models work.
  How they are performing, how they make decisions, how they compare to each other, etc.
  That's why I'm focusing on benchmarks and evaluations." This goal applies across the repo.
  Games are used largely because they offer "a very visual, concrete way to achieve this goal".
- 2026-11-04 (multiplayer foundation implementation): "Implement
  runs/wh3-multiplayer-foundation-plan/worktree/docs/twwarhammer3/multiplayer-control-foundation.md".
  Supersedes that document's planning-only restriction. Implement the full foundation;
  the separately stopped paid VM continuation is not restarted by this request.
- 2026-11-04 (foundation reference probe): owner chose "Use a local window after the
  current game closes" for a bounded deployment-readiness reference probe, with no cloud
  VM or paid calls. The previous checkpoint game has since closed; recheck before launch.
- 2026-11-03 (disk expiry): "$25 a month is a problem ... It shouldn't stay allocated
  forever. Maybe we can set the storage to be deleted about one day after creation."
  This supersedes indefinite retention: preserve the new game disk between compute
  sessions, then schedule its deletion about 24 hours after creation; disclose daily cost.
- 2026-11-03 (retain game storage and handoff): "It's fine to have some storage costs
  as long as I'm aware of it. We shouldn't have to redownload the entire game again
  right now." Keep the game disk across compute sessions; disclose recurring storage.
  The prior disk had already been deleted under its original plan, so that copy cannot
  be reused. Assistant disclosed about $25/month prorated for the new 250 GiB disk.
  Owner also asks to wrap up for a fresh chat; preserve a concrete handoff.
- 2026-11-03 (GCP retry): "We can start a new VM, yes" accepts the pending proposal
  for one additional session capped at $5 and three hours with automatic deletion.
  "Hopefully one with lower latency this time." Record the previous workflow problems
  and make this attempt more time-efficient. Prior spending remains recorded separately.
- 2026-11-03 (multiplayer foundation plan): "Remember that here we will not implement
  anything. We will just write the plan to implement later." Save the
  [plan](twwarhammer3/multiplayer-control-foundation.md) and summarize the approach and tests
  in chat. In the planning interview the owner selected "Small targeted hooks" and
  "Lifecycle plus sync evidence". On fallback: "I'd rather avoid depending on the UI. In
  the future we'd still like to investigate the possibility of a headless run. We can use
  the UI initially if there's no better way", but it is not a permanent solution. Selected
  "Use this acceptance check": six fully automated matches, three per host, plus targeted
  failure tests, exact-tick evidence and no manual recovery in passing matches. This agrees
  the acceptance structure; detailed marked refinements remain proposals, no check has run,
  and writing the plan does not authorize implementation or additional spending.
- 2026-11-03 (Land checkpoint readings): owner chose "Use the existing live-value rule
  (Recommended)": extend the siege rule to Land, require exact numeric morale/speed
  readings, and keep cached stat-panel differences as diagnostics. Preserve the first
  strict failure; verify a fresh run with the new readings.
- 2026-11-03 (multiplayer mod API, later): "We should take a note to investigate later if we
  can modify the Lua API, the mod, etc in order to make this sort of functionality (e.g.
  exposing the functionality of the Start Battle button) easier, faster, more reliable and
  less error-prone. We've been struggling too much with this sort of thing and the mod isn't
  multiplayer-friendly so there will be many more issues like that (and worse)". Recorded in
  [mp-next-steps.md](twwarhammer3/mp-next-steps.md#later-a-multiplayer-friendly-mod-api).
- 2026-11-03 (WH3 checkpoints): "Let's update our checkpoint feature to the new version as
  well" (9.0.5/build 26403568); then "This might be a good time to try the live process".
  After holding launches, owner resumed: "I think you can try running the game now".
  Run the agreed live checks; preserve the existing comparisons and tolerances.
- 2026-11-03 ([multiplayer next steps](twwarhammer3/mp-next-steps.md#owner-decisions)):
  "1. Sure 2. Yes. 3. You can do whatever works best for you. 4. Seems fine 5. We can keep
  it alive for now. Let's take note of these decisions without starting the implementation
  yet": control clients may press their own Start Battle; fixed observation grid in
  multiplayer only; worker link Claude's choice; VM auto-logon; keep the game disk.
- 2026-11-03 (first multiplayer battles): "We should extend the lifetime of the GCP storage for
  a few days too" (applied: game disk kept until 2026-11-06 21:09 UTC). "You should ideally
  require less help from me as we go"; "we should investigate how you can automate lobby
  creation later".
- 2026-11-03 (VM team plan decisions): "you are allowed to spend $10 for now, but let's try to
  minimize the costs. The units are indeed more limited in the VM, so it's fine to use a more
  restricted set." The second account has only the Boris Todbringer DLC, which does not give
  access to all base-game factions. "The two Steam accounts are already added as friends. The
  licencing is fine so don't worry about it." Applied: [VM team plan](archive/vm-team-plan.md#owner-decisions)
  decisions 5-7 and 9; the $10 read as a new cloud allowance from $0.
- 2026-11-03 (WH3 update): "WH3 has received an updated on Steam. Let's re-pin it in our
  code to work with the latest version". Re-pin the normal runtime to the completed local
  9.0.5/build 26403568 install; native checkpoint support remains a separate build guard.
- 2026-11-03 (Boris scenario research): research distinct WH3 battle setups for the account
  entering through Boris Todbringer's standalone End Times pack, with Empire on either
  side; cover mechanics, competitive play, unit/faction variety, terrain and model/team
  behaviour. [Catalogue](archive/boris-scenarios.md); scenario adoption remains open.
- 2026-11-03 (VM setup efficiency): battle setup takes too long. Save and reuse the
  graphics configuration; with working storage, check it once rather than navigating
  graphics settings on every launch. Owner wants the assistant to establish the Windows
  graphics session without requiring them to open RDP. Record this as follow-up work;
  unattended startup and operation without a viewer are separate, unverified capabilities.
- 2026-11-03 (VM deployment): the blue "Start Battle" button must be clicked before
  timing; a static deployment screen is not a running battle or evidence of a freeze.
- 2026-11-03 (verification, empirical and formal): "Something to think about in the meantime:
  we know that our code needs verification, but we can be more articulate and precise about
  this. We need, more specifically, a combination of empirical and formal verification. Not
  sure how formal verification would apply to our project, but it's something worth keeping
  in mind and taking note of." Applied: a proposed section in
  [testing.md](testing.md#empirical-and-formal-verification) (`0b9054e`); nothing adopted.
- 2026-11-02 (VM account clarification): "All the others are not enabled for that
  account since we have a limited DLC that granted access to the base game"; only
  one Khorne unit was available. This supersedes the assumption of a full WH3 base
  roster. Discover selectable units on the actual client; the DLC is Boris Todbringer.
- 2026-11-02 (VM graphics): "It's in the main menu now. I lowered graphics settings
  from Ultra to Low". Record Low as the configuration for this compatibility check.
- 2026-11-02 (VM freeze evidence): "Use the three-second limit": investigate a
  possible stall after more than three seconds without advancing game-time readings;
  recording gaps over three seconds make the interval inconclusive. Neither passes
  based on average speed alone.
- 2026-11-02 (VM manual handoff): record the WSL/RDP/Windows-login/Steam procedure.
  Owner reported that new output hides earlier instructions; repeat the full login
  steps together when handing over and keep them visible in the status question.
- 2026-11-02 (second Steam account content): owns WH3 and only "Boris Todbringer
  Lords of the Endtimes" DLC. Owner reports access to some Empire units, possibly
  more; the exact roster is not checked. Use a compatible army on that client and
  confirm selectable units in its battle setup before running.
- 2026-11-02 (GCP compatibility check): "Use this check": one small unpaused battle,
  120 seconds with Remote Desktop connected and 120 seconds disconnected; reconnect
  to confirm rendering. No crash/freeze, usable screenshots, battle time within 1%
  of Windows elapsed time. This verifies only the tested VM configuration.
- 2026-11-02 (GCP capacity fallback): "make our code more resilient ... by letting it
  try more regions". Add automatic region fallback under the existing cloud boundary.
- 2026-11-02 (GCP pilot budget and licence): owner chose "Approve $5 total, at most
  3 hours" for one Windows/L4 setup session including installation, with automatic
  VM/disk deletion at the deadline. This replaces the earlier $1 cloud cap and includes
  the cleanup tests. Second Steam account: "Yes, it owns WH3".
- 2026-11-02 (GCP setup, proceed): "Let's proceed with the plan for the GCP setup. We
  will stop after confirming that the game does work in the VM (or understanding why,
  if it doesn't)." Improve the cloud guidelines along the way; watch billing, avoid
  overengineering and hidden assumptions, use official GCP docs, and explain manual
  steps concretely and concisely. The initial $1 total limit was later increased above.
- 2026-11-02 (cloud guidelines): "write some guidelines in our repo for cloud usage",
  including prevention of accidental billing and the project ID. "Be concise, no slop."
  [Cloud usage](cloud.md) records the boundary, cleanup requirements and test evidence.
- 2026-11-02 (GCP setup, discussion before deployment): owner logged in through WSL,
  names project `wh3-benchmark`, and says "Boundaries for now will be $1". Before
  instantiation, "first ensure that whatever we instantiate can be automatically
  deactivated/deleted when not in use to avoid accidental billing charges". Discuss
  how and check the login; this does not select a cleanup design or authorize a live
  cleanup test. The second Steam account is prepared; its WH3 licence is not confirmed.
- 2026-11-02 (light factory, several agents in one repository): goal "Continue to improve our
  light factory implementation. No slop, no overengineering, no bloat. Simplify what you can.
  Codex is working in a parallel session, so be careful not to collide with it (and take the
  opportunity to make our processes more resilient to multiple agents working in our repo)."
  Asked whether to land the ended Codex factory session's uncommitted work: "Yes, land it
  (Recommended)" (landed as `0e8833f`). Asked which rule both agents follow, the options being
  own worktree, shared main with no leftovers, or decide later: "Own worktree (Recommended)",
  described as "Each session that edits files works in its own worktree and branch, and merges
  into main when done". Applied in [workflow.md](workflow.md#several-sessions-at-once)
  (`1fd0b6d`); its details (game jobs in main, the worktree as claim) are Claude's, marked.
- 2026-11-02 (cross-domain research reference): find one good published paper testing
  robotics against another domain and summarize it in the research references. Use it
  later to assess evidence connecting robotics or multi-agent systems with WH3.
  This request selects reading material; it does not adopt or run a cross-domain test.
- 2026-11-02 (initial one-army model-team comparison): active goal, "Complete the initial
  test and comparison for the one army multi-agent feature". Owner chose "Agree to this
  initial comparison": one fresh team battle and one fresh single-controller battle on
  `emp5-emp5`, same cheap Anthropic model at 1x; compare engine outcome, final condition,
  cost, calls and order age, retain failures, and keep the existing WH3 Anthropic ledger
  below $3 cumulative including earlier spend. The approved team test is the team arm;
  no strength claim from one battle per arm. Card: `runs/team-initial-20261102/card.md`.
  After the team run the owner clarified call accounting: "Agree: count captured API
  attempts" inside each exchange record, whose container can hold several retries.
- 2026-11-02 (retain earlier results): keep the earlier GPT Sol cavalry-flanking example
  visible with the new benchmark results, "until we find a better replacement at least".
  The canonical report retains the historical catalogue and its annotated Sol flank;
  the new mirror results keep their own scenario and scoring.
- 2026-11-02 (initial benchmark visuals): "Didn't we have an HTML file with visuals and
  benchmark scores? ... It should be considered a part of that". Integrate the initial
  benchmark with the existing visual HTML report, including its current scores and evidence.
- 2026-11-02 (session context audit): "Let's take note of these suggestions somewhere in our
  repo to plan their implementation later". Save the [context suggestions](archive/workflow-proposals.md#session-context-improvements)
  for later planning; this does not adopt the changes or their proposed comparison method.
  Follow-up: "Let's take note of these potential improvements as well" saves the
  [concurrent-work suggestions](archive/workflow-proposals.md#concurrent-work-improvements), also for later planning.
- 2026-11-02 (initial WH3 benchmark follow-up): "We should add 2 swordsmen to the enemy side
  to make it more challenging" after observing the standing army win. Version5 selects six
  enemy Swordsmen plus Great Cannon, still attacking; our five units stay unchanged.
  "We shouldn't be relying on screenshots to check health values for units. The game
  should be easily providing us that. If it currently isn't, we'd be able to modify it
  to enable that." Use the engine health API; the screenshot health-tolerance requirement
  is withdrawn. This does not establish challenge, balance or model strength.
- 2026-11-02 (later WH3 mirror confirmation in implementation thread): "Use that roster
  and role", answering the explicit proposal: replace enemy Crossbowmen with a Great
  Cannon, keep four Swordsmen, and make the enemy attack our unchanged army. Version4
  records this clarification separately from the earlier version3 composition below.
  Also approved keeping the old Crossbowmen readback case and adding separate Cannon tests.
- 2026-11-02 (WH3 mirror task, 02:27): after pilot-r4's `hold` battle stood still (we
  attacked, the AI defended): "This is bad. We should give the opponent an artillery then";
  from the offered options, "Cannon and AI attacks" (a Great Cannon replaces the enemy's
  fourth Swordsmen; the enemy attacks) and "Stop after this battle" for pilot-r4's last two
  pilots. [Profile](archive/benchmark-implementation.md).
- 2026-11-02 (WH3 model team): "1. ok" (merge `wh3-team-report`), "2. ok" (the pass list in
  `runs/overnight-20261031/b3/team-check-card.md`), "3. Model is a cheap ANthropic one.
  Budget at most $3, ideally way less"; first battle on `emp5-emp5`, chosen over the mirror
  task. [Next](twwarhammer3/multi-agent-implementation.md#next).
- 2026-11-02 (initial WH3 benchmark implementation): "Implement the initial version"
  in benchmark-implementation.md; "Use a cheap model from the Anthropic API"; "Keep
  this initial version simple." Agreed screenshot/engine-ending/health checks within
  1 percentage point, plus offline routing/recovery/missing-read/retry cases.
  After three setup failures: "Allow and record enemy AI toggles"; pin our initial
  toggles, record enemy choices and leave its control with the built-in AI.
- 2026-11-02 (WH3 benchmark follow-up, discussion only): use the game's tactical-unit
  health bars, not individual soldiers' HP; start with simple calculations and revise later.
  Start with one Empire-versus-Empire battle: three melee and one ranged unit on each side,
  plus our cavalry versus a weaker non-cavalry unit. Research other battles later.
  Choose and document reasonable initial settings, limits and public battle information.
  "No retries." Engine wins rank above losses. Propose simple, common-sense correctness
  checks; the owner asked what that meant, not to adopt an unseen check. This narrows the
  previous entry; it does not authorize implementation or game runs. Concrete delegated
  defaults remain marked in the [starter plan](twwarhammer3/benchmark-initial.md#first-version-follow-up-2026-11-02).
- 2026-11-01 (WH3 benchmark plan, no implementation): tentative score mainly from unit
  health, with lower morale reducing it and routing penalised more strongly. Research
  battle conditions later; the owner will review comparison options later. Tentatively
  count failures separately as errors instead of partially scoring them. Start the
  evaluation method from a related benchmark, then refine it; no particular reference,
  formula, weights, failure denominator or repeat count was selected. Details and the
  earlier failure-rule reconciliation: [plan update](archive/benchmark-implementation.md#owner-directions-2026-11-01).
- 2026-11-01 (WH3 knowledge skill follow-up): after the tactics research, consider a shared
  WH3 knowledge and game-mechanics skill for Codex and Claude Code. This is a reminder,
  not a built skill. The [tactics reference](twwarhammer3/tactics-reference.md) and
  [engine facts](twwarhammer3/integration.md) can supply material with version and
  verification limits intact.
- 2026-11-01 (WH3 benchmark references): compile three benchmarks including BEHAVIOR;
  investigate how tasks are created, what evaluations measure and how they work, inspect
  their GitHub implementations, explain WH3's real-world parallels and transfer limits,
  and save short reusable summaries for future sessions. Research does not settle the
  benchmark's pending definition or scoring choices.
- 2026-11-01 (code page, WH3 only): "I think the Slay the Spire box in the Map section of the HTML
  is just creating confusion there. Instead of having that, we should just omit that game and
  make it clear that we're talking about only WH3." Also: "multi-agent.html" "doesn't seem like
  the best name now"; "We should update the README with at least some of these visuals." Read as:
  the page is [how-code-works.html](how-code-works.html), "How the WH3 code works"; its map
  leaves Slay the Spire's paths out; the README's WH3 section shows the map and two views.
- 2026-11-01 (control methods on the page): "Find a good way to represent different army
  control methods that we will implement. For now we have the basic one, and then GaP. We need
  clean visuals for those too." Read as: the [page](how-code-works.html) draws each control method
  as it is built, now the basic one (the model picks the orders at each decision) and GaP
  (models write graphs that code plays); drawing GaP in the page itself rests on JUDGEMENT?
  docs/how-code-works.html GaP drawn in the page.
- 2026-11-01 (visual docs): "I like the general idea of helping me quickly understand how the
  code works in a visual, concrete, simple, intuitive way. That's by far the most important
  thing about that." Earlier (2026-10-31): make it "the main way I understand the structure of
  our codebase and execution of the code", keep it current as part of the factory, and avoid
  updating it "after every single commit". On the [plan](how-code-works-plan.md): "My answers:
  1a, 2a, 3a. About the three questions that need my 'yes', I agree with them." So:
  - `multi-agent.html` becomes a "How the code works" map of the whole repo, plus short
    stories built on real battles; today's tabs are frozen as an appendix (superseded
    2026-11-01: WH3 only, renamed, above);
  - refreshes run as away-window upkeep or on request, at most weekly and at most 100 API calls
    each;
  - small excerpts of recorded battles are committed in `docs/`, publicly: a standing exception
    to "run evidence stays out of Git";
  - three 2026-10-31 build answers change: a flagging script in `check.py` with 2-3 tests of the
    script; planned parts hidden by default; status colours behind a switch.

  The plan's other defaults were not answered one by one.
WH3:
- 2026-11-01 (native multiplayer observer smoke): "Okay, let's get this 1v1 battle out of the
  way ... Let's do it now." The owner played the proposed observer card's battle by hand; its
  optional check of the check was not run. Running it does not make the card an agreed check.
  [Result](twwarhammer3/log.md#2026-11-01-native-multiplayer-observer-smoke-one-battle).
Slay the Spire:
- 2026-11-07 (`/goal`, the same words as 2026-11-06's): "Continue the Slay the Spire training work. Let's keep trying to get a
  model that performs better without overfitting". Named no method, data or budget.
- 2026-11-06 (RL on the side), verbatim: "We would try to do Spire on the side for RL, without
  changing our overall priorities." Answers decision 5 of the RL feasibility study
  (`runs/rl-feasibility-20261106/report.md`): Spire RL is a side track and the order in
  [state.md](state.md) stands. It names no method, model or budget.
