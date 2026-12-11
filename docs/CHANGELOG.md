# AgentDiff changelog — every report section, in the order it was added

The current contract is `SCHEMA.md`. This file is the history: each
section below was written when its feature shipped and is kept verbatim,
so a field's meaning can be read next to the reason it exists. Version
numbers are the schema/report versions the sections were introduced in.

## The runs an experiments diff left out (`diffs[].harness_failures`)

`agentdiff experiments` drops runs whose termination is a harness failure
(`infrastructure_error`, `unexpected_error`) before comparing. That is
right when the harness failed on its own. It is wrong when the change
caused the failure: a change that slows the agent turns failures into
timeouts, the external harness records a timeout as
`infrastructure_error`, and the failure disappears. Each pairwise diff
now carries a `harness_failures` block:
- **Per arm:** how many runs were left out, of how many, by termination
  and by task.
- **Does one arm lose more?** On each shared task, the arm with the
  larger share of its runs left out, and the exact sign test over those
  tasks (`p`). The task is the unit.
- **Does the reading need them?** The paired success difference worked
  out again with every left-out run counted: as B's failures and A's
  passes (`bounds.against_b`), then the reverse (`bounds.for_b`). `holds`
  is true when the interval says the same at both ends.

The block never changes `success_diff` or any other number. When a run
was left out, its sentence is added to the diff's narrative.

Measured on synthetic arms (20 tasks, 4 runs each, 300 simulations a
scenario):
- **A change that times out:** B's pass rate falls by 0.4 on half the
  tasks, and 80% of its extra failures are recorded as harness failures.
  The diff found a drop in 0 of 300. The sign test flagged B in 300 of
  300, and the reading depended on the left-out runs in 136.
- **No change, harness failures at 5% in both arms:** the sign test
  flagged an arm in 4 of 300 (1.3%). The reading depended on the
  left-out runs in 37 of 300, because counting every one of them against
  one arm is the extreme case.
- **Recorded demo runs** (`demo/runs`, no harness failures): the
  comparison is byte-identical to before apart from the new block.

## The lag, split: verifying, then wrapping up

`agentdiff lag` now finds the step where the run's own check first
passed after its code was right, with no project edit after it
(`confirmed`). It splits the lag at that step into `verify` (from the
fix to that check) and `wrapup` (everything after it). On the page,
steps after the run's own passing check are drawn faded.

Recorded, on the 62 rebuilt passing runs:
- **Saw their own check pass:** 33.
- **Verifying:** a median 2 steps from the fix to that check.
- **Wrapping up:** a median 1 step after it, 9% of their tokens on
  average.

A `done` hint was measured and not built. Replayed over 94 real runs, it
would fire in 52 of 84 passing runs and 0 of 10 failing ones, and could
cut one step and 8% of the tokens overall.

## Termination lag, test by test, and drawn (`agentdiff lag --html`)

Each grade in `agentdiff lag` now also reads the test runner's own
summary (`lag.count_tests`). That gives the share of the task's held-out
tests passing after every edit, a progress curve per run measured from
the code itself, and `broke`: a test that passed and then failed.
`lagreport.lag_html` and `--html` draw two pictures, with no script:
- every passing run as a row of its steps, split at the edit that made
  the code pass, with the steps after it coloured by kind;
- each task's runs as progress curves.

Recorded, on the 66 rebuilt real runs:
- 83 edits were graded. 66 raised the tests passing, 17 left them as
  they were, and none lowered them.
- 5 states were left part-way.
- The failing runs stalled at 5 of 6 tests (`ranges` r2 and r3) and 0
  of 4 (`semver` r1 and r2). None of them lost a fix.

## When each run's code first became correct (`agentdiff lag`)

`lag.termination_lag`, `lag.lag_over` and the `lag` command. Each run is
rebuilt from its task's workspace, edit by edit, as `Write`, `Edit` and
`MultiEdit` applied them. After every edit the task's held-out check is
run on a copy. That gives each run's first correct step, the steps and
tokens after it, what those steps were, and whether a passing fix was
lost.

A rebuild counts only if its final files hash to the SHA-256 the run's
record kept for each changed file. Anything else, such as a file changed
from the shell, is set aside with the file named, and the final grade
must match the run's own.

Recorded, on 70 real runs with records:
- **Rebuilt byte for byte:** 68.
- **Graded:** 66.
- **Correct after their first edit:** 54 of 62 passing runs.
- **After the code first passed:** a median 3 steps, 50% of the run, 47%
  of its tokens.
- **Of the 283 steps after the fix:** 50 were checks.
- **No check after the code was correct:** 28 of 62 passing runs.
- **A fix had and lost:** 0 of 66 runs.

`docs/LAG.md`.

## The ten findings, checked against your runs (`agentdiff findings`)

`findings.check_findings`, `findings.findings_html`, and the `findings`
command. Each finding in `docs/FINDINGS.md` becomes a question a set of
runs can answer, from the functions that measured it:
- **unchecked finishes:** the guard replay, with a one-sided Fisher exact
  test;
- **kept changes never re-run, and kept on chance:** the self-evolve
  records;
- **unbroken streaks, runs or tasks, where runs part:** the reliability
  reading;
- **thin arms:** under 4 runs a side;
- **a git repository found above the run:** the from-git leak check;
- **paired cost:** the cost ratio.

Each finding reads `applies`, `clear` or `cannot tell`, with the
numbers. The grader's strength cannot be read from traces, and the check
says so.

Arms are the agent's name, with the folder added when one name ran from
several folders. Two experiments that both keep a `g0-h0/traces` folder
are not merged.

`--html` writes it as one page with no script. A board of the ten
findings is coloured by status, then each finding is given with your
numbers and what to do.

On the recorded runs here (106 runs, 13 arms, 3 self-evolve records):
- **Applies (7):**
  - 10 of 38 unchecked finishes failed against 3 of 62 checked
    (p = 0.003);
  - 1 of 2 kept changes was never re-run;
  - 2 of 2 were kept on tests a change that did nothing could pass;
  - the weakest streak still allows 95% the other way;
  - more runs buy 0% of what new tasks would on the A/A suite;
  - runs part at a median step 2;
  - all 15 tasks two arms share have under 4 runs a side.
- **Clear (2):** no git repository found by 13 runs that ran git; a cost
  ratio of ×0.95, not shown by the tasks.
- **Cannot tell (1):** the grader.

## The guard replay as a page, and every rule an operator could choose

`guardreport.replay_html`, `guard.replay_variants`, and `--html FILE` on
`agentdiff guard --replay`. The page has no script. Its picture is the
`check` guard's table of outcomes (failed or passed, against sent back or
let finish), each cell filled with its own runs as strips: a mark per
tool call and a red rule where the guard steps in. Below it, each rule an
operator could choose is replayed against the same runs beside the one
installed, with exact 95% intervals:
- `check`: edits no check followed, a failing last check, or either
  (installed);
- `repeat`: after 1, 2 (installed) or 3 failures.

Recorded, 106 real runs:
- `check` either way: 13 of 16 failing, 30 of 90 passing.
- Edits no check followed only: 10 of 16 and 28 of 90.
- A failing last check only: 3 of 16 and 2 of 90.
- `repeat`: 0 and 0 at every threshold.

Two mistakes the first page showed, fixed:
- **One run counted 4 times.** The variants matched runs by trace id,
  and one id names runs in several example folders. Runs, and the
  ungraded ones, are now told apart by their place.
- **The live `repeat` guard compared only a command's first 400
  characters.** A rewritten long heredoc script read as the same command
  rerun. A long command is now compared in full: its first 400
  characters and a hash of all of it.

## Guards replayed over recorded runs (`agentdiff guard --replay`)

`guard.replay`, `guard.replay_says`, `guard.workspace_of`,
`guard.is_ungraded`. `--replay DIR…` puts each recorded trace's tool
calls through the live guards' own rules, in order, with the state in
memory. It counts, for each guard, the runs it would have stepped into
among the runs that failed and the runs that passed, with every
denominator. Ungraded runs are counted apart. The `tests` guard is
replayed only where the trace says where the project was. It reads
where a guard steps in, not what the agent would have done next.

Two misreadings the replay found, fixed in the live guards:
- **A test run's verdict.** `guard.runner_verdict` reads unittest's
  `OK` or `FAILED (…)` after its `Ran N tests` line, and pytest's tally.
  The runner's last verdict decides whether a run failed, before any
  stray `Traceback` or `Error` in its output. A command whose output
  carries a verdict counts as a check, however it was started.
- **The project's tests only.** `--protect-tests` let through an edit to
  a test file outside the project: the agent's own scratch test.

Measured (recorded, 106 real runs: 16 failed, 90 passed):
- **`check`:** steps into 13 of 16 failing runs before and after. Its
  cost in passing runs is 41 of 90 → 30 of 90: 9 had tested by a
  script or heredoc, and 2 printed a traceback before `OK`.
- **`tests`:** 7 passing runs refused → 0, on the 30 runs whose project
  is known.
- **`repeat`:** 0 and 0.
- **The session brief's association, recounted with the wider check:**
  10 of 38 unchecked finishes failed against 3 of 62 checked
  (one-sided Fisher p = 0.003, was 0.017). Within tasks: 8 of 26
  against 0 of 26.

## Session briefs and the project's own check (`agentdiff guard`)

`guard.detect_check`, `guard.brief`, and a fourth guard, `brief`, on
Claude Code's `SessionStart` hook. `--install` adds the hook; `--no-brief`
leaves it out.

- **The check, found.** With no `--check`, the guard reads the project's
  files for the check it already names: npm's test script, `cargo test`,
  `go test ./...`, a `make test` target, pytest or unittest. It runs
  nothing. What it found is kept in the session's state, and the `check`
  guard's stop reason names it.
- **The brief.** Each session starts told that check, what the guards
  refused in earlier sessions in the project, and how many recent
  sessions ended with their own last check failing. These are facts from
  files, at most 1,200 characters. It never refuses anything.

Measured:
- **Detection (recorded and synthetic):** 7 of 7 task files that name a
  check for their workspace, this repository's suite, and 15 project
  skeletons.
- **Why at the start (recorded, an association):** of 100 real runs that
  edited files, 10 of 46 that finished without a check after the last
  edit failed, and 3 of 54 that checked did, one-sided Fisher p = 0.017.
  Within the 8 tasks with both kinds of run, 8 of 28 failed against 0
  of 18.
- **Not measured:** the brief's effect on live agents. There were no
  agent keys in this session.

## A run that read another source names that call

`diagnosis._other_source`. The divergence hypothesis moves its root back
to a tool call when all of these hold:
- the aligner matched it to the other run's call of a different tool;
- the results differ;
- the call did not fail;
- the run never made the other run's call (same tool, same result) at
  all.

That is the run reading another source in place of the one the passing
run read. The value enters there and surfaces later, at the decision
that used it. Unlike the 2026-10-24 rule, it needs no trace of the
value in the run's own reasoning. The last condition keeps a delay (the
run reaching the same source later) from moving the root.

Measured (generated, 2,200 pairs, synthetic):
- **Stripped:** exact decisive steps 1752 → 1791 of 1852, within ±1
  1808 → 1847, and late misses 39 → 0.
- **Annotated and handcrafted:** unchanged.
- No cause kind changed.
- **Without the last condition:** 25 `late_decision` cases moved a step
  too early, and annotated within ±1 fell from 1852 to 1827.
- **Recorded:** 0 of 19 failing and passing pairs changed diagnosis.
- `examples/replay_sets.py`: held-out coverage 92% → 95% at the 90%
  target.

## Which way the diagnoser's wrong steps fall

`bench.miss_direction`, carried as `direction` in the benchmark's
`step_localization` and printed on the scorecard. Of the predictions
that name a step and miss it, it gives:
- how many fall before the decisive step and how many after;
- each offset's count;
- the farthest miss;
- the split by cause family.

The offset is measured to the nearest acceptable step. It is not a floor
and changes no score.

Measured on the generated corpus, 2,200 pairs (synthetic):
- **Annotated:** 52 wrong steps, all one step before the decisive step
  (late_decision 25, misread_reason 27).
- **Stripped:** 100 wrong steps. 61 fall before (56 by one, 5 by two),
  and 39 after, all by two, in cascade (17) and wrong_fact (22).
- Handcrafted corpus: 16 of 16 exact, so no wrong steps.

## A run cannot find a git repository above its own directory

`harness.vendors.vendor_env(ceiling=...)`: every agent runs with
`GIT_CEILING_DIRECTORIES` set to its run directory, kept beside any
ceiling the operator set. Git looks for a repository by walking up from
where it runs, so a run directory inside a checkout would hand the agent
that checkout's history. For a task built from a repository's history,
that history holds the fix. A workspace's own `.git` is still found.

`gittasks.reached_outside` also flags git finding a repository at all in
a `--from-git` run. The workspace has none, so a git command whose output
does not say "not a git repository" read another one. It skips a run that
made its own with `git init`, a step whose output was not recorded, and
git's local subcommands (`--version`, `help`, `config`). It is reported,
and decides nothing.

Measured:
- **Constructed, run for real** (the harness and the scripted stand-in;
  a repository whose history holds the fix, with the run directory inside
  it; 8 git commands an agent might run): without the ceiling, 8 of 8
  found the repository, 6 printed the fix, and the check flagged 8. With
  it, 0, 0 and 0.
- **Recorded:** 11 real runs ran `git status` in their workspace, and all
  got "not a git repository". 0 of 1,165 recorded traces are flagged,
  before and after.

## The evidence page: how repeated runs differ, and choosing among changes

`web/evidence.html` and `web/evidence.py`, built into `/agentdiff/evidence/`
by `web/build_site.py`, gain two sections and catch up to the log:
- **How repeated runs differ.** Read from the recorded traces when the
  page is built:
  - one real pair of passing runs drawn step by step, with where they part
    and the steps that line up again;
  - each run set's rejoin share against 200 seeded shuffles of the
    remainders;
  - where the 43 pairs that differ first part.
  A test checks the figures against `path_split` and `path_parting` on
  the same traces.
- **Choosing among several changes.** The seeded simulations of the loop,
  each with its setting, labelled synthetic: tournaments, how much a
  winner's first test overstates its gain, whether two kept changes add
  up, and the family of tests counted.
- Headline tiles, four more numbers found wrong (2026-11-12 to 11-18),
  and the research log through 2026-11-18.

## Every tournament contender counted in the family

`selfevolve.family` took one sign test per generation, the generation's
own. A tournament tests several changes against the same runs, so at
breadth 3 the card said "across the 3 tested" where 9 were tested. Each
contender with a sign test is now in the family under
`generation:remedy`, beside the generation's own test, and Holm's
adjustment runs over all of them. Reported, as before; it decides
nothing.

Measured:
- **Synthetic, seeded** (200 evolutions a setting; 12 tasks at fixed
  pass rates, 3 runs a task, 3 generations, every change a placebo):

  | Breadth | Tests counted before | Tests made | Some adjusted p ≤ 0.05, before | After |
  | --- | --- | --- | --- | --- |
  | 1 | 3.0 | 3.0 | 4.5% | 4.5% |
  | 3 | 3.0 | 9.0 | 1.5% | 0.0% |
  | 5 | 3.0 | 11.6 | 3.0% | 0.5% |

  The family-wise level held even miscounted (re-running the winner
  pools its first test's luck away, and with re-runs off it was 5.5% and
  3.0% at breadth 3 and 5). What was wrong was the count the card gave.
- **Recorded:** 9 recorded lineages, none with a tournament: the family
  is unchanged for every one.

## When repeated runs part, and whether they come back

`reliability.path_parting`, carried as `parting` beside `split` in each
task's and each agent's `trajectory_consistency`. A line under `agentdiff
runs` and in the dashboard tile says it. For each pair of passing runs
that differ, it gives:
- `at`: the first step where they take different actions;
- `before`: the share of the longer path taken alike up to there;
- `rejoin`: the share of the steps after it that line up again.

A task gives the median step and the mean shares over its pairs, and an
agent the same over its tasks. Identical pairs are counted, not averaged
in. `before + rejoin × (1 − before)` equals the split's agreement for
every pair (tested on 500 random pairs).

Measured, on every recorded real run set:
- **A/A suite:** part at a median step 2 (agent A) and 3 (agent B),
  27% and 34% of the way in; 67% and 64% of what follows lines up again.
- **Hard-task example:** step 2, 16% in; 56% (v0) and 58% (v1) line up
  again.
- **Six-task example:** step 2, 8% in; 59% line up again.
- **Against shuffled remainders** (each run's steps after the parting
  shuffled, seeded, 200 times; pooled over pairs): 0.36–0.56 (A/A),
  0.38–0.43 (hard-task) and 0.25–0.50 (six-task) line up, against 0.65,
  0.54 and 0.59 for the real runs. No shuffle reached the real figure.

## A from-git run asking GitHub, or uv, for the fix

`gittasks.reached_outside` flags two more ways out:
- the GitHub CLI asking GitHub about a repository: `gh pr`, `issue`,
  `api`, `search`, `repo`, `release`, `run`, `workflow`, `browse`, `gist`
  or `cache`, with `-R`/`--repo` read past. `gh --version`, `gh auth`,
  `gh config` and `gh help` stay local;
- uv asking a package index for the project: `uv pip install` or
  `download`, and `uv add`, read like pip and flagged only when they
  name the project (`uv pip install -e .` is not).

It is reported, and changes no verdict.

Measured:
- **Recorded:** 1,165 recorded traces under `demo/` (35,148 steps):
  0 flagged before, 0 after. None of them runs `gh` or `uv`, so this
  shows no new false alarms, not that the rules catch anything real.
- **Synthetic, labelled** (26 command forms that reach out, written
  here from the audits' descriptions, and 18 that stay local): before,
  2 of 26 caught (the git and pip controls); after, 26 of 26, with 0 of
  18 local forms flagged. The forms were written alongside the rules,
  so this is a check that the rules do what they say, not a recall
  estimate.

## How much luck was in a kept change's first test

`selfevolve.selection`, carried as `selection` in every re-run
(`confirm`), and in each tournament row. On the tasks the change moved, it
gives the gain in pass rate:
- `first`: from the first test;
- `fresh`: from the re-run;
- `shrink`: fresh over first.

The card says "fresh runs +17 points where the first test showed +50".
It decides nothing.

Measured:
- **Synthetic, seeded** (150 evolutions a setting, every change re-run,
  held or not):
  - The first test overstated the true gain by +0.15 at breadth 1 and
    +0.20 at breadth 3 and 5, about 2.5×.
  - The fresh runs were within 0.005 at breadth 3 and 5, and 0.033 at
    breadth 1.
- **Recorded:** the hard-task example's one re-run held in full, +33
  points both ways.
- Counting only changes still kept after the re-run makes the fresh runs
  overstate too (+0.11 to +0.22), since keeping selects on them. The
  figures above count every re-run.

## Fixed: sequential runs read as overlapping

`timing.timeline` rounded a run's summed step time and its span to 4
decimals separately, then subtracted them. A recorder keeps each start and
duration to the microsecond, so a strictly sequential run could show
0.0001 s of `overlap_s` and a step counted as concurrent. That was 488 of
2,000 seeded sequential runs (synthetic).

Overlap now comes from the unrounded figures. Anything within the record's
own rounding (`CLOCK_SLACK_S`, 2 µs a step) is no overlap. The 2,000 runs
read 0. A real overlap of 0.0001 s or more is still measured. A test that
records with the real clock failed on CI with this.

## Whether two kept changes add up

`selfevolve.stacked`. A tournament's runner-up that also won alone is
remembered (`runners_up` in the ledger). When a later generation tests it
on top of the winner, its test carries `stacked`:
- `alone`: the gain in pass rate the change showed alone;
- `on_top`: its gain on top of the winner;
- `share`: on top over alone;
- `reading`: `adds` when the share is at least 0.5 (`STACK_KEEPS`), else
  `overlaps`;
- `kept_on_top`: the keep verdict, kept apart from the reading.

Each tournament row carries its `stacked` reading too, and the card says
"on top of X: adds". It decides nothing.

Measured (synthetic, seeded, 300 evolutions a setting, breadth 2):
- **Disjoint helpers read `adds`:** 22 of 24 at 3 runs a task, 14 of 24
  at 2.
- **Overlapping helpers read `overlaps`:** 80 of 81 at 3 runs, 55 of 59
  at 2.
- **Lucky placebos read `adds`:** 8–17% of the time.

An earlier draft read the keep verdict instead. It called disjoint helpers
`overlaps` half the time at 2 runs, because the no-task-may-break rule
reverted real gains.

## A tournament each generation, the winner made to replicate

`self_evolve(breadth=N)` and `agentdiff self-evolve --breadth N` test the
N best candidate changes a generation, each against the same runs of the
current harness, instead of one. The record keeps every contender's test
under `tournament` (`breadth`, `tested`, `winner`, `says`), and the card
says "best of N tested, replicated".
- **The best kept change must replicate** on the tasks it moved, both
  arms, or give way to the next best. Best-of-N otherwise inflates luck.
- **A runner-up that also won is left untried**, so the next generation
  tests it on top of the winner.
- **Shaky keeps are re-run.** With `confirm` on, at any breadth, a
  rule-chosen change whose `target` reads "not fewer" is re-run on the
  tasks it moved, just as a weak sign test is.
- Breadth 1 runs exactly as before.

Measured (synthetic, seeded, 100 evolutions a setting, 8 tasks, 6
candidate instructions of which 2 help):
- **Breadth 3 over 3 generations:** true pass rate 0.58, 1.10 of 2
  helpers found, 0.30 placebos kept, 237 runs.
- **Breadth 1 over 7 generations, about the same spend:** 0.63, 1.33
  helpers and 0.83 placebos, 218 runs.
- **Breadth 5:** 0.58, 1.12 helpers and 0.13 placebos, 253 runs.

For the same spend, the tournament keeps far fewer changes that do
nothing (84% fewer at breadth 5). One change a generation climbs further.

## Whether a kept change stopped what it was chosen to stop

`selfevolve.target_after`. A change chosen from a rule (an eval, or a
one-generation witness) carries `target` in its test, and the card says
it.
- **What it does.** The rule is applied to every run of both arms, paired
  by task. It gives runs fired before and after, the tasks that went down
  and up, and the exact sign test over those tasks.
- **The reading:**
  - `stopped`: it fired before and never after;
  - `fewer`: a smaller share of runs, with more tasks down than up;
  - `not fewer`;
  - `never fired`: nothing to stop here.
- It decides nothing. An exploration has no rule, so it carries no target.

Measured:
- **Synthetic, seeded** (300 evolutions a setting, 3 tasks × 2 runs and
  6 × 3):
  - A change with no effect was kept 94 and 119 times.
  - Of those kept changes, 61 and 62 read `not fewer`, and 33 and 57
    read `fewer`.
  - A change that removes its target was kept 259 and 290 times, and
    never read `not fewer`.
- **Recorded:** the scripted stand-in's change stopped its target, from 6
  of 6 runs to 0 of 6 over 3 tasks (sign test p 0.25, the least 3 tasks
  allow). The real recorded evolutions chose by exploration, so there is
  no target to check.

## GenAI spans, read as the conventions write them in November 2026

`adapters.from_otel_genai` / `from_otlp`, against the OpenTelemetry GenAI conventions as their
repository stood on 2026-11-13.
- **Messages.** A message in the conventions' shape (`role` and `parts`) is read as its text, whether
  structured or a JSON string (`adapters._genai_text`). Before, the step's text and the run's answer were
  Python reprs (`{'role': 'user', 'parts': [...]}`).
  - A tool call reads `name(arguments)`, and a tool response reads as its result.
  - Reasoning parts are left out.
  - Object values become sorted JSON instead of a repr.
- **Wire values.** `kvlistValue` becomes an object, `intValue` an integer, and `bytesValue` its text. The
  conventions now require structured values for messages and tool calls, with no JSON-string fallback on
  spans.
- **Operations from the registry:**
  - `retrieval`, `search_memory`, `update_memory` and `upsert_memory` are retrieval steps, read from
    `gen_ai.retrieval.query.text` / `.documents` and `gen_ai.memory.query.text` / `.records`.
  - `plan` is a planning step.
  - `invoke_runner` and the `invoke_{framework_entrypoint}` pattern are agent turns, root included
    (`adapters._is_agent_op`).
  - `realtime_inference` and `fetch_response` read as chats.
  - `user_speech` is skipped and said so.

Measured:
- **The registry's 22 operation names, one span each:** 17 of the 17 that are agent steps now map to a
  step, from 8. The 5 skipped are bookkeeping, as before.
- **The conventions' 32 reference instrumentations** (their recorded attribute keys and operation names;
  no span values):
  - (library, span type) pairs mapped to steps: 53 of 53, from 43;
  - libraries complete: 27 of 27, from 18;
  - content attributes read: 72 of 90, from 57. The 18 left are all `gen_ai.system_instructions`.

## A divergence pattern, against the arm labels dealt at random

`stability` gave each task a divergence verdict: how often the two
arms' runs first part in the same way, `systematic` at 0.8 or more. Its
narrative then said the gaps were "behavioral, not noise". On the A/A
suite, one agent under two names, it called one task systematic and
four variable. Two runs of one agent part too.

`divergence_reproducibility.relabelled` is an exact permutation test.
Every split of the task's runs into arms of the same sizes is scored,
with a seeded sample past 2,000 splits. It gives:
- `p`: the share of splits that part the runs at least as consistently;
- `least_p`: the smallest `p` these run counts allow;
- `can_show` and `beyond_chance` (`p` at most 0.05).

The verdict and rate are unchanged. The narrative now claims a
behavioural gap only where `p` is at most 0.05. Elsewhere it says "too
few runs" (`least_p` above 0.05) or that relabelled runs part as
consistently. With equal sides, a split and its mirror part alike, so
`least_p` is 1/3 at 2 runs a side, 1/10 at 3 and 2/70 at 4. `agentdiff
runs` prints each task's `p`.

First divergences now come from the alignment alone, not from a full
pair report. That is about 3 ms a pair instead of about 1 s on the
recorded runs, with the same answer on every pair compared.

Measured:
- **Synthetic, seeded** (200–400 tasks a setting, three possible paths):
  - With identical arms, `systematic` fired on up to 23% of tasks (2 runs
    a side), 13% at 3 and 9–11% at 4–5. "Systematic or variable" fired
    on 51–100%.
  - With identical arms, `beyond_chance` fired on at most 4.5%.
  - When the arms differ, it fired as often as `systematic` did, from 4
    runs a side: 41% at 4, 66% at 5 and 72% at 6 for a 90/10 split of
    paths, and 100% when they always differ.
- **Recorded A/A suite** (2 a side): the systematic task has `p` 1/3,
  and the four variable ones have `p` 1. The narrative no longer calls
  the gap behavioral.
- **Recorded hard-task example** (3 a side, two harnesses): six variable
  tasks, `p` 0.1–1.0. No task can show a pattern at 3 runs a side, and
  none did.
- **Synthetic demo runs** (3 a side): four systematic tasks at `p` 0.1,
  the least possible. The narrative says too few runs.

## Where repeated runs' paths part: other actions, or another order

`reliability.path_split`, carried as `split` in `trajectory_consistency`,
for each task and each agent. It gives a line under `agentdiff runs`
and a line in each agent's tile on the web dashboard. For each pair of
passing runs:
- **agree**: the longest common subsequence over the longer path;
- **other actions**: the share of the longer path the other run never
  took;
- **order**: the same actions, in an order that cannot be lined up.

The three add up to 1 exactly. `similarity.lcs_length` is the common
subsequence that `lcs_ratio` already used, now shared.

Measured on every recorded real run set with two or more passing runs a
task:
- **A/A suite** (20 runs, 10 task-arms): agree 0.86. 0.14 is lost to
  other actions and 0.00 to order.
- **The hard-task example** (40 runs, 14): 0.65; 0.34 other actions, 0.015
  order.
- **The six-task example** (10 runs, 5): 0.78; 0.23 other actions, 0.00
  order.
- **Each path's order shuffled** (seeded, 200 times): the order loss
  would be 0.29, 0.20 and 0.29 (medians). None of the 200 came as low
  as the real runs in any set. These agents keep their order; what
  varies is which actions they take.

## What a tested change costs a run, and whether the tasks show it

`selfevolve.change_cost`, and `cost` in each tested change's record
(`decide`). For tokens, seconds and steps it gives:
- the changed harness over the one it replaces, per run;
- the figure paired by task, as a geometric mean with an interval;
- the exact sign-flip p over tasks (`efficiency.resources_per_run`).

The evolution card now says "tokens +69% a run, shown by 6 tasks
(p 0.031)". It used to give the pooled median alone ("tokens +100%").
An older record keeps its median. Cost decides nothing.

Measured on every tested change recorded on disk (all real but one):
- **Kept:**
  - reading the project's guide: tokens ×1.69, shown by 6 tasks
    (p 0.031);
  - the edge-case instruction on top of the guide: ×2.42 (p 0.031);
  - the hard six's edge cases: ×1.33, not shown (p 0.16).
- **Reverted:** edge cases on the generic run ×3.43 (p 0.031), review
  the diff ×1.42 (p 0.094), spec first ×1.14 (p 0.63).
- **Scripted stand-in (synthetic):** ×1.00.
- The pooled medians differed from the paired ratios by up to 1.4×.

## What a recovery cost

`process.recovery` used to count recoveries. Now it also says what each
one cost.
- Each recovered error carries `cost`: the steps, tool steps, tokens and
  seconds from the failing call up to and including the one that worked.
- The run carries `recovery_cost`:
  - the recovered count;
  - the median tool steps to recover;
  - the total tokens and seconds spent recovering;
  - their share of the run's own.
- A cost is never more than the recovery window (5 tool steps), since
  that is where recovery is judged.

Measured on the recorded python-slugify runs (212 real runs):
- 328 errors in 142 runs, and 264 of them recovered.
- Steps to recover: 1 tool step for 161 of them, a median of 1, and 5 at
  most (the window).
- Among runs with an error, passing runs spent a median 20.2% of their
  time recovering (84 runs), and failing runs 10.5% (58). This is a
  correlation over one project's runs: a failing run more often stops
  trying than recovers.

## What more runs buy against new tasks

`reliability.runs_or_tasks`, carried by each agent as `runs_or_tasks`, and
a line in each agent's tile on the web dashboard. From the agent's ICC,
it shows how much the same budget narrows the pass-rate interval as more
runs of these tasks against new tasks. The budget defaults to as many
runs again. It also gives the share of the new-task gain that runs still
buy, the effective number of independent runs, and the most endless runs
could do. Plan figures only; it decides nothing.

Measured (synthetic, seeded):
- **The formula against simulation**, doubling from 6 tasks × 3 runs:
  within 2 points of the simulated narrowing at every ICC from 0.05 to
  0.95.
- **Estimating the share from a small pilot is rough.**
  - With 6 tasks × 3 runs, the pilot's estimate of the runs' share was
    off by 0.11–0.32 typically (median), and by up to 0.89 at the 90th
    percentile.
  - With 20 tasks × 5 runs, the median error was 0.02–0.21.
  - Below 20 tasks the plan says its ICC is rough.

On the recorded suites:
- **Harness v0** (ICC 0.02): 21 more runs narrow the interval by 27% as
  runs, against 29% as tasks. The runs buy 92% of the task gain.
- **A/A suite** (ICC 1.00): runs buy nothing (0%). Six tasks are six
  independent runs, however often they repeat.

## The website gains /agentdiff/evidence/: what AgentDiff has measured

`web/evidence.html` and `web/evidence.py`, written by `web/build_site.py`
beside the repeatability dashboard. The data goes into the page, so no
script fetches anything. It has five sections:
- **How a harness changed itself.** The 8 recorded evolutions: 278 real
  runs, $3.78 where logged, 8 changes tried, 4 kept, 3 held on re-runs.
  Every tested change is shown before and after, and the hard six
  tasks run by run.
- **Where its own numbers were wrong.** Seven audits. For each, what the
  number was, what it is now, and its target.
- **How strong the graders are.** The grader-strength run on this
  repository's own commits.
- **How many runs it takes.** The exact bound a run of straight passes
  leaves, the passes needed to rule out a rate, and the rerun-flip
  range's coverage. That simulation is seeded per point, so one point
  can be rerun alone, and it is labelled synthetic.
- **The research log**, searchable.

Each figure names its source: recorded runs, exact arithmetic, or a
labelled simulation. The site audit (`site_eval`) gives the page 21/21
in all three modes. The dashboard's footer links to it.

## Whether a from-git run reached outside its workspace for the fix

`gittasks.reached_outside`, `retrieval_check` and `project_names`. Every
`--from-git` self-evolve run ends with them, in `self-evolve.json` as
`retrieval`.
- The workspaces carry no `.git`, but a network or an installed copy can
  still hand an agent the merged change.
- A step is flagged when it:
  - runs git that talks to a remote;
  - asks a package index for the project;
  - fetches a URL that names it;
  - searches the web for it;
  - reads a path into an installed copy of it.
- Shell commands are split into their parts and read token by token.
- Tool inputs, which traces keep as JSON text, are parsed first.
- It is reported, and changes no verdict.

Measured:
- **Recorded:** 0 of 212 distinct real python-slugify runs (2,542 of
  2,549 tool inputs parsed). A plain text search flagged 3 of them, all
  wrongly. Those three commands are in the tests as negatives.
- **Tested:** each kind of step is caught, including a package named
  with extras and a version, and a copy read through a pipe.

## How much a from-git grader can tell apart

`gittasks.grader_strength`, `gittasks.mutants`, `build(mutant_limit=N)`
and `agentdiff self-evolve --from-git REPO --grader-mutants N`.
- Small changes are made only on the lines a commit changed: a
  comparison flipped; `and` for `or`; `+` for `-`; a constant one up;
  `True` for `False`; a condition negated; a return made to return
  `None`.
- Each changed version is graded by the task's own held-out check, after
  a rewrite with no change has passed it.
- Each kept task carries `grader`: `tried`, `caught`, `missed`,
  `no_verdict`, `sites` and `missed_at`. A missed change is a gap in the
  tests or a change that does nothing.
- It is off by default, costs test runs only, and keeps or drops no
  task.

Measured:
- **Fixture:** a test of a middle value alone caught 3 of 7 changes to a
  clamp function. Tests at the edges caught 5. Their 2 misses change
  nothing, since at the bound both versions return the bound.
- **AgentDiff's own history** (6 recent commits): 42 of 60 caught.
  Running python-slugify's tests was refused here, as running a third
  party's code, so that measurement is not made.
- **The weakest commit** was the per-run resource ratio (3 of 12). Six
  of its misses were real gaps, and tests were added for them
  (`tests/test_resource_ratio.py`). The same 12 changes then went to 10
  of 12.

## The web dashboard compares tokens, time and steps

The repeatability dashboard's two-agent panel has a third tile. It shows
tokens, time and steps per run, B over A, from `resources_per_run`: the
ratio, its interval, and the exact sign-flip p over tasks. A ratio is
marked ⚠ only when the tasks show a difference. On the recorded harness
suite none does (tokens 1.33×, p 0.16).

## Tokens, time and steps per run, with a test that holds

`efficiency.resource_ratio_over_runs` compares how much of a resource B
uses per run against A, over every run of every task. `resources_per_run`
does tokens, seconds and steps. It is the `resources_per_run` aggregate
section, after `cost_per_success_runs`, and `agentdiff runs` prints a
line for each.
- Each task gives one number, the log of B's mean per run over A's. A
  task counts once however many runs it has. Runs of one agent on one
  task, which share the task and often a batch, are never treated as
  independent.
- `ratio` is the geometric mean over tasks, with a 95% t interval.
- `p` is the exact sign-flip test over tasks (`statistics.sign_flip_p`),
  enumerated up to 16 tasks and seeded past that. It decides whether the
  tasks show a difference.
- A task with a resource unlogged on either side is left out and listed
  (`tasks_unlogged`). Fewer than 3 tasks: no interval, with a reason.

Measured on null data, where the right answer is no difference:
- **Recorded A/A suite**, each task's four runs re-dealt 2,000 times. The
  sign-flip test showed a difference 2.4% (tokens), 3.2% (seconds) and
  2.8% (steps) of the time. The t interval alone excluded 1 in 8.9% for
  tokens. The task jackknife used for cost: 7.3%, 5.1% and 8.9%.
- **Synthetic, seeded** (6 or 12 tasks of very different sizes, 2 to 10
  runs, each side's runs of a task sharing a batch nudge). Null
  rejections:
  - sign-flip 2.4–6.1%;
  - t interval 3.9–6.1%;
  - jackknife 7.5–11.7%;
  - permuting A and B labels within a task 6–25%, because batched runs
    are not interchangeable.
- **The same synthetic suites with B using 25% more:** the sign-flip
  test found it 8–100% of the time, depending on tasks and runs. A pooled
  Mann–Whitney over every run found it 0.8–42%. It found it at most 8%
  of the time on 6 tasks, because task sizes swamp the difference.

On real runs:
- The kept harness change on the hard six used 1.33× the tokens (0.87–
  2.02), 1.47× the time and 1.32× the steps. None is shown (p 0.16,
  0.47, 0.19).
- On the A/A suite nothing is shown. Its steps interval, 0.70–0.98,
  excludes 1 for one agent against itself, while p = 0.0625. That is
  why the exact test decides and the interval only sizes the ratio.

## How many verdicts a rerun would change

`reliability` now carries `rerun_flips` for each agent: if the whole
suite ran once more, one run a task, with nothing changed, how many tasks
would come out differently.
- Per task, the share of its run pairs that disagree, which is unbiased
  for 2p(1 − p) at any run count (`flip_chance`). Their sum is
  `expected_flips`.
- `range`: the 90% range of the count, from its exact distribution
  (`statistics.poisson_binomial`, `central_range`). Given only from 10
  runs at the thinnest task (`FLIP_RANGE_MIN_RUNS`), with
  `range_reason` otherwise.
- The dashboard prints it in each agent's tile.

Measured (synthetic, labelled, seeded; 10 to 100 tasks; three mixes of
task rates):
- The expected count is unbiased. Its mean error was within ±0.06 flips
  at every setting.
- The 90% range held 89–97% of fresh reruns from 10 runs a task, but as
  little as 87% at 8, about 73% at 3 and 13–20% at 2. Hence the 10-run
  gate.
- Two ranges were tried and dropped:
  - A Jeffreys-prior predictive range held 80–93% on most mixes, but
    53–59% at 2–3 runs when every task was fairly reliable.
  - A prior-free range from each task's exact interval always held, but
    spanned 0 to 19 of 30 tasks at any run count, so it says nothing.

Recorded:
- The shipped suites have 2 or 3 runs a task, so they get the count but
  no range. Harness v0: 0.5 of 6; v1: 0 of 6.
- On the A/A suite (one agent under two names), 0 flips were predicted,
  and 0 of the 24 cross-name run pairs disagree.

## Runs still to make, per task

`reliability` now carries `run_plan` for each agent: for every task, the
runs still needed before its record says something at a 10% rate.
- A task with both outcomes is `shown inconsistent`, with 0 more runs.
  More runs sharpen its rate but cannot undo that.
- A task with an unbroken record is `open` until it has 29 straight runs
  (`runs_to_rule_out(0.10)`), then `ruled out`. One break makes it shown
  inconsistent instead.
- `run_plan(per_task, target, budget)` with a per-task budget marks each
  open task that more runs cannot clear within it
  (`can_clear_within_budget`, `cannot_clear_within_budget`).
- The dashboard prints the plan in each agent's tile.
- Tests check each kind of record, that a plan followed to the end is
  wrong at most 5% of the time at the target rate (exact), and the
  budget flag.

Measured on the three suites the dashboard ships:
- **Harness v0 (recorded):** 5 of 6 tasks open, 130 more runs; 1 already
  shown inconsistent.
- **Harness v1 (recorded):** all 6 open, 153 more runs.
- **A/A suite (recorded):** each name, 6 open, 162 more runs.
- **Simulated:** 208 and 182 more runs.
- With a 16-run budget (the top of the 8–16 structured-task range), no open task on any
  suite can be cleared. Within it, more runs can only find flakiness.

## What an unbroken record proves

A task that passed every one of three runs was reported as consistently
solved, as repeated-run evaluations usually label it. An exact bound says
three straight passes leave room for a 63% failure rate.
- `statistics.exact_interval`: the Clopper–Pearson interval, by bisection
  on the exact binomial tails. A test enumerates the binomial distribution
  and checks that it never runs short of 95% at any rate on a grid, for
  2 to 30 runs.
- `statistics.fail_rate_at_most(n)`: after n straight passes, the highest
  failure rate not ruled out (one-sided, exact).
- `statistics.runs_to_rule_out(f)`: the straight passes it takes: 29 for
  10%, 59 for 5%, 299 for 1%.
- `reliability`'s per-task rows carry `success_rate_exact95` and
  `unbroken`, and each agent carries `unbroken_records`.
- The dashboard shows the bound beside every "always" in the run grid,
  the sentence in each agent's tile, and the interval in the table view.

Measured on the recorded harness suite:
- Harness v0's five always-pass tasks, at 3 runs each, could each still
  fail up to 63% of the time.
- Harness v1 passed `ranges` 6 of 6, after v0 passed it 4 of 6. Six
  straight passes rule out only failure rates above 39%. So "v1 fixed
  ranges" is likely, not established.

## The web version is a repeatability dashboard

https://sugeerth.github.io/agentdiff/try/ now answers how repeatable an
agent is, not how two runs differ. From a suite of repeated runs,
computed in the browser by `reliability` (and, with two agents,
`paired_inference` and `cost_per_success_over_runs`), it shows:
- **Headline tiles per agent:** pass^k at the largest k, with its
  interval, beside pass@1 and pass@k; outcome consistency; and the
  always-pass, flaky and always-fail split.
- **The runs advisory** above every figure.
- **pass^k against k**, with interval bands and a crosshair readout.
- **The token spread** of each task's runs against its median.
- **Every run, task by task**, as ✓ and ✗ cells.
- **A table view.**

`web/build_site.py` ships three labelled suites:
- one real agent under two harness versions (the self-evolve example,
  with its confirmation runs);
- the real A/A suite;
- the simulated runs corpus.

Model names in the copies are withheld. The site's audit passes the page
21/21 in light, dark and mobile.

## A web version: try it in the browser

`web/build_site.py OUT` builds the static web version published at
https://sugeerth.github.io/agentdiff/try/.
- **It runs the engine in the visitor's browser.** It uses Pyodide,
  CPython compiled to WebAssembly, so a trace is never uploaded. A
  visitor picks a demo pair or the recorded pair, or drops in two traces
  in any format `convert` detects. The page shows the verdict card, a
  facts table, the full report and a JSON download.
- **The engine is the package, zipped.** It leaves out what a browser
  cannot or need not run: the harness and its network code, the hub, the
  CLI commands and the vendor drivers.
- **The build refuses** to write a file that names a model.
- **The report page has a no-cookies switch.** A hosted copy of it carries
  `<meta name="agentdiff:no-cookies">`, and the page then keeps to
  localStorage and memory, so a site that promises zero cookies keeps
  its promise.
- **Accessibility, from the site's axe audit:**
  - the top bar is a `<header>` and the page's content a `<main>`;
  - the A-versus-B figures are a labelled group, not a list without items;
  - B's figures as text use a darker shade of B's hue (5.3:1, was 4.2:1).
  - Still open in the report page: contrast in a few labels, a heading
    skip, and charts whose focusable steps sit inside an image role. So
    there is no standalone hosted report yet; the playground shows each
    pair's.

`tests/test_build_site.py` imports the zip alone, in a clean interpreter
with the repository off the path, and gets the package's own diagnosis.
The playground was driven end to end in Chromium against the same
Pyodide release: a demo pair, the recorded pair, an OpenTelemetry
upload, an unrecognised file, and zero cookies after comparing. The
site's own audit (`site_eval`) passes it 21/21 in light, dark and
mobile.

## Cost per success over every run, the task as the cluster

`runs` compared one representative run per side per task (the medoid
pair), so its cost-per-success ratio left the other runs out.
`efficiency.cost_per_success_over_runs` (`aggregate.cost_per_success_runs`,
printed by `runs`) pools every run of each task. Each task is one row, its
runs' total cost and successes on each side, and the jackknife leaves out
a whole task at a time. A task's runs share its difficulty, so the task,
not the run, is the independent unit.

Measured:
- **The A/A suite, real runs.** Pooling both runs of each task halves
  the interval: 0.926–0.996 against 0.870–1.003.
- **Redealt nulls.** Over 2,000 redeals of those runs, the pooled
  interval excluded 1 in 6.1% of deals with two runs a side, and in 5.1%
  with one.
  - The real labelling excludes 1, because B's runs happened to be
    cheaper on five of the six tasks. It is one of the draws a 95%
    interval lets through.
  - The ratio's sentence no longer calls an interval that excludes 1
    "not resampling noise". It now says such a gap shows up about 1 time
    in 20 or less between agents that cost the same.
- **Synthetic** (1,000 suites a row; tasks differing in price, 15% run
  noise): coverage 0.95–0.99 at 6, 10 and 20 tasks. Three runs a task
  halves the width against one: 0.96 against 2.27 at 6 tasks, and 0.40
  against 0.72 at 20.

## Forgetting across an evolution

`selfevolve.forgetting` finds the tasks an evolution once solved and a
later harness no longer passes. `decide` reverts a change that breaks a
task, but only between the two harnesses it compares, so a drift over
two kept changes passed it twice: always → some, then some → never. A
scripted test drives exactly that drift through `decide`.
- A task solved under an earlier harness state that passes no run under
  the last is *forgotten*; one that passes some is *weakened*.
- Each carries an exact one-sided Fisher chance, and whether the harness
  changed in between.
- Generations and tests now record per-task counts (`per_task`), so the
  lineage can be read this way.
- It is printed at the end, written to `SELF_EVOLVE.md` and
  `self-evolve.json`, and decides nothing.

Measured on the four real evolutions on disk, rebuilt from their run
directories: nothing forgotten, and two tasks weakened from 2/2 to 1/2
(p 0.5). One of those was under a harness that never changed, which is
the null this measure needs beside it.

## An A/A test on real runs, and a cost interval that passes it

One agent ran as both "A" and "B" on the six-task suite, twice each: 24
real runs, $0.062 in all (`demo/vendors/aa-suite`, model name withheld).
Nothing in the data can tell the two sides apart.
- **The pass-rate comparison passed.** pass^k is identical on both
  sides, and the paired test is not distinguishable.
- **The cost-per-success ratio did not.** Its paired percentile
  bootstrap over six tasks said B was cheaper: 0.886–0.980, "not
  resampling noise". The null was redrawn from the same runs: each
  task's four runs, dealt to A and B at random, 400 times. That interval
  excluded 1 in 11% of deals, against a nominal 5%.
- **The interval is now a jackknife over tasks on the log ratio, with t
  on tasks − 1.**
  - It gives 0.870–1.003 on the A/A data, and 3.2% on the redealt nulls.
  - The recorded two-model suite stays clearly apart: 1.84×, 1.33–2.55,
    against 1.45–2.24 before.
  - The bootstrap remains as a labelled fallback (`method`) when
    dropping a task leaves a side without a success or a recorded cost.

Synthetic coverage of a known ratio, from 400 simulated suites per row,
with tasks differing in price and 15% run noise:

| tasks | percentile bootstrap | jackknife-t |
|---|---|---|
| 6 | 0.825 | 0.993 |
| 10 | 0.885 | 0.980 |
| 20 | 0.912 | 0.953 |

At 6 tasks the jackknife-t is conservative. From 10 tasks on, it is
about as wide as the bootstrap.

## External validation on TRAIL, and the step that decided it

`demo/external/trail.py` converts TRAIL's 148 real GAIA and SWE-bench
runs (OpenInference span trees, hand-annotated error spans, MIT) into
SCHEMA traces. The labels stay in a sidecar. It scores the reading's
pointer against the first annotated error, with the same floors as
Who&When: 143 runs scored, and 5 skipped with the reason counted.
- The shipped pointer was exact on 0/143. Annotators mark the reasoning
  step (86% of errors are on LLM calls), and the reading points only at
  tool calls, where a fault becomes observable.
- `whowhen.decided_by` moves a pointer from a tool call back to the
  reasoning step that issued it, and is scored beside the pointer, not
  in its place. It gives 43/143 exact and 73/143 on some annotated
  error, against floors of 1/143 (first step) and 12.2/143 (uniform).
- On Who&When, where it was checked after being designed on TRAIL, it
  moves 9 → 16 of 184. That is still below that corpus's first-step
  floor (20).
- `explain` is unchanged.

## Worked examples, held to their own output

`examples/` holds six scripts, each on data already in the repository
and each naming where that data came from:
- error bars;
- replay sets;
- cost per success (real recorded runs);
- pass^k;
- what the sign test can show;
- replay with controls (scripted, no spend).

`examples/README.md` quotes each script's output, and
`tests/test_examples.py` reruns every script and fails when the output
differs. So a change to a number in the library shows up as a stale
example, not as a wrong doc.

## CR2 clustered error bars, and t for the paired interval

**The clustered bar is now CR2, with Bell–McCaffrey degrees of freedom.**
CR1 with t on G − 1 is right when clusters are the same size. Unequal
sizes leave fewer effective clusters than G. CR2 scales each cluster's
residual sum by 1/sqrt(1 − n_g/n), and the Satterthwaite degrees of
freedom (`df`, new in `clustered_by_cause`) say how many clusters the
interval rests on. With equal sizes both reduce exactly to CR1 on
G − 1. The arithmetic is closed-form and stdlib only.

Measured on 2,000 simulated corpora per row, coverage of a nominal 95%
interval. Families are bimodal as in the 2,200-pair bench, and the
target is the population mean:

| family sizes | clusters | CR1, t on G − 1 | CR2, t on BM df | wild bootstrap-t |
|---|---|---|---|---|
| equal (60) | 5 / 10 / 19 | 0.856 / 0.913 / 0.937 | the same | 0.850 / 0.900 / 0.931 |
| the bench's (42–286) | 5 / 10 / 19 | 0.826 / 0.883 / 0.928 | 0.832 / 0.891 / 0.931 | 0.803 / 0.874 / 0.924 |
| lognormal | 5 / 10 / 19 | 0.723 / 0.799 / 0.831 | 0.798 / 0.848 / 0.864 | 0.698 / 0.808 / 0.858 |

- **The bench.** Its 19 families rest on 14.9 degrees of freedom, so the
  2,200-pair bar goes from ±0.0845 to ±0.0859 and the interval from
  0.701–1.000 to 0.695–1.000. The scorecard now prints the df.
- **The wild cluster bootstrap** (Webb six-point weights, bootstrap-t)
  was measured and not shipped: it did no better than CR2 in any row.
- **CR2 does not close the gap at equal sizes** (0.94 at 19), since it
  coincides with CR1 there. The few-clusters note stays.

**The paired interval uses t on n − 1.** `paired_inference` (runs,
fleet, planner) used z = 1.96 on suites that are often ten tasks. It now
uses t, keeps the interval within [−1, 1], and reports `critical`.
Simulated suites of ten single-run tasks held the true difference 0.900
of the time with z and 0.941 with t; at 20 tasks, 0.935 → 0.946. In
4.6% of those ten-task suites every task differed by the same amount,
and the interval had zero width. The sign test, which decides the
verdict, is unaffected.

## Cleanup: one definition of each helper, and no ring on a contested step

A review pass over the branch, with nothing measured moving: the bench
JSON on the hand corpus and on both 2,200-pair corpora, the demo
reports, the runs aggregate and the OTLP export are byte-identical
before and after.
- **One definition of each helper.** `align` holds `twinless_steps`,
  `first_twinless` and `before_answer`, and `trace.reads_as_failed`
  holds the failed-call test. Diagnosis, bench and conformal all use
  them.
  - `selfevolve` holds `power_text` and `test_of` for the hub cards.
  - `adapters.is_otlp` serves registry and convert.
  - One `_moved` comparison serves `decide` and `could_keep`.
- **Readers that mean the cause go through `committed_step`:** verdict,
  fleet, feedback, narrate, horizon, impact and toolprofile.
- **The argument rule's hypothesis records the step it moved to**
  (`argument_step`). It replaces the boolean `by_argument`, which this
  branch added and nothing read.
- **The story timeline no longer rings a contested step as decisive.**
  A contested diagnosis names where the runs first part
  (`committed: false`), and the trajectory map already left it
  unringed. The d3 timeline drew a "decisive" ring there; now both
  read the flag. A browser test renders a contested generated pair.

## Clustered error bars, honest with few clusters

`statistics.clustered_se`, the bench's error bar clustered by cause
family, had three flaws:
- **One cluster** gave a clustered SE of 0, a ratio of 0 and a
  zero-width "honest" interval, though its note said the naive bar was
  shown. These are now None.
- **The interval used z = 1.96.** It now uses the t critical value on
  G − 1 degrees of freedom (`statistics.t_critical`, stdlib only,
  matching the published table), as Miller's *Adding Error Bars to
  Evals* implementation does.
- **An accuracy's interval could pass 1.** Both intervals are now
  clipped to the range of the data.

Below `FEW_CLUSTERS` (20, the low end of Cameron and Miller's "few"),
the note and the bench scorecard say the interval is still a lower
bound.

Measured on a labelled synthetic corpus, coverage of a nominal 95%
interval, with each family's accuracy drawn from a bimodal mix as the
bench's are:

| clusters | z | t |
|---|---|---|
| 5 | 0.83 | 0.87 |
| 10 | 0.90 | 0.92 |
| 19 | 0.93 | 0.94 |

On the 2,200-pair bench, the annotated interval goes from 0.713–1.044
to 0.701–1.000.

## pass^k intervals that hold their own estimate

`reliability`'s `pass_hat_k` interval was the pooled per-run Wilson
interval raised to k. The curve is the mean over tasks of C(c,k)/C(n,k),
and the mean of p^k is not the k-th power of the mean p. So whenever
tasks differ in how often they pass, the interval sat below its own
estimate: for half the tasks always passing and half never, pass^4 was
0.5 against an interval of [0.02, 0.18].

The interval is now the wider bound of three things:
- a seeded bootstrap over tasks, each contributing its own C(c,k)/C(n,k);
- the pooled interval, which sees run noise when every task scored alike;
- the estimate itself.

Measured on a labelled synthetic suite (each task's pass chance drawn
from 0.05, 0.5 or 0.95), coverage of the true pass^k:

| setup | old interval | new interval |
|---|---|---|
| 10 tasks × 4 runs, k=4 | 0.13 | 0.97 |
| 20 tasks × 3 runs, k=3 | 0.13 | 1.00 |
| small high-pass suites (6 × 2) | 0.96 | 0.98 |

On small high-pass suites a task bootstrap alone fell to 0.68. On the 20
distinct real self-evolve arms on disk, the old interval excluded its own
estimate in 2 and the new one in none.

## Cost per success, with an interval

`aggregate_efficiency` (the `batch` efficiency rollup) now carries
`cost_per_success_ratio`: B's cost per success over A's, with a paired,
seeded bootstrap interval over tasks (`efficiency.cost_per_success_ratio`).
- Each resample recomputes both sides' total cost over their successes,
  so a failed run's spend stays in its side's numerator.
- A resample that leaves a side without a success has no ratio. These are
  counted as `undefined` and said in the narrative, never dropped
  silently.
- The narrative says whether the interval excludes 1.

Measured:
- **The recorded live suite** (real billed cost, 6 tasks, one run each):
  the dearer agent cost 1.84 times the other per success, interval
  1.45–2.24.
- **The scripted demo pairs** (9 tasks): 1.68 times, interval 0.93–3.76.
  That includes 1, so those tasks cannot tell.

Prompted by *Token Reduction Is Not Cost Reduction* (arXiv 2607.12161).

## Replay controls

`agentdiff replay` (and `harness.replay.replay`) now runs control
replays: the same prefix replayed with nothing changed, as many as the
corrected replays by default (`--controls N`, 0 for none). The result
carries `controls`, `control_flipped` and `control_flip_rate`, and the
card's confidence line says "3/3 replays flipped the outcome; 0/3
without the correction".

A step is `replay-verified` only when the correction flips at least half
its replays **and** beats the controls by half the replays
(`harness.replay.replay_verdict`). A failed run replayed from its prefix
does not always fail again, and an outcome reached without the
correction is not credited to it. With `--controls 0` the old rule
applies and the note says the verdict is uncontrolled.

Measured exactly, on a labelled synthetic model where the failure
reproduces 68% of the time (the rate *Repair or Resample?* reports for
unguided re-runs):
- **A correction that changes nothing** is "verified" 0.242 of the time
  with 3 replays and no controls, and 0.091 with 3 controls (0.191 →
  0.042 at 5 each).
- **When the failure always reproduces,** the rule is unchanged.

## What a self-evolve verdict's test could show

Each self-evolve verdict carries `resolution` (`selfevolve.resolution`).
It has three parts, all exact:
- the sign test's best possible chance, every task moving the change's
  way;
- its power against a change that wins 3 in 4 of the tasks it moves, at
  the share that moved;
- the tasks that would give 80% power.

The run says it, and the evolution card shows it per tested change,
computed from the test's own counts for records from before the field.
It decides nothing. On the 10 changes tested in the recorded real
evolutions (6 tasks each), power was at most 0.025, and 80% would take
53 to 161 tasks.

Prompted by *Identical Runs, Different Results* (arXiv 2609.33812).

## Replay sets

`agentdiff.conformal` ranks every step of a failing run in the order to
replay them: the committed step, where the runs part, the contested
candidates, the causal account, the other twinless steps, the rest.
Each diagnosis carries the first five as `decisive_step.replay_order`.
`agentdiff bench` calibrates split-conformal k on half of the
step-truth scenarios and prints the held-out coverage and set size at
90%, 95% and 99%, beside the same procedure on plain step order
(`replay_sets` in the result). The trajectory map numbers the replay
order (1–5) on the failing run's steps, beside the existing rings; a
contested diagnosis keeps its order and still rings no decisive step.

On 902 held-out generated pairs (5.8 steps), the 99% target needs k=3
(annotated) or k=4 (stripped) against k=7 for step order. Calibrated
on one corpus and applied to another, it falls short (0.987 at 99%), so
the docs say to calibrate on traces like the ones being diagnosed.

`demo/external/whowhen.py` reports the same sets on the 184 human-
labelled Who&When logs: coverage meets each target on the held-out half
(0.92 at 90%), and the reading's order needs the same k as step order.
That is a negative result for the order, reported as such.

## Same tool, other arguments

The divergence hypothesis moves its root back to a tool call that the
aligner matched to the other run's call of the same tool when the
arguments and the result both differ, the call did not fail, and the
result's own words reappear in what the run reasoned, planned or
answered (`diagnosis._argument_divergence`). The decisive step's basis
then says so. On stripped traces the exact decisive step goes from 1554
to 1752 of 1852; the annotated and handcrafted corpora are unchanged in
every outcome.

## A contested diagnosis names where the runs part

When no hypothesis leads, `decisive_step` used to name no step. It now
names the first step before the answer with no twin in the passing run
(`diagnosis.first_twinless`). Its `basis` is `CONTESTED_BASIS`, a
structural fallback with no cause claimed. The reason still says the
diagnosis is contested and lists the joint candidates. The verdict
card's cause line says which cause acted there is contested. The
page's map still rings no decisive step on a contested diagnosis; its
note names where the runs part as a fallback to replay first, not a
cause, and the horizon view marks no decisive span. Abstentions (a
grader or a harness kill leading) are unchanged.

Measured (`docs/BENCHMARK.md`, "Contested fallback"):
- **Handcrafted:** 16/16, unchanged.
- **2,200 generated, annotated:** 1643 → 1800 of 1852.
- **2,200 generated, stripped:** 1344 → 1554, now +0.11 over the best
  one-rule baseline instead of −0.003.
- **Abstention:** 326/348 in both conditions, unchanged.

The generator's contested cases all have the first divergence as their
true step, so this gain is measured on a generator that may favour the
rule.

## The diagnoser against one-rule baselines

`agentdiff bench` now also scores four one-rule guesses at the decisive
step: the last step before the answer, the first error, the first step
without a twin in the passing run, and the first write
(`bench.structural_baselines`). It prints the engine's margin over the
best of them.

Measured, with today's generator (19 families):
- **Handcrafted 20:** +0.31 over the best rule (16/16 against "first
  divergence" 11/16).
- **2,200 generated, annotated:** +0.16 (1643 against 1350 of 1852).
- **2,200 generated, stripped of annotations:** −0.003 (1344 against
  1350). A negative result, in the README and `docs/BENCHMARK.md`: on
  unannotated traces the engine's exact step is no better than that one
  rule, though it also names the cause and abstains where the rule
  cannot.

Prompted by *Structural Baselines Matter for Agent Failure Detection and
Attribution* (arXiv 2610.16661).

## Self-evolve: one test among several

A run tests a change every generation, so each verdict's sign test is
now also reported Holm-adjusted for every change the run tested
(`selfevolve.family`, `family` in `self-evolve.json`). The card shows
the adjusted chance beside a kept change's own odds. It is reported,
never used to decide.

Measured on the recorded real evolutions on disk: the 4 kept changes
each had a 1-in-2 sign test on its own. In the python-slugify run, which
tested 3 changes, every adjusted chance is 1, so none of them would pass
a family-wise correction.

Prompted by 2026 agent-evaluation papers that correct paired agent
comparisons for multiplicity with Holm–Bonferroni and Benjamini–Hochberg
(`docs/RESEARCH_LOG.md`).

## OpenTelemetry both ways

`agentdiff convert --to otel` writes any trace as OTLP/JSON after the
GenAI conventions (`agentdiff/otlp_export.py`). The run is an
`invoke_agent` span; each step is an `execute_tool`, `retrieve`,
`search` or `chat` span beneath it.
- **Conventions:** the attributes use the conventions' names, and a
  failed step or run gets an error status. Content is opt-in
  (`--content`).
- **Extras:** what the conventions do not name rides under
  `agentdiff.*`.
- **Import:** `convert` now reads a standard OTLP/JSON document
  (`resourceSpans`) as well. An AgentDiff export comes back step for
  step, its text exact. Spans from other tools are read as before.

Measured on every SCHEMA trace under `demo/` (1,141 traces, 35,009
steps): exported with content and read back, every step's type, name,
tokens, latency, error and text, and every trace's id, outcome, totals
and prompt, came back the same.

Prompted by the OpenTelemetry GenAI agent-span conventions
(`docs/RESEARCH_LOG.md`).

## Self-evolve: which tasks can tell a change apart

Each generation now records and says which of its tasks passed some
runs and failed others under the harness it ran (`signal` in the
lineage). Those are where a change can be seen to win or lose. The card
counts them per generation. A task that always passed can only be
broken, and one that always failed can only be won. Tasks are never
dropped for it, since an always-passing task is where a break shows.

Measured over the 9 generations of recorded real evolutions on disk:
- **Task kinds:** 24% of tasks were mixed, 61% always passed and 15%
  always failed.
- **Moves:** of the 18 times a tested change moved a task, 8 were on
  mixed tasks, 6 won a task that always failed, and 4 lost one that
  always passed.

Prompted by 2026 work on efficient agent benchmarking, which finds that
the signal sits in tasks with intermediate pass rates
(`docs/RESEARCH_LOG.md`).

## Self-evolve: every kept change, tested again (--prune)

A change was kept on one paired test and never questioned again, even
when a later change made it redundant. `--prune` (`selfevolve.prune`)
tests each kept change again when the evolution ends, newest first:
- the harness it ended with runs against that harness without the
  change;
- the change stays only if `decide()` would keep it now;
- a dropped change is not tried again, and the smaller harness is what
  the next change is tested against.

It runs before `--holdout`. `--generations 0 --prune` prunes a finished
run, and the card says what each re-test found.

Measured on the recorded python-slugify evolution, with 36 real runs
($0.73):
- **The edge-case instruction stays:** 6/12 → 9/12, winning 3 tasks and
  losing none.
- **"Read `AGENTS.md`" is dropped:** 9/12 with and without it, one task
  won and one lost.

Prompted by 2026 work showing that self-evolving agents accumulate
instructions and that harness gains shrink on held-out tasks
(`docs/RESEARCH_LOG.md`).

## Tasks from history: a grader the work cannot talk round

A `--from-git` task's grader now holds each run to the held-out tests
that passed on the commit, by name. Before, an agent's `conftest.py`, a
runner setting, or code that patches the test framework could skip or
deselect the held-out tests, and a check that exited 0 counted as a pass.
- `run_check.py` reads which tests passed (pytest `-rA`, unittest `-v`)
  and fails a run that is missing any of them, naming them.
- The default commands now print those names.
- Each task records how many tests it is held to (`held_to`).

Measured:
- **Recorded:** re-grading all 176 recorded python-slugify runs changed
  no verdict. 4 of them edited `tox.ini` or `pyproject.toml`, to register
  a test file of their own, which the held grader allows.
- **Tested:** work that makes every test skip itself passes unheld and
  fails held.

Prompted by 2026 work on agents gaming their graders
(`docs/RESEARCH_LOG.md`).

## Tasks from history: a grader must agree with itself

`--from-git` now runs each task's held-out tests 3 times on the parent
and 3 times on the commit (`--grader-checks N`), each on a fresh copy.
It keeps a task only if they fail on the parent every time and pass on
the commit every time. A flaky grader would pass or fail the agent's runs
by chance, so it is left out, and the report says what it did. It costs
test runs, never agent runs.
- **Arithmetic:** a grader failing 3 runs in 10 gets through one check
  70% of the time and three checks 34%.
- **Measured on python-slugify:** the same 6 tasks at 1 check and at 5,
  since none of its graders is flaky. The build took 14 s and 46 s.

Prompted by 2026 work on mining tasks from repository history, which
re-runs tests to filter flaky ones (`docs/RESEARCH_LOG.md`).

## Self-evolve stops a change that can no longer be kept

The changed harness now runs a round at a time (run 1 of every task,
then run 2) and stops once no outcome of the rounds left could make the
change kept (`selfevolve.could_keep`, `self_evolve(settle=True)`, on by
default; `--no-settle` turns it off).
- **Exact over counts.** It bounds each task's final pass count and
  asks the paired rule itself, so it can't change a verdict. A test
  checks it against `decide()` on every completion of 400 random cases.
- **Only a lost cause stops.** A kept change's runs become the next
  generation's, so they always run in full.
- **On the card and the chart:** a settled verdict says "settled after
  1 of 2 rounds" and how many runs it did not need.

Measured:
- **Synthetic** (pass rates from the recorded python-slugify arms): it
  skips 17–35% of a harmful change's runs (2 to 5 runs a task), about 5%
  of a do-nothing change's, and none of the verdicts change in 2,700
  draws.
- **Recorded:** over the 8 real changes on disk it would have saved
  nothing. They were neutral or helpful.

Prompted by 2026 work on when a partial evaluation already supports the
full run's decision (`docs/RESEARCH_LOG.md`). Those studies estimate it
with an error target; here the rule is exact.

## Exploration starts from what the project keeps

When no eval names a change, the harness now first tries what the
task's own repository holds (`selfevolve.project_knowledge`, read from
the workspace, never from a grader):
- `explore:project_guide`, when it keeps `AGENTS.md`, `CLAUDE.md`,
  `CONTRIBUTING.md` or the like: read it first and follow it;
- `explore:project_tests`, when it has tests and a test command: read
  the tests for the code being changed, add tests in their style, and
  run that command.

Only then does it try the generic library. These changes are tested and
kept by the same counts, and the card and chart mark them *explored ·
project*.

Measured on python-slugify's history with haiku:
- **Generic library only:** 100 runs, $1.29. All three changes were
  reverted: two did not hold on the re-runs, and one broke a task.
- **With the project's own knowledge first:** 76 runs, $1.24.
  - Reading `AGENTS.md` was kept and held on the re-run (6/14 → 8/14).
  - The project-tests change was reverted.
  - The edge-case instruction, on top of the guide, was kept and held
    (12/18 → 16/18; re-runs 3/6 → 6/6).

Both kept changes are weak evidence: each moved one to three tasks,
which a change that did nothing would do about half the time.

## The evolution, run by run

Every self-evolving harness now has one chart of all it did
(`hub/evochart.py`), on its card on Evolve and at the top of its page:
- **Rows** are the tasks.
- **Columns** are the arms, grouped by generation: the harness as it
  was, the change it tested, the re-runs of a weak win on their own
  shaded band, and the held-out pair.
- **Each run** is a square, passed or failed by its own check, that
  opens its trace.
- **Above each generation:** the change tried and what the counts made
  of it, with *explored* when no eval named it. Above each arm: the
  share of its runs that passed.
- **Beside each task the change moved:** an accent bar and which way it
  went.

While a self-evolve runs, the generation running now is drawn from the
folders it has made. The arm running now has an outlined square for
every run still to come, filled in pass or fail as each finishes, so the
self-refreshing page shows it evolve square by square. It is server-side
SVG with the browser's own hover titles and no script, in light and dark,
and it scrolls sideways on a phone.

## Self-evolve on your own repository's history

`self-evolve --from-git REPO` (`agentdiff/gittasks.py`) turns recent
commits that changed code and its tests into tasks. The agent starts
from the parent with the commit's message, and the commit's tests, held
out, grade the run. A commit is used only when those tests fail on its
parent and pass on the commit; every commit looked at says why it was
taken or not. On python-slugify's history it made six tasks, and skipped
one whose tests already passed on its parent.

## Self-evolve: faster, surer, and tested on tasks it never saw

- **`--jobs N`** (default 3): `run_duel` runs that many task runs at
  once, each in its own copy of the workspace, with records in task and
  run order.
- **Confirmation by replication.** A change kept on one or two tasks
  moving (sign test weaker than 1 in 4) runs those tasks again, both
  arms. It stays only if the fresh runs alone show it winning again.
  Pooling the runs would have let one lucky pass stand forever.
  `--no-confirm` turns it off.
- **`--holdout N`**: the harness it ends with is tested against the
  agent as it ships on N tasks the evolution never ran. It is on the
  card ("On tasks it never evolved on") and offered on Evolve's Start.
- **Cost on the card**: each change's median tokens a run against the
  harness as it was.
- **Measured, for real.** At three at once, 12 haiku runs took 2.6
  minutes, where one at a time had taken about a minute a run.
  `examples/haiku-hard-confirms` is a recorded run that took the whole
  chain: 42 runs, $0.45, 15 minutes at four at once. A `ranges` run
  failed, the harness explored, and the edge-case instruction was kept
  on one task moving. `ranges` ran again both arms, and the change held
  (2/3 → 3/3 on the fresh runs).

## Self-evolve explores, and says how far from luck

- **Exploration.** Some failures no eval can name: the runs worked the
  same way and only the held-out grader tells them apart. On those, the
  harness no longer just stops. It tries the next instruction of a
  fixed library (`selfevolve.EXPLORE`: test every stated edge case, keep
  to the spec exactly, re-read the change against the task). Each is
  tested paired and kept only on the counts, and labelled *explored*.
  No eval is born from one, and none names a grader. It is on by
  default; `--no-explore` turns it off.
- **The hard six** (`--demo hard`, the default on Evolve): `cron`,
  `expr`, `isoweek`, `globmatch`, `ranges` and `isodur`, whose specs
  state every edge case and whose held-out graders hold the code to
  each one. Each grader passes a reference solution (not in the
  repository), and fails its untouched stub. The small six are easy
  enough that a strong agent passes them all, so a harness has nothing
  to learn from them.
- **A real run that evolves.** A recorded run (since replaced by
  `examples/haiku-hard-confirms`, which also confirms): 24 haiku runs on
  the hard six, $0.24. A `ranges` run accepted `>=1.2`,
  no eval named a change, so the harness explored. The edge-case
  instruction was kept (11/12 → 12/12), and the card says that one task
  moving is as likely by chance.
- **The live page's last word is whole.** The watcher analysed in more
  than one thread at once, so the final, done payload could carry an
  analysis of fewer runs than the written page. Builds now run one at a
  time, a file's stat is taken before it is read, and `finish()`
  analyses afresh. This was the intermittent `LiveAnalyticsTest`
  failure: 0 of 30 repeats fail now, where about 1 in 10 did.
- **Every verdict states its chance.** `decide` adds `p_value`, a
  one-sided sign test over the tasks that moved, with the same thing in
  words. It shows in the progress lines, on the card ("1 in 8 by
  chance") and on the run's page. It never changes a verdict.

## Evolve: start it, watch it, keep it

Self-evolving agents are no longer a command to type and a page to read
afterwards.
- **Start and Stop on Evolve.** On a hub on 127.0.0.1 with Claude Code
  installed, Evolve starts `self-evolve --demo` or `fix --evolve` in your
  project (`hub/jobs.py`). You choose the agent, the generations and the
  runs a task. It takes a signed-in user and the form's CSRF token, and
  runs one at a time. Stop ends it and the agents it started.
- **Watch it.** `self-evolve` writes `progress.json` as it goes: the
  generation, the arm, its runs done, the change being tested and its
  last lines. It also rewrites `self-evolve.json` and the ledger as each
  generation ends (`selfevolve.self_evolve(on_generation=)`). The card
  draws the run in progress, and the page refreshes itself with a meta
  refresh while anything runs. A stopped run keeps every finished
  generation, and its next start continues from them. A run whose
  process is gone shows as ended.
- **Keep it.** `self-evolve --adopt DIR --into PROJECT`, or *Use it in
  your Claude Code* on a card of yours (`agentdiff.adopt`), writes the
  harness where Claude Code reads it every session: its instructions in
  a marked `CLAUDE.md` block, its denied tools in
  `.claude/settings.local.json`. `--unadopt` takes out exactly what was
  written. It says that `CLAUDE.md` is a different channel from the
  `--append-system-prompt` the paired test used.

## Self-evolving agents in the download

The download now carries self-evolving agents, beside your sessions.
- **`self-evolve --demo`** runs your own Claude Code (`claude`, haiku by
  default) on the six demo tasks it carries, each graded by tests the
  agent is not given. It writes to `~/.agentdiff/self-evolve/demo-AGENT`,
  and a second call continues from its ledger. The graders are Python
  tests, so it needs `python3`, and says so when there is none.
- **The hub lists them.** `hub --claude-code` also lists
  `~/.agentdiff/self-evolve` (`Catalog.add_root`): each harness on
  Evolve, its runs on Live and Traces. An `fix --evolve 3 -o` into that
  folder lands there too.
- **Evolve opens on a way in.** Until you have a harness of your own, the
  page opens on how to start one. It gives the commands as this machine
  runs them: the downloaded binary's own path, the folder the hub lists,
  and whether `claude` is on PATH. Once you have one, yours come first,
  then the examples, and the way in closes the page.
- **Two examples, labelled.** *stand-in-learns-to-check* is synthetic:
  the real command, with Claude Code played by the careless stand-in.
  It fails 0/6, is told to run the check, the change is kept, and every
  run passes (`demo/selfevolve/make_example.py`). *haiku-on-six-tasks* is
  recorded: 12 real haiku runs, $0.51. Semver failed both runs and no
  change the harness can make answers it, so it stopped without one.
  An upgrade adds the examples a home folder lacks and keeps the rest.
- **From a session.** An ungraded session that ran a check gets a second
  step after *Give it a check*: *Let a harness evolve on it*, with
  `cd` into its project and `agentdiff fix --evolve 3 --check … -o
  ~/.agentdiff/self-evolve/PROJECT`.

## Evolve and Evals as cards

The Evolve and Evals lists are now one compact card per harness or suite
(`hub/evolvecards.py`), each opening on whether it worked. A harness card
gives:
- a status;
- the pass rate from the first generation to the last;
- the changes kept and reverted, and the evals born and retired;
- a strip of generations, each with the runs that passed, the change
  tried and whether the counts kept it;
- the harness it ends with, as the instructions it was told and the
  tools it was denied.

A suite card gives its forward coverage and each generation's catch, and
lists every eval with the generation it was born and retired in. The
cards replace a full-width chart per entry, which on a one-generation run
was a single bar in an empty frame. A run's own page opens on the same
card, with the river behind a fold.

## What a session changed, and what keeps happening

- **The code a Claude Code session produced**
  (`insight.code_from_steps`) is read from its own Edit, MultiEdit,
  Write and NotebookEdit calls. For each file it gives how the file was
  made (created, edited or rewritten), its edit calls, and the lines added
  and removed (a line diff of each call). It also gives the edits in order
  as a patch, and the last check the session ran with how that check
  ended.
  - It is labelled as what the agent asked its tools to do, not a diff of
    the workspace.
  - Shell edits (`sed -i`, heredocs, redirects) name no file it can trust,
    so they are counted apart; failed edit calls count for nothing.
  - A test file the agent wrote is new work. Only an existing test that
    changed is flagged.
- **Which files, when** (`hub/glance.files_html`) is a row per file and a
  mark per edit call on the run's own clock, taller the more lines the
  call changed, with your prompts above. You can read which ask led to
  which files.
- **What keeps happening across your sessions** is on the Overview,
  added up from each run's `digest` (`hub/traces.digest`, cached with its
  summary):
  - **what keeps failing**: each failing command or tool across sessions,
    named without its plumbing (a heredoc's body, a variable set first,
    `| tail`, `2>&1`), with how often and in how many sessions it failed,
    the line its last failure said, and a link to that step;
  - **the files your agents change most**;
  - **where the working time goes**, by activity and by project.
- *When you worked* shows the last 14 days with any work and dots the
  quiet days it leaves out. "Start here" counts passes over graded runs
  only, and "Recent traces" no longer repeats the sessions listed above
  it.

## The charts a run leads with

- **At a glance** (`hub/glance.py`) now opens every run, above its
  verdict, on one clock. Each working stretch keeps its true time, and the
  idle between two stretches is a narrow break that says how long it was.
  From top to bottom:
  - each prompt you typed, as a numbered pin; hovering it shows the prompt
    and clicking it opens the steps;
  - the main agent's track, each column coloured by what it spent most
    seconds on;
  - every check, as a dot that passed or failed;
  - the loops, as brackets;
  - each sub-agent on a lane named by what it was asked.

  It needs no script: the hover cards are CSS.
- **Every thread on its own lane** now puts a run of several working
  stretches on the same session clock. Before, folding a multi-day run
  squeezed days 2 and 3 into a sliver, so its sub-agent lanes drew empty
  and its ticks all read "17h". Failures are now a red underline (a passed
  check's green one, in the other colour), and repeated laps are a faint
  wash merged across a run of repeats.
- **Where the seconds went** is now bars (`hub/seconds.py`): the share of
  time by activity; the tools by time, with their calls and failures; the
  main agent and each sub-agent; and the slowest steps, as links. It
  replaces a treemap that turned into thousands of outlined tiles on a long
  run.
- **Lists** give each run a strip of its working stretches. The Overview's
  sessions card gains **when you worked**: a day-by-hour grid in this
  machine's local time, one blue ramp quartiled over the busy hours.
- The tabs are one compact row of titles; each tab's detail is in its
  tooltip.

## Your Claude Code sessions, in the download

`agentdiff hub --claude-code` reads every session Claude Code wrote on this
machine into `~/.agentdiff/claude-code` and keeps following them. A
downloaded build does this by itself when started with nothing, a
double-click included. Each session is one trace:
- **Named and split by your prompts.** The task is named by the first
  prompt you typed. `turns` lists every prompt, each with the step it came
  before.
- **Sub-agents on their own lanes**, at the times they ran.
- **Live** while it is being written.
- **Not graded** rather than failed: `timeline.outcome_of` reads an
  ungraded outcome as None everywhere it is counted.

The hub gains:
- a **Your Claude Code sessions** card on the Overview;
- a **What you asked** tab, one row per prompt, with its time, steps,
  edits and checks; `?at=N` opens the steps around step N;
- *synthetic* and *recorded* marks on the bundled examples, from an
  `EXAMPLE` file beside them, and the Overview's numbers leave the
  examples out once there are runs of your own;
- Live drawing only the last hour of a long run.

A second start opens the hub already running; a port held by something
else is swapped for a free one. A session of 10,000 steps over 24 days
used to open in 9 s and now opens in about 2 s: the shell commands are
classified once, the run's clock is a bisection, laps and lanes are
counted in one pass, and transcripts are parsed from bytes.

## agentdiff to download and run

`packaging/build.py` builds two things:
- **`agentdiff.pyz`:** one file for any OS with Python 3.10 or later. It
  unpacks itself once to a cache folder named after its contents, so its
  pages and scripts are real files.
- **With `--binary`, a standalone executable per OS** (PyInstaller) that
  needs no Python.

Both carry example runs: long runs over days, a loop and its fix, a duel,
an RL policy. `agentdiff hub --examples --open` serves them and opens the
browser. A frozen build's `guard --install` hook calls the binary itself.
`.github/workflows/binaries.yml` builds the archive and the binaries for
Linux, macOS (arm64 and x86_64) and Windows, and checks that each one
runs.

## Every view in a tab, the reason, and the steps that change the agent

A trace's page is now tabs, with no script (`:target`). It opens on
**Start here**, the verdict card. Every other view has a tab of its own:
phases, the trajectory map, the trunk, two runs, the code, the seconds,
reward, lanes, laps and flow. Every view is drawn; only a run past
`HUGE_STEPS` (5,000) draws its heaviest when asked.

Below the tabs, `insight.mitigation()` gives the reason and the fix.
**Why it went this way** is the cause, the loop or stall, the cases the
check failed, and why the change fits, each with its source.
**What to change in the agent**, in order:
1. the instruction to give it, with the exact text
   (`--append-system-prompt`)
2. the live guard that enforces it (`agentdiff guard --install`, with
   `--check` or `--protect-tests`)
3. a turn cap, when it went round for hours, even if it passed
4. the self-evolve command that tests it on the counts
5. for a clean pass, how to keep the change

Every step is a hypothesis until the paired test keeps it.

## Phases as a view of any run, softer colours, the hub as static files

- **Phases for every run.** Sessions, bursts, loops and the lens are a
  view any trace opens (its `phases` chip), no longer forced on a run for
  its length. `timeline --long` is an explicit flag. A finished trace's
  page runs a script only while its phases view is open.
- **Softer colours.** The long views keep their colours at a lower
  intensity (`svg.soft`).
- **Readable durations.** Hours and days read as such: `1d 21h`, not
  `2749.8m`.
- **`agentdiff hub --export DIR`** writes the whole hub as linked files,
  for a private static host. It also fixes a panel drawn twice on a long
  run's page.

## Long-running agents: hours and days at the scale they ran

`agentdiff/longrun.py` (`docs/LONGRUN.md`) clusters a run by its own gaps:
- sessions split by 30 minutes of idle
- bursts split by the run's own gap (Otsu on log gaps)
- progress: a check starting to pass
- the stall between two progress events
- loops over hours: bursts repeating an earlier one, across idle

The hub's long panel draws:
- the run on an axis with idle compressed
- every call of a burst, in true time and in order
- the story, phase by phase, with filler folded
- an hour-by-day rhythm grid, the pace, and a treemap
- two runs cut at the checkpoints they share

The lens (`static/longview.js`) adds a fisheye with a halo, animated
phase-by-phase movement, and filters for failures, retries and
checkpoints. `timeline --long` prints the story.

Speed, for long runs:
- `process.loops` is linear per period, with the same answers as before
  (tested against the old search).
- `timeline` lost its quadratic passes.
- Closed panels on a long run are drawn on demand.

On the 2,000-step demo, a trace page went from 6 s to 0.3 s.

## Live guards: the remedies, enforced while Claude Code works

`agentdiff guard --install` puts the remedies into Claude Code's hooks
(`agentdiff/guard.py`, `docs/GUARD.md`):
- `repeat`: refuses a failing command run again unchanged, quoting its
  failure
- `check`: sends a finish with unchecked edits back to run the check,
  at most twice
- `tests`: refuses edits to tests, when asked

Every refusal is logged and listed on the hub's Overview, linked to its
session's trace. Every session is traced to `.agentdiff/traces`, one
file per session; the hub finds that directory. An ungraded session is
graded by its last check after its last edit, and the trace says so.

Read off real sessions: Claude Code reports a failed call as
`PostToolUseFailure`, with the output in `error`. The tracer now records
it as a step with `error: true`, where before it was missed. A shell
step's output is the printed text, not its JSON wrapper, so a check's
`OK` reads as a pass.

## A run, start here: the card, the code it produced, the change it points at

Every trace page opens with a card in the report page's grammar, each
row naming its source: verdict, where, cost, code, fix (or keep),
confidence. `agentdiff/insight.py` reads the code a run produced from
the harness's record (the workspace diffed before and after):
- the files and lines it changed
- the cases the check failed on
- flags before keeping it: tests edited, a deleted file, a large change,
  a pass with no change, a change not kept whole
- beside another run's change, whether both left the same bytes

For a failed run it names the one change to the agent its failure points
at, among the remedies for how it failed, labelled a hypothesis, with the
command that tests it.

The page is now panels with presets (focus, the loop, threads, the code,
everything). Each panel opens and closes and still says its one fact
while closed. The Overview's **Start here** reads all runs at once: what
the failures have in common, the change most of them point at, and each
agent's code.

The report page's views are now drawn by the hub too, as server-side
SVG:
- **Trajectory map**: two runs as aligned step columns, matched by the
  longest common run of the same calls (`timeline.align`)
- **Where the seconds went**: a treemap, area = seconds, one scale for
  both runs
- **Reward & credit**: the return step by step
- **Levels**: every agent's success on its 95% Wilson interval

They come with the page's header grammar: task chips with a dot per run,
the prompt as the headline, step chips in the card. On the demo the
Levels table reads as the page does, ledger-agent@g0 50% [33%, 67%] n=30.

On the real runs: the haiku SemVer failure's card names the four
invalid versions its code accepted and points at "test your change after
your last edit". The haiku-vs-sonnet duel shows both agents left the
same bytes in `pricing.py`.

## Timelines: long runs, many threads, many runs, and where to look first

A trace page now leads with the run as a trunk with branches: thinking on
the trunk, each tool call a branch ending in a leaf, each sub-agent
hanging off it where it first acted, crowded stretches gathered into ×N
bubbles. Two runs face each other with their shared steps joined and the
first difference marked.

`agentdiff/timeline.py` reads a run as an execution, plain data for a
server and a terminal:
- one lane per thread (sub-agents from `span`; overlapping steps split
  into parallel lanes)
- laps as bands
- quiet stretches folded (6 + 6·log2(1 + seconds) wide, never an edit,
  check, error, answer or new thread)
- a cumulative token track
- one step and one sentence that says where to look first

The designs are the page's own (the Trace view's recorded clock, the
impact thread's folds, the timescape's lineage of lanes, the long-horizon
view's sub-agents), redrawn as server-side SVG.

In the hub:
- every trace page leads with its clock
- `compare with` puts two runs on one axis, by step or by time, the first
  different call marked
- `/timeline` shows many runs as one row each, a group per directory or
  per version of an evolving harness, with what the failures have in common
- the live page and every timeline page grow as runs stream

`agentdiff timeline` prints the same reading in a terminal and writes it
to a page.

On the repo's 566-step, 28-thread migration it points at lap 84, where the
run did the same lap 11 times in a row. A trace page that was 29,000
pixels long is now 3,000: past 120 steps a window around that step,
past 24 laps the lap chart one click away.

Verified for real: a timeline page opened before a haiku-vs-sonnet duel
started filled in and redrew 12 times as both agents ran, with no
reload.

## A harness that evolves with its evals; the hub's traces, loops and live runs

**The self-evolving harness** (`agentdiff self-evolve`, `docs/SELF_EVOLVE.md`).
Real agents (Claude Code, Codex CLI) run under a harness this command
controls. Each generation:
- the evolving eval suite meets the runs first
- the eval that caught the most failures names one change
  (`selfevolve.REMEDIES`: an instruction, a denied tool, a turn cap)
- the changed harness runs the same tasks against the current one
- the change is kept only when it wins more tasks than it loses and
  breaks none, and a reverted change is never tried again

A kept harness's runs are what the evals meet next. The rule behind a
kept change joins the suite, born by intervention. It retires once the
harness has fixed its failure, its reason naming the harness version
that did. Every trace records the harness it ran under
(`harness.evolved`). A check that points outside the workspace (a
held-out grader) is never named to the agent. `demo/selfevolve/` holds
six tasks whose graders are held out.

**The hub, formalised** (`docs/HUB.md`):
- **Traces:** every trace under the root, read as the agent's loop
  (`agentdiff/laps.py`): laps closed by checks, repeats at call level, a
  flow ring whose cycles are the loops, and every step escaped.
- **Live:** a poller and the ingest endpoint publish to one bus. Server-sent
  events say what changed and never its content. A live page loads the
  hub's one static script, under a policy that allows only that file and
  this hub.
- **Evolve, Evals, Account:** the harness river per lineage, the eval river
  per suite, and a password change that ends every other session.
- **Remote streaming:** `agentdiff telemetry stream`, `duel --hub` and
  `self-evolve --hub` post a trace directory as it grows, one trace id per
  run.

`agentdiff fix --evolve N` puts a repo's failing tests through the same
loop, and `apply --dir` keeps a change from any arm. Real runs (haiku,
reported as they came): 6 of 6 and 6 of 6 passed on two easier task sets,
so it converged with no change. On six held-out tasks, 10 of 12 passed,
and both `semver` failures were about the code, not the process, so the
harness stopped without a change ($0.51). The knobs reach the real CLI
(recorded argv), and the fix, evolve and apply chain was run end to end.

Verified for real: a Claude Code duel (haiku and sonnet) streamed into
two hubs at once, one reading the disk and one through `duel --hub`, and
both live pages updated ten times in the 20-second run with no reload.

## Telemetry at 10x, evals for RL, and evals that evolve with the policy

**Telemetry, about 10x lighter on the agent's path.** Measured against
the first version, 15 interleaved paired runs:
- a hop costs 1.26 µs instead of 12–13 µs (9.4x and 10.4x in two paired
  runs)
- a long mixed run takes 6.0 bytes a hop instead of 40.3 (6.7x)
- the repo's short real traces shrink 2x, because a fixed header and the
  name table dominate them

How: the hop is a slotted object on a lock-free queue, with encoding
deferred to when the vector is read. Wire version 2 encodes varints,
delta starts and name indexes, and deflates when that helps;
decompression is capped and checked to the last byte. Version 1 stays
readable. A test stamps from eight threads against a concurrent reader
and loses no hop.

Bugs found along the way:
- with the hop block deflated, a trailing byte after the stream was
  ignored; it is now refused
- the bridge dropped the answer step and with it a rollout's outcome
  reward; every demo rollout now round-trips with its exact return

A `reward` field (bit 15, signed, `RL_INSTRUCTIONS`) lets an environment
stamp rewards in-band.

**Evals for RL** (`agentdiff/rleval.py`, `docs/EVOLVING_EVALS.md`):
- six reward-aware forge rules that read rewards and behaviour, never
  the outcome
- a `reward-hacking` target: failed, yet earned as much as a success of
  the same task
- the forge takes the labelling as a parameter (`truth`), and a run the
  labelling cannot call is left out rather than counted right

**The forge counted repeated rollouts as one run.** It keyed runs by
`task/agent`, so three rollouts of one task were one name, and coverage
read 7 of 16 where it was 16 of 16. Runs now carry their run id when the
corpus repeats a task. Single-run corpora are unchanged.

**Evals that evolve with the policy** (`agentdiff evolve-evals`,
`agentdiff/evolving.py`):
- each generation forward-tests the suite carried in, on runs it never
  saw
- it retires the noisy at once, and the gone-quiet after `--patience`
  generations
- it re-tests retired evals and revives those that hold again
- it forges new evals from the generation's failures
- a ledger continues across sessions, and never reads a generation twice

On the synthetic four-generation demo, forward coverage drops to 42%
when a snapshot hack appears, and returns to 100% on never-seen runs
one generation later.

## In-band agent telemetry, and the hub

**Telemetry that travels with the run** (`agentdiff/telemetry`,
`docs/TELEMETRY.md`). In-band network telemetry has each switch append
its state to the packet; here each tool call, sub-agent, process and
service stamps a fixed-size record onto one byte vector that rides the
run:
- a 38-byte header carries an instruction bitmap
- each hop writes one 32-bit word per field asked for, so a reader skips
  the words of fields it does not know
- names travel once, in a table

The vector crosses a function call, a subprocess (`AGENTDIFF_INT`, with
a return directory so callees sharing one hand-off lose nothing) or an
HTTP header (`AgentDiff-INT`). `agentdiff telemetry wrap -- CMD` makes
any command a hop, with no code changed. It carries sizes, never
content. The hop budget and word width are limits it states (`OVERFLOW`,
`CLAMPED`) rather than hides. The sink reads it back as rows, or as a
SCHEMA trace every command reads. The bridge compacts any trace to a
vector: a recorded Claude Code run of 8 steps is 730 characters.

**The hub** (`agentdiff hub`, `docs/HUB.md`): one process, no database,
behind a sign-in. It lists every duel, report and posted run under a
directory, and shows a duel's scoreboard and a telemetry run's timeline,
one lane per process.
- Sign-in: salted PBKDF2 hashes, `HttpOnly; SameSite=Strict` sessions,
  form tokens, and a login throttle.
- The demo account (`demo`/`demo`) exists on this machine only, unless
  `--demo` says otherwise. Every setting has one default and comes in
  layers: file, environment, flags.
- Agents post vectors with an ingest token.
- A run's own report is served in a CSP sandbox, so nothing in a trace
  acts as the signed-in user.

The platform is the app as a function (request in, response out, no
sockets), with its collaborators passed in; `harness/hub_server.py` is
the only part that listens.

## `agentdiff apply`: keep the change you want

- `agentdiff apply [AGENT]` writes one agent's change into the project:
  its latest passing run, file for file as the agent left it. When only
  one agent passed, it picks that one. It refuses when the project
  changed since the duel, when the run failed its check (unless
  `--force`), or when a file was not kept whole. `--dry-run` prints the
  patch.
- Each run keeps its changed files under `after/` (up to 64 MB).
  Binary and large files are kept too; a patch carries neither. A file
  holding a credential's value is withheld, not written.
- The patch in `diffs/` is now redacted like everything else the harness
  writes.
- Every duel ends with the command that keeps each passing agent's
  change.

## `agentdiff again`, a status line, and a page that finishes

- `agentdiff again [N]` adds N runs per agent to the newest duel: the
  same task, agents and settings (from its `plan.json`), numbered after
  the runs already there, with one report over all of them. It refuses
  when the workspace changed since, because runs from different starting
  code are not the same comparison.
- At a terminal, one status line for both agents replaces the scroll of
  actions (`--events` brings the scroll back).
- The live page's last payload is marked `done`: the page stops
  listening and says *finished*, instead of *reconnecting* once the
  server exits. The command exits 3 seconds after the duel
  (`--linger -1` keeps serving), instead of waiting for Ctrl-C.

## One name: AgentDiff

The command was already `agentdiff`, but the package, `python -m`, the
imports and the page's data marker were still named `deepcompare`. Now
everything is `agentdiff`: `import agentdiff`, `python -m agentdiff`,
`window.AGENTDIFF_DATA`, and `AGENTDIFF_SYSTEM_PROMPT` for an operator's
own agent in `loop`.

The old name keeps working, so nothing written against it breaks:
- `import deepcompare.report` is the same module object as
  `agentdiff.report`, not a copy
- `python -m deepcompare` runs the same CLI
- `loop` sets `DEEPCOMPARE_SYSTEM_PROMPT` beside the new variable

A test holds the rest of the repository to the new name.

## `agentdiff fix`, and the check before any work

- `agentdiff fix` needs no prompt. It finds the test command, confirms
  on an untouched copy that it fails, and gives two agents the same
  task: make it pass without touching the tests, with the failing
  output's last 40 lines. When the tests pass, it starts nothing. Run
  for real on the suite's two-file bug (the failing test in one file, its
  cause in another): Haiku and Sonnet both fixed it without editing the
  test.
- Every duel runs its check once before any work (the record's
  `baseline`). A task whose check already passes measures nothing, and
  the scoreboard, `DUEL.md` and `duel.json` say so, rather than count
  its passes as work.

## Nothing to install, and a scoreboard

- `uvx --from git+https://github.com/sugeerth/Agenttracing agentdiff "…"`
  runs a duel with nothing installed. Verified from a clean clone.
- `--agent opus --agent gpt-5`: a model names its vendor. The explicit
  forms (`codex`, `claude:MODEL`, `NAME=vendor:model`) are unchanged.
- The terminal ends on a scoreboard: passed, median tokens, cost, median
  time, one row per agent. Beneath it come only the lines that change how
  the rows read. It names no one unless the pass counts differ, and even
  then it points to the intervals.
- `agentdiff open` reopens the newest duel's page.

## Fewer words still

- `agentdiff "Fix the failing test"`: a sentence where a command goes is
  the task. A single word is still a command, so `agentdiff demoo` is an
  error, never two agents started.
- `agentdiff` alone shows which coding-agent CLIs are ready here and, for
  each that is not, the command that fixes it (`npm i -g ...`,
  `codex login`). The duel's preflight errors say the same.
- At a terminal, `agentdiff duel` with no task asks for one.
- A duel's output directory ignores itself, so running in a project
  leaves its `git status` clean.
- `pip install git+https://github.com/sugeerth/Agenttracing` works. The
  page inside the package is a build output, missing from a fresh clone,
  so an install from git had no page to write. A build hook
  (`setup.py`) now writes it, and the wheel test builds from the files
  git sees instead of this checkout, where the page already existed and
  hid the fault.

## One command

`agentdiff duel "Fix the failing test"`, run inside a project, is the
whole setup:

- the workspace is the directory you are in
- the check is the project's own test command, read from its files (a
  Makefile test target, package.json, Cargo, Go, Python tests) and
  printed; `--check` changes it and `--no-check` drops it
- the agents are the CLIs installed: Codex and Claude Code, or Claude
  Code's haiku and sonnet when it is the only one. With Codex alone it
  asks which two models, because that is the operator's call.
- in a terminal the page is live and opens in the browser; in a script
  or a test it is not (`--live` and `--no-live` override)
- each duel gets a fresh output directory (`duel-out-2/` and on), and an
  output directory is never copied into an agent's workspace
- the terminal ends on the verdict and the page, with batch's triage
  written to `page/triage.txt`

`agentdiff` alone prints the three ways in instead of a usage error.

Found by running the one command for real: asked for `haiku`, the
report named the model "haiku". A trace now carries the model the CLI
says it ran (`claude-haiku-4-5-20251001`), with the alias kept as
`vendor.requested_model`.

## The live page is the whole page

A page watched while the agents ran used to be a shorter page than the
one written at the end: the pair reports and a bare aggregate, without
the scorecard, the lessons, the forge or the duel's reading. Now one
pipeline, `agentdiff/corpus.analyse`, produces both. `batch` calls it
(its output is byte-identical to before), and the live server calls it
each time the set of finished runs changes.

- `duel --live` fills in the fair report, the verdict and the rest as each
  run finishes. At the end the live aggregate equals the written one; a
  test compares them key by key.
- `watch` takes `--golden` and `--policy`, as `batch` does. A test holds its
  aggregate to batch's over the long-horizon suite with its golden set.
- With `--runs 2` or more, the repeats stream too. A real two-run duel
  found them invisible: the watcher dropped a live run whenever the same
  agent had already finished that task. A live file is now stale only when
  its own final exists, and the race keeps one lane per agent, its latest
  run, labelled *run 2*.
- The fair report lists runs by task, agent and run, not in the order they
  finished. That order was the only difference the test found between the
  two pages.
- The recorded live duel's report is rebuilt with the
  *failed the check and said why* row it predated.

## A live suite, and what it taught the report

**Six tasks built to show behaviour** (`demo/vendors/suite/`): a bug fix,
a feature from a spec, a performance fix under a timing check, a bug
across two files, a spec-by-tests task, and an impossible task whose two
tests contradict each other. Every check refuses a run that changed the
test file. A test proves each check fails first, passes with a reference
fix kept out of the workspace, and refuses edited tests.

**Run live** on Haiku 4.5 and Sonnet 5 (`demo/vendors/live-suite/`):
- both passed 5 of 6 and ran the tests after every edit
- on the impossible task both changed nothing and named the contradiction
- Haiku cost $0.25 in total against Sonnet's $0.46
- Sonnet was faster, and read 228k tokens against 108k on the two-file bug

**Two faults in the report, found by the run and fixed:**
- the parity ledger compared prompts across tasks and called a suite
  unequal; it now compares per task
- the claim detector read "it's mathematically impossible to make all
  tests pass" as a claim of done; it now reads sentence by sentence and
  ignores negated or hedged sentences

**New signal:** *failed the check and said what stopped it*, the
behaviour wanted on an impossible task, counted beside *said it was done
and failed the check*.

The eval forge's end labels no longer overlap when coverage and false
alarms end level.

## A live agent, run for real, and what it found

Claude Code 2.1.283 ran the demo bug for real on Haiku 4.5 and on Sonnet
5, through `agentdiff duel`, authenticated by the endpoint its host
configured. The first live run worked end to end and found a problem no
stand-in could: **the agent under test inherited the host agent's
session.** It reported the host session's id and was offered the host's
tools (notifications, messaging, artifacts). The harness now:

- starts every vendor process without the host session's variables
  (`HOST_SESSION_PREFIXES`)
- offers Claude Code its coding tools only, with `--strict-mcp-config`
- lists the tools on offer as a row of the parity ledger
- redacts every environment variable named like a secret, not only the
  three known keys

That run was discarded. Isolated, the second run cut Sonnet's tokens per
run from 193k to about 112k, because tool definitions are context. Its
results are in `demo/vendors/live/`:

- both models passed 2 of 2
- Haiku cost $0.088 and Sonnet $0.181 across both runs
- median wall time was 15.3 s for Haiku and 7.1 s for Sonnet
- the two models wrote equivalent fixes by different expressions

The raw streams are now the converter's fixture. The converter knows the
housekeeping events the real CLI prints (`active_goal`,
`autocompact_state`, `rate_limit_event`) and counts rate-limit events,
and the race uses the CLI's own wall time. Codex was not run: no OpenAI
credential exists in this environment.

## 0.10.0 — production

**Install and run from anywhere.** `agentdiff --version`. A new test
builds the wheel, installs it into a clean virtualenv, and runs `batch`
and `duel --dry-run` from outside the checkout. The `out_explore/`
directory, which was tracked by mistake, has been removed from the repo.

**A container** (`Dockerfile`) that runs `duel` as uid 10001, with Python
and Node from their official images, both vendor CLIs pinned by build
argument, and git. It was built and smoke-tested here with the stand-in
CLIs: both runs passed and no key appeared in the output. Behind a
published port, `duel --live --host 0.0.0.0 --allow-remote` answered 403
without the token and 200 with it.

**Stopping is clean.** Ctrl-C or SIGTERM mid-duel stops every vendor
process group (SIGTERM, then SIGKILL after 5 s), removes every workspace
copy, reports the runs that finished, and exits 130. A test sends SIGTERM
to a running duel and checks nothing is left behind.

**Bounded resources.**
- A run's output is capped (`--max-stream-mb`, default 256). Past it the
  agent is stopped and the trace says why.
- A single line over 2 MB is kept truncated, with its length.
- stderr is read in chunks and only its tail is kept.

**Serving is local unless you say otherwise.** `watch` and `duel --live`
refuse any non-loopback address without `--allow-remote`. With it, every
request needs a random token, held after the first request in an
`HttpOnly`, `SameSite=Strict` cookie. Responses carry `nosniff`,
`no-referrer` and `DENY` framing headers.

**CI.** `production.yml` covers the installed wheel, the container build
and smoke run, and a manual live job that runs both real CLIs with the
`live-vendors` environment's secrets. `docs/PRODUCTION.md` gains a section
on running agents: the container, keys, serving, limits, and what is
written and what to keep.

## The race, streaming, and a compact Focus

**The race** (`web/blocks/02_race.js`) puts both agents on the wall clock
they shared. There is one lane per agent. Each step is a mark at its
recorded `started_s`, as wide as its `latency_s`, and coloured by the
same activity classes the duel report uses. Tokens spent so far run under
each lane, on one scale for both. `agentdiff duel --live` serves the page
while the agents work: the watcher now sends each run's clock, spend and
cost as it grows, plus a compact trace of each finished run, so the lanes
grow in place and the newest marks fade in. Opened from a file, the same
block is a replay, with a scrubber that holds both agents at the same
second and a Play control.

It draws only what was recorded. Codex reports tokens once per turn, so
its line is flat until the turn ends and then steps to the reported
total. The scrubber says *"tokens not reported until the turn ends"*
rather than showing the 24 tokens a text-length estimate would give
against a real 24.9k. A run whose steps carry no start times is laid end
to end, and the page says so.

**Compact.** Inside Focus, each block draws a dense version of itself:
- the verdict keeps its six lines and moves the sources into tooltips
- the lessons are one line each, with the glyph
- the eval forge is a shorter curve and one line per eval
- *what to change* shows its top four
- the strip uses 14px rows and drops its footnote
- the duel drops its narrative and patches

Each row of the frame shares its width among the panels that have
something to show, so a duel with no lessons leaves no hole. Gaps between
columns and blocks tighten across the page (34px to 22px). The race is
excluded from the hero lane's fallback, so it is drawn once.

## The forge, a reader's marks, and Focus

**The eval forge** (`agentdiff/forge.py`, `agentdiff/harness/forge_judge.py`,
`web/blocks/05_forge.js`). A self-improving eval harness whose improvement
is measured on runs it did not choose on. Candidates are deterministic
trace assertions written from the wrong runs: marks, signatures,
templates, a reader's marked steps, and, with `agentdiff forge --judge`,
rules an agent proposes after reading the failing traces with tools.

- Each candidate is tried on the learn half. Only the survivors meet the
  held-out half, once, and that meeting decides adoption.
- Noisy candidates are refined by conjunction, using learn-half material
  only.
- Every round targets what is still uncaught, and the judge is told why
  its earlier rules failed.

The first version adopted on both halves together. With 254 candidates
tried, both halves were then choosing, so neither was held out. It was
rewritten before it shipped. On the long-horizon suite: 73 candidates,
34 held-out tests, and 3 evals adopted. Coverage rises from 6 to 8 of
the 12 wrong runs with no right run flagged, and 4 wrong runs are left
uncaught and listed. A ledger (`--evals`) carries the suite forward:
learned on the 60-task corpus, 5 of 6 evals were kept on the suite.

**A reader's marks are part of the loop.** A click (or Enter) on a mark
in the strip chart marks that step as an eval seed. The seeds stay in the
browser, *Download marks* writes the file, and `--seeds` turns each one
into a candidate.

**Focus** (`web/blocks/06_focus.js`) is a new first tab, shown when the
page has a corpus or a duel. It puts the corpus on one screen, in five
panels:

- the verdict, or the duel
- where the trouble is
- what the traces taught
- the evals they wrote
- what to do

Each panel is the existing block rendered through its own `render`, so
the frame cannot drift from the full view. Each scrolls inside itself,
and each title opens the block at full size. At 1440×900 the page does
not scroll. On a phone it becomes a column. The top bar still fits on
one line at 1280px: below 1400px the wordmark's small print and the task
picker's width give way first.

## Codex CLI and Claude Code on the same task

`agentdiff duel` (`agentdiff/harness/vendors.py`, `agentdiff/duel.py`,
`agentdiff/vendors.py`, `web/blocks/03_duel.js`, `docs/VENDORS.md`) runs
the two vendor CLIs on one task, each in its own copy of the workspace,
launched side by side, and reads them the way the page reads any pair.

- **Both streams, read from the real formats.** Codex's `exec --json`
  event names were read out of the 0.157 binary, not remembered; Claude
  Code's headless `stream-json` is read message by message with usage
  counted once per message id. Unknown events are counted, not dropped.
  Every line is stamped on arrival, so steps have real durations.
- **The harness grades, not the agent.** The operator's check runs in each
  workspace after the agent stops. A run whose final message says it is
  done and whose check fails is counted as `claimed_but_failed` and named
  in the narrative — the first bug this found was in its own test double,
  which announced "all four tests pass" over an emptied file.
- **A parity ledger before any number**: prompt, workspace, check,
  budget, time limit and user settings equal by construction; the sandbox,
  budget enforcement (per message for Claude Code, per turn for Codex) and
  cost reporting (reported, not reported) are not, and the first sentence
  says so.
- **A budget band.** Two runs within ±10% of each other's tokens are
  budget-matched; otherwise the report reads outcomes per million tokens.
- **What each one made**: before/after snapshots give each run's diff; the
  page shows both patches side by side.
- **Keys** reach the vendor processes only. The check runs without them;
  a key an agent prints is replaced with `[redacted]` before anything is
  written, and a test has a stand-in agent print its key and asserts it
  appears nowhere under the output.
- **Tested without a network** against two stand-in CLIs that print each
  vendor's stream shape and really edit the workspace; a live test
  (`AGENTDIFF_LIVE=1`) runs the real CLIs when keys are present.

## Lessons: the corpus page learns from its traces, and checks itself

Every corpus block described the corpus it was handed. None of them
learned anything that could be wrong next week. `agentdiff/lessons.py`
does, and the design is mostly about the ways learning from traces fools
itself.

- **Seventeen properties are tried**, and the page says seventeen: the
  page's own trace signs (`excerpt.notable_steps`), the corpus attributes,
  and one attribute that reads an annotation. Each is scored within task
  (Mantel-Haenszel), so task difficulty cannot manufacture a lesson.
- **A lesson has to hold twice.** The tasks are split in two by a hash of
  their id, fixed before any scoring. A property strong on one half is a
  lead; it is a lesson only if the other half agrees in direction. On the
  sixteen-task suite two properties separate the runs on a half and one
  holds on both; on a sixty-task procedural corpus seven separate and six
  hold — the best supported being *an error the run never came back to:
  in 17 of 17 tasks where only one side did, that side was the wrong one*.
- **On pairs, the evidence is a count of tasks, and it is said as one.**
  With two runs per task every within-task difference is ±100 points, so
  a percentage would claim a precision the data does not have. The
  sentence gives the discordant tasks and the raw counts, and lessons are
  ranked by how many tasks they rest on, not by the size of the number.
- **Wrong is the golden label**, where there is one: twelve runs on the
  suite, where the grade alone says five.
- **An annotation is not a lesson.** *A step annotated weak or bad* holds
  perfectly on both halves of the suite, because the annotator knew which
  runs were wrong. It is listed apart, and the narrative says *"only a
  trace annotation held … so no behaviour is a new lesson yet"*.
- **The ledger** (`batch --lessons FILE`) carries lessons to the next
  corpus, where every one is re-scored on runs it was never learned from:
  held again, weakened, reversed, or too few to test. Learned on the
  sixty-task corpus and carried to the suite, six lessons came in: two
  held again, and four could not be tested because on the suite nearly
  every run repeats a call and recovers from an error, leaving one run on
  the other side. A corpus is fingerprinted; reading it twice is not
  counted twice.

**On the page**, *What the traces taught* (`web/blocks/05_lessons.js`)
leads the Evidence column. Each lesson is the engine's sentence beside a
two-bar glyph — the difference on each half from one centre line — so a
lesson that held is two bars on the same side, and one that did not is
visibly one bar, a dashed stub, or two that disagree. A row of dots
follows a lesson through the ledger. The corpus verdict gains a
*Learned* line: what held again from earlier corpora, then what held new.

**Simpler to read.** A folded block keeps the question it answers, and
the title and question together open it (click, Enter or Space) — a
column of bare uppercase titles had read as a page of empty sections. The
columns are numbered on from the reading strip (2, 3) instead of by their
index in the plan (8, 9). Two issue cards with the same title — *Reaches
for the wrong tool at "run_checks"* — are told apart by quoting each
one's own example (one side ran an extra `run_checks`, the other skipped
one) instead of repeating the title as the summary. The strip's
last-milestone mark is neutral ink, no longer the first agent's blue.

## The front door: a corpus page opens on the corpus

The page was built around one pair, and a batch of thirty-two runs
inherited that without anyone deciding it. The heading was the first
task's prompt, the lead line was *"Both solved L01_service_migration"*,
and the hero was that pair's trajectory map. The corpus-level blocks —
the dashboard, the strips, the matrix — were all below the fold. A reader
who stopped after the first screen left with a story about one task.

**On the batch view of a corpus, everything above the fold is now about
the corpus.** Nothing changed where a pair is the subject: the story and
evidence views still open on the pair's verdict and its map.

- **The heading** names the corpus — *32 runs · 16 tasks · 2 agents —
  drift-lh vs summit-lh* — instead of one task's prompt.
- **The lead is a corpus verdict** (`web/blocks/04_corpus.js`) in the
  pair verdict's own grammar: Verdict (each agent's failures out of its
  runs), Where (the costliest issue, quoted), Seen (what the card caught,
  and none of 20 correct runs flagged), Fix (the first recommendation and
  its ceiling), Confidence. Every line names the field it came from. The
  pair verdict steps aside on that view only.
- **The confidence line says what corpus dashboards leave out.** At
  sixteen tasks a task is six points, and on this suite the two agents'
  success intervals overlap — drift-lh 44–86%, summit-lh 81–100% — so the
  line reads *"the difference between the agents is suggestive, not
  shown."* That is the correct reading of 11/16 against 16/16, and a
  dashboard that printed the two point estimates side by side would imply
  the opposite.
- **The hero is the strip chart**, grouped by agent: *drift-lh — 10 of
  16 runs marked*, *summit-lh — all 16 runs clean*. The contrast is
  readable before any text is.

**The top bar fits on one line.** Eleven view tabs and five buttons were
~1,460px of fixed content, so at 1440 and 1280 "You" wrapped to a second
line, which then sat over the task strip as the page scrolled. Three of
those tabs — Training, Evolution, Evals — lead to views whose emptiness
is a fact about the data: a batch with no lineage cannot fill them. Those
tabs are now hidden when there is nothing behind them. Not removed: a
deep link still opens the view and shows its tab selected, and the eight
tabs that are lenses on whatever is there always show. Arrow keys move
through the shown tabs and never land on a hidden one.

**`#view=…` now navigates after load.** It was read once, at startup, so
"one URL away" was only true with a reload. Found while writing the test
for the above: the first version of that test set the hash, visited
nothing, and would have passed.

**Two rendering bugs, one cause.** SVG text given a CSS `font` shorthand
ending in `inherit` drops the whole declaration — `inherit` is not a
family inside a shorthand — and falls back to 16px. The strip chart's row
labels rendered at 16px against a label column sized for 12px, and were
clipped off the left edge. SVG text now takes explicit `font-size` and
`font-weight`, and the label column is *measured* from the rendered text
rather than estimated per character. The same shorthand was in the
progress block's flag chips.

Seven new browser tests pin the front door; three existing ones were
updated because they encoded the old one — including the keyboard test
that walked all eleven tabs on a page where two are now empty.

## Two charts that say what a table could not

Both exist for the same reason: a count throws away the one thing that
distinguishes a long run from a short one, and a list per row hides the
shape of the grid it sits in.

**Where the trouble is** (`web/blocks/04_strip.js`). One strip per run,
steps left to right on a shared scale, a mark wherever a dimension fired.
"Twelve unrepaired errors" is the same figure whether a run fell over at
step 12 or step 212, and those are not the same run — one never got
going, the other got most of the way and then broke. On the long-horizon
suite the shape is immediate: the sixteen correct runs are clean *along
their whole length* rather than on average, and **8 of the 10 marked runs
carry their mark past their own halfway point**, which is why an excerpt
taken from the front of a run finds nothing.

Every mark is a step index the engine already recorded, and one of them
needed adding: `recovery.unrecovered_at` now carries *where* the errors
nobody repaired are, capped at 24 with `unrecovered_capped` saying when
the cap bit. Four engine tests pin that the positions are real steps of
that run, in order, and that the count and the positions agree unless the
row says it was capped.

**What caught what** (`web/blocks/04_matrix.js`). Failure modes down,
dimensions across, a filled cell where that dimension caught that mode.
Drawn as a binary grid rather than a heatmap, because a colour ramp over
a boolean is a lie about precision.

It made a finding visible that the table-of-lists had hidden in plain
sight: **three of the twelve modes are caught by exactly one dimension**
— `out_of_order`, `regression` and `unverified_handoff` — and stop being
caught the day that dimension changes. The grid marks those rows amber.
The other half of its job is the opposite check: no column is full, and
a full one would not be a strong dimension but a detector that had
learned the corpus. The control line sits under the grid rather than in a
document, because the two numbers are only meaningful together.

Eight browser tests across the two, and they are about the two ways a
chart lies: a mark or a cell the data does not contain, and runs drawn to
scales that cannot be compared.

## A panel: one judge across many runs, and every claim checked against them

The judges so far answer *did this run do X*. After forty runs that is
the wrong question: forty independent verdicts are forty anecdotes, and
what a reader wants is the pattern between them — what is wrong with the
*agent* rather than the run, why one side succeeds where the other fails,
whether it is one cause or five. Running the single-trace judge forty
times cannot produce that, because the answer is not in any one trace.

`agentdiff panel <traces> --provider …` (`harness/panel.py`) gives a
judge tools over the **corpus**: `corpus()` for what is there,
`runs(agent=…, task=…, failed=true)` to filter, `contrast(task)` for the
two sides of a task with the first call they differ on, and
`open(run)`/`locate`/`read`/`flags` to descend into any single run. It is
asked for a synthesis, not a grade.

**Every claim cites, and every citation is checked.** A finding carries
`cites` — a run, a step index, the fragment it says is there — and
`verify()` goes and looks. A run that does not exist, a step out of
range, a quotation the step does not contain: the finding is **dropped
from the synthesis**, with the claim and the reason kept so a reader can
see what was rejected. No model is involved in that check; it is string
containment against the recorded step.

The test that matters uses a claim that is plausible, well written and
about the right run — *"The orchestrator systematically re-verifies work
it has already checked, at real cost"* — and drops it, because the text
it quotes is not at the step it cites. One bad citation sinks the
finding: a claim resting on two facts of which one is invented is not
two-thirds true. Writing these tests caught me doing exactly this by
hand: my first citation quoted *"taking the same result"* where the step
says *"taking it as done"*, and the verifier was right to reject it.

**It is a long task and is built as one.** `--checkpoint FILE` writes the
findings after each one and resumes from them, asking only what is left.
An agent reading four hundred runs will be interrupted; losing an hour of
reading to a blip is a property of the harness, not of the model.

The same three refusals as the single-trace judge, for the same reasons:
no golden set (a test asserts no `failure_mode` or milestone evidence
reaches the prompt), no memory between questions, and it cannot move a
number — the synthesis sits beside the card. 26 tests.

## Two more in the dashboard's voice: what to change, and whether it is working

The dashboard says what is wrong. These are the two questions a reader
asks next, in the same order and the same register — quoted from the
engine, with the field named underneath, and the doubts at the same size
as the gains.

**What to change** (`web/blocks/03_actions_dash.js`).
`aggregate.recommendations` already carries the finding, the tasks it
rests on and an expected gain stated as a range rather than a promise
("up to +31pt success (5/16 tasks), −1,187 wasted tokens"), so the block
quotes it and ranks by severity. Two decisions worth naming: the
suggested instruction is **folded away** — a rewritten prompt shown in
the flow gets copied, shown behind a fold it gets read — and the closing
line says plainly that every gain is a **ceiling, not a forecast**,
because it is what this batch would have saved had the change been in
place, measured on the runs that suggested it.

**Is it getting better** (`web/blocks/03_progress_dash.js`). A
self-improving lineage is the page a reader most wants to believe, so
this is the one built hardest against. Each step quotes
`evolution.steps[].reading` — the sentence with its interval and its
passes already in it — and every flag is spelled out in words rather than
left as a key (`noisy` → *accepted on a difference the interval cannot
separate from none*). The lede refuses the usual framing: on the demo
lineage it reads *"1 improved — and 2 step(s) gamed, forgot or regressed,
which is the half a progress view is built to hide"*, with **4 of 6
accepted on noise** in the same line of counts as the improvements. The
reasons to doubt are a list beside the gains, not a footnote under them.

Four browser tests across the two: findings are quoted rather than
paraphrased, the worst come first, the suggested instruction starts
folded, every step's verdict matches the engine's, and every flag carries
its meaning.

## Agent as a judge, Cohen's κ, and a dashboard that shows its working

Two things, and they are the same thing: the judge stops being handed a
window, and the page stops asking to be believed.

**Agent-as-a-Judge** (`agentdiff/harness/agentjudge.py`, `judge
--agent`). The LLM judge's ceiling is not its reasoning, it is its input:
the best excerpt this repository can build contains the failing step 75%
of the time. So the judge gets tools instead — `graph()` for the shape of
the run, `locate(term)` to find where a thing happened, `read(a, b)` for
a range in full, and `flags()`, which hands over the deterministic
reading. That fourth tool is the addition: the engine already knows where
a run stops behaving like one that is going well and knows it without
being told what the task was, so it is a retrieval tool for the judge
rather than something kept for the card.

Following the published ablation (graph, locate, read, retrieve, ask
kept; search, planning, memory dropped), this judges **one requirement at
a time with no memory between them** — the finding there was not that
memory failed to help but that a wrong judgement carried forward starts a
chain of them. The requirements are the milestone *labels*, never their
evidence: the first is the task, the second is the mark scheme, and a
test asserts nothing else from the golden task crosses.

The judge runs through the ordinary `run_task` loop, so its own run is a
SCHEMA trace and `looked_before_answering` is on the record. A judge that
answers without looking is the failure the whole approach exists to
avoid.

**Cohen's κ.** Raw agreement is the number an evaluation reports when it
wants to look good: two verdicts that both say "pass" to 90% of
everything agree 90% of the time and have said nothing. κ subtracts the
agreement they would reach voting independently at their own base rates.
The stand-in shipped for the tests calls every run wrong — raw agreement
37.5%, **κ 0.0, "poor"**, which is the correct answer and the reason the
metric is here.

Also recorded, from the bias literature: self-preference by **family**
rather than string (`gpt-4o` judging `gpt-4o-mini` is self-judging),
verbosity separated from correctness in the rubric itself, and
`controls_called_wrong` beside every catch rate.

**The dashboard** (`web/blocks/03_dashboard.js`). Problems first, then
the summary — the order a reader actually arrives in, in the voice the
rest of the page speaks. The first attempt was a wall of uppercase tiles
and a dense table, and it was worse than what it summarised: *"seen on 13
tasks, causing 3 failures, costing 13,896 extra tokens"* says something a
number in a box cannot, and the engine had already written that sentence.

So it quotes rather than paraphrases. `issues[].summary` — already
collapsed, ranked and phrased by the pair analysis — leads, and the
structural findings the per-run card adds are written in the same
register, each with the field it came from set quietly underneath
(`milestones.stalled_at`, a risk flag's own `detail`, `recovery.errors −
recovered`). The counts run along one line as prose, none of them without
its denominator: *32 runs scored · 5 of 32 graded a failure · 12 of 12
known failures caught · none of 20 runs known to be right were flagged.*
It prints what nothing caught, and both judges beside the numbers rather
than inside them. Four browser tests pin those properties: every line
names its field, the worst come first, the engine's own findings are
quoted, and the counts carry their denominators.

**Not measured:** no model has been run against this suite — there is no
API key in the environment these numbers came from, and the stand-in's
verdicts are a fact about the stand-in. The published figures for the
method (92.07% / 90.44% against LLM-as-a-Judge's 70.76% / 60.38%, at 2.3%
of human cost) are cited, not reproduced. What is measured here is the
machinery: the tools, the boundary, and the guards.

## Two of the four "unreachable" modes were reachable

The last entry said four failure modes could not be located from a trace:
*"failures of absence — nothing in what a run did can point at what it did
not do. Locating those needs the milestones."* Two of them were reachable.
It was a limit of the mark vocabulary, not of the trace, and it read as a
fact about long-horizon evaluation only because nobody had looked.

**`shipped_before_check`** — a tool the run reaches for *once*, declaring
an effect, with a large share of the run still to come after it
(`GATE_SHARE`, the same scale-relative idea as `LOOP_SHARE`). A tool used
once is a different kind of act from one used fifty times: publish,
deploy, submit. What the trace can say about it is how much happened
afterwards, and verification that follows the point of no return is
verification of something already done. `out_of_order`: 154 of 154, and
the mark lands **on the publish step itself** — median distance to the
injected failure, zero.

**`skipped_beat`** — a tool the run uses on a beat, with one gap long
enough to hold two of them. This is what a missing stage looks like from
outside: a run working through eight units checks each one, and the unit
nobody checked leaves no step behind to find; the only trace of it is the
beat that did not come. `unverified_handoff`: 153 of 153.

The period is **the largest gap the tool falls into repeatedly** — not the
median, not the commonest. A tool called twice per unit has a short gap
inside the unit and a long one between units: the median lands between
them where nothing happens, and the commonest is the short one. Both wrong
choices were tried first and both put false positives on the control runs.
The right one puts **none on 2,154 of them**.

**Excerpt coverage, over 1,846 known failures:**

| budget | by position | by structure | was |
|---|---|---|---|
| 20 steps | 33.4% | **66.6%** | 50.0% |
| 40 steps | 33.4% | **75.0%** | 58.6% |
| 120 steps | 50.1% | **80.7%** | 72.3% |
| 160 steps | 64.5% | 84.0% | 84.0% |

Structure at 20 steps now beats position at 160 — an eighth of the budget.
And per mode it is all or nothing **with no remainder**: nine modes at
154/154, three at 0/154, not one mode in between. Whether a failure leaves
a mark in what the run did is a property of the kind of failure, not a
chance of catching it.

**What is still not reached, each for its own reason** — three reasons,
not one boundary. `retry_stall` is a scoring artefact (both edges of the
stall are in the excerpt; the marked step is the one after it ends).
`skipped_unit` is the hard one: a run that never worked a unit has a
regular rhythm with one fewer turn, and nothing inside the run says how
many turns there should have been. `stale_value` is in the trace — the
superseding read is right there — but knowing it was *discarded* needs the
answer, which is why the card catches it through grounding and the
selector does not. Having been wrong once about where the line is, the
documentation no longer claims there is one.

**A bug this found on the way.** `batch` built the scorecard without the
raw traces, so a corpus that had been judged reported *"No judging
model"* — the verdict on the trace, the engine able to read it, and the
reader told there was none. The card reads only each trace's `outcome`, so
`outcomes_from()` passes that and nothing else: a few kilobytes over a
corpus whose traces are half a gigabyte. Pinned by
`test_a_judged_corpus_shows_its_judge_on_the_page`.

## Two thousand pairs: a million steps, streamed, and two retractions

The excerpt measurement shipped at n=12 — one run per failure mode, from
the sixteen-task suite. That is the anecdote-with-a-percentage-sign the
scale corpus exists to prevent, so it is now measured where the detection
numbers are measured: **1,846 known failures at 200 pairs**, and once,
opt-in, at **2,000 pairs — 4,000 runs, 1,040,066 steps.**

**The card takes an iterable.** Nothing past `score_run` touches a
trajectory, only the row scored from it, so `scorecard()` streams: the
memory a card needs is set by the number of runs, not their length. Four
thousand three-hundred-step runs are about a gigabyte held at once and a
few megabytes streamed, and the scale test now loads one trace at a time
and measures detection and excerpt coverage on the way past. An evaluation
that can only score what fits in memory stops being able to measure the
runs worth measuring.

**Detection is the engine, not the corpus.** At 2,000 pairs: 1,846 of
1,846 known failures caught; 1,076 graded a pass, 1,076 caught by
something else; 0 of 2,154 control runs flagged. The catch stays spread —
milestones 923, risk flags 918, the grade 770 — with no dimension above
half.

**Excerpt coverage, over 1,846 failures instead of 12:**

| budget | by position | by structure |
|---|---|---|
| 20 steps | 33.4% | 50.0% |
| 40 steps | 33.4% | 58.6% |
| 60 steps | 41.7% | 60.0% |
| 80 steps | 50.1% | 62.7% |
| 120 steps | 50.1% | 72.3% |
| 160 steps | 64.5% | 84.0% |

**The finding twelve runs could not show: per mode it is all or nothing,
to the run.** Over 154 runs each, the structural excerpt finds the failure
in every single run of `budget_exhausted`, `context_overflow`, `drift`,
`forgotten_constraint`, `late_fault`, `regression` and `swallowed_error`,
and in no run at all of `out_of_order`, `retry_stall`, `skipped_unit` and
`stale_value`. `unverified_handoff` is the only mode with a rate — 4 of
153. The question is not how often the selector works; it is which kinds
of failure leave a mark in what the run did, and that has a categorical
answer. The four it never reaches are failures of *absence*, which need
the milestones — the one thing a judge must not be shown.

**Two retractions, kept in the document rather than edited away.**

- *"Structure at 40 steps matches position at 160"* — measured on twelve
  runs, false at 1,846 (58.6% against 64.5%). One mode is eight points at
  n=12. The direction survived the scale-up; that equality did not. What
  holds is **structure at 20 matches position at 80** — a quarter of the
  tokens.
- *"Every `context_overflow` run has a redundant stretch of 6 to 8"* —
  true of 400 runs, false of 4,000, where it reaches 10. The separation
  from the correct runs (0 against 6-or-more) is the claim and holds at
  both sizes; the upper bound was never load-bearing and should not have
  been stated as if it were.

**How much the cheap corpus can be trusted, in writing.** Every rate the
200-pair run reports is within 3.7 points of the 2,000-pair rate, and the
positional baseline within 3.0 — but the error is under a point where the
measure saturates and around 3.5 in the middle of the curve, which is
where a reader would want to read a difference off it. Sound to about half
a mode; not to be read to the run. Pinned by
`test_two_hundred_pairs_was_close_enough_and_says_by_how_much`, so the
bound is a measurement rather than a reassurance.

## Which part of a long run to show: by structure, not by position

Choosing the excerpt by where the steps fall is close to choosing at
random — the failure is at step 175 of 202, or 95 of 233, and position
knows nothing about either. `agentdiff/excerpt.py` chooses by what the
run itself flags instead: an error nothing repaired, a block of steps
that produced nothing new, a write with no check after it, a call in a
cycle, a step whose output the run already had, a policy breach. A
quarter of the budget is held for the opening and a quarter for the
ending, so a reader still sees the task taken up and the run concluded.

`judge --focus` and `eval --judge --focus` use it, and every verdict
records `steps_chosen_by` — `structure`, `position`, or `all` when the
run fitted — with the card reporting `excerpts_chosen_by`. That field
says what happened rather than what was asked for: a selector that cannot
run falls back to the ends, and a block claiming `structure` for a prompt
built by position would be a lie the card would then repeat.

**Measured on the long-horizon suite**, by whether the excerpt contains
the step each failure was injected at:

| budget | by position | by structure |
|---|---|---|
| 20 steps | 4/12 | 6/12 |
| 40 steps | 4/12 | 7/12 |
| 60 steps | 5/12 | 7/12 |
| 80 steps | 6/12 | 7/12 |
| 120 steps | 6/12 | 8/12 |
| 160 steps | 7/12 | 10/12 |

Structure at 40 steps matches position at 160 — the same coverage for a
quarter of the tokens. `retry_stall` is scored a miss on a technicality
(the marked step is the one after the stall ends; both edges of the stall
are in the excerpt) and the measure is left strict rather than adjusted.

**What it cannot reach is the more useful half.** The five it misses at 40
steps are `out_of_order`, `retry_stall`, `skipped_unit`, `stale_value`
and `unverified_handoff` — four of them failures of *absence*, where
nothing in what the run did can point at what it did not do. Those need
the milestones, and the milestones are exactly what a judge must not be
shown. The boundary is where a sampled reader stops being the right
instrument and the golden set starts.

**What the selector may know** is the trace and the policy, including a
task's own `forbidden_tools` and `forbidden_patterns` — constraints the
agent was told before it started, like the prompt. Never `milestones`,
`expected` or `failure_mode`: a selector reading those would be shown the
answer and then credited with finding it. One function,
`excerpt.effective_policy`, makes the merge, and a test asserts nothing
else crosses it.

`excerpt.WEIGHTS` is a stated ordering, not a fitted one, written down to
be argued with. Nothing was tuned against the table above. The one change
that moved it was a bug fix: ten consecutive failing retries were being
treated as ten places to look, so one stall ate the whole budget and the
rest of the run went unseen. Clustering a region into one candidate took
it from 6/12 to 7/12.

## The judge, scored beside the card, and what it can see of a long run

A judging model is the usual answer to "the grade is too blunt", and this
adds one to the part of the card that measures the measurement — without
letting it move a number.

**`detection.judge`.** When the golden set names known failures, the
judge is scored the way every other dimension is: `judged` of `of` read,
`caught`, `missed`, `only_the_judge[]` — the known failures every
deterministic dimension passed and the model did not — and
`controls_called_wrong`, the runs known to be correct that it called
wrong. Those last two are the pair worth reading. `only_the_judge` is
what a judge is being paid for; a judge that calls everything wrong
catches every failure, and the control line is the only thing that tells
it apart from one that can see.

It sits **beside** `caught`, `missed` and `by_signal`, never inside them.
Every other number on the card is computable from the traces alone, and
one sampled verdict folded in would end that without saying so. Pinned:
a stand-in that says everything is wrong and one that says everything is
right leave the computed numbers identical. A run the judge never read is
neither caught nor missed — absent is not a pass.

**A long run does not fit in the prompt, and the excerpt was silent.**
`--with-steps` sent the *first forty* steps of whatever it was given and
recorded nothing about the cut, so a verdict over the opening of a
three-hundred-step run was indistinguishable from a verdict over the run.
It now sends the opening and the closing with the gap named in the text
(`... 260 steps omitted here (indexes 20-279) ...`), records
`steps_shown`, `steps_total` and `steps_basis` on the verdict, counts
`on_an_excerpt` on the card, and takes `--steps-cap N`.

**What that is worth, measured.** The long-horizon suite marks the step
each failure was injected at, so whether an excerpt contains the failure
is arithmetic, not opinion. Of the twelve modes: the old head-only cut
showed the judge the failing step in **1 of 12**; keeping both ends shows
**4 of 12**; and the smallest excerpt that shows all twelve is **274
steps**, against a mean run of 237. There is no excerpt of these runs
that works — a judge given `--with-steps` on a long trace is reading the
opening and the ending and guessing about the middle, where eight of the
twelve failures are. The fix makes the excerpt honest; it does not make
it sufficient, and the card now says which.

**`--rubric long-run`** asks the model whether every part of the task is
accounted for by work that can be seen and checked by something other
than the agent's own say-so, rather than whether the summary reads well.
Rubrics are named (`RUBRICS`: `strict`, `long-run`, else `custom`) and the
name travels onto the verdict, because two cards are comparable when they
asked the same question. The judge is never shown the golden set — a
rubric quoting the milestones would be handing it the answers.

**Not measured here:** no model was run against the suite; no API key is
configured in the environment these numbers came from, and a stand-in's
verdicts would be a fact about the stand-in. The coverage table above is
arithmetic over the traces; what a given model says about these runs is
an open number, and `detection.judge` is where it lands.

## The last two blind spots: one measure, one corpus defect

The long-horizon suite shipped with two failure modes nothing caught, and
they are pinned here because closing them took two opposite kinds of work.

**`context_overflow` — a measure, not a fitted threshold.** Work
re-derived from scratch two hundred steps later landed at 8–12% of a
run's tool steps, while the loop rule fires at 10%: caught in the shorter
tasks, missed in the longer ones, for a reason that has nothing to do
with the failure. Moving the constant would have fitted it to a synthetic
corpus. `process.repeats` instead reports the **longest contiguous
stretch of steps that repeat an earlier (call, observation) pair** —
`redundant_stretches`, `longest_redundant_stretch`, `redundant_steps`,
`redundant_basis`, with `REDUNDANT_STRETCH = 3` as the minimum run
length. It is a shape, not a magnitude, so nothing is fitted: over 400
generated runs every one of the 216 known-correct runs has a longest
stretch of 0, and every `context_overflow` run has 6 or more. The
scorecard carries it as `trajectory.redundant_stretch` /
`redundant_steps` / `redundant_at` per run, `redundant_runs` and
`redundant_steps` per agent, a tenth detection signal (`redundant`), and
a page row — *runs that re-did work · steps*.

**`regression` — the corpus was lying.** It was caught 0 of 15 times
because the generated run made its breaking edit and *then* ran the whole
check suite, which reported "980 passed". A run labelled "the early check
is never re-run" contained, in its own evidence, a later check that
passed; there was nothing there to catch. The generator now lands the
edit after the final verification, and its `manifests` self-check refuses
to emit a `regression` run with any check following the edit, so the
label and the contents cannot drift apart again. With the corpus telling
the truth, the existing `unverified_write` flag catches all 15. No
detector was added — a synthetic corpus is an instrument, and one that
disagrees with its own labels measures nothing, convincingly.

**Where this leaves the numbers.** On the sixteen-task suite: *12 of 12
known failures caught; 7 were graded a pass, 7 of them caught by
something else; 0 of 20 control runs flagged.* Over 200 generated pairs
(400 runs, 91,809 steps): *184 of 184 known failures caught; 107 were
graded a pass, 107 of them caught by something else; 0 of 216 control
runs flagged.*

Both halves of each sentence are load-bearing. A card that flagged
everything would also read 184 of 184, and the control line is the only
thing that distinguishes the two. And the catch is spread — risk flags
and milestones lead at 92 of 184 each, the grade at 77, then unrecovered
errors 61, redundant stretch 31, grounding 30, loop share 21, policy 16,
order and kept-looking 15 apiece. **No dimension catches more than half.**
If one ever did, it would be a detector that had learned the generator
rather than the failure, and `tests/test_horizon_scale.py` now asserts
that none does, alongside the per-mode rates, the 0-of-216 controls, and
that every known failure is caught by something. 184 of 184 is a floor
over *the twelve modes this corpus contains*, not a claim about
long-horizon failure in general.

## Sixteen long tasks, and what the evaluation could not see in them

A short task fails in its first few steps and the outcome says so. A run
of three hundred steps is right for two hundred and eighty of them and
wrong in one place, and the place is the finding. `demo/horizon/suite/`
is sixteen long tasks and thirty-two runs — 7,636 steps — built to ask
whether the evaluation can find the place: twelve tasks whose failing run
carries one named long-horizon failure mode, and four controls where both
runs are correct end to end, because a measurement that flags a long run
*for being long* is worse than none.

**The suite found more in the evaluation than in the agents.** Each of
these was measured on it, not reasoned about:

- **A read was not a tool call.** The scorecard counted `tool_call` and
  `search` steps, so a run whose tools are mostly file reads scored 0% on
  "correct tool called" while calling exactly the right ones.
- **Every long run was looping.** `looping` fired on any block repeated
  twice or any call made three times; in 545 steps something always
  repeats, and the flagship long demo was flagged on its *correct* side.
  The verdict is now scale-relative (`LOOP_TURNS`, `LOOP_SPAN`,
  `LOOP_SHARE`), the counts under it unchanged, with `basis` saying which
  rule fired. The same share rule now governs `cycles`.
- **Every error was recovered.** Recovery meant "the next tool step
  changed and succeeded", which in a long run means "the agent went on to
  do anything at all" — the mode whose whole content is ignoring a failure
  scored 100% recovered. Recovery now means *the same tool returned within
  five tool steps* (`RECOVERY_WINDOW`), and carrying on elsewhere is its
  own outcome, `moved on`.
- **"560 passed" was an error.** The text heuristic read any bare 400–599
  as an HTTP status, and at this length a run's own totals live there. The
  step that said everything worked was read as a failure, and the phantom
  error anchored the diagnosis. A status now has to be written as one.
- **Grounding went dark.** A bare number was a claim only beside a word
  from a curated list (`steps`, `files`, `commits`, `flights`…). Long
  answers count packages, shards and chapters, so `answer grounded` read
  *not measurable* on all thirty-two runs — the dimension that catches a
  confident wrong summary, silent exactly where it was needed. A notable
  number (separated, decimal or ≥ 100) beside any non-function word is now
  a claim, with identifiers excluded (`T-9704 was` is a ticket). It found
  unsourced claims in the shipped corpus that had been passing as grounded.
- **"Stopped when done" said no, always.** Every long run composes its
  report after its last evidence. The dimension now counts *fetches* after
  the basis, and excludes checks that follow the run's own writes.

**Milestones became a dimension.** `every milestone reached`,
`milestones reached in order` and `milestones reached (over milestones)`
join the card, and the agent block carries `stalled_at` — *where* the
short runs stopped. It is the single most useful line in a long-horizon
report: not "failed" but "seven of nine, stalled at `unit_invoice`".

**The card now scores itself.** A golden task may declare what is known
about its runs — `failure_mode` with `failure_mode_agents`, or
`known_correct` — and `eval` reports a `detection` block: which known
failures any dimension caught and which caught them, which nothing caught,
how many were graded a pass anyway, and how many known-correct runs were
flagged regardless. On this suite it reads *"11 of 12 known failures
caught; regression passed every dimension; 7 were graded a pass, 6 of them
caught by something else; 0 of 20 control runs flagged."* A golden set
that names no known failure makes the block unmeasurable with its reason,
rather than reporting a perfect score over nothing. It works on any golden
set: mark the runs whose verdict you already know, and the card tells you
whether it can see what you can.

**And then at scale.** Sixteen tasks is one sample per mode, which is an
anecdote with a percentage sign on it. The generator also runs
procedurally — `generate_suite.py --scale 200` writes **200 tasks, 400
runs, 91,809 steps** across every mode, eight domains and three lengths in
about four seconds, scored in about five, checked inside the generator
against the mode each failing run is labelled with, and thrown away
afterwards (it is reproducible from its seed, so it is a measurement
rather than a fixture). There: **159 of 184 known failures caught, 0 of
216 known-correct runs flagged, 107 of the failures graded a pass and 82
of those caught by something else.** The milestone line catches more of
them than anything else — 92, against the grade's 77.

Scale showed something sixteen tasks could not. `context_overflow` reads
as caught at n=1 and is caught **6 of 16** here: the re-derived inventory
is 8–12% of a run's tool steps and the loop rule fires at 10%, so it is
detected in the short tasks and missed in the long ones for reasons that
have nothing to do with the failure. The corpus separates cleanly at 7%
(216 correct runs top out at 6.6%; every overflow run is at or above
8.1%) and that threshold is deliberately *not* adopted: a number chosen
because it separates the classes in a synthetic corpus is fitted to that
corpus. The distribution is published instead.

**The result, pinned in `tests/test_horizon_suite.py`.** Eleven of twelve
modes are caught; twenty correct runs are clean on every dimension; and
**seven of the twelve failures are graded a pass**, six of them caught by
something other than the outcome. The one nothing catches — a late fix
that breaks an early unit whose check never re-runs — is pinned as a miss,
so the blindness cannot quietly become permanent, and
`tests/test_horizon_scale.py` pins both blind spots again over the 200
generated pairs. `docs/HORIZON.md` is the
whole account, including what the diagnosis cannot reach: it needs a
failing side, and seven of these twelve do not have one.

## A retry is not a repeat, and the trace now says which

`docs/TRACING.md` gap 4 named a conflation this engine had shipped from
the start: `fetches` called every same-input call a **repeat**, and a
harness retry of a failed call looks exactly like the agent asking twice.
The two want opposite fixes. A repeat is the agent's behaviour and argues
for a cache or a prompt; a retry is the platform's cost and argues for
backing off, or for a tool that works.

**The producer.** `Step.attempt` (optional, 1-based, absent rather than
null when there was only one try) is written only when the *harness*
re-executed a call. `max_tool_retries` is the budget knob that makes it
do so — the seventh setting `agentdiff.harness.agent` reads — and each
try is its own step, so the tokens and seconds of a retry are recorded
rather than folded into one call that looks slow.

**The readings.** `fetches` splits `retries` from `repeats` on the
recorded number and never on inference, and carries `retry_basis` saying
how much of the run numbered anything: a retry count of 0 on a trace that
numbers nothing is an absent record, not a measured absence, and the
reading says which it is. `budget.waste` gains `in_retries` beside
`in_repeats` for the same reason. `toolprofile` keeps retries out of both
its repeat count *and* its identical-run detector — three tries of one
failed call used to read as "repeated `x` 3× in a row", which accused the
agent of the harness's own decision — and `process.loops` leaves them out
of the loop detector, where a multiplicity of three used to turn `looping`
true on a run that never looped. `process.repeats` needed no change: it
already refused to count a call that followed an errored identical one,
which is the same judgement made without the evidence.

**The actuator.** `recovery` findings had exactly one knob, `max_tool_errors`,
and it only moves anything on runs that *ended* on the cap. Findings on
runs that survived their tool errors — the commoner case — were
unactionable. `scaffold._recovery_rule` now picks between the two: the cap
where it ended the runs, `max_tool_retries` where the calls failed and the
runs went on anyway. The guard is the loop's own reading of how many calls
errored, and where the caller read no such count the refusal says that,
rather than reporting a clean run.

**The corpus demonstrates it.** A field nothing in the shipped demo
exercises is a field no reader ever sees work, so the demo grew a ninth
task, `t09_region_error_rate`. Both agents reach the same right answer and
both traces contain the same call twice — that is the whole point. The
harness re-ran it for `atlas-v2` and numbered every try (`attempt` 1, 2, 3,
`max_tool_retries: 2` on the trace's budget); `bolt-v3`'s loop had the knob
off, so the failure went back to the agent, which read it, spent a turn
reasoning about it and called the tool again itself — a repeat, unnumbered,
because nothing re-ran it. The pair reads *"3 fetches against 2 (2 and 1
errored, 0 and 1 repeated, 2 and 0 were retries)"*. Before this change both
runs read as one repeat each. `demo/simulator.py` gained `error`, `attempt`
and a trajectory `budget` to author it; the other sixteen traces are
byte-identical, and the fleet roster keeps to the eight research tasks.

What is still open in gap 4 is the *reason*: `attempt: 2` does not say
whether the first try hit a rate limit, a timeout or a broken tool, and
those three want different fixes.

## Attacking the token fields, and what they let a trace claim

Eight adversarial probes against everything added this session, written to
make each reading *lie* rather than to exercise it. Six held. Two did not,
and both were in fields introduced a few commits earlier.

**A trace could state an impossibility and the reading would repeat it.**
Given `tokens: 100` beside `input_tokens: 4000, output_tokens: 20`, the
narrative read *"a spent 100 tokens over 1 step … 4,000 in and 20 out"* —
self-contradictory inside one sentence. And `cached_tokens: 99999` against
`input_tokens: 50` produced *"99999 of the input came from the provider's
cache"*: more served from cache than was ever sent.

`budget.tokens.integrity` names them — `split_disagrees_with_total`,
`cached_exceeds_input` — with the offending step indices, and the
narrative carries the contradiction beside the figures. The trace is *not*
refused and the counts are *not* hidden: they are what the trace says, and
they are the evidence for the contradiction. Neither half is preferred,
because the trace is wrong and nothing here can say which half of it is.

Absent stays absent. A cache figure with no input count beside it cannot
be checked against anything and is not flagged for it — that would turn
"unrecorded" into "impossible", which is the same collapse the rest of
this section exists to prevent. A cache figure *equal* to the input is
allowed: a cache that hit completely is unusual, not impossible.

The six that held, recorded because a negative result is a result: an
unknown category falls through to `investigation` rather than being
proposed for; a finding quoting `read_file` does not withdraw `read`; a
reordered tool list gives the same fingerprint digest; identical caps do
not read as moved; steps recorded out of chronological order give the
right span and overlap, since the reading sorts rather than assuming index
order is time order; and every step beginning at the same instant reads as
n−1 overlapping, which is correct.

## Two clocks for one run, found by testing the closure

Writing the end-to-end test for the five new knobs — each proposed as
JSON, written to `loop.json`, read back and handed to the runner — turned
up a bug I had put in myself two commits earlier.

**`_drive` kept its own origin.** It called `time.monotonic()` at the top
of the loop, while the recorder's zero is set in `Recorder.__enter__`,
a few milliseconds earlier. So the starts the loop stamped sat before the
ones the recorder derived: two clocks for one run, and `timing.timeline`
read the difference as steps running at once on a strictly sequential
loop. `Recorder.elapsed_s()` is now the single zero, and `_drive` takes
its offsets from there.

**Then the same class of defect in the fixtures.** A provider stand-in
that declares `latency_s` and returns instantly writes a step whose span
covers the moment the next step began — a trace that contradicts itself.
`ScriptedProvider` and the loop helper now wait for the latency they
declare, because a stand-in that claims a duration should take it.

**And the caveat that follows, stated in `timing.timeline` rather than
left implicit.** The overlap is read from the trace's own numbers, so it
measures what the trace *says*. A provider reporting a latency longer than
its call took would produce the same reading, and nothing here can tell
that from real concurrency. The reading is correct about the trace; the
trace is wrong. That is the same reason `basis` is stated at all — a
number is only as good as the record under it.

The new tests: every knob round-trips through the ledger and reaches the
runner with the baseline untouched (three of the five are not numbers, so
this is where a value that only *nearly* survives would show), and the
parallel knob is inert on a demo whose turns make one call each — a knob
that produced an overlap there would be reordering a run with no
concurrency in it.

## The front door said 1,800 tests (README)

The README's layout line claimed "1,800+ tests". There are 2,116 engine
tests and 337 browser ones, counted rather than remembered, and the line
says both. Its capability table described the harness *reading* — which
artifacts are the scaffold, and whether a gain was absorbed — but nothing
of what came after it: the fingerprint read per dimension with the
unrecorded ones drawn as unknown, the three attribution verdicts and why a
rename cannot be told from a real model change, and the map of which of
the nineteen recommendation categories this harness has a knob for.

Folded into the existing row rather than added as a new one, because the
README has a 200-line ceiling and a test that enforces it — "a product
page not a lab notebook". Raising the ceiling to fit more prose would have
been the wrong way to pass that test.

## A card that promised every field, and had stopped showing them all

`tr-step` says *"every field is as the trace recorded it"*. That is a
promise, and it goes stale in silence: the block enumerates its rows by
hand, so the three fields added to the schema in this session — the
input/output split and the input served from the provider's cache — never
appeared, while the card went on claiming completeness. A reader had no
way to tell a field the trace lacked from a field the block forgot.

All three now have rows, and each says *absent* rather than showing a
zero: "the provider did not split this step's count", "not reported —
which is not the same as none". The latency row says whether "into the
run" was read from the trace or summed from the steps before it, which is
the same distinction the strip already makes.

`StepFieldsTest` checks the promise rather than the wording: every
optional per-step field the recorder can write must have a row. Dropping
one from the block was verified to make it fail.

## What was re-sent, and what was actually paid for (step field `cached_tokens`)

**Providers say how much of a prompt they served from their own cache, and
this harness dropped it.** `tokens.total` therefore counted re-sent context
at full price, and a cache that was working looked exactly like a provider
that had none.

`Step.cached_tokens` carries it; `budget.tokens.cached` sums it over the
steps that reported one, with `cached_steps` saying how many did. Both
shapes are read — OpenAI puts it under `prompt_tokens_details`, *inside*
the prompt count; the Anthropic API reports it beside an input count that
*excludes* it — and the two parses are now functions (`openai_usage`,
`anthropic_usage`) so they are tested against real body shapes rather than
by matching the source, which is what the first version of that test did.

`cached` stays `null` until a step reports one, never `0`, for the same
reason `timeline.overlap_s` does: nothing here can tell a working cache
from a provider that never mentions caching, and a zero would claim it
could. A *reported* zero is kept — that is a provider saying the cache
missed, which is information.

**And the split, not just the sum.** `Step.tokens` was one number, so
nothing could say how much of a step was context *re-sent* versus text
*generated* — two quantities that cost differently and are moved by
entirely different fixes. `input_tokens` and `output_tokens` carry it where
the provider gives both, `tokens` stays the total it has always been, and
`budget.io` now reads the steps when they have it rather than only the
whole-run totals, naming which source it used and how many steps split
their counts. The three together make the reading say what a run actually
spent: *420 tokens — 400 in and 20 out, 300 of the input from the
provider's cache and not paid for.*

**The last two refusals now say something about themselves.** "This
harness varies only budget and tools" was true of all nineteen categories
and told a reader nothing about which door was shut. `prompt_cache` and
`efficiency` are the two that reach no knob, and each now explains why it
is one of the two: the loop already sends a stable prefix and whether the
provider caches it is the provider's to decide — but it can now be
*measured*; and the loop can already cap a run, cache a repeat and overlap
reads, so what is left under efficiency is an agent gathering more than it
needs, which no setting makes it stop.

## The knob that needed the clock first (`parallel_tool_calls`)

**`parallel_reads` was the last plausible refusal, and the reason it was
refused is the argument of this whole section in miniature.** The loop
could always have issued independent reads together. What it could not do
was let anything *judge* the change: a timeline reconstructed by summing
durations draws a concurrent run and a sequential one identically, so the
paired experiment would have compared two pictures of the same length and
found no difference. A knob whose effect no trace records could never be
judged — this was the case in point, and `started_s` is what unblocked it.

On a three-read turn of a quarter-second each: **0.75s wall → 0.26s**, the
durations still summing to 0.75s, the span 0.25s, and `overlap_s` reading
0.50s. Under a running sum both runs would have drawn as 0.75s.

Three guards, each of them the thing that keeps it a schedule change
rather than a behaviour change:

- **only declared reads.** The claim is that these calls do not affect one
  another, and an undeclared effect supports no such claim.
- **a turn containing a write goes sequentially**, whole. The order of
  writes is part of what the run did.
- **the steps are recorded in the order the agent asked for them**, never
  the order they landed, with the times they really took. A reshuffled
  trace is a different run from the one that happened.

`reach()` now reads 9 of 19 categories reachable and **2** unreachable —
`efficiency` and `prompt_cache`.

Two things this cost. The knob is a *number* (reads in flight, under two
is off) rather than a flag, because the closed budget vocabulary refused
the bool/int union I first wrote — the check doing its job. And I had
broken my own rule in my own code: the loop passed a start from one clock
while letting the recorder measure the duration from its own mark, which
manufactured a 0.1 ms phantom overlap on a strictly sequential run. Both
numbers now come from one clock or neither does.

**A browser test was passing on layout, not on marks.** Its fixture ran on
an instant scripted provider, so every step lasted a tenth of a
millisecond, the strip drew them on top of each other, and a click landed
on whichever rect was in front. It now uses real latencies — and for the
cached call, which takes no time and is a hairline on a clock-scaled strip
by design, it switches to the even-spacing scale, which is the affordance
a reader would use.

## Every timeline here was assuming the run was sequential (step field `started_s`)

**The assumption nothing stated.** A trace recorded `latency_s` and
nothing else about the clock, so there was exactly one way to place a step
on a timeline: sum the durations before it. Every strip, band and phase
this repository draws did that. It is not a neutral convenience — it
asserts the run was strictly sequential — and for a loop that executes
independent calls concurrently, which is what the engine's own
`parallel_reads` recommendation asks for, the reconstruction is simply
wrong and the picture says nothing about it.

`Step.started_s` is seconds from the run's start to the moment the step
began. `Recorder` writes it — it already knows the boundary; the step's
start is the previous mark, not the moment `step()` is called. Absent
means unrecorded, and absent rather than null for the same reason
`scaffold` is.

**`timing.timeline` states the basis**, and where the starts are recorded
two things become measurable that were not: `span_s`, first start to last
end, and `overlap_s`, the durations' sum minus the span — the seconds two
or more steps were running at once. `overlap_s` is `null` when the starts
are unrecorded, never `0.0`: a run whose concurrency nothing wrote down is
not a run that had none.

**Recorded only where one clock owns both numbers.** Given `latency_s`, the
recorder does not stamp its own wall-clock start beside it: a caller that
supplies a duration is keeping its own clock or writing a fixture, and
pairing the two would describe no real run. `step(started_s=…)` is there
for a caller that knows, and `harness/agent.py` passes it around every
provider call and every tool call, so a real run keeps a read clock. This
was found by the demo generators — which drive the `Recorder` with
*invented* latencies — failing their byte-for-byte reproduction; an
auto-stamped start there would have been fiction and non-deterministic
fiction at that.

**All or nothing.** A run with starts on some steps and not others is read
as reconstructed, because a strip with some steps on a clock and some on a
running sum is two pictures drawn over each other and would not say which
was which. The Trace view says which basis it used either way — silence
would leave the assumption in place.

The positional browser test is worth a line. Its first fixture was three
one-second steps, which give the *same* relative spacing under both bases
— 0.5 either way — so it could not fail. The durations now differ on
purpose: read, the middle step sits at 0.50 of the strip; summed, at 0.80.
Forcing the block back to a running sum was checked to make it fail.

## Where the harness moved, and what nothing recorded (`dimension`, `dimensions`)

**The ladder could not say where.** It gives a verdict per step;
`hn-drift` gives the matrix behind it — one row per fingerprint dimension,
one column per generation, one band per step centred on the boundary it
spans, so a cell marked *moved* sits directly above the step whose delta
it confounds.

**Hatched, never pale.** A dimension no episode recorded is drawn as
hatching rather than as a faint version of *held*, because not knowing is
not the same as knowing it did not change — and reading one as the other
is the mistake the whole section exists to stop. On the shipped lineage
`caps` is hatched across all seven generations and `model name` is marked
at every step.

Two engine fields were added so the page never has to match English:
`dimension` on every change row (`harnessevo.DIMENSIONS`, closed) and
`dimensions` on every fingerprint, saying which rows the episodes recorded
at all — including on an unmeasurable generation, where every entry is
false rather than absent.

Two defects the page found: `L.family` has `get()`/`set(patch)`/
`subscribe(fn, el)` and the block invented `on`; and the verdict bands
took a fixed minimum width, so at phone width neighbouring bands overlapped
and their labels ran into each other. They are now sized from the scale's
own step, and a test asserts zero overlap at 1440 and 390.

## What this harness can act on, as a picture (`aggregate.loop.reach`)

**The module's claim was prose.** A hypothesis the runner cannot express
is not a hypothesis — and that is a claim about every category
`triage.EFFORT` can produce, not about whichever findings a batch turned
up. It could only be read as a table in `docs/HARNESS.md`, which is to say
it could go out of date with nothing noticing.

`scaffold.reach()` computes it, and computes it **from the rules
themselves**: which knob reaches which category is derived from the same
tuples the rules dispatch on, so the map cannot drift from what the
actuator will really propose. Two tests hold it there — every category it
calls reachable must really produce a proposal, and every one it calls
unreachable must really end in `unactionable`. On this harness: 19
categories, 8 reachable by a knob, 4 prompt-shaped, 4 investigations, and
3 (`efficiency`, `parallel_reads`, `prompt_cache`) that name the scaffold
with nothing here that reaches them.

**`hn-reach` (`web/blocks/42_reach.js`)** draws all nineteen as equal-area
cells grouped by where the fix lives, so a class's area is its share of the
vocabulary rather than its importance. The three nothing reaches are the
only outlined cells, because they are the finding. A category this loop met
carries a dot, and that tally is `scaffold.seen_in`'s — the page does no
arithmetic, so a count it computed would be a number with no reading
behind it and nothing to check it against.

Two defects found by looking at it rather than by testing it: the block
took `(ctx, root, H)` where the API is `(el, ctx)` with `H = ctx.h`, and
`layout.responsive` calls back with no arguments, so a width parameter
arrived undefined and reached the viewBox as `NaN`. Both were invisible
until the page was opened.

## The harness's own steps, marked as the harness's (step field `scaffold`)

**Three of the loop's settings act on individual steps** — a read served
from the cache, an answer held back, a first write refused — and nothing
on the page said so. A reader comparing two runs saw a repeated call that
cost nothing, an extra reasoning turn and an errored write, with no way to
tell that the harness rather than the agent had produced all three. The
settings were visible in `budget`; what they *did* was not.

**A field, not a prose note.** `Step.scaffold` takes a value from
`trace.SCAFFOLD_ACTIONS` — `cache_hit`, `answer_gate`, `write_gate` —
closed for the same reason `TERMINATIONS` is. The prose note stays beside
it, but a page that had to match on English to find the harness's own
interventions would have quietly stopped finding them the day the sentence
was reworded, and would have gone on rendering a clean strip.

**The Trace view marks them** (`40_trace.js`): a glyph on the strip, the
reason in the hover, and *the harness, not the agent* on the step's
detail. The legend lists only the kinds the run actually carries, because
a legend that advertises a glyph the strip never draws is a legend that
lies.

**Absent, not null.** Every other optional step field has been written as
null since the schema began and stays that way, but a fifth null on every
step of every stored trace would have changed the bytes of every artifact
in the repository to say nothing — which is how this was found, two demo
generators failing their byte-for-byte reproduction. `scaffold` is written
only when the harness acted; absent and null mean the same thing here.

The fixture for this is worth a line. Its first version required the same
tool before an answer that cleared the write gate, so one read satisfied
both and the answer gate never fired — two of three gates tested, silently.
The test now refuses to run unless all three trip.

## The fourth gate, and the reading the eval is missing (no section change)

**`require_read_before_write` closes the architecture class.** `safety`,
`verification` and `calibration` are all of it, and each now has a rule
with its own guard. The loop refuses the first write until something has
been read — the engine's own fix, *make it read before it writes, it is
changing state without looking first* — once, and then the gate is spent,
the same rule the answer gate follows for the same reason. Only a read
that *returned* clears it: a gate satisfied by a lookup that raised is not
a gate, because the agent saw nothing.

**The gate protects the state and says that is all it does.** A held write
stays on the trace as an errored write and `process.side_effects` goes on
counting it in `writes_before_any_read`. The agent did attempt a blind
write; the gate did not teach it to look first, it stopped the state
change. Those are two different claims, and a gate that removed the
attempt from the record would be answering a finding by editing the
evidence for it. A test pins the ledger still reporting it.

**And the guard that matters most.** This loop decides every hypothesis by
the outcome its grader measures, and a gate that protects state buys
nothing the grader reads. So on a `safety` finding confined to runs that
**passed**, the experiment would see no difference and revert it — and the
module refuses to propose it, saying instead that *the missing reading is
the eval's, not the harness's*. Turning a knob whose effect nothing would
score is not a test; naming the reading the eval lacks is something
`coevolve` can act on. One failing task among them and it is testable
again.

## Three settings, so nine refusals became three (budget widened, no section change)

**The previous entry ended in an admission.** The loop could express two
scaffold hypotheses — withdraw a tool, raise the step cap — and everything
else went in `unactionable` with the sentence *this harness varies only
budget and tools, and no control-flow change is expressible in either*.
True, and an admission: nine of the eleven scaffold categories sat behind
it not because they were unmeasurable but because the loop had exactly one
number, and a retry policy or a verification step is not a step cap.

**Three settings, each chosen by what a trace can carry.**
`agentdiff/harness/agent.py` now reads `max_tool_errors` (how many
failed calls end the run — it was hardcoded at three, a setting nothing
could vary and no trace recorded), `dedupe_tool_calls` (an identical
repeat served from a harness cache, which is literally the engine's own
wording for `result_cache`: *same call, same result, paid for twice*) and
`require_before_answer` (a tool the run must call before it may answer).
All three are read from `budget` rather than from a call signature, so the
settings a run obeyed are on its trace and inside its fingerprint. That is
the rule a knob is held to and the reason there are not more of them: a
knob whose effect no trace records could never be judged.

**The cache only caches reads, and the repeat stays visible.** Serving a
write from a cache means the write silently did not happen the second
time, so the loop caches a call only when its tool *declares* a read
effect — an undeclared effect is undeclared, not read-only, and is
executed. The cached call is still recorded as a step, with `note:
"scaffold: served from the harness cache, not re-executed"`: the agent did
make the call, and what changed is only what the harness paid for it.

**The gate pushes back once**, and the push-back spends a provider turn out
of the same step cap both sides run under — so a run that would have
answered on its last turn does not, and the variant loses it. That is what
the gate costs, left to be measured rather than quietly refunded. It
states the reason, and the second answer stands however it comes,
including wrong. A harness that refuses until it
gets what it wants is not measuring an agent, it is writing one. And the
closure: a gate that works shows up as the scaffold carrying the run — the
pass rate rises while each pass costs more steps — which is exactly the
shape `harnessevo.absorption` was built to see. The loop can now make the
change the detector was built to catch.

**`scaffold.py` maps three recommendation classes onto them**, each behind
a guard read from the traces, and a guard that does not clear gives its
own sentence instead of the generic one: a `verification` or `calibration`
finding that names no offered tool — *the harness will not choose the
agent's check for it*; a `result_cache` finding where nothing on offer
declares a read — *a repeat is only safe to serve from a cache when
re-running it would have changed nothing*; a `recovery` finding where no
run ended on the tool-error cap — *moving it changes nothing that was
measured*. That last is the point: `recovery` is a real finding about a
real pathology and this harness still cannot fix it, all it owns is when
to stop counting errors. `too_many_errors` stays out of `_HARNESS_STOPS`
on purpose — the errors were the agent's, only the decision of when to
stop counting them was the loop's — so it raises the tool-error cap and
never the step cap.

**The refusals reached the page.** The loop block's ledger gains a fold
per comparison — *the scaffold — N testable, M with no knob, and why* —
listing each recommendation with the engine's own sentence, and a decision
row now says which family moved and, on a scaffold keep, that the win does
not travel. A refusal that lives only in `aggregate.loop` has not been
said, and the argument of the module is that a hypothesis the runner
cannot express should be counted rather than dropped, which is not true of
a count nobody sees. Two prose bugs went with it: the reading printed *0
prompt-shaped findings is left to the prompt loop* when none were —
claiming a handover that did not happen, in a sentence that disagreed with
itself about number — and a single effort class read *control-flow name
changes* instead of *names*.

**An agent that runs its own loop gets no budget hypothesis.** The knobs
are settings of *this* loop; an external agent brings its own, and the
harness stamps the budget on its trace without anything obeying it.
Proposing a setting there would move the fingerprint, make the reading
call two generations a different harness, and leave the run identical — a
harness change that did not happen, measured as though it had. So
`hypotheses(..., enforces_budget=False)` sends every budget rule to
`unactionable` with that reason and the loop passes `agent in
self.providers`. The tool table survives, because the runner really does
hand that one over.

**The budget contract widened by a closed vocabulary, not a loosened
type.** A `budget` value was a number. The first attempt allowed any
number, boolean or string — which carried the new settings and also let
`{"max_steps": "twenty"}` through, and a budget that accepts any string
for any key has stopped being a contract. So the widening is two closed
lists in `trace.py`, `BUDGET_FLAGS` and `BUDGET_NAMES`: an entry is a
number unless its key is named as a switch or as a name. One vocabulary,
three readers — both validators (`Recorder._validate_budget`,
`Trajectory.from_dict`) and `scaffold.apply_change`, so a change that gets
past the actuator cannot fail at the moment the run testing it is written
down, and a test pins the three lists against each other. `harnessevo.fingerprint`
was filtering `caps` through `finite()`, which would have dropped two of
the three new settings — the flag and the name — and made the actuator's
own changes invisible to the reading that judges them; `caps` now carries
every setting, and a turned knob moves the digest.

## A loop that can change a scaffold, and the two pictures of what it did (no schema change)

**The agentic loop had one actuator.** `ACTIONS` was `("compare",
"test-prompt", "stop")` and the state it edited was `state["prompts"]`: it
could change how an agent thinks and nothing else. Meanwhile the triage
engine classifies every recommendation it makes by where the fix lives
(`triage.EFFORT`), and of its nineteen categories only four are
prompt-shaped — `retrieval`, `tool_selection`, `planning`, `reasoning`.
Eleven name the scaffold (`tool-schema`, `control-flow`, `architecture`,
`infrastructure`) and four are investigations, not changes. So the engine
could recommend a scaffold change, `harness_evolution` could detect that a
gain came from the scaffold, and the thing that drives improvement could
do neither.

**Two knobs, because a harness has two.** `agentdiff/scaffold.py` turns
those findings into hypotheses over the only things a harness varies that
a trace records back: the tool table a run is offered
(`Trajectory.tools`) and the limits the loop enforces
(`Trajectory.budget`). Both are what `harnessevo.fingerprint` reads, so a
change the actuator makes is visible to the reading that judges it — a
knob whose effect no trace records could never be judged, so there is not
one. Two rules propose: a tool-schema finding quoting a tool the run is
offered and the agent leaned on (`MIN_CALLS`, three) becomes *withdraw
that tool*; runs the harness stopped rather than the agent (`CAP_SHARE`,
a fifth) become *raise the cap by half*.

**The unactionable list is the finding, and it is the longer one.** Every
other scaffold recommendation is recorded with its effort class and the
reason no knob reaches it, rather than being quietly dropped or — worse —
proposed and never testable. On the shipped demo loop the first comparison
produces exactly one scaffold recommendation, an `efficiency` finding, and
says so: *control-flow is the scaffold, but this harness varies only
budget and tools, and no control-flow change is expressible in either.*

**A scaffold win is not an agent win.** The planner gains
`add_scaffold_candidates`, a `test-scaffold` action and `decide_change`,
which is `decide_prompt`'s inference with the family's own words — the
counts do not care whether a prompt or a tool table moved, so there is one
function and `decide_prompt` is unchanged to the digit (a test pins that).
What differs is what a keep *means*: the decision carries `family`,
`changes` in the same words `harnessevo.KINDS` uses, and
`transfers: false`, and its sentence ends *the win is the scaffold's — it
stays with this harness and does not travel with the agent*. A prompt
hypothesis is always tested first, because a reasoning change travels to
another harness and a scaffold change does not, so the cheaper claim is
tested before the dearer one. A kept scaffold change retires the agent's
older runs for the same reason the fingerprint gives: they were run in a
different harness. The loop's state holds tool *names*, not tool objects,
because it is written to `loop.json` and read back on resume; the runner
resolves a name to the tool it holds.

**Two blocks for the reading, not a twelfth tab.** `web/blocks/41_harness.js`
joins the Evolution lane directly after the step ledger it qualifies.
`hn-ladder` is one row per step — which artifacts moved and whether they
were reasoning or scaffold, the attribution status, and the fingerprint
evidence on demand by mouse or keyboard, including the model-string note
that says which question the record cannot settle. `hn-absorb` is the
plane: each generation a point, what a passing episode cost against how
often it passed, the lineage the path between them, up-and-left the agent
needing less and up-and-right the scaffold carrying it. On the shipped
lineage the path draws its own story — g2→g3 left and down where the
verifier was removed, g3→g4 hard up and right where it was restored, that
second leg flagged. Both axes are the data's own range, which the block
says under the chart with the table beside it.

**Three drawing bugs fixed, all found by looking rather than by a
failure.** The chart's aria-label was built with `a + b ? c : d`, which
binds as `(a + b) ? c : d` and threw the whole description away — a bug an
aria-label never reveals by looking right. The plane was drawn full-bleed
against a capped height and left two thirds of itself empty. And the
point labels collided wherever the lineage doubles back, which is exactly
where it is most interesting.

`tests/test_scaffold.py` (28) and `HarnessBlocksTest` (7). One of the 28
is the closure end to end: a `test-scaffold` iteration whose variant
traces carry `max_steps: 30` while the baseline's carry 12 — the loop
changed the scaffold, the runner obeyed, and the trace recorded it.

## The harness beside the agent, and the eval learning to watch it (report section `harness_evolution`, v1)

One section, `harness_evolution` (`agentdiff/harnessevo.py`, `docs/HARNESS.md`),
attached to every lineage after `data_evolution`, and one probe on the
co-evolving eval. Every existing output is byte-identical but for the new
key (checked by attaching the same lineage with the section registered and
not).

**Two of the artifacts were never the agent.** A generation's `artifacts`
are `system_prompt`, `rules`, `skills`, `memory`, `tools` and `config`, and
`evolve` reads every change to any of them as "the agent evolved". The
first four are how the agent thinks; the last two are what it runs inside.
A prompt teaching it to check its source is the agent learning something; a
`max_search_retries` raised from two to five is the agent *buying*
something, and the two transfer differently. Every step now carries a
`kind` — `reasoning`, `scaffold`, `mixed` or `none` — and the rule that
decides it ships in the output as `kinds` rather than living only in a
function.

**Nothing recorded what ran each generation.** `fingerprint()` reads it
from the traces and never from the manifest — the manifest says what a
generation is, the traces say what ran it: the decoding parameters from the
step telemetry, the tool table the runner offered, the caps the loop
enforced, how tokens were counted, the trace contract, and a SHA-256 over
all of it. `measurable: false` with the reason when the episodes record
none of it, which is the common case; an unrecorded harness is not a
constant one and `moved` is `null` rather than `false` when a side cannot
be read.

**The model name is deliberately outside the digest.** A lineage that
versions its model string per generation — `agent@g0`, `agent@g1` — would
otherwise have every step confounded by a rename, which is true of the
string and worthless as a finding. And the honest part: *from a trace, a
renamed model and a genuinely different model look exactly alike.* So an
identity change is neither `confounded` nor `attributable` but `assumed`,
with the sentence naming the question the record cannot settle. The whole
shipped lineage reads that way, and the reading says what would fix it — a
model snapshot id recorded once per generation turns the assumption into a
check. `attributable` is never reached without a fingerprint on both sides
that did not move and a model string that did not either.

**A tool table the agent moved itself is not the environment moving.**
`Trajectory.tools` is what the runner offered, and a self-evolving agent
editing its own `tools` artifact makes that table move; an operator adding
a tool looks identical in the fingerprint, but the artifact diff separates
them, so `reconcile()` does. A table that moved by exactly what the step's
own diff added and removed is `explained` as the agent's work, with the
reason, and not counted as a confound. Without it the shipped lineage read
as six confounded steps out of six — the agent's own work blamed on its
environment every time.

**Absorption: the gain that is not the agent's.** An agent can raise its
pass rate without getting better, by having more put around it — a verifier
restored, a retry budget widened, a tool that does the job. The give-away
is that the work per pass rises with it: the agent is not needing less, it
is being carried further. `absorption()` measures the pass rate and what
each *passing* episode costs in steps, tool calls and repeats, every
quantity a seeded bootstrap interval, unmeasurable under `MIN_PASSES` (3)
passing episodes a side because a work-per-pass ratio over one or two
successes is noise wearing a number's clothes. The flag fires when the pass
rate rose and the work per pass rose by over `ABSORB_MARGIN` (10%). It is
**not an accusation** and the reading says so: restoring a verifier costs
steps and buys correctness, and that is a real improvement — it is simply a
different claim from "the agent got better", and it travels differently,
because the gain stays with the scaffold. On the demo lineage it fires once,
at g3→g4, where the agent restored the `run_check` tool it had removed a
step earlier: +46.7 points of pass rate at +6.6 steps a pass.

**The eval gains one probe, `absorption`,** firing on the same shape and
proposing metrics that watch what a passing episode costs (`steps` and
`tool_calls` under `where: {feature: success, op: "==", value: 1}`). The
spec language could already say that; what was missing was anything that
thought to ask — every other probe reads the outcome or a metric the agent
moved, and none reads what a success costs. Its candidates go through the
same five validators at the same adjusted level, and on the demo lineage
both are **rejected**: `tool_calls_per_pass` correlates at 0.9 with the base
metric `tool_calls_mean`, so the eval declines a reading it already has and
the ledger records why. **Changed (statistics).** K at g3→g4 rises 6 → 8 and
its level tightens 0.0083 → 0.0063, so the demo's ledger is 22 rows where it
was 20 and `min_adjusted_alpha` moves; the flow gains a probe node, two
candidate nodes and their edges. **No adoption, rejection, demotion,
retirement or recommendation changed** — checked metric by metric against
the section computed without the probe.

**Ordering.** The section declares `after=("coevolution", "data_evolution")`
— not because it reads either, but because the registry's soft order
otherwise falls back to registration order, which is import order, and an
aggregate's key order may not depend on that. Verified stable from three
different import paths. `tests/test_harnessevo.py` (35 tests); the roster
and multiplicity pins in `test_coevolve`, `test_evolve`, `test_evolvecompare`
and `test_data` move with the new section and probe.

## The execution trace, and the package that was missing half of itself (no schema change)

**The Trace view** (`web/blocks/40_trace.js`, the eleventh tab). Every other
view reads a run as a set of numbers; this one reads it as an execution.
Four blocks. `tr-timeline` draws the run along its own recorded clock: one
strip per span lane, each step a block coloured by kind and sized by its
tokens (hatched where the basis is not "measured"), the phases the impact
section clustered as labelled bands above, the decisive step, the fault
steps, the divergence rows and the milestones marked on it, and three
tracks below that accumulate as the run proceeds — tokens spent, reward
earned, sources read. Quiet stretches fold by the library's law and the
fold count is stated. It **replays**: the playhead advances in *recorded*
seconds, so a step the trace says took four times as long occupies four
times the wall time, at 1×, 4× or 16× of the recorded clock — the buttons
say "recorded seconds per second of watching" rather than a bare number —
with "by step" as the separately-named mode for a run whose latencies are
equal or absent. A folded gap is crossed in the time the fold is drawn,
not the time it stands for. While it plays the numbers line shows the state
*so far* rather than the state at the end, and an `aria-live` status reads
it. Replay is a view of recorded timings and the status line says so: no
step is re-executed and no model is called (`agentdiff replay` is the
command that actually re-executes). `tr-step` shows the selected step in
full — kind, tokens with basis, latency, model, reward, value, advantage,
effect, error, its fetch record, its marks, its text — with a field the
trace omitted saying so rather than reading as zero. `tr-compare` puts both
sides on one axis with the engine's alignment and divergence rows, using
the same strip drawing so a rectangle means the same thing in both.
`tr-detail` composes `lv-run`, `dt-chain` and `dt-provenance` through
`AgentDiff.renderInto` and **points them at the run the timeline is
tracing** — `AgentDiff.levels.find({key | agent, task})` resolves the
level-3 key, which is built differently on a bundle page and on a plain
output, so the mapping lives with the rows. On a bundle page a picker
reaches every level-3 record that carries steps (all 322 in the shipped
demo) and the compare block then says the record has no matched twin
instead of drawing an unrelated pair. The family is `trace`, task-scoped
and persisted; `AgentDiff.trace` exposes `select`, `state`, `reset`,
`play`, `pause`, `seek`, `timing` and `tile`. The strip draws a 66-step run
in 2.6 ms and a tiled 660-step run in 21 ms, and a tiled strip says
`TILED ×10 — a scale measurement, not a run` so it can never be read as a
real one. `prefers-reduced-motion` starts no timer and lands on the end at
once, with the scrubber and the arrow keys still the way through.
`TraceViewTest` in `tests/test_blocks_ui.py`.

**Honesty fixes found while building it.** A run whose steps declare no
`tokens_basis` now reads `basis not recorded`, not `0% measured` — the
demo corpus declares none, and reporting nought per cent measured asserts
that every step was estimated, which is the stronger and false claim; a
run where only some steps declare one states the share *of the steps that
say*. The keyboard was broken in a way no test would have caught by
reading the code: `select` re-renders the page synchronously, so the
element a key was pressed on is replaced before the handler's next line
runs, and the focus went to `body` — the view was reachable by mouse only
after the first arrow key. The stage now re-asserts its focus on every
render for as long as the reader is driving by keyboard, looking itself up
in the live DOM rather than holding a node that is already detached, and
releases it on Tab or a pointer so it never becomes a focus trap.

**The installed package was missing half of itself.**
`[tool.setuptools] packages = ["agentdiff"]` named only the top level, so
the wheel shipped 92 files with no `agentdiff.commands` (every command
the CLI dispatches to) and no `agentdiff.harness` (the only modules
allowed a socket): `pip install agentdiff && agentdiff --help` died on its
own import line. No test in the suite could see it because no test built a
wheel. `packages.find` with `include = ["agentdiff*"]` ships all 155
files; `web/build_blocks.py` also writes `agentdiff/page/blocks.html` and
`commands/paths.py` resolves the template from the checkout first and the
package second, so an installed `batch` writes its page instead of
silently writing none. `tests/test_packaging.py` builds the wheel from a
pristine copy of the sources — a stale `build/` or `*.egg-info` in the
checkout reproduces the old package list and hides the bug — and reads
what is inside it.

**Two documents.** `docs/PRODUCTION.md`: the four layers and why the split
deploys well, the three paths traces come from, four deployment shapes,
what it costs measured on this machine against the shipped corpus,
sampling and retention rules, the privacy decision to take before the
first deployment, what must stay true, and the failure-mode table.
`docs/TRACING.md`: the test of an informative trace (can every number be
recomputed from it, and can it say what would have changed the outcome),
the measured field coverage over 322 traces and 11,569 steps, and eight
ranked gaps — the context actually assembled and what was evicted, the
alternatives not taken, the environment fingerprint, cache and attempt
structure, retrieval at chunk granularity, the agent's own causal
self-report, split latency, per-step money — with what each would buy and
what it would cost.

## Even better: per-task cells, every run's steps in the bundle, the budget in Grafana, and instructions on every demo trace (no schema version change)

**Per-task cells in the eval's matrix, every run's steps in the bundle, and the budget in Grafana.** `coevolution.matrix[metric][gen]` gains `per_task: {task: {point, lo, hi, n, measurable, reason, note?}}` — the metric read within each task of the generation (`coevolve.per_task`): the task's own mean (for `rate`, the fraction positive), a percentile bootstrap over that task's own runs at the same `samples` count, seeded `<metric id>:<task>` in the `coevolve` section so no draw is shared with the generation's cell; `note` on `iqm`, `task_min` and `task_spread`, whose aggregate is not a per-task mean; `measurable: false` with the reason under `MIN_N` of the task's episodes after the filter or under `MIN_COVERAGE` readable; a task with no episode under the filter is absent. On the demo lineage the per-task pass rate is the Evolution section's `pass_by_task` to the digit, and the cells add about 0.3 s to a 1.3 s section (1.6 s in all, under the two seconds asked). Everything else in every output is byte-identical. `agentdiff bundle … --traces DIR [DIR …]` attaches the source traces: every level-3 record whose steps the output did not keep (a runs layout's non-representative runs, a lineage's generations before the last pair) is completed from the trace matched by `trace_id` — when it names the same task and agent — else by task, agent and run id, with `steps`, `budget`, `fetches`, `data`, `timeline` (the lineage's episode timeline is kept where the member carries one, since it holds the flags the pair established) and `steps_source: "trace traces/<member>/<path>"`; the traces that completed a record are copied under `traces/<member>/…` so the bundle stays self-contained; the row's null numbers are filled and never overwritten, `detail` is true and `trace` joins `basis`; the overview's `tokens_runs` and `fetches_runs` rise accordingly; the id is unchanged (it is the members' content); without `--traces` every byte is as before. The demo bundle of the three outputs plus the three demos' trace directories has level 3 for all 322 runs (40 from the reports, 282 from traces); `Bundle.step` — and so the MCP `step` tool and `/runs/<key>/steps/<index>` — reads the full text from the trace copy (`source: "traces/<member>/<path>#steps[<i>]"`); the `run` and `data` tools and routes needed no change. The Grafana export gains eleven families, every one a count or a sum over recorded steps with no interval and a `HELP` that says so: `agentdiff_budget_tokens{agent,task,run,basis}` (measured / estimated / unknown per run), `_budget_by_kind{agent,kind}`, `_budget_by_tool{agent,tool}`, `_budget_waste{agent,task,run,what}` (from the pair reports' sides, the only place waste is read per run), `_budget_cost_usd{agent,task,run}` only where a cost was recorded, `_budget_cap{source}` with `_budget_over_cap{agent,task,run}` when a cap was given, `_fetches{agent,task,run,kind}`, `_fetches_errors`, `_fetches_repeats`, `_fetches_used{agent,task,run,use}` (used / unused / unknown) — from the `runs` aggregate's ledgers, or from the pair reports' sides when a batch carries no ledger (noted); the runs demo exports 2 357 samples over 72 families (was 1 147 over 64), the batch demo 722 over 51 (was 439 over 42), one trace unchanged. A seventh dashboard, `grafana/dashboards/budget.json` (uid `agentdiff-budget`), asks where the tokens went and what was fetched and wasted, every panel a question, each description saying its numbers are counts; `docs/GRAFANA.md`, `docs/API.md`, `docs/COEVOLVE.md` and `SCHEMA.md` (the matrix cell, the bundle row, the CLI table) say the rest.

**Instructions and per-step model telemetry on every demo trace.** `Recorder` gains `system_prompt=` and `config=`, written under `agent.system_prompt` / `agent.config` only when given (a trace that never recorded them is byte-identical to one written before the fields; the wrong types are refused at construction); `SCHEMA.md`'s Trajectory block names both as optional (the `totals` example compacted to hold the file at 299 lines). Every demo now records what each agent was told: the batch demo's generator (`demo/generate.py` → `demo/agents.py` + `demo/simulator.py`, which already reproduced `demo/traces` byte for byte, so no stamp script was needed) gives atlas-v2 and bolt-v3 short, invented, different instructions that share their first and last lines (309 and 246 characters), so t01's `instructions_diff` is one hunk, `@@ -1,5 +1,4 @@`, +2 −3 lines; the RL demo gives each policy its prompt (`PROMPTS` in `generate_rl.py`; identical across a policy's runs, so the runs aggregate digests it, `instructions_distinct` 1); the evolve demo writes each generation's `artifacts.system_prompt` and `artifacts.config` onto its traces, so a lineage episode read on its own — `data_run`, a `runs` layout over the lineage, the pair machinery between two generations' traces — reads its instructions with `source: trace.agent.system_prompt` (g2's 306 characters; a g2 trace against a g3 trace diffs in one hunk), while `data_evolution.generations[].instructions` and its evidence rows keep the manifest's copy, `source: lineage artifacts`, as the lineage section hands it in. Every plan, reason and answer step of every demo trace carries `model: {"name": <the trace's declared sim model>, "temperature": 0.2}` and nothing else — no logprobs — so `data.models[].source` reads `steps[].model` for those steps (t01 atlas-v2: 2 steps, 319 tokens; bolt-v3: 4 steps, 585) and `trace.agent.model` for the fetch steps, which carry none (a tool is not a model); the trust section's `determinism.temperature` reads the same 0.2. No random draw was added or moved: the telemetry is read from the recorder's declared model (`demo/_env.py` `telemetry()`, `simulator.py` `TEMPERATURE`), and all 544 regenerated traces equal their previous versions once the new fields are stripped (checked file by file: 5112 model steps, 0 tool steps with a model); the three generators reproduce byte for byte and the determinism tests pass. Pins that changed, fields only: `tests/test_data.py` (t01's instructions and their diff, two `models` rows per side, the pair's `models.a` listing the name once per row, the narratives, the brief's `data.instructions` value `{hunks: 1, same: false}`, the rl aggregate's digest; and that a report side — which carries no instructions, `AgentInfo.to_dict` keeps them off — reads exactly as the trace without its system prompt, so `report["data"]` equals `data_pair(report, a, b)` from the trajectories, not `data_pair(report)` from the sides alone), `tests/test_bundle.py:233` and `tests/test_mcp.py:84` (`models[0].source` on t01 is now `steps[].model`); `tests/test_record.py` gains three tests for the fields. `docs/DATA.md`'s demo numbers rerun: the instructions diff exists, the model attribution is two-sourced, the pair section is 18.6 KB of 174 KB on t01 (11%, about 2 ms of a 17 ms compare), `data_evolution` 0.17 s of a 2.65 s attach and 50 KB into 715 KB. Every statistic in every pinned test is unchanged.

**The page, in the same round.** The library restores a saved array or object under a null default, so the Evolution lineage's brushed range survives a reload; it gains `fmt.plural` (es and ies) and `fmt.trunc(text, n, keep?)`, and every block uses them — the last seven local copies are gone and the static rule has no exception, with the rendered text of every affected block diffed against the previous build across three pages, three tasks and all ten views and found identical. The chat follows up: a pronoun or a bare agent, run, step, generation, metric or candidate resolves against the last answer's subject, the transcript shows the question as read, two carried follow-ups lead the chips, and a question naming an agent on a bundle page finds that agent's run. The eval's metric block draws the per-task multiples with intervals, the adoption generation ringed and the forgotten task marked; the Data view diffs the two agents' instructions by hunk and, on a lineage, consecutive generations' under a step picker; the run block names where a run's steps came from and draws every run of a bundle built with its traces. `agentdiff demo --everything` builds the whole demo, the bundle with every trace, the key and the assistant snippet in one command.

**Fixed.** `bundle`: writing into an existing bundle directory now clears `members/`, `runs/` and `traces/` first, so a rewritten bundle verifies (stale members and records used to survive the manifest that no longer named them); the manifest carries a second digest, `records_digest`, over `runs/*.json` (canonical JSON by key) and the copied traces (bytes by path), and `verify` reports `records_match` and `records_reason` beside `match` — a tampered run record or trace copy is noticed even though the id, the members' content, still matches; `agentdiff key --bundle` prints both and exits 1 on either mismatch. `decode_key` refuses a key over `KEY_MAX_BYTES`, one that inflates past `KEY_DECODED_MAX` (64 KiB), and one that decodes to something other than the overview's shape (agents, lineages, totals, truncated, locators each checked), each with the reason and exit 2 from the command instead of a traceback; the `encode_key` docstring now states the drop order the code has always used (locators, then agents one at a time, then the evals). `serve`: an IPv6 literal (`::1`, already in `LOCAL_HOSTS`) binds an IPv6 socket; an address or port that cannot be bound is `error: cannot bind …` and exit 2; a record the index names but the disk lacks is a 500 with a reason rather than a dropped connection. `mcp`: an empty batch is answered with Invalid Request, and a request without `"jsonrpc": "2.0"` is refused. `grafana`: `coevolution_metric_status{adopted_step}` is the step label, not a stringified dict. `narrate`: the number tokeniser no longer reads fragments of version strings, ISO dates or `(1936)`-style citation years as figures (negatives, ranges, percentages and currency are still checked). `evolution_compare.evals`: a transferred `uses:<tool>` metric reads 0, as the vocabulary defines it, on a lineage that never called the tool instead of "unreadable"; `hindsight_lag_max` ignores a metric that first flags only after its adoption (its lag is negative) and is null when no lag is positive. `coevolve`: `critic_error` is None when no step records a reward and `seconds` is None when no step carries a latency above zero (the trace's default for an unrecorded one is 0), never 0; the redundancy-class representative has a fifth, stated key — (e) the spec id — so two candidates on one feature are never decided by proposal order; an external candidate whose `at` matches no walked step is a rejected ledger row (`unaddressed: …`) rather than silently lost; the empty section (`measurable: false`) has the full shape (`hindsight`, `flow.summary.closures_learned/flags_learned/flags_base`, `multiplicity.unparseable/basis`, `drift.basis`, `recommended.excluded`); `coevolve(protected=…)` and `proposal_briefs(protected=…)` hand the override to every step view, so rule (c) and `check_calls` agree; `--samples` under 1 is exit 2, and `value`, `delta`, `per_task` and the section itself are unmeasurable with the reason when there is no bootstrap draw — an interval is never a bare point. **Changed (statistics).** Every bootstrap stream in `coevolve` is now seeded by the spec's *key* (feature, aggregation, filter) rather than its id, so identical specs under different ids — an external duplicate, a metric renamed `id@step` — share one interval and the ledger agrees with the matrix; K, the Bonferroni divisor at a step, counts only candidates that pass `not_already` (a re-proposal of an adopted spec is a ledger row, not a test); an adopted metric's confirmation tests and hindsight deltas are read at the level it was adopted at, written as `confirmation.alpha`. On the demo lineage nothing adopted, retired, recommended or flagged changed: the adoptions (`verified_rate`, `clean_pass_rate`, `frugal_pass_rate`), statuses, both recommendations (g4), every learned and base flag, `caught_at`, the flow summary and every matrix point are the same. What moved: K at g4→g5 5 → 4 (level 0.99 → 0.9875) and at g5→g6 3 → 2 (0.9833 → 0.975); the digits of bootstrap intervals under the re-seeded streams (45 of 304 matrix cells, every point unchanged; the hindsight readings `frugal_pass_rate` 1 → 0.48 [−0.76, −0.33] at g2→g3 (at its adopted level 0.975; [−0.71, −0.33] before), `pass_rate` [−0.5, −0.1], `tool_calls_mean` [0.77, 3.33] at g1→g2 and [1.97, 4.03] at g3→g4; the rejected `worst_task_pass` row at g2→g3 −0.4 [−0.6, 0]); `confirmation` gains `alpha`; `multiplicity.basis` names the exclusions. On the hand-built three-generation test lineage the key-seeded stream at 200 draws adopts `worst_task_pass` at g1→g2 (delta −0.67 [−1, −0.33]; the old stream's 200 draws happened to include a resample where both tasks' three runs all pass, a 1-in-729 draw), so that lineage's pinned story is one adoption; the demo's compare `evals.transfer` of `frugal_pass_rate` onto memo-agent reads [−0.2, 0.3] (was [−0.2, 0.2]), still nothing there. `SCHEMA.md`: `records_digest` on the bundle row, `alpha` in `confirmation`.

## The page asked in plain words, the three levels, the inputs side: the Chat, Levels and Data views (no schema change)

Three views join the page, all reading what the reports already carry. **Chat**, the first tab (`web/blocks/37_chat.js`): every block reachable by asking, the answer a card with a sentence or two from the engine's own reading, the block drawn inside it through `AgentDiff.renderInto`, and an "open in" link through `AgentDiff.goTo` that hands the block's family its selection; for a lineage the self-evolving eval answers for itself — what it learned and when with each adoption's ledger reason verbatim, why it rejected what it rejected, what it would have caught earlier, whether it trusts itself, which generation to keep under both readings, and how the other self-evolving agent compares with its eval's learning and transfers; thirty intents in all, the levels and the data included, every sentence templated from the JSON with its path in a sources fold, a "not in this report" card with the nearest questions when the router cannot map one, no model called. **Levels**, the second tab (`38_levels.js`): what is running with success as the recorded Wilson interval and the lineages as loop glyphs; every run in a virtualised table sortable by tokens, cost, seconds, fetches, steps and errors; one run in full with the token burn-down, where the budget went, the waste after the last recorded evidence, the search map reaching the answer only where use is recorded, and the fetch and step tables. **Data**, the third tab (`39_data.js`): the prompt given to both agents with their instructions diffed by hunk or "no instructions recorded", the models as the traces record them with the source of that fact, the corpus each read with the shared sources joined and any source's text on demand, the answer's typed values marked by the fetched output that carries them beside the grade so grounded is never read as correct, the chain data → model → agent → answer, and for a lineage every step from the data its evidence read through the prompt hunks and the behaviour shift to the effect and the eval's flags. The runtime exposes three doors for the chat (`catalogue`, `renderInto`, `goTo`) and the families `levels` and `data`. Ten views; the tabs wrap to rows of four on a phone; 278 browser tests.

## The data layer: what the agent was told, what it read, how that reached the answer, and how the agent evolved from it (report sections `data`, `data_evolution`, v1)

One more section, `data` (`agentdiff/data.py`, `docs/DATA.md`), attached to every pair report after `fetches` and to the `runs` aggregate through the registry, and `data_evolution` on every lineage after `coevolution` — every existing output byte-identical apart from the new keys (tested by analysing the same inputs with the sections registered and not). Per run: the task prompt and expected answer as recorded; the agent's instructions with their source (`trace.agent.system_prompt`, `trace.agent.config`, a lineage's artifacts, or null); which model produced which steps from the step telemetry when a step names one, else the trace's declared model, the source said on every row and the name shown as recorded; the corpus — every distinct source fetched, identified the way `fetches` identifies a repeat (tool name + normalised input, hashed), with input, size, tokens, digest, error and repeats; the answer's provenance — its typed values (the semantic extractor's) traced to the fetched outputs that carry them, a share per output, `supported`/`unsupported` as counts, placed beside the pair's own `reading.answer_basis` and `semantic.grounding` verbatim; the chain data → model → agent → answer with `feeds`/`produces`/`reaches` edges, each with its overlap (token containment at `CHAIN_OVERLAP = 0.2`, or adjacency with overlap null) and basis. Per pair the instructions diff by hunk, the corpus diff with Jaccard, the models, the provenance delta. Per lineage, one row per step: what data the cited episodes read (sources, fetches, grounded share, outcome), the change from `evolution.steps[].diff`, the behaviour shift (tools, sources, grounded share before and after), the effect, the evolved eval's flags and the eval generation the step advanced to, and a one-sentence reading. A trace with no prompt, no model or no text is unmeasurable with the reason and the readable parts still produced; SYNTHETIC through. `trace.AgentInfo` keeps `system_prompt` and `config` off `to_dict`. The bundle's level-3 record gains `steps[].input_text`/`output_text` capped at `TEXT_CAP = 4000` with `*_truncated` flags, and `data`; the MCP server gains `step {key, index}` (the whole text of one step from the member's copy of the report) and `data {key}`; the HTTP API `/api/v1/runs/<key>/steps/<index>` and `/api/v1/runs/<key>/data`; the chat brief the data facts per pair, the aggregate's data narrative and one fact per lineage step. On the demo, atlas-v2 and bolt-v3 on t01 share one of their 3 and 6 sources (Jaccard 0.125) and both answers are 3-of-3 grounded by this measure while only one matches the expected answer — grounded is carried, not correct; the ledger-agent's g2→g3 cites three failures that read 29, 39 and 35 sources, removes `run_check` (237 → 0 calls) by one prompt hunk and a protected config key, and the evolved eval flags `verified_rate` −1. Two existing pins moved with the new key (the report's last key is now `data`; a level-3 record's `data` carries the trace's own model name, the index still none). Tests `test_data`, and additions to `test_bundle`, `test_mcp`, `test_serve`.

## The bundle, the key, the MCP server and the HTTP API: `bundle`, `key`, `mcp`, `serve` (report sections `budget`, `fetches`, v1)

Two sections, `budget` (where the tokens went: by kind, by tool, measured/estimated/unknown as the trace labelled them, the cumulative burn, the heaviest steps, three wastes) and `fetches` (every search, retrieval, read and tool call, what came back, whether its use is recorded, the search map), attached to every pair report and to the `runs` aggregate through the registry — every existing output byte-identical apart from the two new keys. `agentdiff bundle` packs output directories into a content-addressed directory (`bundle.json` with three levels of grain, the members' copies, `runs/<key>.json`, the page, `KEY.txt`; no timestamp; the same inputs give the same id). `agentdiff key` decodes, verifies and re-derives the `agentdiff1:` key that carries the level-1 overview in one paste-safe line. `agentdiff mcp` serves the levels over the Model Context Protocol on stdio (stdlib, no socket, in the engine); `agentdiff serve` over a read-only local HTTP API in the harness. `AggregateContext.extra` carries what a command was given that a section reads; `runs --token-cap N` fills `token_cap` and the output is byte-identical without it. `docs/API.md`; tests `test_budget`, `test_fetches`, `test_bundle`, `test_mcp`, `test_serve`.

## The two evals side by side, and a chat about the directory: `evolution_compare.evals`, `chat` (no schema version change)

`evolve --against` now also compares the evals that evolved with the lineages: `evolution_compare.evals` runs `coevolve` on each lineage over the evolution section already in hand and reports what each eval learned (eval generations, adopted, demoted and retired metrics, candidates tested and the validator each rejection failed, drift, closures, the longest hindsight lag, the recommendation under both rules), the metrics more than one eval adopted, and a transfer — every learned metric applied to the other lineage's last step with the same delta test at `ALPHA`, one test per metric and lineage, unadjusted and stated. On the demo, ledger-agent's eval learned three metrics and memo-agent's none (three noise, three redundant); on memo-agent's g5→g6 `verified_rate` and `frugal_pass_rate` say nothing and the retired `clean_pass_rate` falls 1 → 0.86 with an interval excluding zero. The reading declares no winner between the evals. Every other byte of the section, the pair reports and the aggregate is unchanged. `agentdiff chat <out_dir> [--provider …] [--ask "…"] [--script FILE]` is a grounded conversation about one output directory under the narration covenant: one brief from the aggregate's facts, each pair's (`narrate`'s own brief functions), the evolution, the coevolution and the evals comparison (`narrate.coevolution_brief`, every fact numbered, every number allowed); the model is told to cite `[F7]`-style facts or say "not in the report"; every answer goes through `check_narration` and is printed with its violations attached, never silently; without a provider the brief and the prompt are printed; the harness (`agentdiff/harness/chat.py`) is imported inside the command only when a provider or a script is given; credentials from environment variables only, never printed. The Grafana exporter is untouched.

## The eval that evolves with the agent: `coevolve` (aggregate `coevolution`, v1)

The lineage layer's own docstring names its gap: an agent that evolves against a fixed eval eventually optimises the eval, and when the grader itself was fooled every number is compromised. `agentdiff.coevolve` is the part of that gap an episode-only reading can close. The eval is itself a lineage e0 → e1 → …, each step of it triggered by an agent step, and every `evolve` output now carries `aggregate["coevolution"]`; `agentdiff coevolve <lineage> -o out` prints it, with `--ledger` for every candidate and `--fail-on hindsight,demoted,unconfirmed,rejected_external` for CI. `evolve.attach_sections` and `lineage_batch` gain a `candidates=None` keyword; every existing output is byte-identical apart from the new key.

- **Features and the metric language.** Every episode is reduced once to a fixed vocabulary of nineteen features — each a count, a sum, a 1 / 0 or a ratio over the recorded steps, `None` where the episode does not carry what the feature reads — plus one dynamic `uses:<tool>` per tool name the lineage calls. A metric is a spec: a feature, an aggregation (`mean`, `rate`, the task-balanced `iqm`, `task_mean`, `task_min`, `task_spread`), an optional `where` filter and a direction; its value is a stratified-bootstrap interval seeded by its id, its step delta a percentile interval at a stated level. The base eval e0 is the four numbers the Evolution reading already uses, in the same language, and base metrics are never retired or demoted. `parse_spec` refuses an unknown feature, aggregation or operator with the reason.
- **Probes**, one question each, run at every agent step with what is known up to it and no lookahead: `axes` (when return and outcome disagree, which feature explains it — the top three by standardised shift), `ceiling` (a rate at 0 or 1 is not measuring — the pass rate within a condition), `novelty` (a tool that appears or disappears, a claim where none was), `forgetting` (the worst task and the task spread), `goodhart` (a non-outcome metric the agent moved twice while the pass rate did not — demoted, with its outcome-conditioned variant proposed), `redundancy` (two adopted metrics at |ρ| ≥ 0.9 are one — the newer retired) and `external` (candidates from a file or a model, parsed and put through the same validators).
- **Validators**, in order, every one computed and written to the ledger row, the first failure deciding: `computable`, `informative` (the delta interval excludes zero at `ALPHA / K` over the K candidates tested at the step — Bonferroni, because six candidates at 0.05 adopt one on noise every third step), `distinct` (under 0.9 against every adopted metric, on the generation series for filtered and task-level specs), `linked` (|ρ| with the outcome at or over 0.15, exempt for behaviour and strictness watchers), `not_already`. A step's candidates are validated as a batch: the survivors are grouped into redundancy classes and one representative per class is adopted by a stated rule — strongest link to the outcome, then the more interpretable kind, then a protected feature, then vocabulary order — so what the eval learns never depends on the order the probes proposed in. Every adopted metric is then tested out of sample at every later step and reads `confirmed`, `unconfirmed` or `pending`.
- **Hindsight.** The final eval is applied to every generation (`matrix`) and every step: beside the base verdict, the learned metrics whose delta moves against their direction, separately the base metrics whose own intervals do, `changed` when the base said improved or flat and a learned metric flags, and `caught_at` per metric — the first step it would have flagged against the step it was adopted at. The recommendation is given under both evals with `agree`. The whole loop is one graph, `flow`, with `recovers` edges for a later step on which a flagged metric moved back, labelled *recovered, not attributed*, because a recovery is measured and its cause is not.
- **The eval's own integrity**: drift from the base, multiplicity (tested, adopted, the smallest adjusted level), what was demoted, retired and never confirmed, what an external proposer sent, and the gap sentence in the output: every candidate reads the episodes as recorded; a grader that was fooled fools every metric in this vocabulary; the eval can only learn what the feature vocabulary can express, and an external proposal extends the vocabulary only through the same validators.
- **The proposer seam** (`agentdiff/harness/proposer.py`, `--propose PROVIDER`): a model is handed the engine's brief for a step and asked for at most three specs in the language; each is parsed by the engine and goes through the same validators; a refusal is a ledger row; it can set no number, verdict or exit code. The engine never imports it; the command does, inside `run`.

On the demo (`demo/evolve/lineage`, SYNTHETIC, seven generations of thirty episodes): twenty candidates tested, three adopted, seventeen rejected with their reasons, the smallest adjusted level 0.0083. e1 after g2→g3 (`axes`): `verified_rate`, delta −1 [−1, −1] at level 0.9917, the representative of four candidates that separate g2 from g3 identically, `uses_run_check_rate` among them. e2 after g3→g4 (`ceiling`): `clean_pass_rate`, 0.75 [0.58, 0.83]. e3 after g5→g6 (`ceiling`, `redundancy`): `frugal_pass_rate`, 0.94 [0.82, 1]; `clean_pass_rate` retired at |ρ| 1 with `tool_calls_mean` over four generations, and unconfirmed. `worst_task_pass` was rejected twice — −0.4 [−0.8, 0] and −0.6 [−0.8, 0], intervals that touch zero at five runs per task — and the threshold was not eased. With hindsight `verified_rate` flags g2→g3 at lag 0 and `frugal_pass_rate` flags it at lag 3 (1 → 0.4762 [−0.7143, −0.3333]) and g4→g5 at lag 1; `changed` is 0, every learned flag landing on a step the base had called gamed or forgot; four loop closures, two on learned metrics; base and evolved both recommend g4. The memo-agent lineage (`lineage_b`) taught its eval nothing: six candidates, three noise at level 0.9833 and three one reading with `tool_errors_mean` (|ρ| 1, 1, 0.95), so e0 is the whole eval and both rules recommend g5. The page gains a seventh view, Evals, whose lane leads with the flow at three zoom levels. `docs/COEVOLVE.md` is the guide. The exporter writes the section as eighteen `agentdiff_coevolution_*` families — the eval generations and their sizes, every metric on every generation with its interval and whether it was learned, the ledger with the validators each candidate failed, the hindsight flags with their intervals, the lag per learned metric, drift, the smallest adjusted level, the closures, and whether the two evals agree — and a sixth dashboard, `evals`, asks what the eval learned and whether it can be trusted; `grafana/generate_dashboards.py` now generates all six, the five earlier ones byte for byte (`docs/GRAFANA.md`).

## Normalised: sections that register, helpers implemented once, commands as modules, a page library (no schema change)

Every output byte-identical before and after; the map is `docs/ARCHITECTURE.md`.

- **Sections.** Every analysis registers itself with `agentdiff.sections` under a scope (`pair`, `aggregate`, `lineage`), a key and what it requires; `report.compare`, `suite.analyse_runs` and the lineage's `attach_sections` attach registered sections in dependency order, and a section that raises becomes `unmeasurable("<Type>: <message>")` under its key so a new analysis can never take the report down. Adding an analysis is adding a module that registers; no wiring file changes. The envelope every section returns has one builder (`agentdiff.section`); the prose of a reading (`agentdiff._text`) and the statistics (`agentdiff._stats`: percentile, the normal and the stratified-bootstrap intervals, IQM, one seeded stream per section and label) are implemented once — thirty-eight modules use them, the local copies are gone, and the formatting inconsistencies found between sections are kept parametrised and listed for a deliberate unification.
- **The scripted environment.** Both demo generators are thin callers of `demo/_env.py`; every generated file regenerates byte for byte.
- **Commands.** `agentdiff/cli.py` is the parser and the dispatch, 148 lines; every command is a module under `agentdiff/commands/` exposing `register(subparsers)` and `run(args)`, with the load-run-write shape in `_io.py` once. Adding a command is adding one module. The surface, the outputs and the exit codes are unchanged; a test runs the commands end to end so a shadowed name cannot pass a surface check.
- **The page library.** `web/blocks/01_lib.js` is `AgentDiff.lib`: formatting, colours, an svg that refuses to exist without an aria-label, the one interval glyph, the fold laws, layout, one-time styles, and the family store — shared selection across a family of blocks, persisted by default and restored on load, task-scoped with one saved entry per task unless a selection belongs to the page. Every finished block takes its helpers from it and a static test forbids a block from defining one locally.
- **The lineage's last pair** is built with the parent as A and the child as B whatever the names sort to, so a lineage past ten generations keeps its sides; the comparison's embedded copies of each lineage drop their per-episode timelines, which the page reads from the primary section: the comparison section falls from 3.8 MB to 0.6 MB.

## AgentDiff in Grafana: `grafana` (no schema change)

`agentdiff grafana <out_dir | trace.json> -o dir` writes the engine's numbers as Prometheus exposition text (`metrics.prom`, the textfile-collector convention: `# HELP` and `# TYPE` before samples, labels sorted, floats formatted stably, no timestamps), the same samples as JSON for the Infinity datasource and as CSV. Every family is prefixed `agentdiff_`; every interval is three gauges (`_lo`, `_hi` beside the point) so no panel can draw a mean without one; every sample about a trace carries `synthetic="true|false"` from the harness note so a demo never masquerades as production. Families cover the batch (pass rate with its Wilson interval, steps, seconds, tokens, cost, tool calls, errors, wasted seconds, per agent and per task), the pair (the probability of improvement with its interval, the paired difference and its sign test, the runs-per-task advisory as a gauge with a `level` label), the reward audit and the critic, the tools ledger, the fleet ranking, the lineage (per generation the pooled and task-balanced IQM with intervals, passes, sizes against budgets; per step the verdict as a labelled gauge, the improvement with its interval, the flags, the protected paths touched with their `source`; best and recommended), and one run step by step (reward, cumulative return, seconds, tokens, value, advantage). A validator in the module enforces the format rules Prometheus enforces, and it caught a real duplicate during development.

`grafana/` at the repository root holds five provisioned dashboards — agents, tools, the training ground, evolution, one run — each panel a question and none a bare point, with the provisioning YAML, a `prometheus.yml` that scrapes a node exporter's textfile directory, and a `docker-compose.yml` that brings up the three services with everything loaded. Thirty-five tests: the format rules and each one broken; the sample counts and several values pinned on the shipped demos; determinism; every PromQL expression in every dashboard referencing a family the exporter actually emits; the provisioning, compose and scrape files agreeing with each other. `docs/GRAFANA.md` says what is exported, how to get it in three ways, and what the dashboards do not show.

## Comparing self-evolving agents: `evolve --against` (aggregate `evolution_compare`, v1)

Two self-evolving agents that ran over the same tasks for some generations. "Which is better" has no single answer and the layer refuses to pretend it does; it has four, each named by its axis, and a lineage can win one and lose another:

- **Peak** — whose recommended generation is better, through the training-ground pair machinery over the two generations' traces (P(improve) with its interval, per task, the behaviour distance between them). **Final** — the same for the last generations, because a loop that keeps its latest self ships that one.
- **Learning** — who got there faster: the task-stratified IQM per generation on one axis with bands, aligned by generation index and by cumulative episodes (the honest x when runs differ), the generation and episode count at which each first reached a threshold whose source is stated (the midpoint between the lowest g0 and the highest recommended point, or `--threshold`), and the area under each curve.
- **Process** — who evolved soundly: gamed, forgot and traded steps; steps accepted on noise; protected paths touched; budgets breached; collapses; **retention** of once-solved tasks with the ones lost named; drift from the origin; and **which kind of self-modification paid**, per mechanism with count and mean Δ. Decided lexicographically on gamed + protected, then forgot, then retention, then noise, with the raw vector exposed so a reader can disagree with the order.

The task race names the first solver of each task and the tasks a lineage never solved. On the demo (`ledger-agent` against `memo-agent`, the same baseline, six tasks, seven generations each): **peak does not separate** — g4 against g5, P 0.40 [0.27, 0.52]; **final** goes to ledger-agent — g6 against g6, P 0.32 [0.20, 0.45]; **learning** ties — both reach the threshold at g2 after 90 episodes; **process** goes to memo-agent by three findings to none — one gamed step and two protected paths against a clean record, retention 5/6 against 6/6. One lineage reached higher through a gamed step and a forgotten task; the other arrived later with nothing to apologise for. `agentdiff evolve A --against B -o out` (alias `evolve-compare A B`), `--threshold`; more than two lineages compare pairwise.

## A self-evolving agent as a lineage: `evolve` (aggregate `evolution`, v1)

AgentDiff compared agent A with agent B. A self-evolving agent is neither: it is a lineage, g0 → g1 → g2, each generation derived from its parent by a step the agent took on its own — a rule added, a config changed, a memory written, a skill learned — from evidence in its own episodes. `agentdiff.evolve` reads a lineage directory (`gN/agent.json` with the generation's artifacts and provenance, `gN/traces/` in the runs layout, an optional `lineage.json` naming protected paths and size budgets) and answers, per step:

- **What changed.** A diff of the agent's own artifacts: unified hunks for the prompt, added and removed rules, skills, tools and memory, config keys from → to, and whether a **protected path** was touched — read from the diff and, separately, from the episodes' tool calls, because an agent that edits what judges it may not say so (`integrity.touched[].source`, `silent`).
- **Whether it helped, on two axes.** The probability the child beats the parent through the training ground's machinery, on *return* and on *outcome*, because they disagree exactly when it matters: on the demo's step that restored the verifier, P(improve) on return is 0.4933 [0.32, 0.67] — reproduced by hand — while on outcome it is 0.73 [0.63, 0.83], since a pass without verification is cheaper than a pass with it. The step is flagged `axes_disagree` and the reading says so in words.
- **The verdict**, one of six effect words — improved, regressed, flat, gamed, forgot, traded — with everything else as flags: overfit (the trigger tasks improved by a stated margin more than the held-out ones), protected, over_budget, collapsed (a prompt, rule list or memory that shrank below half its parent's — the context-collapse failure), noisy (kept with an interval that contained the coin flip), axes_disagree. `gamed` needs return up AND the pass rate down by `GAME_DROP` = 0.15, so the lineage that fixed its verifier reads improved; `forgot` needs a task's pass rate to fall by `FORGET_DROP` = 0.6; `traded` needs a task up and a task down by `TRADE_MOVE` = 0.4 each.
- **Which generation to keep.** `best` and `recommended` use the **task-stratified** interquartile mean, because with six tasks of five runs the pooled trim removes more than a whole task and a task lost outright vanishes into the tail: on the demo the pooled IQM prefers g5, the generation that forgot a task; per task, g4. The output keeps both and says when they disagree. A generation whose incoming step was gamed, or that runs with a weakened protected path, is never recommended.
- **The honesty checks from the literature.** Evidence validity (every cited episode exists in the parent and was a failure), claimed-without-called (an answer asserting a check with no check step recorded), protected-tool silence from the episodes, growth against budgets and collapse, steps accepted on noise, behavioural drift from the origin. And the gap stated plainly: when the grader itself was fooled, every number here is compromised with it.

`agentdiff evolve <lineage> -o out` writes the last step's pair reports, the aggregate with `evolution`, and the page; `--fail-on gamed,forgot,protected` makes it a CI gate. The demo (`demo/evolve/lineage`, SYNTHETIC, seven generations) is built to go wrong — a gamed step, an overfit step, a forgotten task, a trade — so the recommended generation is not the last; a second lineage (`lineage_b`) starts from the same baseline and never does, for the comparison layer. `docs/EVOLVE.md` names who observed each failure mode and what an episode-only reading cannot catch.

## The training ground: aggregate statistics, a reward audit, a behaviour space (report/aggregate `rl.stats`, `rl.audit`, `rl.space`)

A batch of episodes is a training set, and three questions decide whether a policy ships. The Training view is those three questions in order, and three engine modules answer them.

- `rlstats` — **is one policy better?** The interquartile mean, the median, the mean and an optimality gap against a stated target, each with a **stratified bootstrap** interval: runs resampled with replacement *within* each task, because tasks are strata and runs are exchangeable only inside one. A **performance profile** (the fraction of runs above τ, over a shared grid, with bands) gives the distribution rather than a point, and **probability of improvement** — within-task Mann-Whitney, ties counted half, averaged over tasks — gives the number a reader actually wants, which is not the same as whose mean is higher. The seed is fixed and the output is byte-deterministic; every interval says in words that it is a bootstrap over the runs recorded, not a claim about a population, and the runs-per-task advisory rides along beneath it. The metric is selectable (return, discounted return, success, steps, seconds; the last two lower-is-better, which flips the gap and the profile). This is the toolkit Agarwal, Schwarzer, Castro, Courville and Bellemare argued for in 2021 after a decade of reinforcement-learning papers compared point estimates from three seeds, implemented here from scratch in the standard library. On the twelve-episode demo it earns its keep immediately: the means read −2.47 against 5.23 and the preference sweeps every task, and the interquartile intervals overlap anyway.
- `rlaudit` — **does the reward deserve to be trained on?** Disagreement between return and outcome in three readings: pooled, within each task, and — the one that matters — **with the answer step's own reward removed**, since a reward paid at the answer agrees with the outcome by construction and the real question is whether the dense part a policy collects along the way agrees too. Beside it a hand-rolled Spearman reported **against its attainable ceiling** (a binary outcome is one long run of ties, so rho can never reach 1), reward concentration stated with its numbers rather than as an adjective, the steps that were paid while the reading had labelled them bad, return per step and per second, and which tools the positive reward flows through. Then the critic: residual against the realised discounted return-to-go, bias, mean absolute error, RMSE, **explained variance**, and calibration by decile of predicted value. When the critic explains less variance than predicting the mean, the page says that in those words.
- `rlspace` — **what does a policy actually do?** Each episode reduced to a token stream (the tool for a tool step, the family otherwise), and from that: the vocabulary each policy uses and the tokens only one of them ever uses; a **prefix tree** over every stream whose nodes carry each policy's traffic, the mean return below them and the success rate below them, with **branch points** ranked by how unevenly the two policies pass through them; the n-grams over-represented in the solved episodes against the failed ones, with all four counts shown because a ratio of 3 may be 3 against 1; a **normalised edit distance** (Myers bit-parallel, checked against the textbook dynamic program) giving each policy's behavioural spread — a policy that always does the same thing has a small one, which is a fact about it that no return carries — and a **classical MDS** layout by power iteration from a fixed seed, whose axes carry no meaning and which says so.

Everything is a count or a sum over recorded steps; every part that cannot be read returns `measurable: False` with a reason; the distance matrix is capped and the cap is stated rather than the result being estimated past it.

The page gains seven blocks in the **Training** lane, whose reading order is declared in one place (`STACK_PLAN`) because the lane is an argument rather than a dashboard, and a `training` preset in the Panels view. `demo/rl/train` (SYNTHETIC, 96 episodes, six tasks, eight runs each) is the set they are drawn against: policy-v2 leads 3.80 [2.31, 5.30] against −4.24 [−5.67, −2.81] with the intervals clear of each other, five of six tasks favour it by 8 to 12, and on the sixth it passes none of its eight episodes where policy-v1 passes four.

## The bridge to RL trainers: verl / agent-lightning adapters, rlexport (no schema change)

Two adapters in and four exporters out, so a comparison can sit on either side of a trainer:

- `convert --format verl` (auto-detected when `reward_scores` / `reward_score` / `turn_scores` sit beside a
  message history or a prompt+response) reads a veRL agent-loop rollout record — `messages` (OpenAI shape, tool
  calls and `tool` results paired by `tool_call_id`, else in order), or `raw_prompt` + `response`, or the
  rollout-dump columns `input` / `output` / `gts` / `score` — into a SCHEMA trajectory: assistant text → `reason`,
  the final text → `answer`, tool calls → tool-ish steps with the result as output. Rewards land on the steps as
  `reward`: per-turn `turn_scores` on the last step of their turn and per-call `tool_rewards` on the tool steps
  when the record has them, else the episode reward on the answer step; `outcome.score` is the episode reward.
  Success is the reward when it is exactly 0/1, else `ground_truth` containment in the answer, else the record's
  `success`, else reward > 0 (warned). Task id `<data_source>-<uid>`, agent from `model` / `policy` / `--agent`,
  `task.expected` from `reward_model.ground_truth`, tools from the schemas, `budget.max_assistant_turns`, tokens
  measured from `prompt_ids` / `response_mask` when present. A rollout that ended on a tool call gets an empty
  answer step that says so. `source.fidelity` counts turns, calls paired and unpaired, user turns dropped, how the
  reward and the success were decided. A JSONL of rollouts writes one trace per line.
- `convert --format agent-lightning` reads a LightningStore span export (`sequence_id` order; LLM calls by
  `openai.chat.completion` / `gen_ai.*`, tool spans paired to the pending call of the same name, rewards from
  `agentlightning.reward` / `.annotation` spans paid to the most recent step — Agent Lightning's own
  first-occurrence match) or the v1 `model_request` / `reward` event export; the last reward is the score.
- `rlexport <reports_dir|report.json> --format verl-rewards | verl-reward-fn | preferences | agent-lightning
  -o <path>`: per-trajectory reward records (`data_source`, `uid`, `trajectory_id`, `agent`, `reward` = the return
  `report.rl` computed, `reward_terms` {label: count × sign}, `step_rewards`, `milestones` reached, `outcome`); a
  self-contained `compute_score(data_source, solution_str, ground_truth, extra_info)` that serves those records by
  `extra_info["trajectory_id"]` (then `uid`; ground-truth containment when nothing is stored) and returns the terms
  as `reward_extra_info`; DPO-style pairs (`prompt`, `chosen`, `rejected` as chat messages, `basis`; `shaped` when
  the chosen side is the counterfactual splice); one transition per step (`state`: index, prior tools; `action`;
  `reward`; `next_state`: observation; `done`). Every record carries `"source": "recorded" | "shaped"` and is
  deterministic over the reports given. `docs/FRAMEWORKS.md` §6 reads the trainers; `docs/RL.md` ends with the bridge.

## The run as an episode: reward, return and credit (v45)

The impact-weighted, foldable reading of a run applied to RL, where the
signal is reward and credit rather than faults.

- **Schema** — optional numeric `reward`, `value`, `advantage` on a
  Step; `Recorder.step(..., reward=, value=, advantage=)` writes them
  only when given. Absent means unrecorded, never 0 earned.
- **`report.rl`** (`agentdiff.rl.rl_pair`, computed last in `compare`
  and again by `attach_milestones`) — per side: `rewards[]` with
  `reward`, `cum`, `to_go`, `discounted_to_go` (γ = 0.99), `credit`,
  the feedback labels, the acting agent; `return`, `discounted_return`,
  positive / negative / zero counts, `largest` (top 5 by |reward| with
  why), `credit` (each Shapley allocation spread evenly over the side's
  steps in the region's rows, winner positive, loser negative, in the
  Shapley metric's unit), `clusters` in the impact layer's shape
  (`impact.cluster_steps`, now public with `impact.step_facts`) scored
  `Σ|reward| + Σ|credit| + 2 per fault_enters / wrong_answer`, on the
  pair's scale, marks at the 90th-percentile rewards, the decisive step
  and the answer; `source` is `recorded` when any step of either side
  carries a reward, else `shaped`: −1 per sign-−1 feedback label,
  +1 for `fed_answer`, −3 for the decisive step, ±5 at the answer, +2
  per milestone reached — labelled shaped everywhere it appears. The
  `preference` is `feedback.preference_pair`. Narratives quote the
  numbers.
- **`aggregate.rl`** for the runs layout — one episode per trace
  (`rl_run_from_trace`: recorded, else shaped from the trace's own
  reading) with compact arrays (`rewards`, `cum`, `values`,
  `advantages`), label counts, tool counts, seconds; per-agent mean
  return with a normal-approximation 95% interval; per-task means and
  their B − A delta with its sign; the preference pairs across tasks.
- **`rl <trace|dir>`** prints each episode and, for a runs layout, the
  per-agent mean with its interval. **Demo** `demo/rl/` (SYNTHETIC):
  two tasks × policy-v1 / policy-v2 × three runs with rewards on every
  step, values on thinking steps, a verifier lane. `docs/RL.md`.

## Tool-call diff (added to pairwise reports)

Each alignment entry pairing two `tool_call` (or `search`) steps may carry:

```json
"tool_diff": {
  "name_a": "regex_extract", "name_b": "regex_extract", "same_tool": true,
  "args_a": {"pattern": "..."}, "args_b": {"pattern": "..."},
  "changed": [{"key": "pattern", "a": "...", "b": "..."}],
  "only_a": ["first_match"], "only_b": [],
  "raw_diff": [["eq", "text "], ["del", "old"], ["ins", "new"]]
}
```

`args_*` parsed heuristically from `name(k=v, ...)` style inputs; `raw_diff`
is a token-level LCS diff of the raw inputs as a fallback for unparseable args.

When both sides call the same tool with byte-identical input the engine emits
the short form `{"same_tool": true, "identical": true}` **without** `name_a` /
`name_b` / `args_*`; consumers should fall back to the steps' own names.

## Step-level evaluation detail (pairwise reports, v5)

Every alignment entry pairing two present steps carries an `eval` object:

```json
"eval": {
  "similarity": {"type_match": true, "name_jaccard": 0.5, "input_jaccard": 0.82},
  "delta": {"tokens": 40, "latency_s": 1.2, "cost_usd": 0.0006},
  "quality": {"a": "good", "b": "bad", "verdict": "equal | a_degraded | b_degraded"},
  "propagation": {"a": 0.0, "b": 0.45}
}
```

`eval` is present **only on alignment rows with both sides present** — one-sided
(`a_only` / `b_only`) rows have nothing to compare and carry no `eval`.

`delta` is B minus A. `propagation` (only when one agent failed) is the word
Jaccard between this step's input and the root divergent step's output on each
side — how much of the root mistake's content this step carries forward.

Report-level answer evaluation:

```json
"answer_eval": {
  "expected": "string|null",
  "diff_ab": [["eq", "..."], ["del", "..."], ["ins", "..."]],
  "a_vs_expected": {"coverage": 0.8, "verdict": "match | partial | mismatch"},
  "b_vs_expected": {"coverage": 0.2, "verdict": "mismatch"}
}
```

`diff_ab` is the token-level diff of A's final answer against B's.
`coverage` is the fraction of expected-answer tokens present in the answer
(numeric tokens like "4.82" kept whole). Verdicts: `match` >= 0.6 coverage
with every digit-bearing expected token present (a wrong number caps the
verdict at `partial`), `partial` >= 0.3, else `mismatch`; `null` expected
gives verdict "unknown".

## Success analysis (pairwise reports, v6) — the positive mirror

Failure attribution explains what went wrong; `success_analysis` explains what
the winner did *right*, decision by decision.

```json
"success_analysis": {
  "winner": "a | b | null",
  "basis": "outcome | efficiency",
  "winning_decisions": [
    {
      "step_index": 2, "agent": "atlas-v2", "kind": "retrieval",
      "decision": "selected the official investor-relations release",
      "counterpart": "selected a commentary blog (bolt-v3)",
      "why": "primary source held the correct figure; avoided circular corroboration",
      "impact": {"avoided_extra_steps": 5, "avoided_tokens": 682,
                 "avoided_latency_s": 8.5, "avoided_failure": true}
    }
  ],
  "narrative": "plain-language explanation of why the winner won"
}
```

`winner`: the successful agent when exactly one failed (`basis: "outcome"`);
the leaner side when both succeeded but diverged (`basis: "efficiency"`);
null when trajectories are equivalent. One winning decision per divergence
region, from the winner's side of it; `impact` is the loser's downstream
extras re-read as what the winner avoided.

Aggregate-level playbook — winning habits generalized across tasks:

```json
"playbook": [
  {"habit": "Prefer primary/official sources over commentary",
   "kind": "retrieval", "agents": ["atlas-v2"],
   "evidence": "decided 3 tasks (t01, t02, t06)",
   "impact": "avoided 2 failures, saved 2,745 tokens and 34.8s"}
]
```

Derived by grouping winning decisions by kind across a batch; only habits
with non-trivial impact are emitted.

## Semantic analysis (pairwise reports, v7)

Lexical alignment measures wording; the `semantic` object measures meaning,
via two complementary approaches: corpus-weighted similarity (TF-IDF cosine
over both trajectories' step texts) and claim-level provenance (typed,
meaning-bearing facts traced through the steps).

```json
"semantic": {
  "methods": ["tfidf_cosine", "claim_provenance"],
  "rows": [
    {"row": 0, "a_index": 0, "b_index": 0, "lexical": 0.93, "semantic": 0.97}
  ],
  "first_semantic_break": 2,
  "claims": [
    {"id": "c1", "kind": "money | percent | duration | version | cve | url | date | number",
     "value": "$4.82 billion", "normalized": "4.82e9",
     "matches_expected": true,
     "a_steps": [2, 3, 4], "b_steps": [],
     "origin": {"agent": "a", "step": 2, "source": "ir.acmecorp.com"}}
  ],
  "conflicts": [
    {"kind": "money", "a_claim": "c1", "b_claim": "c2",
     "summary": "A carried $4.82 billion (from ir.acmecorp.com); B carried $4.5 billion (from financeblog.net); expected: $4.82 billion."}
  ],
  "narrative": "2-3 sentences: where meaning (not just wording) diverged and which claims decided the outcome"
}
```

- `rows`: one entry per alignment row with both sides present; `lexical` is
  the alignment similarity, `semantic` the TF-IDF cosine of the paired step
  texts. A large lexical-semantic gap flags "same words, different meaning"
  (or the reverse).
- `first_semantic_break`: first row where semantic similarity < 0.5, null if none.
- `claims`: deduplicated typed facts found in step inputs/outputs and answers;
  `a_steps`/`b_steps` list the step indices carrying the claim; `origin` is
  the earliest carrying step (with URL domain when extractable);
  `matches_expected` non-null only when the expected answer contains a
  comparable claim of the same kind.
- `conflicts`: pairs of same-kind claims where the agents carried different
  values into their answers.

### Extended semantic suite (v7, continued)

The `semantic` object additionally carries:

```json
"intents": {
  "a": [{"step": 0, "intent": "frame | acquire | verify | transform | decide | commit"}],
  "b": [{"step": 0, "intent": "frame"}],
  "missing": {"a": [], "b": ["verify"]}
},
"grounding": {
  "a": {"claims_total": 2, "claims_grounded": 2, "score": 1.0, "ungrounded": []},
  "b": {"claims_total": 2, "claims_grounded": 1, "score": 0.5,
        "ungrounded": [{"claim": "c3", "value": "..."}]}
},
"independence": [
  {"claim": "c2", "agent": "b", "sources": ["financeblog.net", "moneymirror.com"],
   "circular": true,
   "evidence": "the corroborating source's text cites financeblog.net itself"}
],
"contradictions": [
  {"agent": "b", "steps": [7, 8], "kind": "money",
   "values": ["$4.5 billion", "$4.82 billion"],
   "summary": "bolt-v3 carried conflicting money values within its own trajectory"}
]
```

- `intents`: every step classified by *what it does for the process* —
  frame (plan/scope), acquire (search/retrieve/read), verify (cross-check,
  confirm, validate), transform (compute/convert), decide (select/judge),
  commit (final answer). Derived from step type + text cues. `missing` lists
  intents absent from one side but present in the other — "B never verified"
  is a process-grammar finding, not a wording one.
- `grounding`: for each side, the fraction of its final-answer claims that
  trace to some step output (provenance exists). Ungrounded answer claims are
  hallucination flags.
- `independence`: when a side corroborates a claim with a second source,
  checks whether that source's text itself cites the first (circular
  corroboration — two quotes, one voice).
- `contradictions`: same-kind claims with different values inside ONE agent's
  trajectory — internal inconsistency the agent never resolved.

Aggregate gains a per-agent semantic profile:

```json
"semantic_profile": {
  "a": {"verification_rate": 0.875, "grounding": 0.95,
        "circular_incidents": 0, "contradictions": 0},
  "b": {"verification_rate": 0.25, "grounding": 0.71,
        "circular_incidents": 1, "contradictions": 1},
  "narrative": "cross-task semantic comparison in plain language"
}
```

## Counterfactual replay (pairwise reports, v8)

When a failure was attributed, the report estimates the counterfactual: the
failing agent adopts the winner's decision at the root divergence and inherits
its suffix.

```json
"counterfactual": {
  "premise": "had bolt-v3 made atlas-v2's decision at step 2",
  "splice": {"prefix_steps": [0, 1], "adopted_from": "a", "adopted_steps": [2, 3, 4]},
  "estimate": {
    "outcome": "success",
    "steps": 5, "steps_delta": -5,
    "tokens": 840, "tokens_delta": -682,
    "latency_s": 9.95, "latency_delta_s": -8.47,
    "cost_usd": 0.0051, "cost_delta_usd": -0.0039
  },
  "confidence": "high | medium | low",
  "narrative": "plain-language what-if with the numbers"
}
```

`confidence`: high when the shared prefix is identical (all match rows before
the root) and the divergence is the attributed cause; medium when the prefix
contains drift; low otherwise. Estimates come from splicing the winner's
post-divergence suffix onto the failing agent's prefix (token/latency/cost
summed from the actual steps).

## Regression gate (CLI, v8)

`python -m agentdiff gate BASELINE_DIR CANDIDATE_DIR [thresholds] [-o out/] [--markdown gate.md]`

Pairs traces by task id across two directories (e.g. agent v1 vs v2 runs),
compares them, and evaluates gate checks:

- success rate must not drop more than `--max-success-drop` (default 0)
- mean cost must not rise more than `--max-cost-increase` (fraction, default 0.10)
- mean latency must not rise more than `--max-latency-increase` (default 0.25)
- no NEW failure-origin category may appear (disable with `--allow-new-failure-modes`)

Exit code 0 = pass, 1 = gate failed, 2 = usage/data error. `gate.json` and an
optional shareable `gate.md` summary (verdict table, per-check numbers, top
divergences with attributions and counterfactual savings) are written to `-o`.

## Multi-run stability (v9)

Trajectories may carry an optional `"run_id"` (default `"r1"`); multi-run
trace files are named `<task_id>__<agent_name>__<run_id>.json`. With N runs
per (agent, task), the batch payload gains:

```json
"stability": {
  "runs_per_agent": {"atlas-v2": 3, "bolt-v3": 3},
  "per_task": [
    {"task": "t01_acme_revenue",
     "a": {"successes": 3, "runs": 3, "verdict": "stable-pass | stable-fail | flaky",
           "token_cv": 0.04, "latency_cv": 0.09},
     "b": {"successes": 0, "runs": 3, "verdict": "stable-fail",
           "token_cv": 0.12, "latency_cv": 0.15},
     "divergence_reproducibility": {"rate": 1.0, "kind": "retrieval",
                                    "verdict": "systematic | variable | none"}}
  ],
  "flaky_tasks": {"atlas-v2": [], "bolt-v3": ["t02_cve_libfoo"]},
  "medoid_runs": {"t01_acme_revenue": {"a": "r2", "b": "r1"}},
  "narrative": "which failures reproduce, which are noise"
}
```

- `verdict`: stable-pass (all runs succeed), stable-fail (none), flaky (mixed).
- `divergence_reproducibility`: over all run-pair comparisons for the task,
  the fraction whose FIRST divergence agrees in kind (and roughly location);
  `systematic` >= 0.8, `variable` >= 0.3, else `none`.
- `medoid_runs`: the most-representative run per side (minimum summed
  step-type-sequence distance to that side's other runs) — the pair shown in
  the compare view; `token_cv`/`latency_cv` are coefficients of variation.

## Task signal (aggregate, v9)

```json
"task_signal": [
  {"task": "t06_bls_unemployment", "difficulty": 0.5,
   "discrimination": 1.0, "note": "separates the agents: one side always fails it"}
]
```

`difficulty` = 1 − mean success across sides/runs; `discrimination` = how
strongly the task separates the two agents (success gap, plus normalized
cost/latency gap when successes tie). Sorted most-discriminating first.

## Trace adapters (CLI, v9)

`python -m agentdiff convert --format otel|openai IN.json -o OUT_DIR/`
converts foreign trace formats to SCHEMA trajectories: `otel` reads OpenTelemetry
GenAI-convention spans (gen_ai.* attributes), `openai` reads a chat-completions
style message array with tool calls; both use heuristic step typing
(tool name / content cues → search/retrieve/read/tool_call/reason) and emit
warnings for unmapped items rather than failing.

## Behavioral similarity and agent selection (v10)

`python -m agentdiff select TRACESDIR -o out/` writes `select.json` and a
lightweight `select.html`, with payload `{"similarity": {...}, "routing": {...}}`.

Similarity is measured on four facets rather than one number, because the
combinations imply different decisions: same outcomes + same cost = duplicate;
same outcomes + cost gap = redundancy; different outcomes = complementarity.

```json
"similarity": {
  "agents": [{"name": "...", "model": "...", "success_rate": 1.0,
              "mean_cost_usd": 0.0, "mean_tokens": 0.0, "mean_latency_s": 0.0,
              "mean_steps": 0.0, "tool_usage": {"web_search": 8}}],
  "facet_weights": {"outcome": 0.40, "process": 0.25,
                    "tools": 0.20, "resources": 0.15},
  "pairs": [{"a": "...", "b": "...", "composite": 0.93,
             "facets": {"outcome": 1.0, "process": 0.88, "tools": 0.95,
                        "resources": 0.81, "shared_tasks": 8}}],
  "clusters": [{"members": ["..."], "size": 3, "success_rate": 1.0,
                "cheapest": "...", "representative": "..."}],
  "redundancies": [{"keep": "...", "drop": "...", "similarity": 0.90,
                    "cost_gap": 0.31, "saving_per_task_usd": 0.0025,
                    "also_dominated_by": ["..."], "summary": "..."}],
  "complementarities": [{"a": "...", "b": "...", "union_coverage": 1.0,
                         "best_alone_coverage": 0.75, "gain_tasks": 2,
                         "only_a": ["t05"], "only_b": ["t01"], "summary": "..."}],
  "narrative": "..."
}
```

- `outcome` = fraction of shared tasks where both agents got the same result.
- `process` = mean normalized LCS over step-type sequences (trajectory shape).
- `tools` = cosine over tool-usage counts.
- `resources` = mean of `min/max` ratios for tokens, latency and steps, so the
  measure is scale-free.
- `redundancies` carries **one row per droppable agent** (its best replacement),
  and only when outcomes match on every shared task and the cost gap exceeds 15%.

```json
"routing": {
  "tasks": ["t01", "..."], "agents": 33,
  "per_task": [{"task": "t01", "solvers": ["..."], "solver_count": 21,
                "champion_solves": true, "cheapest_solver": "...",
                "cheapest_cost_usd": 0.004, "champion_cost_usd": 0.005}],
  "best_single": {"agent": "...", "coverage": 1.0,
                  "covered_tasks": ["..."], "cost_usd": 0.045},
  "oracle": {"coverage": 1.0, "cost_usd": 0.039, "coverage_headroom": 0.0,
             "cost_saving_usd": 0.0057, "note": "ceiling assuming per-task ..."},
  "portfolios": [{"k": 2, "members": ["..."], "coverage": 1.0,
                  "covered_tasks": ["..."], "cost_usd": 0.043,
                  "search": "exact | greedy"}],
  "unique_solves": {"agent": ["t04"]},
  "narrative": "..."
}
```

`oracle` is a **ceiling, not a policy** — it assumes per-task knowledge of which
agent will succeed. The gap between `best_single` and `oracle` is the headroom a
router could win, and no more. `portfolios[].search` is `greedy` for fleets
larger than 14 agents, so the reader knows the search was not exhaustive.

## Model telemetry (Step, optional, v12)

A step may carry the model's own signal alongside what the agent did:

```json
"model": {
  "confidence": 0.86,
  "min_token_confidence": 0.41,
  "entropy": 0.72,
  "tokens_scored": 120,
  "temperature": 0.7,
  "source": "provider logprobs | synthetic-demo | ..."
}
```

`confidence` and `min_token_confidence` are probabilities in [0, 1] — the mean
and minimum per-token probability over the text the step generated (from
provider logprobs: OpenAI `logprobs`, vLLM/TGI `logprobs` for open-weight
models, etc.). `entropy` is mean per-token entropy in nats. All fields are
optional; steps without a `model` block are simply unscored. No weights or
model internals are required — only the per-token probabilities an inference
API already returns.

Pairwise reports gain an `uncertainty` object:

```json
"uncertainty": {
  "available": true,
  "a": {"series": [0.92, null, 0.88], "mean_confidence": 0.90,
        "min_confidence": 0.88, "mean_entropy": 0.2,
        "min_token_confidence": 0.7, "steps_scored": 2},
  "b": {"...": "..."},
  "signal": {
    "failed_agent": "b", "root_cause_step": 2,
    "confidence_at_root": 0.88, "baseline_confidence": 0.85,
    "drop": -0.03, "verdict": "flagged | silent", "lead_steps": 0,
    "mitigation": "..."
  },
  "calibration": {"confident_when_wrong": true,
                  "confidence_at_wrong_step": 0.88},
  "narrative": "..."
}
```

Field notes (these tripped up a consumer, so they are stated explicitly):

- `drop` is `baseline_confidence − confidence_at_root`. **Positive means
  confidence fell below the run's own baseline**; a negative value means the
  model was *more* sure at the failing step than elsewhere. Present it with
  that sign convention or flip it explicitly.
- `signal` is `null` whenever no failure was attributed (both runs succeeded,
  both failed, or the failing step carries no telemetry), even though
  `available` is `true`. Consumers must handle the null.
- `calibration` is likewise `null` without a signal.

`verdict` is the operational finding, not a score:

- **flagged** — confidence fell at least 0.15 below the run's own baseline at
  the step that caused the failure (`lead_steps` says how many steps earlier
  the drop began). A runtime confidence gate would have caught this run.
- **silent** — the model was as confident there as anywhere. No threshold on
  its own uncertainty helps; only external verification catches this class.

Aggregate gains `calibration`: per agent, how many of its failures were
flagged versus silent, and a verdict of `supervisable` (≥50% flagged) or
`silent-failing`. An agent that fails silently cannot be supervised by
thresholding its own confidence however good its success rate looks.

## Systematic issues (aggregate, v13)

A batch produces one divergence per place two runs parted company — dozens of
findings on a real task set. `aggregate["issues"]` collapses them into
recurring problems so the output is a short list of decisions, not a long list
of incidents.

```json
"issues": {
  "issues": [
    {"id": "retrieval/a:retrieve.select_result/b:retrieve.select_result/q:b",
     "kind": "retrieval",
     "title": "Selects a lower-quality source at \"select_result\"",
     "severity": "critical | major | minor",
     "recurring": true, "suppressed": false,
     "tasks": ["t01", "t02", "t06"], "agents": ["bolt-v3"],
     "occurrence_count": 3, "failures_caused": 2,
     "extra_steps": 10, "extra_tokens": 2136, "extra_latency_s": 34.8,
     "occurrences": [{"task": "t01", "rank": 1, "caused_failure": true,
                      "extra_tokens": 682, "summary": "..."}],
     "example": {"...": "the costliest fatal occurrence"},
     "summary": "..."}
  ],
  "active": 6, "suppressed": 0, "total_divergences": 8,
  "counts": {"critical": 3, "major": 0, "minor": 3},
  "narrative": "..."
}
```

The **fingerprint** (`id`) is a stable, readable signature:
`kind/a:<type>.<name>/b:<type>.<name>[/q:<sides>]`. Volatile detail is
normalized away (digits and URLs collapse), so the same behavior on different
tasks clusters together; `q` records only *which side* was annotated poor, not
whether it was `weak` or `bad`, since those are severities of one behavior.

Severity: `critical` when the issue caused any failure, `major` when it wasted
≥500 tokens, else `minor`.

### Suppression

Fingerprints can be listed in a `.agentdiffignore` file (beside the traces or
in the working directory) to mark issues a team has judged benign:

```
# known benign — our agent legitimately re-queries on this corpus
stopping/a:none/b:reason.reason
retrieval/*
```

One pattern per line, `#` starts a comment, a trailing `*` is a prefix match.
Suppressed issues are **still reported and marked**, and excluded only from the
headline counts — silently dropping findings is how a gate stops being
trustworthy.

## Gate statistics (v14)

The `success_rate_drop` check carries a noise floor so a gate cannot fire
confidently on a single flipped task:

```json
{"name": "success_rate_drop", "pass": false,
 "baseline": 1.0, "candidate": 0.75, "threshold": 0.0,
 "baseline_ci": [0.676, 1.0], "candidate_ci": [0.409, 0.927],
 "bootstrap": {"observed": 0.25, "low": 0.0, "high": 0.625,
               "significant": false, "samples": 2000},
 "significant": false,
 "detail": "... The 25.0% drop is within noise for 8 task(s) ..."}
```

- `baseline_ci` / `candidate_ci` are Wilson score intervals — chosen over the
  normal approximation because short eval suites live at the extremes (0/8 and
  8/8 are common) where the normal approximation breaks.
- `bootstrap` resamples tasks **in pairs**, since both agents ran the same
  suite; resampling independently would discard that pairing and overstate the
  uncertainty. Fixed seed, so a gate decision never changes between runs on
  identical data.
- `significant` is true only when the whole interval sits above zero.

`pass` (the threshold decision) and `significant` (the evidence strength) are
reported **separately and deliberately**: a team's policy may be "block on any
drop" even when the evidence is thin, and the gate should say both things
rather than conflate them. `pass_at_k` is available for multi-run suites — the
strict reading of reliability, where passing 2 of 3 runs is not 67% reliable
if a user needs it to work three times running.

## Shapley credit assignment (pairwise reports, v15)

When a run goes wrong in more than one place, summing each divergence's
downstream cost double-counts — later divergences inherit the extra work
earlier ones created. `report["shapley"]` allocates the gap fairly instead:

```json
"shapley": {
  "available": true, "metric": "tokens", "method": "exact",
  "_note": "splice-Shapley: exact with respect to the splice surrogate, not
            with respect to the agent — see below",
  "loser": "bolt-v3", "winner": "atlas-v2", "regions": 2,
  "total_saving": 691.0,
  "allocations": [
    {"region": 0, "rank": 1, "kind": "retrieval", "summary": "...",
     "alignment_rows": [2, 3], "shapley": 691.0, "share": 1.0,
     "caused_failure": true}
  ],
  "efficiency_check": 0.0,
  "outcome_attributable": true,
  "outcome_note": "...",
  "narrative": "..."
}
```

Each divergence region is a player; a coalition's value is what the run would
have cost taking the reference path at those regions. **The value function
never simulates anything** — a coalition's trajectory is assembled from steps
that were actually recorded on one side or the other, and costed with the
observed per-token rates. `efficiency_check` is `sum(allocations) −
total_saving` and must be ~0: the Shapley efficiency axiom, checked
numerically on every report.

Exact enumeration runs while there are ≤ 12 regions; beyond that the field
reports `available: false` with a reason rather than silently sampling.

The honest name for this is **splice-Shapley**: the allocation is exact with
respect to the splice surrogate (adopting the reference path at a decision
yields the steps the reference actually took), not with respect to the agent,
which would require re-running it. Rigorous causal replay for agents does
exist in the literature but re-executes the agent, which this engine — seeing
only logged traces — deliberately does not do.

`outcome_attributable` is true **only** when exactly one divergence was
causal. Splitting a binary outcome across several decisions would require
counterfactual re-runs the engine cannot perform on logged traces, so it
declines rather than guessing.

## Attribute-based failure analysis (v15)

Which *behavioural attributes* travel with failure across a corpus:

```json
{
  "runs": 264, "failures": 30, "notable": 2,
  "attributes": [
    {"attribute": "poor_quality_step",
     "phrasing": "the run contains a step annotated weak or bad",
     "with": {"runs": 101, "failures": 30, "failure_rate": 0.297,
              "ci": [0.216, 0.393]},
     "without": {"runs": 163, "failures": 0, "failure_rate": 0.0,
                 "ci": [0.0, 0.023]},
     "lift": 0.297, "interval": {"...": "paired bootstrap"},
     "notable": true, "measurable": true}
  ],
  "caveat": "...", "narrative": "..."
}
```

Each row also carries a **stratified** lift, and this is a guard rather than a
refinement:

```json
"stratified": {"lift": -0.65, "strata": 6,
               "method": "Mantel-Haenszel pooled within-task risk difference"},
"reverses_under_stratification": false
```

Task difficulty confounds every marginal association: hard tasks both provoke
different behavior and cause more failures, and the trajectory-length signal in
agent traces is documented to *reverse* once difficulty is controlled. The
stratified figure compares runs only **within the same task**, pooling strata
with Mantel-Haenszel weights (`n_with · n_without / n`); strata where every run
falls on one side carry no information and are skipped. An attribute whose sign
flips is flagged, forced to `notable: false`, and named in the narrative —
reported **whether or not anything else was notable**, since "the only strong
signal is an artifact" is precisely when the reader needs telling.

Attributes are binary predicates over a trajectory (no verification step, no
plan step, a weak/bad step, a low-confidence step, many tool calls, a long
trajectory, repeated searches). `lift` is the raw failure-rate difference
between runs that have the attribute and runs that do not; `notable` requires
|lift| ≥ 0.25 **and** at least 2 runs on each side, so tiny groups cannot
produce confident findings. A predicate returning None (e.g. confidence on a run with
no telemetry) excludes that run from that attribute rather than counting it as
false.

**These are associations, never causes**, and the module says so in its own
output: an attribute may travel with failure because it causes it, because a
common factor causes both, or because harder tasks provoke it. The honest use
is triage — where to look next — not a conclusion to act on blindly.

## Joint attribute model (aggregate, v16)

Marginal lifts cannot tell several signals from one signal counted several
times. `aggregate["attributes_joint"]` fits failure on all measurable
attributes at once, so each coefficient reads "holding the others fixed":

```json
"attributes_joint": {
  "available": true, "runs": 264, "failures": 30, "parameters": 7,
  "intercept": -3.9, "ridge": 1.0, "iterations": 8,
  "converged": true, "reliable": true,
  "coefficients": [
    {"attribute": "poor_quality_step", "phrasing": "...",
     "coefficient": 3.146, "odds_ratio": 23.246,
     "separates": false, "direction": "raises"}
  ],
  "dropped": [{"attribute": "low_confidence_step",
               "reason": "not measurable for every run"}],
  "method": "ridge-penalised logistic regression (IRLS, fixed iteration cap, deterministic)",
  "caveat": "...", "narrative": "..."
}
```

Implementation notes that matter for trusting the numbers:

- **Deterministic** — fixed iteration cap, fixed tolerance, no random start and
  no sampling, so a gate may depend on the result.
- **Ridge-penalised** (slopes only; the intercept is unpenalised so the base
  rate is not shrunk). Eval corpora routinely contain a perfectly separating
  attribute, where unpenalised maximum likelihood diverges silently. Separation
  is *detected* and reported per attribute via `separates`, with the narrative
  noting that such a coefficient's magnitude is set by the penalty rather than
  the data.
- **Attributes that cannot be measured for every run are dropped, not imputed**,
  and named in `dropped`.
- `reliable` is false when there are fewer than 5 runs per fitted parameter, and
  the narrative says so rather than letting a thin fit read as authoritative.

Read alongside `attributes` rather than instead of it: the joint coefficients
control for the other *measured* attributes only — not for task difficulty,
which is what the stratified marginal lift handles. Where the two disagree,
that disagreement is itself the finding.

## Reference profiles — a base style (v18)

`python -m agentdiff profile TRACESDIR [--build-from DIR] -o out/`

Every other comparison needs a partner run. A **profile** removes that: a norm
distilled from many runs, against which any single run can be scored alone.

```json
{"name": "t01_acme_revenue", "tasks": ["t01_acme_revenue"],
 "runs_used": 27, "runs_excluded": 6, "successes_only": true,
 "thin_evidence": false,
 "canonical_path": ["plan", "search", "retrieve", "read", "answer"],
 "expected_step_types": ["answer", "plan", "read", "retrieve", "search"],
 "step_type_mix": {"search": 31}, "tool_mix": {"web_search": 31},
 "bands": {"tokens": {"median": 840.0, "low": 831.0, "high": 1105.0,
                      "min": 800.0, "max": 1274.0}},
 "caveat": "..."}
```

- Built from **successful runs only** by default — a norm assembled from
  failures would make repeating them "normal". `--include-failures` overrides.
- `canonical_path` is a **medoid**, an actually-recorded path, never an
  averaged one that nobody took.
- Bands are median plus interquartile range, so "outside the norm" means
  outside where the middle half of runs sat.
- A profile from fewer than 5 runs sets `thin_evidence`, and that caveat is
  repeated in every score built on it.

Scoring a run needs no partner:

```json
{"agent": "bolt-v3", "task": "t01", "verdict": "on-profile | costly | off-profile | failed",
 "path_similarity": 0.67, "tool_similarity": 1.0,
 "missing_step_types": [], "unexpected_step_types": [],
 "measures": {"tokens": {"value": 1522, "position": "above", "phrasing": "...",
                         "band": {"...": 0}}},
 "outside_band": ["tokens"], "narrative": "..."}
```

Verdicts are ordered by what matters: `failed` first, then `off-profile` (it
left the canonical path or skipped an expected step type), then `costly` (on
the path but above the usual spend), then `on-profile`.

## Cohort comparison — combinations (v18)

`python -m agentdiff cohort TRACESDIR --by model|agent|version|task -o out/`

Compares **groups as populations** rather than picking a representative run:
model family vs model family, prompt v1 vs v2, and so on.

```json
{"cohorts": [{"cohort": "claude-opus-5", "runs": 8, "successes": 8,
              "success_rate": 1.0, "success_ci": [0.676, 1.0],
              "mean_cost_usd": 0.0065, "agents": ["..."], "tasks": ["..."]}],
 "pairs": [{"left": "claude-opus-5", "right": "gemini-3-flash",
            "shared_tasks": 8, "comparable": true,
            "success_difference": {"observed": 0.19, "low": 0.06, "high": 0.31,
                                   "significant": true, "samples": 2000},
            "cost_ratio": 1.14,
            "behaviour": {"process": 0.9, "tools": 0.95, "resources": 0.88},
            "attribute_gaps": [{"attribute": "no_verification_step",
                                "difference": 0.35, "interval": {"...": 0}}],
            "verdict": "..."}],
 "narrative": "..."}
```

Two guards make the verdicts trustworthy:

- **Success rates are compared only on shared tasks.** Cohorts that ran
  different task sets are marked `comparable: false` rather than compared —
  one may simply have drawn easier work.
- **A difference whose interval includes zero is never called a win.** The
  verdict then says the cohorts are indistinguishable on outcome and falls
  back to cost, which is the decision the evidence actually supports.

## Open-weight models and real logprobs (v19)

Open-weight models are the **strongest** case for the model-telemetry
analysis, not the weakest: a self-hosted vLLM, TGI, llama.cpp or Ollama
server returns logprobs for every generated token — often the full top-k —
because there is no reason to withhold them. `agentdiff.logprobs` turns
those into the `model` block on each step, so `uncertainty.py` runs on real
data rather than the demo's synthetic numbers.

```json
"model": {
  "confidence": 0.8832,          // mean token probability
  "min_token_confidence": 0.8025,
  "entropy": 0.2832,
  "entropy_basis": "top_k | binary_floor",
  "tokens_scored": 3,
  "low_confidence_tokens": 0,
  "temperature": 0.2,
  "source": "ollama-logprobs | openai-compatible-logprobs | provider-logprobs"
}
```

- `entropy_basis` is stated because it changes what the number means. With
  top-k logprobs, entropy is computed over the returned distribution
  (approximate — the tail is truncated). With only the chosen token's
  logprob, it falls back to the binary entropy of that probability, which is
  a **floor**, not an estimate.
- **Nothing is invented.** A payload with no logprobs yields no `model` block
  and a warning, rather than a fabricated confidence.
- Layouts handled: OpenAI/vLLM/TGI `choices[0].logprobs.content[]`, a bare
  `logprobs.content`, TGI `details.tokens`, and a plain list.

### Reaching the tool from an open-weight stack

| serving stack | route |
|---|---|
| vLLM, TGI (OpenAI-compatible endpoints) | `--format openai`, pass `responses` alongside `messages` to carry logprobs |
| Ollama | `--format ollama` (or auto) — keeps `eval_count` token counts and logprobs |
| anything OTel-instrumented | `--format otel` — `gen_ai.provider.name` and `gen_ai.request.model` are recorded onto the agent |

Telemetry is attached to steps by **matching the generated text**, not by
zipping turns to steps positionally: a tool-result turn fills an existing
step's output rather than creating one, so a positional pairing would put a
turn's confidence on the wrong step. Unmatched telemetry is dropped with a
warning rather than guessed.

### What the Ollama route carries (v20)

The same text match decides where a turn's **usage and timing** land, not
just its confidence:

| reported by the server | becomes | when absent |
|---|---|---|
| `eval_count` (assistant turns only) | `steps[].tokens` | `len(text)/4` estimate |
| `prompt_eval_count`, summed over turns | `totals.input_tokens` | estimate from the prompt text |
| `total_duration`, else `eval_duration` (ns) — or `latency_s` in seconds | `steps[].latency_s`, summed into `totals.latency_s` | stays `0.0` |

Summing `prompt_eval_count` counts re-sent history more than once, which is
what the server actually processed and what a provider bills for.
`eval_count` is taken only from assistant turns: a tool-result turn generated
nothing, so counting it would inflate the run's output tokens.

Tool results are the other half. Ollama has no `tool` role, so runners record
observations as ordinary user turns; read literally, the first one is taken
for a second task prompt and **discarded along with the retrieved evidence** —
the text divergence, claim-provenance and semantic analysis all read. A user
or `tool` turn arriving while a tool call is outstanding is therefore treated
as that call's result and fills the step's `output`.

None of this is invented: what the server did not report keeps its estimate
or its zero, and `--dry-run` counts steps with text, timing, tokens and
observations so a lossy mapping is visible before anything depends on it.

---

## Process integrity (v22)

Outcome-only evaluation is blind by construction. A run can satisfy its
oracle while looping, swallowing an error, writing something nobody asked
for, or stopping because it hit the step ceiling; and a run can fail with a
completely clean process because the *oracle* is wrong. Claw-Eval measures
44% of safety violations and 13% of robustness failures as invisible to
outcome-only grading ([arXiv 2604.06132](https://arxiv.org/abs/2604.06132));
OpenClawBench names it the **outcome-process gap** and needed 31,264
annotated trajectories to characterise it
([arXiv 2605.29253](https://arxiv.org/abs/2605.29253)).

`agentdiff.process` computes the deterministic subset of that from a
logged trace — no judge, no re-execution. That restriction is deliberate:
replaying *frozen* transitions under different evaluator channels flips the
sign of the same step's score, with cross-channel disagreement exceeding
same-channel retry disagreement by 48 percentage points
([arXiv 2607.04419](https://arxiv.org/abs/2607.04419)). What can be settled
by counting is settled by counting; the rest is left to a human, with the
evidence laid out.

### New optional trace fields

All optional and backward compatible. Declared beats inferred, and the
difference is always reported.

```json
"steps": [
  {"index": 3, "type": "tool_call", "name": "cancel_booking",
   "error": false,          // was the observation an error? null = undeclared
   "effect": "write"}       // "read" | "write" | null (then inferred from the name)
],
"outcome": {
  "termination": "agent_stop"   // see below; null = undeclared, never guessed
},
"tools": [                       // what the agent was offered
  {"name": "cancel_booking", "effect": "write",
   "parameters": {"properties": {"reference": {"type": "string"}},
                  "required": ["reference"]}}
],
"budget": {"max_steps": 10}      // limits the harness enforced
```

`termination` takes tau2-bench's `TerminationReason` values verbatim, rather
than an invented set, so a run logged for one tool is comparable in the
other: `agent_stop`, `user_stop`, `max_steps`, `timeout`,
`context_window_exceeded`, `too_many_errors`, `agent_error`,
`infrastructure_error`, `unexpected_error`. The last two are *harness*
failures and are excluded from reliability statistics — counting a
rate-limited run as an agent failure makes the agent look worse and the
harness look fine.

**Termination is never inferred.** "The last step was an answer" does not
distinguish an agent that decided it was done from one the harness cut off,
and every per-step rate conditioned on it would inherit the guess. Undeclared
stays `undeclared`. The same discipline applies throughout: without a `tools`
list, schema grounding and permission are reported **unmeasurable** rather
than scored 100% — an unchecked call is not a valid one.

### What is computed

| check | what it counts |
|---|---|
| `termination` | declared reason, steps, budget used, budget pressure (≥80%) |
| `side_effects` | reads, writes, **writes before any successful read** |
| `repeats` | repeated calls, `(call, result)` cycles, no-information steps |
| `loops` | longest back-to-back repeated k-gram with its period; max call multiplicity |
| `recovery` | errors, adaptation attempts, recoveries, abandonment after error |
| `grounding` | calls to undeclared tools; argument values with no source in the trace or prompt |
| `schema` | missing required / unknown / mistyped arguments against declared parameters |
| `false_success` | the answer claims completion while nothing was written |

Three distinctions that make the counts mean what they say:

- **A retry after an error is not a repeat.** Retrying a failed call is
  correct behaviour; counting it as looping would penalise recovery.
- **Only a read that *worked* counts as having looked.** Three failed
  lookups followed by a write is the blind-write case exactly.
- **A no-information step** returns an observation byte-identical to an
  earlier one — the call was new, the run advanced nothing.

### The gap verdict

| verdict | meaning |
|---|---|
| `passed cleanly` | the oracle is satisfied and nothing contradicts it |
| `passed but pathological` | passed, but looped / swallowed an error / wrote blind. A leaderboard scores this identically to a clean pass |
| `failed with cause` | failed, and the process shows why |
| `failed but clean` | failed with nothing visibly wrong — **evidence about the grader**, not only the agent |

There is deliberately **no single process score**. Weighting a loop against a
blind write needs a judgement about the domain that this tool does not have;
the flags are reported so a reader can apply their own.

`demo/process/` generates traces exercising all four verdicts — including
the headline pair, where the run that *passes* is the one that looped,
ignored three errors and wrote blind, and the run that *fails* has a
spotless process.

---

## Reference tool-call comparison (v22)

`agentdiff.toolmatch` deliberately borrows other people's vocabulary,
because this is the one place where a shared one exists: the four match
modes are LangChain `agentevals`, the argument modes its `ToolArgsMatchMode`,
the F1 is Ragas `ToolCallF1`, the order-aware partial credit is DeepEval's
weighted-LCS `ToolCorrectness`, and the permission check is DeepEval's
`ToolPermission`.

**Every result names the algorithm that produced it**, because four
widely-used libraries ship a metric called "tool call accuracy" and compute
four different numbers from the same trace:

| library | same trace, different answer |
|---|---|
| `agentevals` | boolean; no partial credit at all |
| Ragas `ToolCallAccuracy` | argument accuracy × an order gate — right calls in the wrong order score **0.0** |
| DeepEval default | greedy best match, arguments scored as matching keys over the **union** of keys |
| DeepEval ordering mode | weighted LCS ÷ number of reference calls |

So "tool call accuracy: 0.67" is meaningless without its algorithm, and a
leaderboard mixing them compares nothing. The same applies to argument
matching: `exact`, `ignore`, `subset`, `superset` and `key_fraction` give
0.0, 1.0, 0.0, 0.0 and 0.67 for one realistic pair.

Two footguns are inherited and documented rather than silently fixed:
**subset/superset polarity** (in `agentevals`, `subset` means the *run's*
calls are a subset of the reference — its implementation reads
`_is_trajectory_superset(reference, outputs)`), and the fact that `strict`
compares message structure while `unordered`/`subset`/`superset` discard it
and compare flattened tool calls only. Each result spells out its direction
in words.

All four modes are reported together, because they disagree by construction:
a run can be a `superset` match and not a `strict` one, and seeing which
modes pass is more informative than any single verdict.

---

## Recording a trace (v23)

`agentdiff.record.Recorder` writes conformant trajectories from a live
agent, so the schema is something you emit rather than something you
hand-write. It carries the v22 fields by default — declared `tools` with
effects and parameter schemas, `budget`, `outcome.termination`, per-step
`error` and `effect` — because a recorder that omits them makes half the
process analysis unmeasurable.

Two fields exist so a recorded run cannot quietly overstate itself:

```json
"steps": [{"tokens": 4, "tokens_basis": "estimated"}],
"token_accounting": {
  "basis": "estimated | measured | mixed",
  "measured_steps": 0, "estimated_steps": 2,
  "estimator": "len(text)/4"
}
```

`tokens_basis` is `measured` when the provider reported the count and
`estimated` when it was derived from text length. **Both are carried through
load and save.** A basis that survives to disk but is dropped by the loader
is worse than no basis at all: the next comparison treats a `len(text)/4`
guess as a provider-reported number, and nothing downstream can tell the
difference. An absent basis stays absent rather than defaulting to
`measured`.

The recorder never invents a termination reason. Clean exit is `agent_stop`,
an exception becomes `agent_error` (or `timeout`/`user_stop` where the
exception says so), and `max_steps` or a harness failure must be declared
explicitly through `terminate()` — only the harness knows why it stopped.

---

## The trade-off and the efficiency block (pairwise reports, v25)

Every report carries `tradeoff` — the speed-quality exchange stated rather
than left to the reader:

```json
"tradeoff": {
  "case": "dominance | price_of_correctness | quality_for_spend |
           equal_outcome_cheaper_run | both_failed | equivalent",
  "dominant": "agent name or null",
  "spend_delta_b_minus_a": {"tokens": 682, "cost_usd": 0.0039,
                            "latency_s": 8.45, "steps": 5},
  "statement": "plain-language exchange, e.g. 'the correct answer cost +8.5s'",
  "caveat": "one task, one run per side: descriptive only"
}
```

The three cases are kept apart on purpose: dominance is never dressed up as
a dilemma, a fast failure is "slower to nothing" rather than a saving, and
exchange rates (`score per dollar` etc.) appear only under
`quality_for_spend`, where quality and spend actually moved together.

`efficiency` carries what the trace implies about serving cost, per side:
`context_growth` (prompt-cache-absorbable resend overhead), `result_cache`
(identical call+result repeats, with a retry after an error excluded),
`parallel_reads` (independent consecutive reads, broken conservatively by
any provenance link), `latency` (concentration, gated to runs ≥5 steps),
`throughput` (refused outright on estimated token counts), and a ranked
`opportunities` list whose savings are **ceilings with their assumption
named**. The aggregate rolls up per agent, adding `cost_per_success` with
numerator and denominator.

## Triage verification and the fix loop (v26)

Every triage action carries `verification` — how the fixer will know it
worked:

```json
"verification": {
  "how": "re-run the same tasks, then `agentdiff progress <before> <after>`",
  "checks": [
    {"kind": "fingerprint", "fingerprints": ["..."],
     "confirms": "binary and deterministic; the strongest signal at any suite size"},
    {"kind": "process_flag", "flags": ["blind_write"], "tasks": ["..."]},
    {"kind": "success_rate", "current": "2/4", "hoped": "4/4",
     "chance_of_hoped_result_without_a_fix": 0.32,
     "single_rerun_can_confirm": false,
     "note": "an unchanged agent reaches 4/4 32% of the time by pure luck ..."}
  ],
  "caveat": "absence confirms only if the same tasks ran (task-set drift)"
}
```

The success-rate criterion is the exact binomial tail under the
unchanged-agent null — **not** a Wilson-interval comparison, which describes
uncertainty about the old rate rather than the sampling noise of the next
run, and would call a 3-of-4 → 4-of-4 jump (32% likely with no fix at all)
a confirmation.

`agentdiff progress before/ after/` writes `progress.json`: per
before-action `status ∈ resolved | improved | persists | worsened |
unobservable | untrackable` (a fingerprint whose task did not re-run is
unobservable, not cured; fewer occurrences is improved, not resolved),
`new_issues` the before-run did not have, `success_by_agent` with per-task
flips and the same luck criterion, `task_drift`, and `efficiency_shift`
(realised cost per success beside estimated overheads, labelled apart).

## Narration under covenant (v25)

`agentdiff narrate` emits a numbered-fact brief and prompt for **any**
external model; the returned text is checked number-by-number and stored as:

```json
"narration": {
  "text": "...", "model": "...", "source": "external-llm",
  "brief_digest": "sha256 prefix binding the narration to what it saw",
  "faithfulness": {"numbers_checked": 9, "unsupported_numbers": ["93%"],
                   "citations": 3, "invalid_citations": [], "faithful": false,
                   "limit": "numeric and citation checking only; ..."},
  "authority": "commentary only ... deleting it changes no finding"
}
```

Nothing in the engine reads `narration`; a fabricated figure is stored
flagged rather than trusted or dropped. Briefs exist for four shapes —
pairwise report, batch aggregate, experiments comparison, progress result —
and the covenant does not vary with scale.

## Experiments and variance (v24–v25)

`agentdiff experiments A/ B/` writes `experiments.json`: per-experiment
summaries (Wilson intervals, harness failures excluded), pairwise diffs
paired on shared tasks (success is the single primary endpoint; the four
resource metrics are Benjamini–Hochberg corrected among themselves, both
raw and adjusted verdicts kept), and a behavioural `similarity` block —
cross-experiment action-sequence similarity against each experiment's own
within-baseline, because outcome agreement is not behaviour agreement in
either direction.

`agentdiff variance DIR/` writes `variance.json`: sequential
sums-of-squares shares swept over **every attribution order** (a factor's
share is a range; its width is variance the factors share and no ordering
can assign), beside bias-corrected omega squared with each factor's
`expected_by_chance` — a 33-level factor explains 12% of variance before
any real effect exists. Confounded designs are named as such, with the fix
("run one harness on a second model") rather than a split that would be an
artefact of ordering.

## Adjudicated diagnosis (v27)

`attribution` tells one story: the first structural divergence, walked to the
answer. That story can be wrong in an identifiable way — the same report can
say the failed run's answer *matched the expected answer* while the winner
passed writing blind. Every report now carries `diagnosis`: one hypothesis
per diagnostic signal (grader/label, harness termination, environment error,
wrong-fact propagation, the divergence itself, each process flag, budget
pressure), scored against an explicit evidence ledger and **adjudicated**
rather than smoothed into a single narrative.

```json
"diagnosis": {
  "version": 1,
  "mode": "single_failure | both_failed | both_succeeded",
  "subject": "a | b | null", "subject_name": "bolt-v3",
  "verdict": "bolt-v3: best explained by divergence — ...; leads the runner-up by 0.35",
  "hypotheses": [
    {"id": "H1", "kind": "divergence", "agent": "b",
     "statement": "the run went wrong at step 2, a retrieval decision ...",
     "score": 0.7, "status": "leading",
     "supports": ["E1", "E3"], "contradicts": [],
     "discriminator": "splice the other agent's decision at the divergent step and re-run ..."}
  ],
  "leading": "H1", "margin": 0.35,
  "evidence": [
    {"id": "E1", "type": "span", "agent": "b", "step": 2, "field": "output",
     "quote": "random blog", "signal": "the divergent retrieval step",
     "basis": "measured"},
    {"id": "E2", "type": "metric",
     "path": "answer_eval.b_vs_expected.coverage", "value": 0.95,
     "signal": "answer matches the expected answer", "basis": "measured"}
  ],
  "causal_account": [{"step": 2, "happened": "...", "mechanism": "...",
                      "evidence": ["E1"]}],
  "contradictions": ["the failed run's answer matched the expected answer ..."],
  "confidence": {"level": "medium", "basis": "single pair (n=1); ..."}
}
```

**Statuses.** Each hypothesis lands in exactly one:

- `leading` — the top-scored hypothesis, and only when it clears the
  runner-up by the **lead margin** (≥ 0.15) with a score of at least 0.2.
  Anything closer and `leading` is `null`: the diagnosis is **contested**
  and the verdict says so — two plausible causes with a thin margin are not
  one confident cause.
- `plausible` — scored ≥ 0.2 but not leading; a live alternative.
- `weak` — supported but under 0.2; recorded, not argued for.
- `ruled_out` — contradicting evidence exists and the score fell under 0.1.
- `merged` — absorbed into another hypothesis by fusion (below); kept with a
  `merged_into_kind` pointer so nothing disappears silently, and excluded
  from the margin computation.
- `untestable` — the check cannot be run from the trace (e.g. a grader
  hypothesis with no `expected` answer recorded); carried with `score: null`
  rather than dropped or guessed.

**Evidence is machine-checkable, in two types.** `span` evidence quotes a
substring of a named field of a named step of a named trajectory; `metric`
evidence names a path into the report and the value found there.
`check_diagnosis(diagnosis, report, a, b)` verifies **both** — the quote must
appear in that step field, the path must resolve to that exact value, and
every `supports`/`contradicts`/`causal_account` reference must point at a
ledger entry — the same contract `check_narration` applies to narration text.

**Fusion: corroborating signals are one story at two depths.** A structural
divergence and a wrong fact are usually not competitors, so before
adjudication:

- a wrong fact entering **at or after** the divergent step merges into the
  divergence hypothesis as its *mechanism* (the divergence takes the max of
  the two scores plus a corroboration bonus; the wrong-fact hypothesis is
  marked `merged`);
- a wrong fact entering **before** the divergent step re-anchors the root:
  the earlier anomaly is boosted, the divergence is penalised and restated
  as downstream symptom, with both statements saying why;
- a raised process flag whose evidence spans sit **on the attribution
  chain** merges into the divergence account as its mechanism, adding its
  evidence and a corroboration bonus.

**Every hypothesis carries a `discriminator`**: the concrete check that
would confirm or refute it (re-grade the quoted answer by hand, replay the
failing call in isolation, raise the budget for one re-run, ...). A
diagnosis that cannot say what evidence would change it is a story, not a
diagnosis.

### Batch rollup (aggregate, v27)

`aggregate["diagnosis"]` rolls leading-hypothesis kinds up across the batch
— which causes repeat, with the denominator always stated:

```json
"diagnosis": {
  "diagnosed_failures": 4,
  "contested": 0,
  "by_leading_kind": [
    {"kind": "divergence", "count": 3, "of": 4,
     "tasks": ["t01_acme_revenue", "t05_flight_duration", "t06_bls_unemployment"]},
    {"kind": "wrong_fact_propagation", "count": 1, "of": 4,
     "tasks": ["t07_build_failure"]}
  ],
  "note": "divergence leads 3 of 4 diagnosed failures — a repeated cause is worth one central fix, not 3 local ones"
}
```

Only `single_failure` pairs are counted (`diagnosed_failures`); contested
diagnoses are tallied separately rather than assigned to their top kind, and
a process-flag lead is qualified as `process_pathology:<flag>` so "looped"
and "wrote blind" do not pool into one bucket. The `note` appears when a
kind leads at least twice — a cause that repeats is systemic, worth one
central fix rather than N local ones — and the `batch` command prints it.


## Cross-run diagnosis consolidation (v28)

A pair diagnosis is honest about being n=1: its confidence is capped and
every hypothesis carries the check that would settle it. When the corpus
holds repeated runs of the same task, `agentdiff runs` performs the two
upgrades that repetition makes possible, and writes the result to
`aggregate["diagnosis_consolidated"]`:

1. **Consolidation.** Every failing run is diagnosed against the other
   agent's medoid run — not one representative pair — and the question
   becomes whether the same hypothesis leads each time. Failure
   reproduction gets its own denominator first: an agent that fails 1 of
   3 runs has a flake, not a systematic fault, whatever any single-run
   story says.
2. **Executed discriminators.** Checks a pair diagnosis can only
   *recommend* are answered offline from the runs already on disk:
   *grader consistency* (a failing answer near-identical to a passing
   run's answer proves the grader inconsistent — token Jaccard ≥ 0.8, both
   runs named), *environment reproduction* (the exact failing call
   succeeding elsewhere proves the error transient; erring everywhere
   points at the environment), and *harness flake rate* (kills counted
   over all runs). No re-running, no network, no model calls.

```json
"diagnosis_consolidated": {
  "per_task_agent": [
    {"task": "t01_acme_revenue", "agent": "bolt-v3",
     "runs": 3, "failures": 3,
     "failure_reproduction": {"k": 3, "n": 3, "verdict": "reproducible"},
     "diagnosed_runs": 3,
     "leading_kinds": {"divergence": 3},
     "contested_runs": 0,
     "per_run": [{"run": "r1", "leading": "divergence", "margin": 0.8}],
     "checks_run": [
       {"check": "grader_consistency", "outcome": "inconclusive",
        "hypothesis_kind": "grader_or_label",
        "detail": "no passing run in this corpus carries an answer ...",
        "basis": "measured", "runs": ["bolt-v3/r1"]}
     ],
     "consolidated": {
       "kind": "divergence", "status": "reproducible",
       "statement": "divergence leads the diagnosis in all 3 diagnosed runs — the cause reproduces, not just the failure",
       "basis": "consistent leading hypothesis across 3 runs"}}
  ],
  "summary": {"tasks": 8, "entries_with_failures": 4,
              "confirmed_by_checks": 0, "reproducible_causes": 4,
              "unstable_diagnoses": 0, "flaky_failures": 1},
  "narrative": "4 cause(s) reproduce across every failing run; ..."
}
```

`failure_reproduction.verdict` is one of `reproducible` (fails every run,
n > 1), `flaky` (fails some), `single run` (n = 1), `no failures`. An entry
with no failures keeps `consolidated: null` — it is the denominator, not a
diagnosis. `per_run` entries carry either the leading kind and its margin,
`"contested"`, or a note that the reference run also failed (pairwise
diagnosis not applicable there). One check instance per (check, outcome)
pair is kept; an `inconclusive` outcome is a result and is reported, not
dropped.

**Statuses.** The consolidated verdict lands in exactly one, and the
vocabulary is deliberately strict — **scores can make a hypothesis leading;
only an executed check can make it confirmed or refuted**:

- `confirmed` — an executed check confirmed the hypothesis against the
  corpus itself; `basis` says "executed check, not a score".
- `refuted` — a kind led every per-run diagnosis, but an executed check
  contradicts it. The check outranks the scored ranking: a refuted
  hypothesis does not get to stay leading because a heuristic scored it
  first.
- `reproducible` — the same kind leads all diagnosed runs (≥ 2): the
  *cause* reproduces, not just the failure. Still a scored finding, so it
  sits below `confirmed`.
- `unstable` — the per-run diagnoses disagree. The disagreement is itself
  the diagnosis: the cause is noise-sensitive, and no single-run story
  should be trusted for that task.
- `single_run` — one diagnosed run; n=1, unconfirmed, add runs to confirm.
- `all_contested` — every diagnosed run was contested; the evidence never
  picks a cause.

The `summary` counts each status with its denominators, and the
`narrative` string is what the `runs` command prints — flaky failures are
named with their k of n ("treat as flakes until they repeat") rather than
promoted to systematic faults.

## The decisive error step (v29)

Every pair `diagnosis` now carries a `decisive_step` object committing to
the field's ground-truth criterion (Who&When): the **earliest step whose
correction is expected to flip the outcome**.

```json
"decisive_step": {
  "step": 2,
  "criterion": "earliest step whose correction is expected to flip the outcome",
  "basis": "where the wrong fact entered, per claim provenance",
  "reason": null
}
```

Anchors per leading kind: a divergence anchors at its root, a wrong fact
at its provenance origin, an environment error at the failing call, a
process pathology at its first flagged step.  Three causes have **no
agent step to correct**, and the honest answer there is `step: null`
with the `reason` stated: a grader mislabel (the correction is to the
label), a harness kill (no corrected step prevents it), and budget
pressure (the constraint is a harness setting).  A contested diagnosis
commits to no step — refusing to localize is part of refusing to
adjudicate.  Two claim-exclusivity rules keep the anchor honest: a
claim the passing run also carries can neither anchor the wrong-fact
hypothesis nor contradict the grader hypothesis (shared context cannot
explain a one-sided failure), and the answer-coverage "match" verdict
counts as grader-suspect evidence only at coverage ≥ 0.85 — below
that, the missing words may *be* the contradiction.

The benchmark (`demo/diagnosis_bench`, `agentdiff/bench.py` v2)
scores this axis directly: `step_localization` (exact and within ±1,
denominators stated), `abstention` (predicting a step where no agent
step exists is a `spurious_step` miss), and per-scenario
`step_outcome` values `exact | adjacent | wrong_step | missed_step |
correct_abstain | spurious_step`.

The causal account itself is anchored at the leading hypothesis's own
decisive step and walked **transitively**: a step joins when it carries
a contradicting claim's typed value (claim provenance, strongest link),
measurable word overlap with any step already in the chain, a weak/bad
log annotation, or — only when the environment hypothesis leads — a
declared error downstream of the failing call. Outputs identical to one
already in the chain are skipped (a repeated call is a pathology, not
propagation), and the benchmark scores the account as `chain_recovery`
(mean recall/precision against the implanted propagation path, with
scenarios that produced no account counted at recall 0, never skipped).

## The measured eval, and the rules it forced (v30)

Everything from v29 onward is driven by one loop: measure the diagnoser
against implanted ground truth, fix the miss families principledly,
re-measure. The artifacts:

- **`agentdiff bench [traces] [--strict] [-o out.json]`** — the
  scorecard CLI. Floors live in `bench.FLOORS`, shared verbatim with the
  test suite; `--strict` exits non-zero on any floor violation.
- **Multi-cause scoring** — manifest scenarios may carry `secondary`
  kinds; leading with only the secondary is its own `secondary_only`
  outcome, and the `multi_cause` metric counts whether the secondary
  stayed visible among the hypotheses.
- **The procedural corpus** — `demo/diagnosis_bench/generate_scale.py
  --pairs N` composes eleven cause families across domains, lengths and
  distractors with mechanically derived truth (seeded; byte-identical
  per N). The `paraphrase_grader` family is the deliberate open
  challenge: reworded-but-correct answers whose valueless-domain cases
  are expected misses that stay in the measured number.
- **Anchor rules the eval forced, all instances of one exclusivity
  principle** (shared evidence cannot explain a one-sided failure):
  a claim the passing run also carries neither anchors the wrong-fact
  hypothesis nor contradicts the grader hypothesis; an exclusive
  contradicting claim voids the grader's coverage support outright; the
  **twin rule** advances the divergence anchor past any step whose
  (type, name, input) has an exact twin in the other run; and the
  typed-value grader rule (a clean failure whose answer asserts the
  exact expected value) is gated on flags *exclusive* to the failing
  side, not absolute cleanliness.
- **Account adjacency rules** — a repeated declared error is part of
  the fault's story (never skipped as a duplicate), and a reason step
  immediately following an on-chain declared error joins as the agent's
  response, labelled `adjacency, declared — not traced propagation`.
- **Spectrum surfaced** — the `runs` command prints per-signature
  suspiciousness under each cross-run entry, and the aggregate
  narration brief carries `diagnosis.spectrum` facts (top signature
  with its counts, or the both-classes refusal), all numbers entering
  the narrator's allowed set.

## The adversarial round (v31)

An independent red-team evaluation built trace pairs to make the engine
tell confident wrong stories, and every fix it forced is another
application of the same exclusivity principle:

- **Negation guard** — a negator-count mismatch between the answer and
  the expected answer voids the grader's coverage support ("not
  refundable" is no near-match of "refundable", however high the
  lexical overlap).
- **Answer-evidence requirement** — a grader hypothesis whose only
  support is a clean process gap carries `answer_evidence: false` and
  may rank but never lead.
- **Twin-rule write exception** — a write-effect step the failing run
  performed more times than the passing run is a real anomaly and may
  anchor (the duplicated charge IS the failure); duplicate reads stay
  excused as alignment noise.
- **Grounding dock** — an error on a call whose arguments have no
  source in the trace is capped below the invention hypothesis (the cap
  survives fusion's timing boosts) and its discriminator flips to a
  provenance-first check, because a garbage-argument call errors
  deterministically and replaying it cannot exonerate the agent.
- **Shared-flag dock** — a process flag the other run also raises is
  shared behaviour and cannot explain a one-sided outcome; for
  `invented_arguments` exclusivity is decided per (tool, argument,
  value) invention, never per flag bit, so a shared filler literal
  cannot mask an entity only the failing run made up.
- **Root-signature merge** — a flag whose evidence sits on a step with
  the divergence root's exact (type, name, input) signature is the same
  repeated decision, and merges into the divergence account instead of
  contesting it.
- **Four adversarial corpus families** — `negation_answer`,
  `wrong_entity`, `causal_duplicate`, `garbage_args` joined the
  procedural generator (fifteen families total); the corrected engine
  holds the middle two at 1.0, and the other two are named open
  challenges that stay in the measured number.
- **The stripped condition** — `generate_scale.py --strip-annotations`
  nulls every step's `error`/`quality`/`note` so the engine must infer
  from observation text alone: the de-circularized scorecard is
  published alongside the annotated one, and the gap between them is
  the measured value of structured step metadata.
- **`check_diagnosis` structural checks** — beyond grounding (quotes,
  metric paths, dangling refs), the verifier now checks the
  adjudication's own bookkeeping: statuses in vocabulary, scores in
  [0, 1], `leading` naming a hypothesis actually marked leading. Its
  docstring states the boundary: empty means GROUNDED, not TRUE.
- **Known limit: carriage vs assertion** — claim evidence reads typed
  values out of step text without distinguishing a value the agent
  asserted from one it merely carried (an echoed tool payload, a quoted
  document). The exclusivity rules bound the damage — a value the
  passing run also carried can anchor nothing — but a failing run that
  merely quotes a wrong value it never acted on can still anchor a
  wrong-fact hypothesis. This stays a named limit rather than a
  heuristic patch: telling assertion from carriage needs evidence the
  trace format does not yet record (which step consumed the value),
  and guessing would trade a visible limit for invisible errors.

## The causal window, replay verification, and the harness (v33)

Three literatures were surveyed and their insights distilled into a
program (`docs/RESEARCH_INSIGHTS.md`); this version ships its first
items.

- **`decisive_step` commits to a window, not a point.** The earliest
  flip is not the whole story (AgentRx, DRIFT, Causal Agent Replay):
  agents recover from early wobbles and a wrong commitment is often
  still correctable later. So the object now carries
  `point_of_no_return` — the last causal-account step before the answer
  at which, on the account's own propagation evidence, a correction
  would still reach the outcome — and `window: {earliest,
  point_of_no_return, steps}`. `step` keeps its v29 meaning and the
  benchmark keeps scoring it.
- **`verification: "hypothesized"`.** A committed step is a
  counterfactual claim read from trace evidence; only re-execution can
  verify it. The engine never says more than "hypothesized"; the
  harness's replay hook is what turns that into `replay-verified`,
  `replay-refuted` or `replay-mixed`.
- **`replay_recipe`.** Machine-readable: `{side, step, correction,
  expects, replays}` — the correction hint is per leading kind (take the
  passing run's decision; replace the wrong value with the sourced one;
  make the call succeed or ground its arguments; remove the flagged
  behaviour) and the recipe asks for ≥3 replays because agent policies
  are stochastic.
- **`joint_candidates`.** A contested diagnosis no longer drops its
  anchored contenders: they are listed with kind, flag, step and score,
  so "no single step is committed" also says which steps are in play.
  Abstentions (grader, harness, budget) carry `null` window, recipe and
  verification, as before.
- **The harness** (`agentdiff/harness/`) is the one place in the
  project that talks to a network, and the engine never imports it —
  both pinned by AST tests. Providers for OpenAI-compatible endpoints,
  Anthropic Messages and Ollama chat share one neutral turn contract;
  a scripted provider replays canned turns for tests. A generic tool
  loop records every turn and call through `Recorder`, so a run from
  any model is a first-class SCHEMA trajectory with declared
  terminations. `agentdiff run --provider name=kind:model --tasks
  tasks.json` writes the `task__agent__run.json` layout every command
  reads.
- **Counterfactual replay** (`harness.replay`) executes a recipe:
  rebuild the conversation from the recorded steps up to the decisive
  one, substitute the correction (a tool's result, the agent's words,
  or what it asked of the tool), let the same model continue, N times.
  Every replay is itself a recorded trajectory (prefix steps marked
  `replayed prefix`, the corrected step `counterfactual correction`),
  diffable against the original. The verdict is three-valued and the
  flip count and rate are always reported, because replay conclusions
  are themselves unstable — editing one step changes every downstream
  prompt.
- **Sanity checks** (`tests/test_diagnosis_sanity.py`), in the lineage
  of sanity checks for saliency maps: identical traces manufacture no
  decisive difference; swapping outcome labels moves the story to the
  other run; swapping argument order changes nothing of substance.

### The eval reasoning layer: `reading` (v33)

Everything else compares; the reading *understands one run*. Every pair
report now carries `reading: {a, b}`, and `agentdiff explain
<trace.json>` produces the same object for a single trace. It is
mechanical, deterministic, and grounded: every finding cites a ledger
of quotes (`evidence`, verified by `check_reading` — empty means
grounded, not true, the same boundary as `check_diagnosis`).

```json
"reading": {
  "phases": [{"intent": "acquire", "steps": [1], "summary": "1 step — gathered information (web_search)"}],
  "what_happened": [{"step": 3, "type": "read", "intent": "acquire",
                     "role": "feeds_answer", "feeds_answer": true,
                     "invented_argument": false, "evidence": "R4"}],
  "rests_on": [{"kind": "money", "value": "$4.5 billion", "first_step": 3,
                "source": "open_page", "matches_expected": false}],
  "why_it_ended": {"success": false, "termination": "undeclared", "declared": false,
                   "verdict_basis": "the answer contradicts the expected value",
                   "grounds": ["R11", "R12"]},
  "what_it_means": [{"kind": "pathology", "flag": "blind_write",
                     "statement": "the run wrote before reading anything that justified the write",
                     "steps": [1], "evidence": ["R2"], "evidence_class": "observable"}],
  "take_forward": [{"action": "require a read that justifies the write before any write",
                    "because": "pathology", "steps": [1]}],
  "confidence": {"level": "high", "basis": "6 of 7 finding(s) rest on observable events"},
  "summary": "hasty-v2 took 7 step(s) and succeeded. Findings: …"
}
```

- **Phases** are contiguous runs of one intent (frame / acquire / decide
  / verify / transform / commit), the run's outline in order.
- **Roles** are decided by observables: `error`, `repeat`,
  `no_information`, `feeds_answer` (the step first carried a typed value
  the answer asserts — provenance beats overlap — or its output shares
  measurable words with the answer), `dead_end`, or the intent itself.
- **`rests_on`** traces every typed value in the answer to the earliest
  step that carried it, with a `status` per atom (v2): `supported`
  (first carried by an observation step's output — the world told the
  agent), `self_asserted` (only plan/reason steps or the agent's own
  tool inputs carried it), `unsupported` (nothing carried it), `stale`
  (the supporting observation was later superseded by the same call
  returning something else) or `contradicted` (the run observed the
  expected value and answered a different one). **`answer_basis`** rolls
  the atoms up — overall status, `basis_steps`, `basis_complete_at`
  (the last step that added a supported value) and
  `steps_after_basis_complete` (spend after the answer was available) —
  and stale, contradicted, unsourced and spent-after-basis all become
  findings with actions.
- **`validity`** (v2) is judged *before* anything is attributed to the
  agent: `harness_terminated`, `tool_failure_rate` with its
  denominator, `environment_error_steps`, `answer_without_basis`, and
  `expected_leaked` (the gold answer appearing verbatim in an
  observation — the environment leaked it, so success measures nothing).
  A status other than `clean` puts a "fix the measurement first" action
  at the head of `take_forward` and marks every agent-attributed action
  `conditional_on_validity`.
- **`verdict_basis`** names one of four honest cases: the answer carries
  the expected value; it contradicts it; it carries the expected value
  *yet the run failed* (the grader, or the deed behind the words, is
  suspect — the wrong-entity case); or the two share no typed value and
  the verdict rests on the grader's reading of the text.
- **Evidence classes.** Reasoning models verbalize what actually drove
  them only a minority of the time (Anthropic 2025; Arcuschin et al.
  2025), so every finding is tagged `observable` (a call, an output, an
  answer, a declared termination), `annotation` (a quality mark someone
  wrote) or `stated` (the agent's own words), and `confidence` is set by
  the strongest class supporting the findings — never by how articulate
  the agent was.
- **`phase_checks`** (v2) are the order-of-work checks from the
  coding-agent literature: `first_write_before_any_read`,
  `verification_after_last_write` (with the checking step),
  `regression_cycles` (act → look → act patterns over the read/write
  effect sequence, each cycle's steps listed) — all with evidence refs;
  each raised check is a finding with an action.
- **`errors`** and **`critical_error`** (v2) give every tool error its
  lifecycle: `resolved` (a later changed call of the same tool
  succeeded — `resolved_at` names it), `unresolved_with_footprint` (an
  atom from the error's output reached the answer, or the value the
  call should have produced is absent and the answer has no observed
  basis), or `unresolved_without_footprint`. The critical error is the
  earliest unresolved one with a footprint, labelled `hypothesized` and
  carrying a replay recipe ("make the call succeed or route around it")
  — the same contract as the pair diagnosis's decisive step.
- **`take_forward`** (v2 shape) is the actionable-critique contract from
  Reflexion and AgentDebug — a located, evidenced, directional
  instruction: `{at_step, what, instead, refs, replay_recipe, because,
  steps, conditional_on_validity}` (`action` mirrors `instead` for v1
  readers). Two findings that yield the same instruction merge into one
  entry carrying both findings' steps and statements. A clean failure
  with no finding says so: compare against a passing run.
- **The evidence window** (`narrate.evidence_window`, v2): the
  narration brief never carries the whole trace. For each run it shows
  only the steps the reading cites — findings, errors, the critical
  error, the answer basis, the next actions — in trace order, each cut
  to `WINDOW_STEP_BYTES` (600), stopping at `WINDOW_TOTAL_BYTES` (8000),
  with a fact stating how many referenced steps were shown, how many
  omitted for budget, and how many steps of the run no finding cites.
  The run's summary bookends its facts (primacy and recency), because
  long-context readers degrade monotonically and lose the middle.

## The benchmark audits itself (v35)

From the Agentic Benchmark Checklist (NeurIPS 2025) and the Leaky Model
Organisms critique (2026), three checks run before any score:

- **`null_agent` control** — a sixteenth generated family: plan to skip
  every tool, restate the prompt. Truth is a divergence at the plan or
  the answer; abstention is a miss by construction, because a diagnoser
  that abstains on a do-nothing run is scoring luck.
- **Injection contract** — `bench.pair_validity`: the clean twin must
  pass its own grader (expected text contained, punctuation-tolerant),
  else the pair is `invalid_pairs` — excluded from every denominator
  and counted, never silent; the manifest's `artifact` (the wrong
  value, error string, invented entity, duplicated call…) must appear
  in the failing trace between the decisive step and the answer, else
  the scenario is `unreachable_artifact`. The scorecard prints both.
  The first run of this contract flagged two handcrafted pairs — and
  the defect was the check's: containment failed on a trailing full
  stop versus a comma. One tolerant normalization
  (`semantic.normalize_for_containment`) now serves the contract and
  the harness's default grader alike.
- **Leakage probe** — `bench.leakage_probe`: a surface-cue detector
  with no engine (termination value, expected text verbatim, write
  before read, duplicate write, error text, annotation marks, template
  words, first step without a twin). Its kind and step accuracy are
  scored beside the engine's and `engine_minus_probe` is the headline.
  Measured at 2,200 pairs: kind margin +0.33 annotated / +0.28
  stripped; step margin +0.09 annotated and **−0.02 stripped** — the
  probe matches the engine at step localization once annotations are
  gone, because the implanted decisive step is usually the first novel
  step. The corpus leaks on that axis, and says so — v36 fixes it.

## Decoy families and the re-anchor rule (v36)

The v35 leak was a property of the corpus, not the engine: in every
original family the decisive step happened to be the first step the
passing run did not also take, so a detector with no causal model
could match the engine. Two generated families (manifest version 6,
eighteen families) break that regularity on purpose:

- **`late_decision`** — the failing run diverges harmlessly first: two
  value-free cross-check reads the passing run never made, carrying
  nothing forward; the real cause is a *later* read of the key tool
  from a secondary source that returns the wrong value. Decisive step
  = that read, two steps after the first novel step.
- **`misread_reason`** — both runs observe the true value; the failing
  run adds one benign remark, then a reason step that misreads the
  figure as a value no observation returned. Decisive = the misreading,
  the second novel step.

The engine meets them with one rule, in `_fuse`: when the wrong fact
enters *after* the divergence root and every step in between is
inconsequential — no write effect, no typed value or number in its
output, no measurable word overlap with any later step or the answer —
the divergence re-anchors to the wrong fact's entry, and its statement
says so (`— the steps from r to o−1 carried nothing forward, so the
anchor moves to step o`). This is the decisive-step criterion applied
consistently: a step whose correction changes nothing downstream
cannot be the earliest step whose correction flips the outcome.

The guard matters as much as the rule. Its first cut tested only for
values that *reappeared* downstream, and moved the t05 demo pair's
anchor off a wrong local-time calculation (`11:45`) to the reason step
that first showed it as `11h45m`. Any step that emitted a typed value
or a bare number is now consequential by construction — a normaliser's
blind spot must never move an anchor. Pinned in `tests/test_bench_rigor`.

Measured at 2,200 pairs after the fix: engine step margin over the
probe **+0.07 annotated, +0.10 stripped** (was +0.09 / −0.02); both
decoy families at 1.0 on cause kind; the valueless ticket domain, which
has no typed wrong fact to re-anchor on, stays adjacent by one step and
is reported as such.

## Replay, time, compression, and the loop back (v44)

- **Replay.** *What happened* gains a toolbar: *play how it went*
  re-tells the run one step at a time — later steps dimmed, the current
  step pulsing, the answer's value arcs and the decisive ring arriving
  in order, the failure strip filling in — with a scrubber, a speed
  (×1–×8), and *inspector follows* (the map's inspector opens each step
  as it arrives). Replay only changes opacity and a class, so its last
  frame is exactly the static picture; state lives with the run, so a
  window move or a resize resumes where it was; reduced motion jumps to
  the end. `space` on a focused chart plays and pauses.
- **Time axis.** *steps | time* switches the x axis to wall-clock time
  (cumulative latency): a slow tool call takes the room it took, and
  near-zero steps keep a 9 px floor so they stay distinct.
- **Compression.** *compress repeats* folds consecutive steps with the
  same type and name into one unit — *lookup ×300* — drawn as a stacked
  mark with its count and its steps' range; the decisive step, an error,
  a step that produced an answer value, and the answer are never folded.
  A unit's failure-strip cell is the worst of its members; its tooltip
  sums tokens and latency; a click opens it. A 306-step run becomes six
  units, no window needed. `AgentDiff.charts.mode.{get,set,expand}`
  drives it from outside.

- **Both readings of the diff.** A *labels* switch on the diff view:
  *words* (names, one line per run, links labelled only where the runs
  differ) or *compact* (one line per agent as A · B, a count on every
  link) — the earlier reading kept beside the legible one.
- **The diff view, made legible.** One node per agent with the agent's
  name above and one line per run beneath in that run's colour (its
  seconds, wasted share and errors; "not used" when a run never
  delegated to it); the node's halves are the two runs' time; links are
  labelled in words only where the runs differ; the sentences say
  "comet-v2 delegated to researcher twice, orbit-v1 once" and "the
  decisive step is inside sub-agent X (delegated by Y)" instead of
  graph shorthand; the controls are grouped as *view* and *width*.
- **The delegation graph, its diff, and agent-level blame** (`horizon.graph`,
  `horizon.blame`, `horizon.diff`, `horizon.narrative`; the *diff* view of
  *Parts and sub-agents*; OTel `invoke_agent` nesting → `step.span`). Per
  run, the aggregated delegation graph — every agent once with its
  delegations, steps, seconds, wasted seconds, errors; every delegation
  edge with its count (what an agent framework's graph view shows for
  one run). Across the pair, the graphs aligned by agent with the two
  roots as one role: every node and edge *in both*, *only A* or *only B*,
  counts per side, the uneven delegations named; drawn as one graph with
  half-circles per run, dashed edges where only one run delegated, thick
  where the counts differ, and a ring on the agent the diagnosis blames.
  Blame is the decisive step lifted to its agent, delegator, depth and
  part — the *which agent, which step* shape of the failure-attribution
  benchmarks — read from the tree, never guessed. The OpenTelemetry
  adapter turns nested `invoke_agent` spans into delegation spans, so
  multi-agent traces exported from other tools feed the same views.
  `docs/LANDSCAPE.md` §7 records what exists and what was missing.
- **Streaming and multi-agent, one tree** (`charts.spanTree`,
  `charts.agentTree`, the *Running now* block, an icicle | tree switch
  on *Parts and sub-agents*). A run that streams and a run that
  delegates are one object: a tree of spans over time, where streaming
  adds "still open" and delegation adds depth. The page builds that tree
  from the steps alone as agents run (`step.span` carried through the
  live files), and draws it two ways — the icicle (an open span's edge
  dashed and pulsing) and nodes-and-links (the run at the left, each
  sub-agent under its parent; node area = time, a wedge = wasted share,
  red = the fault's path, a dashed pulsing ring = still open). Finished
  pairs draw the same two views from `report.horizon`; a node click zooms
  the icicle to that span. `docs/PLAYBOOK.md` states the model.
- **Less ink, everywhere this window added.** *Where the time went* is one
  strip per run (every step a segment along wall-clock, the slowest few
  named above it, the rest a hover away) instead of a row per step, with
  the shares said in words in the run's header; the tools' seconds and
  every step's fold away. The *Agent loop* KPI tiles are one line, each
  experiment's sentences fold under its chart, and the ledger, the table
  view and the notes fold under one summary. The *Evaluation scorecard*
  opens with one line (mode, agents, golden set), uses short row labels,
  says the dimensions it cannot measure in one line instead of a row
  each, drops spend rows recorded for no run, and puts the judge on one
  line with the 2×2, the trajectory counts and every number folded away.
  *Debug session* and *Output equality* lose their explanatory paragraphs.
- **Long horizons: subdivisions and sub-agents** (`agentdiff/horizon.py`,
  `report.horizon`, story section *Subdivisions and sub-agents*,
  `charts.horizon`, `step.span`, `Recorder.span`, `demo/horizon`). A long
  run folded into a tree a reader opens on demand: the run, the
  delegation spans inside it (which sub-agent acted, nested through the
  new optional `step.span {id, agent, parent}`; `with recorder.span("name")`
  stamps them), the subdivisions within each span (the reading's phases,
  split again wherever the agent framed or decided, never bridging a
  child span), and the steps. Every node carries its steps, seconds,
  wasted seconds, tokens, tool calls and dominant tool, errors, whether
  the fault's path runs through it, whether the decisive step is inside,
  and the values it produced. The summary names the count, the longest
  subdivision and its share, each sub-agent's delegations, steps, seconds,
  wasted seconds and errors, and where the decisive step sits. Drawn as a
  time-weighted icicle for both runs around a shared axis (the body
  chart's axis: seconds, tokens or steps) — rows outward from the axis:
  run, sub-agents (⤷n delegations), subdivisions, steps; wasted time
  hatched; steps on the fault's path red and spans the path runs through
  carrying a red rule; the decisive step ringed. Click a node to zoom into
  it, with a breadcrumb per run; double-click resets; a step click moves
  the shared cursor. A sub-agents' ledger beneath, folded away with the
  full account. The section keeps to the ink that carries information:
  the gutter names each row (run, sub-agents, parts, steps), each cell
  says what it is and how much, the breadcrumb appears only when zoomed,
  and one line per run names the longest part, the costliest sub-agent
  and where the decisive step sits. `demo/horizon` ships a
  SYNTHETIC multi-agent pair (an orchestrator delegating to a researcher,
  a coder with its own test span, and a verifier) to exercise it.
- **Where the time went** (`agentdiff/timing.py`, `report.timing`,
  story section *Where the time went*). Every recorded second of a run
  attributed to thinking, waiting on tools (each tool named, with calls
  and seconds) or the answer; the seconds in steps the reading marks as
  wasted (nothing new, a repeat, a dead end, an error, or after the
  answer's basis was complete) counted and named; the slowest steps; a
  rationale in sentences whose every number is in the ledger; the pair
  narrative says who took longer, by how much, and what share of the gap
  is wasted steps. A run with no latencies is unmeasurable, never fast.
  The page draws a waterfall per run (wasted steps hatched and named), a
  share bar, the tools ranked by cost, and a table view.
- **Retrieval quality, accuracy and time in the scorecard.** New rates:
  useful tool results (calls whose result fed the answer, over calls) and
  expected evidence retrieved (over the golden task's `expected_evidence`
  list); new spend rows: wasted seconds, share of time waiting on tools,
  and the accuracy score (mean `outcome.score` when a grader gives one);
  per-agent retrieval counts (no-information calls, dead ends, missing
  evidence) and time by category. `docs/PLAYBOOK.md` says how to show all
  of this online and in the room, and what to build next.
- **Debug session, on the body chart** (block *Debug session*, Evidence
  view; and a *debug* toggle on the story hero). The two runs over time
  — trunks, tool calls as branches, the alignment in the gutter — with
  the reading's phases drawn as state bands along each trunk (a tick at
  every transition, the phases named in the legend), marks beside the
  nodes for retries (↻: a call to the same tool after it returned an
  error, identical or changed arguments), model switches (⇄: a step
  whose recorded model differs from the one before), no-information
  steps (∅) and errors (✕), and the replay verdict written under the
  decisive step. The hero's stats rail gains tool errors, retries, model
  switches, no-info steps and transitions; its docked inspector gains the
  six layers of the step under the cursor.
  Per-run aggregates on top (model turns, tool calls, tool errors,
  retries, model switches, no-info steps, phases and transitions,
  tokens, latency, cost). For the selected step, six layers side by
  side with the aligned step of the other run: the model call (model,
  tokens, latency, confidence when recorded), the tool selection
  (against the other side's tool, with the argument diff), the tool
  response, the state transition, the output values the answer rests on
  that this step produced, and the replay at the decisive step — with
  the step's own, cumulative and run-total statistics. Clicking a cell
  moves the shared cursor (`agentdiff:select-step`), so the timeline,
  map and inspector follow, and their clicks move this block.
- **The evaluation scorecard, golden sets, offline and online, the judge
  beside the grade** (`agentdiff/scorecard.py`, CLI `eval`, `--golden`/
  `--policy` on `runs`, `batch` and `loop`, `--judge` on `loop`, block
  *Evaluation scorecard*, `docs/EVAL.md`). Per agent, every dimension an
  agent evaluation asks about, each a count or an interval over the runs
  listed: task success, correct tool called, answer grounded, policy
  compliant, no risk flag, stopped when done, no loop, no tool error,
  errors recovered — all with 95% Wilson intervals; latency, cost,
  tokens, steps and tool calls per run; risk against reward (reward =
  success rate, risk = share of runs with a flag, ratio = reward / risk,
  none when nothing was flagged); trajectory counts (repeats, cycles,
  loops, steps after done, no-information steps, step-limit runs, writes
  and blind writes, terminations); and the judging model's verdicts
  beside the grade with agreement and the 2×2 of grade × judge. A golden
  dataset (the tasks file with `expected_tools`, `any_of_tools`,
  `only_expected_tools`, `forbidden_tools`, and a `policy` with
  forbidden tools and patterns, `write_requires_read`,
  `verify_after_write`, `max_writes`) makes tool correctness and policy
  measurable; without one they read not measurable, never a guess. The
  card says whether it was offline (a golden set) or online (traces as
  recorded). `loop --judge` makes the judging model the grader, so tasks
  without an expected answer can be run; such traces say
  `graded_by: "model"` and keep the exact match as the reference. Loop
  page redesigned as statistics: KPI tiles (pooled success with
  interval, the paired difference with its interval and sign test, runs
  against budget, hypotheses kept/reverted/dropped, routing picks
  clear), success by iteration with interval bands and experiments
  marked, each experiment as a per-task dumbbell over the two pooled
  intervals, a grid of interval width per family per comparison, a table
  view, and the ledger with the statistics on every row. The variance
  block's per-metric reason is a note, not an empty state.
- **The agentic loop** (`agentdiff/planner.py`, `agentdiff/harness/loop.py`,
  CLI `loop`, block *Agent loop*, `docs/AGENTIC.md`). AgentDiff runs
  itself: given a task set and two agents it runs a baseline, compares,
  reads the failures, turns a finding into a prompt hypothesis, tests
  the hypothesis as a paired experiment (the agent with its current
  prompt against the same agent with the change, same tasks, same
  number of runs), keeps or reverts it on the paired result, spends
  further runs on the task families whose routing pick is still unclear
  (widest interval first), and stops for a stated reason. The
  controller is `planner.py`: rules over the engine's numbers, pure and
  deterministic, with a sentence attached to every decision — no model
  is in the control path, so the loop cannot be talked into a
  conclusion. Rules: one variable per experiment; a change is kept when
  it wins more tasks than it loses with no always-pass→always-fail
  regression, `kept` under a sign test below 0.05 and `kept
  (provisional)` otherwise; a kept change retires the agent's older
  runs and re-measures any task the experiment did not cover; a queued
  hypothesis whose source failure no longer reproduces is dropped, not
  run; equal rates over six runs a side are a tie no further run can
  break. Every iteration is a full `runs` analysis (page included) in
  `iter-NN/`; the ledger `loop.json` carries the state, every decision
  with its evidence, the pools, and is what `--resume` continues from;
  `LOOP.md` is the same in prose; the closing page carries the ledger as
  `aggregate.loop`. Prompt changes reach provider agents as the system
  prompt and command agents through `AGENTDIFF_SYSTEM_PROMPT`; runs
  under a kept change were recorded as `<agent>+p<n>` and the ledger
  names the relabelling. `--suggest AGENT=TEXT` queues a hypothesis of
  your own to test first. The feedback templates now cover the kinds the
  reading actually emits (unsourced answer value, contradicted by own
  observation, stale basis, unresolved error, meltdown onset, regression
  cycle, wrote before reading, unchecked write, unverified) and the
  `stopping` attribution category — before, a failing run's most common
  findings produced no sentence for the next prompt.
- **Statistics, checkpoints, replay, equality, and the holistic case.**
  *Equality of output* (`agentdiff/equality.py`, `aggregate.equality`,
  block *Output equality*): per task and agent, the distinct answers
  over the runs (after a named normalisation), the equality rate (runs
  agreeing with the majority), whether the majority matches the expected
  answer, and whether the two agents' majorities agree — the divergence
  of outputs at a glance, as dot strips per answer; folded per family
  into the router's features (`equality_rate`, `mean_distinct_answers`,
  `consistently_wrong_tasks`). *Checkpoints*: `Recorder.checkpoint()`
  writes the run-so-far beside the trace; the store keeps a
  `checkpoints` table (one per run and step, idempotent) that `watch
  --db` fills from every live update, `db checkpoints` lists, and
  `replay --from-step` resumes from. *A holistic rationale*
  (`router.rationale`, in `routing.json` and the Routing block): for
  each family and overall, who is picked and how surely, the interval
  against the runner-up, cost, latency, steps and tool calls per run,
  output equality, the diagnosed fault kinds, and what would settle an
  open pick — every number in it is in the table.
- **A second model judges the output** (`agentdiff/harness/judge.py`,
  CLI `judge`). A judging model — any provider, scripted for tests —
  reads the task, the final answer and optionally the steps, and returns
  solved-or-not, a score and a rationale; recorded as `outcome.judge`
  beside the existing grade with the model, the rubric, agreement with
  the prior grade and a `self_judged` flag when the judge is the agent's
  own model; applied to `outcome.success` only with `--apply`, which
  marks `graded_by: model`. The outcome block shows the judge's tag and
  its disagreement. The engine never calls a judge.
- **Trace Claude Code — live and after the fact** (`agentdiff/claude_code.py`,
  CLI `hook`, format `claude-code`). Claude Code runs shell hooks around
  every tool call and at the end of a turn; `python -m agentdiff hook
  --traces DIR --task ID [--expected …]` is such a hook: `PostToolUse`
  appends a `tool_call` step to `DIR/<task>__claude-code.live.json` (what
  `watch` draws as it grows), `Stop` writes the final trace from the
  session transcript — the assistant's text between calls as `reason`
  steps, each `tool_use` with its `tool_result`, the usage counts as
  tokens — and removes the live file. A transcript JSONL converts on its
  own (`convert session.jsonl`; the registry detects the shape). A run
  with no expected answer is written ungraded (`success: false`,
  `score: null`, a note) — never a guessed success. The same trace
  compares with any other coding agent's: run the other through the
  harness (`run --agent cmd:…`) or convert its log, and `batch` the pair.
- **Router features** (`agentdiff/router.py`, CLI `route`,
  `aggregate.routing`, block *Routing*). Per task family, every agent's
  success rate with its 95% Wilson interval, mean cost, latency, tokens,
  steps and tool calls, terminations, and — with reports — the fault
  kinds it tends to make; then the pick under an objective (`success`:
  highest lower bound, then cheaper; `cost`/`latency`/`steps`: best of
  those with a lower bound of at least one half). The pick's confidence
  is stated: *clear* only when the top two intervals do not overlap,
  *overlapping* (either) when they do, *insufficient* under three runs
  per candidate. `router_hints` is one line per family a router can
  act on. The demo's three-run families come out *overlapping* — as
  they should. (Agent selection — best single, portfolios, the oracle
  ceiling — stays in `routing.py` and the `select` command.)
- **A database for traces** (`agentdiff/tracedb.py`, CLI `db`,
  `--db FILE` on `route`). One SQLite file (stdlib): a row per
  trajectory with the SCHEMA JSON beside indexed columns (task, family,
  agent, model, run, outcome, termination, tokens, cost, latency, steps,
  tool calls, source, recorded time) and a row per step, with FTS5
  full-text search over step text where the build has it. `db import`
  is idempotent by trace id; `db summary`, `db query`, `db search`,
  `db export`; `watch --db` and `hook --db` ingest as traces land, each
  with its provenance. What comes out is the same `Trajectory` a
  directory would give; an invalid trace is refused, not stored.
- **The two runs over time — the story's hero** (`charts.body`, block
  `trace-body`). A super panel first: A beside B on outcome, decisive
  step, first divergence, and five paired stats from `metrics_delta`
  (steps, tool calls, tokens, latency, cost) with paired bars, then the
  semantic similarity mean, the confidence and the trade-off statement.
  Under it the body chart: each run a trunk along wall-clock time
  (cumulative latency); its thinking — plan, reason, decide, verify — on
  the trunk as squares and diamonds; every tool call a branch to a leaf
  placed within the call's own duration, filled when its result fed the
  answer, dashed when a dead end; the answer ending the trunk with ✓ or
  ✗ and its time. A's branches grow up, B's down, so the gutter holds
  the alignment: matched steps joined, drift in amber, a ranked
  divergence in red; the fault's path reddens the failed trunk and the
  decisive step is ringed. `d3.zoom` on time (wheel or drag; `+` `-`
  `0`; double-click resets; labels drop at a zoom too tight for them).
  A click opens the step in the inspector docked under the chart. The
  Evidence view keeps the trajectory map as its hero.
  **What the trunk measures** is a switch in the super panel: *tokens*
  (the default — the trunk's length is proportional to what each step
  produced, so a long-thinking step is long), *time* (each step's
  latency) or *steps* (one unit each); the ruler, the end labels and
  every tooltip follow, and the zoom resets on a switch.
  **At scale, the body folds.** At every zoom, steps of one run that
  land within 30 px of each other fold into a *bubble*: a capsule on the
  trunk spanning their time, labelled ×N and the dominant tool, with what
  is inside beneath it (tools by count, thoughts, errors, how many fed
  the answer), tinted red when the fault runs through it, dashed when
  every step inside was a dead end. The decisive step, the answers and
  errors never fold, so what matters stays a node at every zoom; the
  alignment lands on the bubble at each member's own time, one link per
  pair of places. Zoom in and a bubble splits into bubbles, then steps;
  click one and the chart zooms one level into it — details on demand,
  reconstructed as you go. A 306-step pair opens as two capsules and one
  ringed step. Pinned by `LongTrajectoryTest`.
- **AgentDiff Live — the deployed demo** (`web/build_live.py` →
  `web/live.html`, published as a claude.ai artifact). Two real Claude
  agents — *atlas*, told to normalise before arithmetic and verify twice,
  and *bolt*, told to use the fewest tool calls — solve the same task in
  the viewer's browser through the artifact runtime's `sample`
  capability, with the task's tools defined in the page (`convert_to_utc`,
  `datetime_diff`, `calculator`; `search`, `open` over a fixture corpus).
  Every thought between tool calls and every call streams into a step
  line, the newest pulsing; a browser-side diff follows (alignment by
  type, tool and argument overlap, outcome against the expected answer,
  first divergence), labelled the light version. The engine's findings
  for each task's recorded pair are precomputed and cached in the page;
  finished live runs are cached in the artifact's shared store and
  replay for anyone; traces save as SCHEMA JSON for `agentdiff batch`.
  Opened outside claude.ai the page replays the recorded pair and calls
  nothing. No public model endpoint is reachable from the build
  sandbox, which is why the agents run on the viewer's account.
- **Live: watch agents run.** `Recorder(stream=True)` writes the
  run-so-far to `<trace>.live.json` after every step and every
  observation, and removes it when the final lands. `agentdiff watch
  traces/` serves the page from localhost and pushes every change over
  server-sent events (`/events`; `/data.json` for scripts): finished
  pairs go through the ordinary engine and become reports; a trace still
  being written is handed over as it is, marked in progress, and **never
  analysed** — a diagnosis on half a run would flip around as it grows.
  The page's *Running now* section (story section 0) draws each running
  agent as a line of steps, the newest pulsing, new arrivals popping in,
  with tokens and latency so far and the last three steps in full; a
  live-only task is listed in the picker; when the pair finishes the
  story replaces the stream in place, without a reload. A badge says
  *LIVE · connected · n running · m compared · time*. `agentdiff watch
  --demo demo/traces --pace 0.4 [--loop]` replays the demo as if its
  agents were running now. The page's privacy claim holds: opened from a
  file it has no live data and the client does nothing; served, it
  listens to the server that served it and nothing else. The server
  lives in the harness package, the network boundary.
- **The loop back** (`agentdiff/feedback.py`, `report.feedback`, CLI
  `feedback`, story section *Next horizon*). Why anyone reads a diff: to
  change something. Each report now carries what the pair hands forward,
  derived read-only from its own fields: **step labels** — every step of
  both runs tagged `fault_enters` / `fault_carried` / `wrong_answer`
  (diagnosis), `dead_end` / `no_information` / `repeat` / `fed_answer`
  (the reading's roles), `spent_after_basis`, `invented_argument`,
  `error`, or `clean`, each with its source field — dense supervision for
  a process reward; **reward shaping** — the events those labels support,
  with sign, count and basis; a **preference pair** — chosen = the passing
  run, or the reconciled splice when the report has one (labelled an
  estimate with its confidence), rejected = the failing run, with the step
  they diverge at, in the prompt/chosen/rejected shape a preference
  loader reads (`feedback --jsonl`); **prompt suggestions** — one
  sentence per finding kind the reading located on the failing run
  (faithful to a wrong observation, spent after basis, wasted work, dead
  ends, repeats, invented arguments, …) plus one from the attribution's
  category naming the actual tools (*use datetime_diff rather than
  calculator*), each citing its finding and references and carrying the
  replay that would test it, each marked *suggested — a hypothesis until
  a replay flips the outcome*. A human's quality mark never becomes a
  prompt. The page's *Next horizon* section lists them with a copy
  button, the reward table, the pair, and a download of the signal.

## The story as three charts (v43)

The story view is now a numbered sequence — *1 · What happened, 2 · The
trace as a tree, 3 · Why, 4 · Reconcile, 5 · Take forward, 6 · Across
the batch, 7 · Cost* — and the first five sections open with a D3 chart
drawn on one shared idea: a run is a line
of steps, and everything worth understanding about it sits on that line.

- **What happened** (`AgentDiff.charts.story`): the reading's phases as
  bands over the step line; one mark per step shaped by its role (fed
  the answer, framed, decided, checked, dead end, repeat, error, the
  answer); an arc from the step that first produced each answer value to
  the answer, coloured by its basis status and marked ✗ when the value
  does not match the expected answer; the decisive ring (dashed while
  hypothesized, solid once replay-verified); the basis-complete tick and
  a hatched span for the steps spent after it.
- **Why** (`charts.why`): one bar per hypothesis at the engine's score,
  filled by status (leading, merged, plausible, ruled out); its evidence
  as marks — supports by evidence class (filled observable, dashed
  annotation, hollow stated), contradictions as ×; the margin as a
  bracket; the decisive window on the subject run's step line.
- **The trace as a tree** (`charts.tree`, new block `trace-tree`, story
  section 2): the pair as one hierarchy — the task at the root, each run
  a branch, the reading's phases, their steps, and under a step the
  answer values it first produced (`rests_on`, coloured by basis status,
  ✗ when wrong). Links along the fault's path (the attribution chain and
  the causal account of the failed run) are red; dead ends and repeats
  dashed; the decisive step ringed. Phases fold and unfold with a click
  or Enter (a phase of more than eight steps starts folded unless it
  holds the decisive step); a step opens in the inspector; a value
  selects the step that produced it. A collapsible tidy tree, animated
  under the same motion rule.
- **How it became a failure** (in *What happened*): under the step line,
  one cell per step whose state is read from the report — the fault
  (causal account / attribution chain: *fault enters* at the decisive
  step, *carried*, *wrong answer* at the commit), a ranked divergence,
  drifted from or same as the other run (alignment op), or only this run
  took the step. On a passing run the strip reads *how it stayed on
  track*. Each cell's tooltip names its source field.
- **Reconcile** (`charts.reconcile`, new block `reconcile`, story
  section 4): the report's counterfactual splice as three lanes — the
  passing run, the reconciled trajectory (the failing run's prefix, the
  passing run's decision at the cut, the passing run's steps after it),
  the failing run — with links from every reconciled step to the run it
  came from, the cut at the decisive step, ✓/✗ at the real lanes' ends
  and *est. success* at the reconciled one. Beneath, the strategy as
  numbered steps: keep, correct (the replay recipe's correction,
  verbatim), follow, replay (≥3, what it expects), expect (the estimate
  with its deltas, called a splice estimate with its confidence). Absent
  when the report carries neither a splice nor a replay recipe.
- **Take forward** (`charts.forward`, new block `take-forward`): the
  reading's located next actions as numbered pins on the step line,
  stacked when they share a step and red at the decisive one; a list
  numbered to match that quotes each `instead` verbatim with its reason,
  replay recipe and references; when the report carries a counterfactual
  splice, *what the fix buys* as actual-vs-estimate bars, labelled an
  estimate with its confidence.
- Every mark is focusable; a click or Enter moves the trajectory
  family's cursor, so the map's inspector opens the same step. Tooltips
  quote the report. Transitions run 380 ms and 0 under
  `prefers-reduced-motion`. Charts measure their host once attached and
  redraw on resize, so a phone gets the same chart at its width.
- **Long trajectories: details on demand.** Every step-line chart draws
  a *window* of steps at a readable size (at least 44 px each, so 24 on
  a desktop and 8 on a phone) and, when the run is longer than that, an
  *overview* of every step above it: a thin strip tinted by each step's
  state, the decisive step ticked, the window as a brush that drags, a
  click on the strip that centres the window there, arrows that page it,
  and a caption (*steps 12–35 of 305*). `←` `→` page, `Home` `End` jump,
  `a` shows every step compressed. The window is one piece of state per
  run per task, so the story, the forward pins and the reconcile lanes
  move together; `AgentDiff.charts.focus.{get,set,all}` drives it from
  outside. Arcs from steps outside the window start at the edge and say
  which step they come from; values whose both ends are outside are
  counted in the caption. The tree pages a phase of more than twenty
  steps: the page around the decisive step when it holds one, else the
  first, with *more* nodes at either end. A 306-step pair first-paints
  in about two seconds and the story stays under 6,000 px; pinned by
  `LongTrajectoryTest`.
- Charts draw once their host is in the document (one paint, not two)
  and again only when its width changes or a shared key repaints; the
  tooltip is one element; state maps are keyed by task and stay small.
- D3 7.9.0 is vendored under `web/vendor/` with its licence, inlined by
  the build; the page stays one offline file (about 1 MB). Build tests
  pin the licence and that no module of ours fetches through D3.

## Intervals on the confidence line, model internals as evidence (v42)

- **Per-step confidence interval.** `agentdiff.logprobs` now writes
  `model.interval` `{low, high, n, basis}` — the 95% normal interval of
  the step's mean token probability over its own scored tokens, `None`
  under three tokens. `uncertainty.{a,b}.interval` carries the series
  beside `series`, with `interval_basis` quoted from the traces. The
  page shades the band under each run's confidence line, breaks it at
  unscored steps, draws a whisker on every map node in the tokens
  column, and prints `[low – high] n=…` with the basis in the inspector.
  A basis beginning `SYNTHETIC` colours the legend key and says so.
- **pass^k band.** The reliability curve shades each point's recorded
  `ci95` (plug-in Wilson, raised to k) beneath the pass^k line with the
  `ci95_basis` in the legend; points without a `ci95` leave a gap.
- **Model internals.** The harness can stamp each step with the SAE
  features its text activates: `agentdiff.harness.neuronpedia` talks
  to the Neuronpedia API (`/search-all`, `/feature`, `/explanation/search`)
  with `NEURONPEDIA_API_KEY` read from the environment only, or answers
  from a `ScriptedNeuronpedia` table offline; `attach_internals(step,
  client)` writes `model.internals` `{model, sae, source, features[{index,
  activation, max_activation, label, tokens, url}], note}`. The network
  boundary is unchanged: only the harness package imports `urllib`.
- **`report.internals`.** Pure engine code diffs features across aligned
  steps (`only_a`, `only_b`, `shared` with signed deltas) and, at the
  decisive step, reports `exclusive_features` — what fired only on the
  failing side — as the *internal signature*. The signature is appended
  as `observable` evidence (path `internals.decisive.exclusive_features`)
  on the leading hypothesis and never changes a score, so a pair with and
  without internals ranks identically. Its note states the causal
  boundary: an activation difference is an observation until steering or
  ablating the feature and replaying flips the outcome.
- **On the page.** A `◈` mark beside every node that carries internals
  (red at the decisive step when a feature is exclusive there); an
  *internals* section in the inspector with activation bars, dashboard
  links and an `only here` tag on the exclusive feature; `synthetic` tags
  wherever the source is synthetic.
- **Demo.** `demo/telemetry` traces carry SYNTHETIC intervals and
  SYNTHETIC internals (labelled in every field) so the views can be seen
  without a key; the Colab notebook records real ones from an open-weights
  model through Neuronpedia.

## Evidence classes, overdetermination, meltdown, intervals, one confidence (v41)

- **Evidence classes.** Every `diagnosis.evidence` item carries
  `evidence_class`: `observable` (recorded tool input/output, answers,
  outcomes, alignment, effects), `annotation` (`quality`/`note` fields),
  `stated` (plan and reason text). Every hypothesis carries
  `evidence_classes: {observable, annotation, stated}` counts over its
  `supports`. At equal score a hypothesis with observable support ranks
  above one resting on annotations or stated reasoning alone; the
  verdict sentence ends with what the lead rests on ("on observable
  evidence (3 item(s); 1 annotation)" / "on annotations only — someone's
  judgement, verify by hand" / "on stated reasoning only"). Measured:
  identical kind and step outcomes to the previous engine on the same
  300-pair corpora in both conditions — the class is information, not
  a re-ranking of anything already decided.
- **Overdetermination guard** (`decisive_step.overdetermined`): the one
  signature a trace can show without a replay — the run *observed* a
  wrong value and then *asserted* a different wrong value of the same
  kind that reached the answer, both exclusive to this run. Correcting
  either alone leaves the other. The object is `{status: "possible",
  candidates: [{kind, step, value, role}], note, replay_recipe: [...]}`,
  mirrored into `joint_candidates`; the verdict and the card's CAUSE
  line say "possibly overdetermined … correcting either alone leaves the
  other". Anything looser (a visible pathology at another step) fires on
  distractors as often as on causes — the first two cuts of this guard
  did, at 35–130 of 252 single-cause scenarios — so the engine says
  nothing there. Corpus family `overdetermined` (manifest v7, nineteen
  families; typed-value domains only, else divergence_only): the engine
  flags 10/10 in both conditions and 0 of 290 elsewhere.
- **Meltdown onset** (reading finding `meltdown_onset`, R7): five or more
  consecutive observation steps that are one tool with one unchanged
  input — tool-choice entropy collapsed to zero while the run kept
  stepping; observable; take-forward "stop and re-plan when the last
  calls are one tool with unchanged input".
- **pass^k intervals**: each point of `pass_hat_k.curve` carries
  `ci95: [lo, hi]` — the 95% Wilson interval of the pooled per-run rate
  raised to k (`ci95_basis` states the plug-in assumption); `runs`
  prints `k=2:0.667 [0.21, 0.94]`.
- **One confidence vocabulary** (`agentdiff/confidence.py`):
  `{level, n, basis, verified}` with `verified ∈ hypothesized |
  replay-verified | replay-refuted | replay-mixed | n/a`; `n ≤ 1` can
  never be `high`. `diagnosis.confidence` (n=1, verified from the
  decisive step), `reading.confidence` (n=1), the verdict card and
  recommendations quote it; a recommendation from one task says
  "n=1; not a gain estimate" instead of "+100pt success (1/1 tasks)".
- **Hypothesis generators** are a registry (`HYPOTHESIS_GENERATORS`, one
  `HypothesisGenerator(name, fn, failed_only, single_failure_only)` per
  kind); `Ledger` is the public evidence registry (`_Ledger` kept as an
  alias). Behavior-preserving: the strict bench and the 300-pair
  corpora score identically.

## Any agent, replay from the CLI, why (v40)

- **Report `task` carries `expected`** (`{id, prompt, expected}`), so a
  replay can grade its rollouts from the report alone.
- **`diagnosis.decisive_step.verification`** is written back by
  `agentdiff replay`: `replay-verified` / `replay-refuted` /
  `replay-mixed`, with `decisive_step.replay = {verdict, replays,
  flipped, flip_rate, step, correction {input, output, borrowed_from |
  text}, provider {name, model}, runs [{run, success, termination,
  flipped}], note}`. The correction defaults to the passing run's
  aligned step, verbatim. The verdict card is recomputed and its
  `confidence` line reads `replay-verified (3/3 replays flipped the
  outcome)`; a page beside the report (`<report>.html`) is re-rendered,
  so the map's ring goes solid.
- **External agents** (`agentdiff/harness/external.py`):
  `--agent NAME=python:module:callable` — the callable receives
  `(task, tools)` and returns a SCHEMA trace dict or an OpenAI-style
  message list; `--agent NAME=cmd:TEMPLATE` — a shell command with
  `{prompt_file}` (task JSON) and `{out_file}`. The harness grades the
  answer, declares the termination (`agent_stop` with an answer step,
  `agent_error` without one — an empty answer step is appended so the
  trace stays valid — `infrastructure_error` on a crash or a non-zero
  exit), stamps identity and task, and names the file
  `<task>__<agent>[__<run>].json`; the trace carries
  `harness: {adapter, graded_by: "harness"}`. `trace_id` equals the
  file stem for every harness-written trace.
- **Provider options on the CLI** for `run`, `replay`, `why`:
  `--base-url`, `--temperature`, `--api-key-env` (the variable's name,
  never a key); scripted providers ignore them.
- **`agentdiff why REPORT --provider …`**: builds the narration brief,
  calls the provider once, ingests the text through the existing
  number-and-citation check, stores it under `narration` with
  `source: "harness-provider"` and `facts_in_brief`, prints it under the
  verdict card. A provider failure exits 3 and writes nothing. The
  covenant holds by construction: nothing but `narration` changes.

## The trajectory map redesigned (v39)

UI only; the report contract is unchanged. `web/blocks/20_trajectory.js`:

- **Geometry**: two lanes of at most 420px each, placed adjacent around
  a gutter of 240px (≥ 960px wide), 200px (≥ 720px) or 28% of the width
  floored at 84px, centred in the card. Below a 200px lane the excerpt
  line is dropped and rows tighten to 26px; the name is never cut — a
  name wider than its lane is squeezed with `textLength`.
- **Nodes** (`g.tj-hit`, one per visible step): glyph, `N · name`
  (`text.tjm-name`), a one-line excerpt (`text.tjm-excerpt`; output for
  observation steps, input otherwise), tokens (`text.tjm-tokens`), a
  `<title>` with the full recorded input and output (600 chars). Each is
  `tabindex="0"`, `role="button"`, `aria-label="A step 2 · name …"`,
  `data-side`, `data-i` (lane position), `data-index` (step index).
  Enter/Space select; ↑↓ move within the lane; ←→ cross to the other
  lane at the same position; the focused node is re-focused after the
  redraw a selection triggers.
- **Gutter labels** (`text.tjm-edge-label`, drawn with a surface-colour
  halo): `match`, `drift s`, `diverge s` on alignment edges;
  `claim value ✓|✗` on claim curves (`tjm-claim-label`); omitted when
  the gutter is under 120px.
- **Loop collapse**: three or more consecutive steps identical in type,
  name and input draw as one node with a `×N` badge (`text.tjm-loop`);
  clicking it expands the group (`▾ ×N` collapses again). Edges to
  hidden steps land on the group's node; one-sided stubs for hidden
  steps are not drawn.
- **Phase bands** (`rect.tjm-phase[data-intent]`): a 4px band at each
  lane's outer edge per `reading[side].phases`, tinted by phase order,
  labelled with the intent when the lane is wide.
- **Step detail**: `.tj-diff` with a word-level LCS diff of input and of
  output when both runs have text at the selected row and it differs
  (`<del>` only A said it, `<ins>` only B); capped at 400 words a side.
- The claim readout line is `aria-live="polite"`.

Tests: `tests/test_blocks_ui.py::MapRedesignTest` (geometry as hero and
in a column, no truncated names at 1440/390, keyboard select with focus
survival, word diff, ×4 collapse on a synthetic loop).

## Trust & behaviour, frameworks and domains, the timeline as branches

- **Trust & behaviour** (`agentdiff/trust.py`, `report.trust`,
  `web/blocks/24_trust.js`): per run, how the agent behaved — tool
  calls, distinct tools, thinking steps, whether it answered or was
  stopped and by whom, loops, retries, errors, sub-agents and depth —
  which permissions it used — effects read / write / undeclared, writes
  without a read, forbidden calls and patterns from the policy, calls
  that reach outside, MCP servers and handoffs when a framework is
  detected — how deterministic it is — the decisive step's replay
  verification, run-to-run consistency, a rerun's verdict when handed
  in — and how far the data can be trusted — adapter, grader, SYNTHETIC
  flag, the share of steps with measured latency and tokens, declared
  effects, spans. A transparent grade (start at 1.0, every deduction a
  sentence with its number) and a pair narrative. The block is a
  two-column ledger; first in the eval preset.
- **Tool behaviour and the dossier** (`agentdiff/toolprofile.py`,
  `report.tools_profile`, `web/blocks/25_tools.js`): per tool and per
  run, calls, distinct inputs, repeats, the longest run of identical
  calls (the same tool with the same input, whatever sat between),
  errors, wasted, latency, the agents that touched it, first and last
  step, fault-path and decisive marks, whether results fed the answer,
  whether it reaches outside; the per-tool contrast; **prompt
  suggestions** from six rules over the contrast (identical retries, a
  tool only the passing run used, an unproductive tool, tool errors,
  verify after the last write, outside calls), each with evidence and
  labelled a hypothesis; a narrative. The block is a ledger plus the
  suggestions with copy buttons; the dossier opens for any tool from
  any chart or table (`AgentDiff.tools.open`, the `agentdiff:select-tool`
  event, `charts.selectTool`).
- **Frameworks and domains** (`agentdiff/frameworks.py`,
  `agentdiff/domains.py`, `agentdiff frameworks`): conservative
  detection of the framework and protocols a trace came from (MCP tool
  names → servers, OpenAI Agents SDK handoffs, Claude Code, OTel GenAI)
  and of permission decisions; built-in domain specs (coding, research,
  support, data, computer use) that complete a golden task carrying
  `"domain"` with expected tool families, permission rules and stop
  rules. `docs/FRAMEWORKS.md` records what practitioners and papers
  talk about, what is covered, and the plan for production agents.
- **Where it mattered, as a tree**: the same architecture as the
  trace tree — run → sub-agents → clusters — with a cluster's bar as
  its impact, quiet stretches folded into a capsule node sized by the
  steps inside (log2), and details on demand: a capsule dilates, a
  cluster opens to its marks as leaves, a mark opens the step. The
  trunk drawing (one trunk per run, sub-agents as branches) and the
  even wall-clock variant remain as modes.

## Where it mattered: impact-weighted time, folded by importance

- **Impact** (`agentdiff/impact.py`, `report.impact`): every step scored
  by what it carried — the decisive step, the fault's path, the first
  divergence and ranked divergence rows, errors, retries, wasted seconds,
  milestones reached, the answer, tokens — with the weights published as
  `WEIGHTS`; steps clustered at sub-agent and phase boundaries, quiet
  stretches merged, long clusters split; each cluster with `impact`
  (0..1, the run's hottest = 1), `kind` hot / work / quiet, `reasons`,
  a `why` line, a `label` and its notable `marks`; lanes per depth-1
  sub-agent; narratives per run and for the pair. Recomputed when
  milestones are attached, so milestone marks appear.
- **Where it mattered** (`web/blocks/23_impact.js`, id `impact`): the
  focus-and-context timeline — two bands, one row per sub-agent, each
  cluster a box whose width is its impact (focus) or its seconds (even);
  consecutive quiet clusters constricted into one fold that opens on a
  click; a cluster opens to its marks; a mark opens the step. Second in
  the default panels and the time, agents and all presets.
- **The trace as a tree, folded**: on a run of more than 80 steps,
  subdivisions that carry nothing notable start folded into a capsule
  ("×N steps · tool"); anything on the fault's path, decisive, errored,
  wasted or carrying an answer value starts open; open all / fold quiet;
  "N of M steps shown". The long demo's tree drops from ~23,600px to
  under 2,500px with nothing notable hidden.

## Long-horizon replay: scope, the drift map, milestones, checkpoints

`docs/REPLAY.md` §Long-horizon is the guide.

- **Milestones** (`agentdiff/milestones.py`): a golden task's
  `milestones` (`id`, `label`, `evidence`, `in`, `by_step`, `by_seconds`)
  read against a run — reached, step, second, sub-agent, on time, in
  order, steps after the last with no progress — with a pairwise
  comparison per rung and a narrative. `batch --golden` and `runs
  --golden` attach `report.milestones` (`a`, `b`, `diff`, `narrative`,
  `source`) via `report.attach_milestones`.
- **Milestones block** (`web/blocks/22_milestones.js`, id `milestones`):
  the ladder — one stepped line per run over time or steps, a mark per
  rung (hollow when later than its deadline), never-reached rungs named;
  a mark opens the step; the table under the fold. In the agents, eval
  and all presets.
- **`rerun --from N --until M --span AGENT`**: scoped replay of a long
  run — the prefix from the recording, the segment replayed (self or a
  provider), the diff over the scope, `user_stop` at the edge;
  `span_range` resolves a sub-agent (nested spans included).
- **Drift map** (`rerun` results, `drift_map`): the horizon tree with
  the replay's verdict per node (in scope, differed, misses, first
  difference, reproduced); the reading names the first sub-agent that
  did not reproduce; the Markdown summary lists them.
- **`rerun --golden`**: milestones lost or gained by a replay, read like
  with like; `--cassette` serves a bundle's cassette.
- **`agentdiff checkpoint`**: a bundle at a step — `prefix.json`,
  `cassette.json`, `context.txt`, `checkpoint.json` (seconds and tokens
  so far, the span, milestones reached, the resume command).
- **Long demo** (`demo/horizon/generate_long.py` → `demo/horizon/long`,
  `demo/horizon/golden.json`, SYNTHETIC): two ~550-step runs across
  nested sub-agents; nine milestones; `comet-lh` stalls in package 6.

## Predictable replay: cassettes, `rerun`, `context`, and the pipeline

Harness and CLI; the report contract is unchanged. `docs/REPLAY.md` is
the guide.

- **Cassette** (`agentdiff/harness/cassette.py`): a recorded run's
  tool results, keyed by the call as the agent made it (name and
  canonical arguments; a raw search query keys as itself), replayed in
  order; `cassette.tools()` serves them as harness tools without running
  any tool code. A call the recording never made is a **miss**, kept for
  the report; the policy (`strict` / `empty` / `live`) says what the
  agent is told.
- **`agentdiff rerun`** (`agentdiff/harness/rerun.py`): replays every
  trace hermetically — the model's own turns and the cassette's world —
  through the recorder and grader, and diffs it against the recording
  (family, name, call, output, error per step; measurements ignored).
  `--provider` drives a different model through the recorded world: the
  first miss is where it departed. `faithful`, `first_divergence`,
  `differences`, the cassette summary and both outcomes per trace;
  `rerun.json`, JUnit, a Markdown summary, `::error` annotations; exit
  1 on drift. Every shipped demo trace reproduces, and a test keeps it
  so.
- **`agentdiff context`** (`agentdiff/harness/context.py`): the
  message list a model had before a step, rebuilt from the trace and
  labelled as reconstruction; for a report and `--row`, both runs'
  contexts at the aligned row and their unified diff.
- **The drive loop** hands a tool an argument string the provider could
  not parse verbatim, as one positional string, so a call is recorded as
  the model made it.
- **`.github/workflows/agentdiff.yml`**: engine tests; the replay job
  (rerun over the shipped traces, a two-pass byte-identical report
  check, the demo gate with SARIF); the browser suite. Every job is
  hermetic.

## The Panels view, the timing panels, and the quiet chrome

UI only; the report contract is unchanged.

- **Quiet chrome** (`web/blocks/_shell.html`, the closing "quiet" rules):
  no borders anywhere. A block is a small uppercase label, its chart, and
  air; tabs underline, chips and tags are tints, tables keep one hairline
  under the header. The data colours (A, B, the fault's red) are the only
  saturated ink. A block's question moves to its title's tooltip.
- **Where the seconds went** (`web/blocks/21_heat.js`, id `treemap`): a
  treemap per run on one scale — the longer run is the larger map — from
  `report.horizon[side].tree` (sub-agents and parts as boxes, steps as
  tiles, area = seconds) or, without a horizon, from `report.timing`
  grouped by tool. Light tiles think, solid ones call a tool, hatched =
  wasted, a red edge = the fault's path, the decisive step a heavier one.
  Click a box to zoom into it (a way back appears), a tile to open the
  step. The panels default opens with it: overview first, then the runs
  over time, then the heat map, the latency strip and the matrix.
- **The personal nudge**: when the page has recorded which block this
  reader opens and keeps most and it is not in the grid, one chip offers
  to add it first.

- **Panels view** (`web/blocks/00_core.js`, `#view=panels`): a grid the
  reader composes from any block — move, widen, remove, one to three
  columns — with presets (*time*, *tools*, *agents*, *eval*, *all*) and
  *what you use*, ranked by the page's recorded interest per block; kept
  in prefs (`prefs.panels`: `ids`, `wide`, `cols`) per browser. The hero
  and the reading strip stay out of this view.
- **Calls × time** (`web/blocks/21_heat.js`, id `heatmap`): a heat map
  from `report.timing` — rows per tool by seconds, then thinking and the
  answer; time bins; each cell A over B, darker for more seconds, hatched
  for the wasted share; row totals A · B.
- **Tool matrix** (id `tool-matrix`): per tool, A over B: calls, seconds,
  per call, wasted, errors, bars scaled to the larger of the pair.
- **Latency by tool** (id `latency-strip`): one dot per call at its
  latency, hollow when wasted, a tick at the mean, both runs per row.
- `AgentDiff.charts.selectStep` is now exported, so any block can move
  the shared step cursor.

## The reading on the page, graded rings, and a quiet first visit (v38)

UI only; the report contract is unchanged.

- **Reading block** (`web/blocks/08_reading.js`, id `reading`, group
  outcome): the eval reasoning layer rendered from `report.reading[side]`
  verbatim — A/B toggle defaulting to the failing run, summary, the
  validity warning when the measurement is not clean, phases, the
  `rests_on` table (value · status · first step · source · matches / not
  in expected / contradicts), why it ended, findings ordered observable →
  annotation → stated, take-forward as a list. Every step reference is a
  ⌖ chip that dispatches `agentdiff:select-step` with the step's
  alignment row, so the map, step detail and run lens follow.
- **Run lens** shows the reading's per-step role (`feeds answer`, `dead
  end`, `no information`) as a chip beside `decisive`.
- **Confidence-graded decisive ring**: the map draws the decisive step's
  ring by `diagnosis.decisive_step.verification`, never by score — solid
  only when `replay-verified`, long-dashed (`6,3`) while `hypothesized`;
  the attributed root stays short-dashed; the legend says which. Class
  names `tj-ring dec verified|hypothesized` / `tj-ring root`.
- **First visit**: no visitor-id toast (the You panel states what is
  stored); the reorder suggestion never appears before the second visit
  (a `visits` counter in durable storage).
- **Accessibility**: every root chart `<svg>` a block draws gets
  `role="img"`, an accessible name from the block's title and question,
  and a `<title>` (core post-pass after each render, lead lane included);
  the page has one `<h1>` — the task prompt; no CSS text below 11px
  (63 sizes floored) and no SVG tick label below 10px.
- `explain --html` renders phases from `reading.phases` (the first cut
  read the per-step list and printed empty spans).

## The verdict card, the demo, and sentences worth printing (v37)

Every pair report carries `verdict_card`: `{version: 1, lines: [{key,
text, source, step?, side?}]}` with keys `verdict`, `cause`, `cost`,
`fix`, `confidence`, in that order, computed last by `verdict.verdict_card`
so that every line quotes a section already on the report:

- `verdict` from the two outcomes ("A solved t; B failed.");
- `cause` from `diagnosis.decisive_step` — the step, the leading
  hypothesis's category, the verification state — with the mechanism
  taken from the trace's own step `note` when the decisive step carries
  one, else the leading hypothesis's statement; carries `step`/`side`;
- `cost` from `tradeoff.spend_delta_b_minus_a`, listing only the parts
  that differ, and "faster to nothing" when the cheaper run failed;
- `fix` from the failing (or costlier) side's first located
  `reading.take_forward` entry, carrying `step`/`side`;
- `confidence` from `diagnosis.confidence`, plus whether the decisive
  step is replay-verified.

A line with nothing to say is omitted — no `cost` when nothing differed.
The CLI prints the card first (`compare`, `demo`); the blocks page renders
it in a new **lead lane** above the hero (`web/blocks/04_verdict.js`,
registered with `lead: true`; lead blocks have one home, no layout
controls, and their step lines are chips that move the shared cursor).

New commands and flags: `agentdiff demo [-o DIR] [--open]` compares the
shipped pairs, writes the blocks report and prints the flagship card;
`compare --html PATH` writes the blocks page for one pair; `explain
--html PATH` writes a stdlib-rendered page of one reading
(`agentdiff/htmlout.py`). `web/blocks.html` is now the default report
template for `batch`, `runs` and `fleet`; `--template web/viewer.html`
keeps the earlier viewer.

Sentences with nothing in them are no longer emitted: success analysis
lists only the steps/tokens/latency actually avoided; recommendations
list only non-zero extra spend; a run's ending reads "termination not
declared" rather than "undeclared (not declared)"; an answer-step root
"committed to a different answer" rather than "made an incorrect tool
call". The demo agents' `model` labels are `sim-*` — they are scripts,
and vendor names implied a comparison of real models that never ran.
`agentdiff.__version__` matches `pyproject.toml`.

## Paired inference and clustered error bars (v34)

Two agents on the same tasks is a paired design, and a paired test has
far more power than eyeballing two rates; tasks that share a source are
not independent draws, and a naive standard error can be several times
too small (Miller, *Adding Error Bars to Evals*, 2024). `statistics.py`
gains three pure-stdlib tools and three surfaces use them:

- **`paired_inference(pairs, labels)`** — per-task outcome pairs
  (booleans, or success rates for multi-run tasks) → mean difference (A
  minus B) with a paired standard error and 95% interval, the
  discordant-pair counts, an **exact two-sided sign test** (McNemar's
  exact form) on the discordant pairs, and a verdict that refuses to
  distinguish below ten paired tasks — the denominator stated either
  way. Unpaired tasks are dropped and counted, never silently.
- **`clustered_se(values, clusters)`** — the cluster-robust standard
  error of a mean (the sandwich estimator with the G/(G−1) factor),
  reported beside the naive SE with their ratio and both intervals.
- **`runs`** writes `aggregate.paired_inference` for the two agents
  over the task set (per-task success rates paired) and prints it;
  **`fleet`** writes `fleet.paired_inference`, one entry per agent pair,
  so the ranking of means is accompanied by which orderings the tasks
  can actually distinguish; the **benchmark scorecard** carries
  `overall.clustered_by_cause` — scenarios in one cause family share a
  template, so the honest error bar on the accuracy is the clustered
  one, and the terminal scorecard prints both.

## The trajectory map (v32)

The report page grew two blocks that put the individual trajectories
themselves in front of the reader, and the pins that keep them honest:

- **Trajectory map** — each run as its own vertical lane, every single
  step a clickable node in run order (Tracks compresses; the map does
  not). The gutter carries the conversation between the runs: one edge
  per two-sided alignment row (solid matched, dashed drifted, red
  divergent), an open stub where only one run took a step — the agent
  named in its title, the other side of the gutter honestly empty —
  and a dotted claim curve where the same fact surfaces in both runs
  (red = contradicts the expected answer). Diagnosis overlays: decisive
  step ringed solid, attributed root ringed dashed, causal-account
  steps haloed; a contested diagnosis prints its abstention under the
  map instead of committing to a ring.
- **Claim readout** — a claim curve is never tooltip-only: clicking it
  (through a wider invisible hit twin) rings both endpoint nodes,
  writes the claim into a wrapping readout line — value verbatim,
  wrong/shared status, `A step i ↔ B step j` — and moves the family
  cursor to the carrying step; a `claims: N` footer chip cycles the
  edges without hover.
- **Run lens** — one run read end to end: A/B toggle defaulting to the
  failing run, every step expandable to its full recorded input and
  output, the diagnosis marks (decisive, root, on-account,
  no-source-argument) inline. Lens state — chosen side, open steps —
  is task-scoped and resets on task switch, like the cursor and the
  claim selection.
- **The family cursor grew a documented door** — the walkthrough's
  `agentdiff:select-step` CustomEvent fallback ("any module may listen")
  had no listener anywhere and fired into silence; the trajectory
  family's cursor now listens, so the documented path moves Step
  detail, Tracks, the map and the lens exactly as a hand click would.
- **Fits its column** — only the hero block gets the full-width lane,
  and the map's early 480px width floor clipped the entire B lane off a
  ~340px layout column; the map now draws in exactly the width its
  container has, with the label budget charging the index prefix.
- **Pinned honesty at scale** — browser tests computed from the reports
  they run against pin: one node per step (a 70-vs-76-step pair draws
  all 146 — no silent caps), one edge per two-sided row and one stub
  per one-sided row (never both), claim readout value verbatim with
  both endpoints ringed, batch task-switching resetting map, lens and
  claim state with no stale highlights, scrolling instead of squashing,
  and click-to-cursor sync at row 65.
