# Judgement calls

The owner's rule (2026-10-23): agents execute; the owner decides. A judgement call is a
choice no owner direction made that fixes what a benchmark measures, how something is
verified, what comes next, a design whose alternatives change results or their meaning, or
a parameter with benchmark or plan meaning. Agents made many such calls while the owner was
away, and they read as settled in code and docs. The short rule is in
[AGENTS.md](../AGENTS.md#judgement-calls); the sweeps of October 2026 that marked the first ones are
in the [archive](archive/workflow-proposals.md#judgement-sweeps-of-october-2026).

## The marker

- `JUDGEMENT:` marks a call the owner has not decided. `JUDGEMENT?:` marks a spot the agent
  cannot classify; the owner categorizes it. The "?" means unsure it counts, not unsure of
  the answer.
- Text: one to three lines within 100 characters: what was chosen, who and when, the
  alternative that would change results, what rests on it. No recommendation.
- Placement: one marker per call, at the nearest convenient spot to the line that fixes it:
  a comment above it in Python, JavaScript or Lua; a plain line in a Markdown page; for a
  file that cannot carry one, a line in the page that documents it, naming the file and key.
  Never at uses, mentions or log history.
- Files that carry no marker: JSON configs (no comments); prompt files (model input, compared
  exactly by the prompt tests); the policy modules `scripted.py`, `calibration.py`, `llm.py`,
  `commander.py`, `team.py` and `skills.py` (`controllers.card()` hashes the policy's source
  file into `source_sha256`, which `stats` and the HTML report read to keep controllers apart);
  the Lua mod (the HTML report splits test setups on its source hash); `spire/protocol.py` and
  `spire/policies.py` (byte-stable).
- List: `git grep -n JUDGEMENT -- ':!AGENTS.md' ':!docs/judgement.md'`; add `-F "JUDGEMENT?"`
  for the uncertain ones, or a branch name for unmerged drafts.

The marker checker reads a historical excerpt in a fence opened with `text git:<full-commit-id>:<path>`,
with each range labelled `L<first>–<last>`, against that commit; a mismatch is a warning.

## Lifecycle

- The agent that makes or finds a call adds the marker in the same change and names the
  markers it added in its report, or says it added none.
- A marked spot may be wrong. Anything built on it says "rests on JUDGEMENT <file> <name>";
  its value is copied nowhere without the marker; a change that only holds if the call is
  right is parked, as [autonomy.md](autonomy.md) parks changes to benchmark meaning. A
  marker is not permission to decide.
- Only the owner removes or weakens a marker. An agent does so only when quoting the owner's
  words on that spot in the commit; a standing decision also gets a dated line in
  [owner-direction.md](owner-direction.md). Approval is not verification: what is verified
  is still decided by the [agreed checks](agreed-checks.md).
