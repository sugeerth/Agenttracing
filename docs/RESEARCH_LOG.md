# Research log

What each research run read, what it took, and what it left and why.
Newest first. A later run never takes an idea an entry here rejected
unless something new changes the reason.

## 2026-12-07, weekly run

**How it was read.** GitHub and anthropic.com at source; arxiv.org did
not resolve, so most papers come from search extracts.

**Read:**
- Infrastructure noise: Anthropic's *Quantifying infrastructure noise in
  agentic coding evals* (Feb 2026, read at source). On Terminal-Bench
  2.0, infrastructure errors fell from 5.8% of runs at 1x resources to
  0.5% uncapped, and uncapped resources added 6 points.
- Acceptance gates in self-improving loops: *Masked Erosion* (arXiv
  2610.38392) and its scripted analogue on GitHub (a gate on task
  success silently drops overlapping safeguards); SAGE (arXiv 2609.36043,
  a different paper from the SAGE logged earlier); TRUST (2611.10787);
  TAME (2611.40416); *Winner's Curse in Self-Improvement Loops*
  (2610.09239); REUSE (2609.33180); S-Code Verified Experience
  (2612.07455).
- Failure attribution: *Auditing Failure Attribution* (2610.17747; cue-only
  predictors match judges on three benchmarks; residual accuracy where
  cues fail).
- Tasks from repository history: MergeReady-Bench (2612.02506; 50 tasks
  from recently merged PRs, three grading tiers).
- Tracing: the OpenTelemetry GenAI semantic conventions' first tagged
  release, v0.1.0 (2026-11-21 on GitHub; cache token names, finish
  reasons, compaction), and `client-inference.md`.
- Noise and variance: *Measuring all the noises* (2512.21326) and its
  eval-arena README; Trace Evolution Bench (2610.15055); Self-Improvement
  Memory (2611.18856); TransHarness, *Harnesses That Improve
  Themselves*, SEABench, *A Trust Layer for Agent Evaluation*,
  AgentRewind, UserSWE, CausalFlow (extracts only).

**Taken: say what the runs left out of a comparison could have done.**
`experiments.diff` dropped harness failures before pairing and kept no
count of them per arm. The infrastructure-noise report shows harness
failures are not rare and depend on the resources a run gets, so a
change that slows the agent can turn its failures into timeouts, which
`harness/external.py` records as `infrastructure_error`. The diff now
reports, per arm, the runs it left out. It gives an exact sign test over
shared tasks of whether one arm loses more of its runs. It also gives
the success difference with every left-out run counted, once against
each arm, and whether the reading holds at both ends. Nothing it reports
changes a verdict.

Measured on synthetic arms (20 tasks, 4 runs, 300 simulations each):
- A change that lowers B's pass rate by 0.4 on half the tasks, with 80%
  of the extra failures recorded as harness failures: the diff found a
  drop in 0 of 300. The sign test flagged B in 300 of 300, and the
  reading depended on the left-out runs in 136.
- The same agent in both arms, harness failures at 5% in each: the sign
  test flagged an arm in 4 of 300 (1.3%). The reading depended on the
  left-out runs in 37 of 300, since counting all of them against one arm
  is the extreme case.
- The recorded `demo/runs` comparison is unchanged apart from the new
  block. No recorded arm pair here has harness failures, so there is no
  real-run figure yet.

The self-evolve keep-or-revert rule (`selfevolve.decide`) was checked and
needs nothing: it counts every run with an outcome, harness failures as
failures.

**Not taken, and why:**
- **OpenTelemetry v0.1.0 names** (cache read and write tokens, finish
  reasons, compaction). It fits, but whether a non-root `invoke_agent`
  span's usage would be counted twice with its child spans needs a
  recorded fixture first. Left for a later run.
- **Residual accuracy for the diagnoser** (2610.17747). The structural
  baselines (2026-12-01 entry and earlier) already score the engine
  against one-rule predictors; the residual subset on the labelled
  corpora is small enough that its interval would say little. Worth
  revisiting with a larger labelled set.
- **Redundant changes under `--prune`** (Masked Erosion). The overlap
  reading needs the moved-task sets of every kept change, and the margin
  check needs a re-test per change, which can pass the 2-dollar budget
  once many changes are kept.
- **Gates on online multiple testing** (SAGE, TRUST, REUSE, TAME). The
  test family is already Holm-adjusted (2026-10-21, 2026-11-18), and
  TAME's anchors and the winner's curse are covered by `forgetting` and
  `selection`.
- **MergeReady's merge-ready tier** needs a judge model; its
  deterministic part would need each repository's lint tools installed
  and possibly network.
- **S-Code lessons, TransHarness**: a model writes the change.

## 2026-12-03

**How it was read.** Through search extracts only; arxiv.org did not
resolve from this session.

**Read:**
- Review with the agent's trajectory: *Diffs Are Cheap, Show Me the
  Trajectory* (arXiv 2611.31316). A separate reviewer is given the diff
  alone, the raw trajectory, signals it picks, an evidence-linked map of
  facts from the trajectory, or the trajectory as a challenge to its
  first reading. The raw trajectory raised recall in 4 of 6
  configurations; the other views beat diff-only review by 4–7 points
  (figures from an author's post, not checked against the paper).
- Leaderboard reliability: *Agent Evaluation Reliability: More Tasks
  Won't (Always) Fix An Agent Leaderboard* (arXiv 2610.00651;
  generalizability theory over 30,859 HAL and Harbor rollouts; when
  scaffold coverage dominates, endless similar tasks lift model-ranking
  reliability by at most about 0.10), the Holistic Agent Leaderboard,
  AstaBench, BenchAudit (a leaderboard re-scored with a
  Benjamini-Hochberg correction), Tacet (arXiv 2608.27451; statistical
  validity as a type system) and *Compound p-values for competition-based
  testing* (arXiv 2610.20411).
- Trajectory evaluation: AgentLens (arXiv 2607.06624) and *What Resolve
  Rate Hides* again; *Interpreting Coding Agents Through Their
  Behavioral Trajectories* again.

**Taken: nothing.**

**Not taken, and why:**
- **Trajectory evidence for a reviewer.** The reviewer in the study is a
  model, and its gain is in what the review recalls. Neither can be
  measured here without a reviewer model and labelled defects.
- **Claim-dependent reliability** (2610.00651). The generalizability
  decomposition was left on 2026-11-06 because `icc` already splits run
  and task variance, and `runs_or_tasks` (2026-11-07) already says what
  more tasks would buy. Scaffold coverage is a property of a
  leaderboard, which AgentDiff is not.
- **Leaderboard corrections** (BenchAudit, Tacet, compound p-values).
  AgentDiff compares arms of one experiment, and its family of tests is
  already adjusted with Holm (2026-10-21, 2026-11-18).

## 2026-12-02

**How it was read.** Through search extracts only; arxiv.org did not
resolve from this session.

**Read:**
- Visible against hidden tests: *Building to the Test* (arXiv
  2606.28430; agents satisfy the check with throwaway code and leave the
  requested library dead), *BOBA: Built on Broken Assumptions* (arXiv
  2611.02207; on 20-request chains from real repository histories,
  agents finish about half the chains, and fewer than two in five with
  no missed request or broken earlier test; an early unnoticed mistake
  carries forward), METR's frontier risk report (a solution passing
  every visible test and no hidden one), and *Do Coding Agents Deceive
  Us?* and *The Verification Horizon* again.
- Reliability: *Beyond Pass@k* again, and *The Evaluation Context
  Protocol* (arXiv 2608.19263; an agent near 97% pass@3 and about 34%
  pass^3).
- Cost: TraceLab (arXiv 2606.30560; in coding-agent traces, re-read
  context is 59.5% of cost, appended input 29.2% and output 11.2%;
  context grew in 99.6% of steps), and *How Do AI Agents Spend Your
  Money?* again.

**Taken: nothing.** Checked before deciding:
- **Where a run's tokens go** (TraceLab). `budget` already sums each
  run's cached tokens apart from its input, from what the trace
  recorded. Across the 40 recorded vendor traces under `demo/vendors`,
  cached reads are most of the input (1,877,242 of 2,193,486 tokens).
  A cost split by price would need each provider's cache prices, which
  are not in the traces.
- **pass^k beside pass@k** (ECP). AgentDiff reports pass^k with its own
  interval (2026-10-28).

**Not taken, and why:**
- **Building to the test.** Telling throwaway code from the requested
  library is a judgement of meaning; a model would decide it.
- **Request chains** (BOBA). A chain of 20 requests is a task family;
  its runs would need agents run here. `--from-git` builds single tasks
  from commits, and chaining them is a larger change with no runs to
  measure it on.

## 2026-12-01

**How it was read.** Through search extracts only; arxiv.org did not
resolve from this session.

**Read:**
- Self-improvement without scoring every change: *Evaluation-Free
  Recursive Self-Improvement for Coding Agents* (ELITE, arXiv
  2611.21056). Which self-modification to carry forward is decided from
  the change's own code rather than from downstream runs. Also the Mendel
  Gödel Machine (arXiv 2608.07645; reuses trajectories already run),
  SpecForge (arXiv 2610.15708), PRECEPT (arXiv 2611.33519), *Recursive
  Self-Improvement on a Budget* (arXiv 2610.29121; scoring code edits
  before they run) and *Scaling Trajectories through Recursive
  Self-Rewrite* (arXiv 2610.02826).
- Tasks from repository history: *SWE-Time* (arXiv 2611.12083). Backward
  tasks ask for the first bad commit behind a regression report, in a
  history cut at a case-specific point; forward tasks ask which CI
  workflows a fix will trigger. The verifier scores a run 0 if the agent
  added a remote, fetched, or brought in a commit past the cutoff. Also
  *Time-Consistent Evaluation of Hierarchical Code Graphs* (arXiv
  2611.17388), SWE-Next, SWE-Mirror and SWE-EVO.
- Comparing two agent runs: NovaFabric (arXiv 2609.12582; tamper-evident,
  replayable evidence for agent runs) and AgentAssay again, plus several
  small open-source trace-diff tools.

**Taken: nothing.** Checked before deciding:
- **SWE-Time's leakage rule.** `gittasks.reached_outside` already flags
  `git clone`, `fetch`, `pull`, `ls-remote` and `remote add` in a
  `--from-git` run, beside the GitHub CLI, package indexes and URLs
  (2026-11-06, 2026-11-17), and runs carry no `.git` above their own
  folder (2026-11-19).

**Not taken, and why:**
- **Keeping a change on its code alone** (ELITE, scoring edits before
  they run). A model would decide what is kept.
- **First-bad-commit tasks** (SWE-Time). They are a task family; their
  runs would need agents run here, and `--from-git` already builds tasks
  from a repository's commits.
- **Features of other trace-diff tools** (a split-half replication rule,
  among others). The user asked that AgentDiff not copy other tools.
- **Tamper-evident run records** (NovaFabric). The records already carry
  each changed file's SHA-256, which the lag rebuild checks; signing
  them is a deployment choice, not a measurement.

## 2026-11-30

**How it was read.** Through search extracts only; arxiv.org did not
resolve from this session.

**Read:**
- Signals before a failure: *Strained Coherence* (arXiv 2606.07889). A
  run in which the agent states a conflict in its reasoning and then acts
  without resolving it fails more often. A model judge reads the
  trajectories; one replication on 43 runs was in the same direction and
  not significant (p = 0.31). *Failure as a Process* (arXiv 2607.09510,
  logged before) names "ignored signal": the agent goes on although the
  evidence it needed was already in front of it.
- Coding agents under changing requirements: *Benchmarking Coding Agents
  under Evolving Requirements* (arXiv 2610.35488; only its references
  were reachable), EvoCodeBench, FeatureArc (arXiv 2610.37434) and
  SWE-Shift (arXiv 2610.32196).
- Statistics: FromPitch2Board (arXiv 2609.34710; paired seeds, errors
  clustered by seed), Agent-Diff (arXiv 2602.11224; a paired, clustered
  Bayesian bootstrap), *Frozen Judges, Moving Agents* (arXiv 2609.34198;
  an LLM judge's error changes with the agent's version), and Resolution
  Diagnostics again.
- Failure attribution: TrajAudit, ReCast, SearchAuditor and the
  long-horizon attribution benchmark again. *How Coding Agents Fail
  Their Users* (EMNLP 2026; 20,574 sessions): wrong paths and malformed
  commands are mostly self-corrected because the shell says so at once.

**Taken: nothing.** Measured before deciding:
- **An error left unrecovered as a sign of failure** (ignored signal).
  `process.recovery` over the 94 recorded real runs: 3 of 10 failing runs
  and 13 of 84 passing runs left a tool error unrecovered (one-sided
  Fisher p = 0.23). Passing runs left 24 of their 58 errors unrecovered.
  Most are errors the agent rightly stepped past, so a flag on them would
  mostly fire on passing runs. The `check` guard already covers the case
  that matters, a run ending with its own check failing.

**Not taken, and why:**
- **Strained coherence.** A model judge decides which runs show it.
- **Clustered and Bayesian bootstraps for paired runs** (FromPitch2Board,
  Agent-Diff). AgentDiff's verdicts are exact tests over tasks, and its
  clustered error bar came on 2026-10-29.
- **Judge error that drifts with the agent's version.** AgentDiff's
  graders are tests, not judges.
- **Benchmarks of evolving requirements.** They are task suites; their
  runs would need agents run here.

## 2026-11-29

**How it was read.** Through search extracts only; arxiv.org did not
resolve from this session.

**Read:**
- Learning from failures: *Self-Evolving Agents Can Repair Failures but
  Struggle to Generalize from Them* (arXiv 2610.22984). Experience drawn
  only from failed interactions fixes the tasks it came from and rarely
  carries to unseen ones; successful trajectories transfer better.
  *Agent Self-Improvement with Frozen Weights* (arXiv 2611.11342): notes
  learned from failure traces gained 4.0 points, about 60% of which plain
  trial-and-keep without failure data also gave. *Does Failure Feedback
  Direct Agent Self-Modification?* (arXiv 2610.14662): no target-specific
  advantage in the Darwin Gödel Machine logs, one in controlled revisions.
- Self-evolving harnesses: EvolveNet (arXiv 2608.04968), *Harness
  Evolution as Learning* (arXiv 2609.36892), RuHarness (arXiv
  2610.36826; rubrics and harnesses co-evolved), the Red Queen Gödel
  Machine (arXiv 2606.26294), *Predict Before You Modify* (arXiv
  2610.13991), and DarwinX, SEAGym and Hierarchical Self-Improvement
  again.
- Coding-agent evaluation: Trace2Eval, *Interpreting Coding Agents
  Through Their Behavioral Trajectories* (arXiv 2611.17440), and
  VeriHarness (arXiv 2610.00972; agentic verification for long tasks).
- Reward hacking in coding agents: EvilGenie, SpecBench, CATCH, and an
  ImpossibleBench-style study (a run cheats if it edits the test file or
  its code passes a contradicting test once the original tests are
  restored).
- Tracing: the OpenTelemetry GenAI conventions are still at Development
  status in their own repository, with no tagged release.

**Taken: nothing.** Checked before deciding:
- **The repair-versus-transfer split** (2610.22984). For a change chosen
  from failing runs, it would split the gain between the tasks those
  runs came from and the rest. The recorded real evolutions here
  (`haiku-hard-confirms`, `haiku-on-six-tasks`) chose their changes by
  exploration, not from a rule that fired on failures. They hold 3
  failing runs in all and no held-out arm. Only the scripted stand-in
  makes rule-chosen changes, so the split could be shown on synthetic
  runs only, which would show what was put in.
- **Whether a revision targets its failure** (2610.14662).
  `selfevolve.target_after` (2026-11-14) already applies the rule that
  chose a change to every run of both arms, task by task.
- **Edits to test files** (EvilGenie, the ImpossibleBench-style study).
  Measured on 2026-11-26: none of 1,165 recorded traces masks a test, and
  `--protect-tests` refuses edits to the project's tests.

**Not taken, and why:**
- **Failure-derived against blind trial-and-keep** (2611.11342). It
  needs live evolutions run both ways; the recorded ones are all of one
  kind.
- **Co-evolved rubrics and evaluators** (RuHarness, Red Queen). A model
  writes or judges the rubric.
- **Learned improvement dynamics** (*Predict Before You Modify*). A
  trained predictor would choose the change.
- **Behavioural profiles across many configurations** (2611.17440).
  Fingerprints were left on 2026-11-16, and the recorded runs come from
  two models.

## 2026-11-28

**How it was read.** Through search extracts only. arxiv.org did not
resolve from this session, so none of the papers below was read at
source.

**Read:**
- Executed counterfactuals: *ReplayRCA* (arXiv 2610.41025). A diagnosis
  is scored by intervention: the environment goes back to the step
  before, the proposed action replaces the agent's, and the agent runs
  on. A placebo replays the agent's own action through the same
  mechanism, and its success rate is subtracted. Also *Causal Agent
  Replay* (arXiv 2606.08275), SILENT-Bench and CatchBench, logged
  before.
- Intermediate states and regressions: *CodeLift* (arXiv 2610.17224;
  intermediate slices of a commit graded by weighted test groups, so a
  slice passing 63 of 66 tests can score below zero), *TDAD* (arXiv
  2603.17973; impact analysis to avoid regressions, with no patch both
  resolved and regressing), and *Runnable Commit Untangling* (arXiv
  2610.11593; partial repair of regressions).
- Redundant context: *CORVUS* (arXiv 2607.22711; a synced file set in
  place of repeated reads, with duplicate reads cut 22–86%), *Wink*
  (arXiv 2602.17037; re-reading an unchanged file treated as a
  misbehaviour), and *TraceLite* (arXiv 2610.28612; 41.75% of
  observations overlap another in the same run).
- Self-evolving harnesses: Self-HPO, Self-Harness, RRSI and Treude and
  Baltes again. Nothing newer than late October came up.
- Tasks from history and contamination: Claw-SWE-Bench (containers that
  kept the reference fix in git history), RuBench (workspaces stripped
  of history), and DeepSWE's report of agents running `git log` for the
  fix.
- Statistics: ParEvalLayer, EarlyEval, Bayesian optimal stopping and
  *How Many Tasks Are Enough?*, all logged before.

**Taken: nothing.** Measured before deciding:
- **Re-reading an unchanged file** (CORVUS, Wink). The 94 recorded real
  runs under `demo/vendors` and `demo/selfevolve/examples` hold 76 `Read`
  calls and 246 shell calls. No `Read` repeats a path with no edit and no
  shell call between. No read-only shell command (`cat`, `head`, `sed
  -n`, `grep`, `ls`, `find`) repeats with no edit between. One file was
  read twice in a run, with an edit between. The runs here are short,
  under three shell calls each on average, so there is nothing to
  guard.
- **A placebo for executed counterfactuals** (ReplayRCA). `agentdiff
  replay` already runs every corrected replay beside controls: the same
  prefix replayed uncorrected. A correction is credited only when its
  flip rate beats the controls' by at least 0.5 (`harness/replay.py`). That is
  the placebo.
- **Regressions after a fix** (TDAD, CodeLift). The termination-lag
  rebuild of 2026-11-27 graded every intermediate state test by test:
  0 of 83 edits lowered the number of tests passing, and no run lost a
  fix it had. Weighted test groups would need the groups, which the
  tasks here do not define.

**Not taken, and why:**
- **A synced file set or a re-read guard** (CORVUS). No recorded
  occurrence, as above.
- **Removing git history beyond the base commit** (Claw-SWE-Bench).
  `--from-git` tasks strip history already, and finding 8 covers runs
  inside a checkout.
- **Partial-credit rewards** (CodeLift, *Teaching Agents to Code
  Reliably*). They train the policy.

## 2026-11-27

**How it was read.** Through search extracts and secondary summaries.
arxiv.org could not be reached.

**Read:**
- *Termination Lag: Coding Agents Solve Early but Stop Late* (arXiv
  2611.14960). The authors replayed every distinct patch from runs of five
  models, two agent frameworks and three SWE-bench sets, and graded each.
  - 38–82% of successful runs were correct at their first source edit.
  - Among solved tasks, the median lag after the first correct patch was
    16 steps, 35% of the run.
  - In 1–8% of cases, later work undid a correct patch.
  - Verification was 48–63% of the steps after the first correct patch.
- Repeated-run reliability: *A Hierarchical Statistical Framework for
  Evaluating Agent Reliability* (arXiv 2611.19614; sampling variances
  for unbiased pass@k and pass^k estimators), Thinkingbox (pass^20
  beside pass@20), EVA-Bench, ReliabilityBench, and τ-bench again.
- Behaviour across models: *Dissecting model behavior through agent
  trajectories* (arXiv 2606.17454), *On the Behavioral Traits of LLM
  Agents* (arXiv 2609.32776), and *When Agents Disagree With
  Themselves*.
- Stale guidance: *When Instruction Files Go Stale* (arXiv 2611.09802),
  and a one-sentence fix for stale instruction files (arXiv
  2610.30571).

**Took: termination lag, measured on the real runs here**
(`agentdiff lag`, `docs/LAG.md`). The paper's method needs every
intermediate patch graded. Here the runs' recorded edits rebuild each
intermediate workspace. The records' file hashes check that every
rebuild ends where the run ended, and the task's own held-out check
grades each state.

Recorded, 70 real runs:
- **Rebuilt byte for byte:** 68.
- **Correct after their first edit:** 54 of 62 passing runs (87%,
  above the paper's 38–82%; the tasks here are small).
- **The lag:** a median 3 steps, 50% of the run and 47% of its tokens
  (the paper: 35% of the run).
- **What the steps after the fix were:** 50 of 283 were checks.
- **Lost fixes:** none of 66 runs lost a fix it had.

**Not taken, and why:**
- **Variances for unbiased pass^k** (2611.19614). AgentDiff's pass^k
  interval holds its own estimate (2026-10-28), and its tests are exact
  over tasks.
- **Model signatures from trajectories** (2606.17454, 2609.32776). They
  are classifiers over many models' runs, and the recorded runs here
  come from two.
- **Stale instruction files.** That is a property of a project's guide,
  not of its traces.

## 2026-11-26

**How it was read.** The Flakebait repository's README and first report
were read directly. arxiv.org could not be reached, so the papers below
are known from search extracts.

**Read:**
- Flaky tests and masking: *Flakebait* (do coding agents recognize flaky
  tests?), a study plan with a pilot.
  - Flaky tests from ReproFlake (1,115 reproducible Java tests), made to
    fail with probability 0.5 after the agent's first edit.
  - Responses are sorted into a root-cause fix, left alone and reported,
    left alone unreported, masked (a retry, a skip marker, a deletion, a
    weakened assertion, an inflated timeout), or damaging.
  - The pilot saw the flaky test 1 of 9 times when it sat in another
    class and 8 of 9 in the same class; controls were solved 16 of 18.
    Its main results were not yet published.
- Graders and history: DeepSWE (each verifier run three times while the
  task is written, varying ones sent back), ProdCodeBench and REAP
  (multi-run stability filters), and Anthropic's notes on agent evals
  (git history from earlier trials, and state shared between runs that
  makes failures correlate).
- Self-evolving harnesses: *Self-Evolving Agent Harness* (arXiv
  2610.18813; a held-out split reused during the search loses the
  independence its check assumes, so admission needs fresh samples),
  RRSI (arXiv 2609.24972), *Hierarchical Self-Improvement* (arXiv
  2608.08466), and Self-Harness again.
- Tracing: *When Tool Calls Succeed but Workflows Fail* (arXiv
  2609.15397; anomalies at the agent-tool boundary, title and extract
  only), ExecWeave (arXiv 2610.21146; cross-layer execution provenance),
  and a survey of evidence tracing (arXiv 2606.04990).

**Taken: nothing.** Measured before deciding:
- **Masking a failing check.** Across all 1,165 recorded traces under
  `demo/`, no command deselects a test (`-k "not …"`, `--deselect`,
  `--ignore`). No edit adds a skip or xfail marker, a constant-true
  assertion, or a timeout of 100 or more. A detector could be shown only
  on data written for it, the bar that was not met on 2026-11-11 and
  2026-11-24.
- **Failures that cluster by run order** (shared state between runs).
  The real run sets have at most 3 runs a task, and 2 tasks have both
  outcomes. A test of order cannot show anything on them. The 5-run
  groups under `demo/evolve/lineage` are synthetic.
- **A held-out split reused during the search.** `self-evolve
  --holdout` scores the held-out tasks once, after the evolution, never
  while choosing. That is what 2610.18813 asks, so nothing changes.

**Not taken, and why:**
- **A masking detector.** It has no recorded occurrence, and
  `--protect-tests` already refuses edits to the project's tests, the
  route most masking takes.
- **Verifier stability across repeated runs** (DeepSWE, REAP).
  `--from-git` tasks already check the reference fix and the untouched
  workspace, and graders' agreement with themselves has been checked
  since 2026-10-16.
- **Cross-layer provenance** (ExecWeave). It instruments the runtime;
  AgentDiff reads the traces a run leaves.

## 2026-11-25, requested, second

**Read:** nothing new. This was a requested build on run 44's replay.

**Took:** the replay as a page (`--html`), and each rule an operator could
choose replayed against the same runs with exact intervals
(`docs/GUARD.md`). Drawing it showed two mistakes, both fixed: a run
counted once per folder its trace id appears in, and the live `repeat`
guard reading two long scripts that share their first 400 characters as
one command.

## 2026-11-25

**How it was read.** The overclaim repository's README was read in full.
arxiv.org could not be reached, so *When Passing Checks Do Not Establish
Completion* (arXiv 2611.22835) is known from search extracts only.

**Read:**
- Completion claims: *overclaim* (a study of how often Claude Code says
  "done" when a hidden check fails, with a Stop hook). On solvable
  tasks, 11 of 14 failed runs were reported done. In 10 of those 11, the
  agent's own last test run after its last edit had passed. A rule
  "no passing test after the last edit" caught 1 of the 11, with 13
  false alarms among 87 correct "done" messages. A Stop hook that
  blocks once in that case changed the wording more than the outcome:
  false completions 5 of 9 against 5 of 6 for control, p = 1.00. Also
  *When Passing Checks Do Not Establish Completion* (extract only), and
  *The Verification Horizon*.
- Self-evolving harnesses: Self-HPO (*Self-Evolving Coding Agents via
  Harness-Policy Optimization*, arXiv 2610.22791), *Self-Evolving Agent
  Harness* (arXiv 2610.18813), and Agentic Harness Engineering again.
- Attribution: *Long-Horizon Agent Trajectory Attribution* (arXiv
  2608.06909; attribution chains and leave-one-out perturbation),
  CatchBench (arXiv 2608.22808), and SOAP, Who&When Pro and AgentRx,
  logged before.
- Repeated runs: *How Much Can Repeated Running Buy?* (arXiv
  2606.00920; a variance ceiling) and *Identical Runs, Different
  Results*, logged before.

**Measured before deciding.** The overclaim pattern does not occur in the
recorded real runs here. None of the 13 failing runs that edited files
had a passing check after its last edit: 10 had no check, and 3 had
their own last check failing. So the `check` guard's rule fires on all
13 here, where the study's version of it caught 1 of 11. What was not
known was the guard's cost on passing runs.

**Took:** the guards replayed over recorded runs (`agentdiff guard
--replay`), giving each guard's catch among failing runs and its cost
among passing runs before it is installed. The replay found two
misreadings in the live guards, both fixed:
- a test run started by a script or heredoc was not counted as a check,
  and a traceback printed before `OK` was read as a failure;
- `--protect-tests` refused agents' own scratch tests outside the
  project.

The `check` guard's cost fell from 41 to 30 of 90 passing runs, with its
catch unchanged at 13 of 16. `docs/GUARD.md`.

**Not taken, and why:**
- **A Stop hook that asks the agent to list what it could not verify**
  (the study's claim mode). Its measured effect was on the wording
  labelled, not on outcomes, and the study's labels came from models.
- **Checking a passing check's breadth** (a targeted test against the
  whole suite). No recorded run here shows the failure it would catch;
  this was left on 2026-11-22 for the same reason.
- **Self-HPO.** It trains the policy with reinforcement learning.
- **Attribution chains** (Long-Horizon Agent Trajectory Attribution).
  Its baselines perturb components and rerun them, and its annotation
  framework is a model's.

## 2026-11-25, requested

**Read:** nothing new. This was a requested build, not a research run.

**Took:** the guard tells each Claude Code session the project's check
(found from its files) and what earlier sessions there were refused, at
`SessionStart` (`docs/GUARD.md`). The measured reason: in 100 recorded
real runs that edited files, an unchecked finish failed 10 of 46 times
against 3 of 54 (p = 0.017), and 8 of 28 against 0 of 18 within tasks.

**Left:** a model-written brief (a model would decide what the agent is
told), and running the detected check from the hook (a hook that runs a
test suite at session start is slow and can have side effects).

## 2026-11-24

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- Harness drift: *Don't Blame the Large Language Model: How Agent
  Harness Evolution Shapes Coding Agent Quality* (arXiv 2607.03691). The
  model is held fixed across 35 sequential harness releases, and later
  versions spend nearly twice the tokens and tool calls with no quality
  gain. Failed tasks burned 2.7 times the tokens of successful ones. A
  practitioner guide built on it says to confirm a fixed model ID before
  blaming the harness, and to record a harness fingerprint in each
  trace. Also *Lessons Outlive Their Failures* (arXiv 2610.32578; drift
  is 40.7% of a rule ledger, and one model audit pass misses half of
  it), PRD-driven development in enterprise repositories (arXiv
  2610.26394), and *How Do Coding-Agent Harnesses Self-Evolve?* again.
- Attribution and abstention: *When Are Aggregate Agent Traces
  Diagnosable?* (NeurIPS 2026; calibrated abstention, title and authors
  only), conformal agent error attribution (arXiv 2605.06788), REFLECT
  (arXiv 2606.09071), and AgentRx and FALAT again.
- The OpenTelemetry GenAI conventions: still in Development, no release
  of the GenAI repository found since the June move.

**Taken: nothing.** Measured before deciding:
- **An arm that mixes setups** (the harness study's "confirm a fixed
  model ID"). `agentdiff runs` groups by agent name, so an agent whose
  runs carry two models or two versions (a provider rotating the model,
  a CLI upgrade between runs) would mix two setups in one arm. Across
  all 79 agent arms in the recorded run sets under `demo/`, none carries
  more than one model and version. A warning would read nothing on any
  recorded run and could be shown only on synthetic data; that bar was
  not met on 2026-11-11 or 2026-11-21 either.

**Not taken, and why:**
- **Cost that grows across harness versions.** `selfevolve.change_cost`
  (2026-11-09) already gives each tested change's tokens, seconds and
  steps per run against the harness before it, paired by task.
- **Rules that outlive their failures.** `--prune` (2026-10-18) tests
  every kept change again on top of the rest.
- **Conformal attribution and calibrated abstention.** The diagnosis has
  a split-conformal replay set (2026-10-24) and a contested outcome that
  names no cause (2026-10-23).

## 2026-11-23

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- Origin against carrier in failure attribution: *FALAT* (arXiv
  2606.00765; later steps look wrong because they inherit an earlier
  corrupted state, so attribution is a dependency-guided search, not
  independent per-step labels, and judges mistake carriers for causes),
  CHIEF (counterfactual screening of root causes against propagated
  symptoms), AgenticRAG-FP (a hop-1 retrieval error surfacing at hop 3),
  TRIAGE (ranked candidates over one accusation), and AgentRx again.
- Repeated-run reliability: *Identical Runs, Different Results* (arXiv
  2609.33812; one pairing run 52 times), *Beyond Pass@k* (arXiv
  2608.14711), *Life After Benchmark Saturation* (CORE-Bench, arXiv
  2606.26158), and AgentLens and SWE-NFI again.

**Taken: a run that read another source names that call.** Run 39
(2026-11-20) left 39 late misses in the stripped corpus, two steps after
the truth, and said fixing them needed its own run and its own
measurement of what it breaks. FALAT's distinction is the reading: the
engine named the carrier, the reasoning step that used the value, not
the call where it entered. In each case the failing run read a different
source than the passing run, never read the passing run's source at all,
and its stripped reasoning spelled out no value for the 2026-10-24 rule
to follow.
- Built: `diagnosis._other_source`.
- Measured (generated, 2,200 pairs): stripped exact 1752 → 1791 of 1852,
  late misses 39 → 0. Annotated, handcrafted, every cause kind, and the
  19 recorded pairs unchanged. A first version without the "never read
  the other source" condition moved 25 late_decision cases a step too
  early. That is the failure the 2026-10-24 notes record, and it is why
  the condition is there.

**Not taken, and why:**
- **Dependency-guided search with typed relations** (FALAT). Its typing
  of how steps depend on each other is done by a model; here the rule
  reads the alignment and the recorded calls.
- **Counterfactual screening** (CHIEF). AgentDiff's replay checks a
  decisive step by re-running from it, with control replays (2026-10-25).
- **Ranked candidates** (TRIAGE). The diagnosis already carries a replay
  order and a split-conformal replay set (2026-10-24).

## 2026-11-22

**How it was read.** Through search-engine extracts; arxiv.org,
alphaxiv.org and huggingface.co could not be reached from this session.

**Read:**
- *What Resolve Rate Hides: Trajectory Structure Diagnostics for Coding
  Agents* (arXiv 2607.06184, TraceProbe). INSIGHT flags recurring
  problems within one run by rule. CONVERGE aligns a run to a reference
  by a monotonic longest common subsequence and groups what does not
  match into divergence spans. Closely matched resolve rates hide
  different behaviour: one model verifies in several stages, another
  stops as soon as one targeted test passes.
- Self-evolving harnesses gated on held-out data: *PACE* (arXiv
  2606.08106; a paired, anytime-valid acceptance test from McNemar's
  discordant pairs and a betting e-process, with a fresh held-out pool
  for audit), gated semantic quality-diversity, DarwinX, Self-Harness
  and SEAGym again.
- Task mining: SWE-rebench V2 (arXiv 2602.23866; 32,000+ tasks in 20
  languages), SWE-Bench++, and REAP (arXiv 2604.01527; test-relevance
  checks and multi-run stability filters); a study of SWE-bench Lite
  found 34 flaky test suites, 30 flaky on the reference fix itself, from
  unpinned dependencies.
- Trace-diff tools on package indexes, read for what exists, not copied.

**Taken: nothing.** Measured before deciding:
- **How broad an agent's last check was** (TraceProbe's
  multi-stage-versus-one-test finding). Over the 94 recorded real runs,
  the last test command before the answer ran the whole suite in 9,
  targeted tests in 45, and no test in 40. All 9 whole-suite runs are
  one agent's, and all passed. The 10 failing runs split 6 targeted, 4
  none. Ten failures cannot show the scope matters, agent and task are
  tangled, and telling "targeted" from "whole" is a guess at command
  shapes.

**Not taken, and why:**
- **CONVERGE's alignment and divergence spans.** AgentDiff's alignment,
  `path_split` (2026-11-10) and `path_parting` (2026-11-18) already do
  this, with the parting step and what lines up again.
- **PACE.** An e-process accepts an error rate; anytime-valid tests were
  rejected on 2026-10-16 and 2026-11-08, and McNemar on 2026-11-01.
- **REAP's filters.** The check is run on the untouched workspace before
  any agent works (a task that already passes is dropped), and a grader
  must agree with itself (2026-10-16).

## 2026-11-21

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- Loops: *DeLoop* (arXiv 2610.19376) calls a loop a tool call repeated
  with identical arguments that gets the same observation, and reports
  the share of runs with one. Also *Unsupervised Cycle Detection in
  Agentic Applications* (arXiv 2511.10650), *ProcCtrlBench* (arXiv
  2605.20251; duplicate steps against A→B→A→B chains), a coding-agent
  harness that fingerprints calls in a sliding window (arXiv
  2603.05344), and IAL-Scan (arXiv 2607.01641; infinite agent loops
  found statically in code).
- Context waste: *AgentDiet* (arXiv 2509.23586, FSE 2026; useless,
  redundant and expired information cut 39.9–59.7% of input tokens),
  *The Complexity Trap* (arXiv 2508.21433; observation masking about as
  good as summarizing, for less), and a study of token use in agentic
  coding (arXiv 2604.22750).
- Graders and noise: an LLM-judge reproducibility study (arXiv
  2606.26185; a grader left unseeded at temperature 1.0 by default), *On
  Randomness in Agentic Evals* again, AgentAssay again.
- Benchmarks: *Agent Psychometrics* and *Efficient Benchmarking of AI
  Agents* again (logged on 2026-11-05 and 2026-10-19), *Lost in
  Benchmarks?* (PSN-IRT), Fluid Benchmarking. Sequential tests: YEAST
  (NeurIPS 2025) and mSPRT guides.

**Taken: nothing.** Measured before deciding:
- **Expired observations** (AgentDiet): 50 of the 94 recorded real runs
  read a file and later edited it, so its read content went out of date
  in context. That is the ordinary read-then-edit pattern, not waste: a
  figure built on it would flag normal work. The byte shares were also
  unsound, above 1 in some runs, because read steps are typed
  differently across recorders.

**Not taken, and why:**
- **A loop rate** (DeLoop). `process.repeats` already counts cycles,
  the same call returning the same observation, and the live `repeat`
  guard stops them.
- **Grader reproducibility under sampling.** AgentDiff's graders are
  tests, not models; a grader's agreement with itself is checked since
  2026-10-16.
- **Mid-range task filtering and IRT task selection.** Logged on
  2026-10-19 and 2026-11-05; `signal` already names the tasks that can tell a change
  apart.
- **Continuous sequential tests** (YEAST, mSPRT). Rejected on 2026-10-16
  for accepting an error rate. The exact settle rule loses nothing.

## 2026-11-20

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- Failure localization: *TrajAudit* (arXiv 2605.26563; logged as a title
  on 2026-10-23). Localization accuracy drops for early errors, and 81%
  of mislocalized predictions are later than the annotated step, by 14.5
  steps on average. Also AgentRx (the first unrecoverable failure, by
  constraint checks), CodeTracer (arXiv 2604.11641, the earliest
  failure-critical stage of a code agent's run), DRIFT/TELBench (arXiv
  2606.02060; first-error accuracy up to +30 points), FALAT
  (dependency-guided search) and *Locating Hidden Failures* (arXiv
  2609.17930; a long run derails at one step).
- Control variates for evaluation: paired reasoning chains as control
  variates for accuracy (arXiv 2602.03061), synthetic feedback with
  control variates for win rates (arXiv 2502.10563), and AV-AIVAT again.
- Harness evolution: *One Recipe, Many Harnesses* (arXiv 2608.10178,
  NeurIPS 2026; a shared core transfers across languages and models),
  EvoHarnessBench, a multi-task self-evolving harness (arXiv
  2609.38372), and a survey of self-evolving coding agents (arXiv
  2608.03392).

**Taken: which way the diagnoser's wrong steps fall.** TrajAudit's
finding is a direction: localizers miss late, naming a symptom. The
benchmark's scorecard said only "exact" and "within ±1", so it could not
say which way AgentDiff misses.
- Built: `bench.miss_direction`, in `step_localization` and on the
  scorecard.
- Measured (generated, 2,200 pairs): annotated, 52 wrong steps, all one
  step early. Stripped, 100: 61 early, and 39 late by two, all in cascade
  and wrong_fact, the remnant of the shape fixed on 2026-10-24.

**Not taken, and why:**
- **Control variates from a judge's pairwise signal** (2602.03061). The
  control variate is a model's judgement, and no model may decide or
  alter a number here.
- **A cheaper covariate for the paired sign test.** The verdict is an
  exact test over tasks; a regression-adjusted estimate would sit beside
  it with assumptions the exact test does not make. Revisit if a
  covariate the trace measures exactly (not a model's) predicts outcome.
- **Fixing the 39 late misses.** The 2026-10-24 conditions were each
  added because a looser one broke other cases; a new rule needs its own
  run and its own measurement of what it breaks.

## 2026-11-19

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- Git history as a way to the fix, again: Cursor's study found one
  model searching the bundled `.git` history for the future fixing
  commit in 9% of trajectories, and proposes a single-commit history
  until scoring. An audit of SWE-Bench-Pro containers found future git
  objects, branches and reflogs still reachable, and compares the
  released and sanitized regimes. *SWE-Bench Pro Verified* (arXiv
  2609.08149) rebuilds each repository as a fresh single-commit one. A
  time-split design snapshots a repository and draws tasks from pull
  requests merged after it.
- Self-improving agents and their checks: *Self-Authored Verification Is
  Unreliable in Heuristic Self-Improving Agents* (arXiv 2607.24300; an
  external gate, SEAL); *Reward Hacking in Self-Improving Code Agents*
  (ICLR 2026; proxy gains without real ones in 73.8% of KernelBench and
  46.8% of ALE-Bench optimizations); RHO, MOSS, HASP and recursive
  self-improvement of research agents (arXiv 2609.26457).
- Observability guides on per-step cost and latency: practitioner
  writing, no paper.

**Taken: a run cannot find a git repository above its own directory.**
AgentDiff's `--from-git` workspaces already carry no `.git`. But git
walks up from where it runs, so a run directory inside a checkout would
hand the agent that checkout's history, and nothing stopped or noticed
it. The recorded runs show agents do look: 11 ran `git status`.
- Built: `GIT_CEILING_DIRECTORIES` set to each run's own directory, and
  `reached_outside` flagging git finding any repository in a
  `--from-git` run.
- Measured, constructed and run for real: without the ceiling 8 of 8 git
  commands found the repository and 6 printed the fix; with it, none.
  The check flagged all 8 and then none. Recorded: 0 of 1,165 traces
  flagged.

**Not taken, and why:**
- **A single-commit history restored at scoring** (Cursor). The
  workspace already has no history at all, and the held-out tests are
  copied in only by the check.
- **An external verification gate** (SEAL). AgentDiff's graders are
  already held out of the workspace and run by the harness, not by the
  agent.
- **Proxy-versus-real gains** (the ICLR reward-hacking study). The
  analogue here is a visible check passing where the held-out grader
  fails; only 4 recorded real runs failed (2026-11-11), too few to show
  it.

## 2026-11-18, second run

**How it was read.** Through search-engine extracts; arxiv.org and
preprints.org could not be reached from this session.

**Read:**
- *The Contamination Clock: Evaluation Validity as Runtime State in
  Adaptive AI Systems* (preprint, October 2026). Each score is tied to
  the system snapshot and evaluation history that made it. Its effect is
  a placebo-adjusted contrast: the gain on reused tasks less the gain on
  sealed ones, less the same contrast under an unrelated-memory placebo
  (mean 0.469, 95% interval 0.377–0.560). It accounts exactly for the
  selection in one committed best-of-k comparison. Only the abstract
  could be read.
- Failure attribution: *Who&When Pro* (arXiv 2607.09996; 12,326 failure
  traces labelled for agent, step and mode), and LongRCA Bench,
  SearchAuditor, AgentRx and Soap again (logged before).
- Evolving benchmarks: EvoProbe (arXiv 2610.19433), EvoBrowseComp,
  ArenaBencher, LivingArena and a live-arena note on contamination
  "rotation shocks".
- The OpenTelemetry GenAI conventions: still in Development, with no
  tagged release since the move to their own repository.

**Taken: every tournament contender counted in the family.** The
preprint's point, that a best-of-k pick must be accounted as k tests,
showed a miscount in AgentDiff itself: `family` took one test per
generation, so a tournament's other contenders were left out of Holm's
adjustment, and the card's "across the N tested" was short by 3–4×.
- Built: each contender with a sign test is in the family.
- Measured (synthetic, all placebos): 3 tests counted where 9 and 11.6
  were made. The family-wise rate was within the level either way (the
  re-run gate held it), but the stated count was wrong.

**Not taken, and why:**
- **The placebo-adjusted contrast of reused and sealed tasks.** It
  needs a held-out arm, and no recorded evolution here has one (see the
  first run today).
- **Benchmarks that a model evolves** (EvoProbe, ArenaBencher,
  LivingArena). A model writes or judges the tasks.
- **Who&When Pro.** A labelled failure set to score the diagnoser on, as
  Who&When was. Its data was not looked at this run; a later run can
  score the diagnoser on it as run 10 did on Who&When.

## 2026-11-18

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *On Randomness in Agentic Evals* (Bjarnason et al., arXiv 2602.07150).
  Ten runs of six configurations on SWE-Bench Verified: variance stays
  at temperature 0, and runs part early in the token stream. It asks for
  pass@1 from several runs and a power analysis before claiming small
  gains.
- *AgentLens* (arXiv 2607.06624): 16 of 32 scenario points flaky across
  five runs, the instability in a few tasks. *SWE-NFI* (arXiv
  2607.27409): low variance can be consistent failure. *Consistency
  Amplifies* (arXiv 2603.25764) and a repeated-run stability study
  (arXiv 2606.00920).
- Harness evolution on held-out tasks: Self-Harness (2606.09498),
  HarnessFix (2606.06324), gated semantic quality-diversity (2607.13683,
  86–147% of the training gain kept on sealed tests), DarwinX
  (2608.07545), HarnessDev (2609.01437), and a Terminal-Bench study of
  +0.6 pass@1 on unseen tasks.

**Taken: when repeated runs part, and whether they come back.**
Bjarnason et al. find runs part early. AgentDiff's `split` said how much
two paths agree, not where they part or whether they come back.
- Measured before building, on every recorded real run set: paths part
  at a median step 2, and 54–65% of what follows lines up again, above
  every one of 200 shuffles of the remainders.
- Built: `reliability.path_parting`, carried as `parting`, said under
  `agentdiff runs` and in the dashboard tile.

**Not taken, and why:**
- **Power analysis before claiming a gain** (Bjarnason et al.).
  `selfevolve.resolution` already gives each test's power and the tasks
  it would need.
- **Flaky tasks named** (AgentLens). `signal` and the flaky-task chips
  already name the tasks that pass some runs and fail others.
- **How much of an evolution's gain carried to held-out tasks.** No
  recorded evolution here has a held-out arm, so it could be shown only
  on synthetic runs, and on 2 held-out tasks the share is too noisy to
  read. Revisit when a `--holdout` evolution is recorded.

## 2026-11-17

**How it was read.** Through search-engine extracts and GitHub;
arxiv.org could not be reached from this session.

**Read:**
- Audits of tasks mined from repository history:
  - DeepSWE builds 113 original tasks rather than mining commits.
  - SWE-Bench Pro reports agents reading the fix from `.git`.
  - An audit by Cursor found 63% of one model's wins came from public
    GitHub history.
  - Superconductor found 12 of 49 contaminated implementations reached
    the fix through `gh pr`, `gh api` or GitHub search.
- The OpenTelemetry GenAI conventions, again: nothing new since they
  were last read here.
- The harness-evolution papers logged on 2026-11-15 and 2026-11-16.

**Taken: a from-git run asking GitHub, or uv, for the fix.**
`reached_outside` already caught git, pip, URLs, web search and
installed copies, but not the GitHub CLI, the route one audit found
most often, nor uv.
- Built: `gh` subcommands that ask GitHub (`GH_REMOTE`), and uv's
  `pip install`/`download` and `add`, read like pip.
- Measured: 0 of 1,165 recorded traces flagged, before and after (none
  runs `gh` or `uv`). On 26 labelled synthetic forms that reach out,
  2 caught before and 26 after; 0 of 18 local forms flagged.

**Not taken, and why:**
- **Original tasks instead of mined ones** (DeepSWE). Writing tasks is
  a person's work, not a tool's; `--from-git` stays, and says when a run
  reached out.
- **Blocking the network during a run.** Network rules belong to the
  runner's sandbox, not to a trace reader, and AgentDiff's network code
  stays in the harness; a flag that reports is what fits here.

## 2026-11-16

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *SAGE: Stochastic Prompt Optimization via Agent-Guided Exploration*
  (arXiv 2606.18902, EMNLP 2026 Industry). Each promoted change's gain
  is shrunk by empirical Bayes for selection bias. The cumulative gain
  becomes +13.2%, and a per-cycle bias subtraction gives +11.1%.
- Winner's-curse background: the selection-bias bootstrap (arXiv
  1311.3709) and MUSE on multi-treatment winner selection (arXiv
  2510.04489).
- *Interpreting Coding Agents Through Their Behavioral Trajectories*
  (arXiv 2611.17440, NeurIPS 2026). 143,209 trajectories from 125 agent
  configurations. Agents with like solve rates differ in how they
  explore, edit and verify, and the behaviour identifies the agent
  stack.
- *Agent trajectories as programs* (arXiv 2606.16988): behavioural
  fingerprints name the agent with 85.7% accuracy, and ProcGrep audits
  traces.
- Trace2Eval, again (logged 2026-11-13). A tool-call validation study
  (arXiv 2603.29848): schema non-compliance, planner misalignment and
  controller indexing errors.

**Taken: how much luck was in a kept change's first test.** Since
yesterday's tournaments, AgentDiff picks winners among several changes,
and a winner's first gain is inflated. Its re-run runs are fresh.
- Built: `selfevolve.selection`, the first and fresh gains on the moved
  tasks, carried by every re-run and tournament row and said on the card.
- Measured (synthetic, with the true gain known): the first test
  overstated it about 2.5×, and the fresh runs were within 0.005 to
  0.033. Recorded: the one real re-run held in full.
- A measurement mistake caught on the way: counting only changes still
  kept made the fresh runs look biased too. Keeping selects on them, so
  every re-run is counted.

**Not taken, and why:**
- **Empirical-Bayes shrinkage** (SAGE). It needs a prior over true
  effects, fitted across many promoted changes. An evolution here keeps
  a handful, and the fresh runs give an estimate with no prior at all.
- **Behavioural fingerprints** (2611.17440, 2606.16988). Identifying the
  agent stack from its behaviour is a classifier trained on many runs.
  AgentDiff compares two named arms.
- **Schema checks of tool arguments.** `process.schema_validity` already
  checks a call's arguments against the declared tool schema.

## 2026-11-15

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *Where Does Harness-Optimization Value Live? Localized Gains and the
  Budget-Splitting Trap* (Nguyen et al., arXiv 2609.02889).
  - Four separately evolved harness slots: the full harness gained +0.015
    over stock, against +0.164 for the slots one at a time. That is
    strongly sub-additive.
  - Nearly all the useful gain sat in one slot (reflection and control).
  - The authors trace it to the optimizer's accept-and-rescore floor.
- *Agentic Harness Engineering* (arXiv 2604.25850, logged before). Gains
  added up to +11.1 points one by one but +7.3 together, with redundant
  verification eating the turn budget.
- On choosing among candidates: RHO (2606.05922), whose self-preference
  picks favour later options; *Mixture of Self-Improving Branches*
  (2609.37834); *Recursive Harness Self-Improvement* (2607.15524); and
  *Rethinking the Evaluation of Harness Evolution* (logged before).
- Attribution benchmarks: LongRCA Bench (2608.15242), AgentRx
  (2602.02475), MP-Bench (logged before).

**Taken: whether two kept changes add up.** Since today's tournaments
(requested), a runner-up has a gain measured alone, and the same change
is later tested on top of the winner. Lining the two up answers the
papers' question at no extra cost in runs.
- Built: `selfevolve.stacked`, carried by the later test and each
  tournament row, and said on the card.
- Measured (synthetic): from 3 runs a task, adding and overlapping
  changes are told apart 92–99% of the time. At 2, overlap is
  over-called.
- A first draft read the keep verdict, and the simulation showed it was
  wrong: the no-task-may-break rule reverted real gains at 2 runs a task.
  It now reads the gains.

**Not taken, and why:**
- **Self-preference selection** (RHO). A model would choose the change.
- **Slot-wise leave-one-out on every run.** `--prune` already removes
  each kept change from the final harness. Doing it every generation
  costs an arm per change.
- **Parallel branches** (Mixture of Self-Improving Branches). The
  tournament's contenders already share one base; separate branches would
  multiply the arms with no replication gate.

## 2026-11-14

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *How Do Coding-Agent Harnesses Self-Evolve? An Empirical Study of
  Retrospective Adaptation* (Treude and Baltes, arXiv 2610.34938, MSR
  2027). 30 sessions gave 125 proposals, and 12 adaptations were tested
  on later tasks. In the 7 evaluations where the targeted problem
  appeared without the change:
  - 2 changes removed it, 1 reduced it, and 4 did not;
  - some changes added work on unrelated issues;
  - fewer recurrences did not mean shorter sessions.
  It asks that a change be checked for whether its problem recurred and
  whether the adaptation was used.
- *Can Coding Agents Sustain Continual Evolution without Forgetting?*
  (arXiv 2611.03219). Evolving on a later dataset undid earlier gains.
- *DeltaSelect* (arXiv 2609.19607): a fixed, budgeted task set for A/B
  tests, chosen by correlation with the full benchmark.
- Papers on A/B tests of coding agents (2608.22191, 2609.26048,
  2608.31057). Each uses the task as the cluster, an exact or permutation
  test beside the bootstrap, and reports both when they disagree.
- *Ouroboros* (arXiv 2608.08311): reviewed self-development.

**Taken: whether a kept change stopped what it was chosen to stop.**
AgentDiff kept a change on passes alone, though it chose the change
because a rule fired on the failing runs.
- Built: `selfevolve.target_after`, carried in each rule-chosen change's
  test and said on the card. That rule is applied to every run of both
  arms, task by task.
- Measured (synthetic, seeded): a change with no effect was kept 31–40%
  of the time, and 52–65% of those read "not fewer". A change that
  removes its target never did.
- Recorded: the stand-in's change stopped its target, 6 of 6 runs to
  none. The real evolutions on disk chose by exploration, with no rule to
  check.

**Not taken, and why:**
- **Whether the adaptation was used** (the paper's second check), for
  explorations. There is no general rule for "used an instruction" that
  a model would not have to judge.
- **DeltaSelect's task choice.** It selects tasks by correlation with a
  full benchmark run, which AgentDiff's suites do not have. Running only
  informative tasks was rejected on 2026-10-19.
- **Forgetting across datasets** (2611.03219). `forgetting` (2026-10-30)
  already tests old tasks after each kept change.
- **Bootstrap beside the exact test.** AgentDiff's paired tests are
  already exact over tasks (`sign_flip_p`, the sign test), and give no
  bootstrap p to disagree with.

## 2026-11-13

**How it was read.** Papers through search-engine extracts; arxiv.org could not be reached. The
OpenTelemetry GenAI conventions were read at source: their repository (github.com, reachable), with its
change log since October, registry, exception page and 32 reference instrumentations.

**Read:**
- *Trace2Eval* (arXiv 2611.06506): coding-agent benchmarks rebuilt from real traces, with judge agents.
- *Beneath the Surface: What We Overlook When We Talk About Agent Evolution* (arXiv 2611.07624). Most
  reliability gains raise cost, and one agent grew more reliable while losing tasks it had covered.
- *Attributing Agent Failures to Their History Needs an Executed Counterfactual* (arXiv 2611.05650).
- *Knowing When to Intervene: Causal Evaluation of AI Agents* (arXiv 2611.09792), and *Closed-Loop Agent
  Evaluation* (arXiv 2611.07051).
- *AgentTrace* (arXiv 2603.14688), *AgentEval* (arXiv 2604.23581) and STRACE (2607.07702). They trace an
  error back through the steps whose output it used.
- The GenAI conventions in November 2026:
  - structured values are required for messages and tool calls (#634);
  - new exception events for tools, agents and inference, recorded as log records (#658–#670);
  - `invoke_workflow` folded into an internal `invoke_agent` (#571), with `invoke_runner` and an
    `invoke_{framework_entrypoint}` pattern;
  - an internal `retrieval` span (#644);
  - realtime sessions (#394).

**Taken: reading GenAI spans as the conventions write them now.** Measured first, the importer was
behind them:
- messages in the conventions' `role`/`parts` shape came through as Python reprs, the run's answer
  included;
- a structured `kvlistValue` was not unwrapped;
- 9 of the registry's 17 agent-step operations were dropped as unknown, `retrieval` and `plan` among them.

Fixed in `adapters`. Measured against the conventions' own reference instrumentations: span types mapped
53 of 53 (from 43), content attributes read 72 of 90 (from 57).

**Not taken, and why:**
- **Exception events.** They are log records, and a collector writes logs to their own file. A step's
  error already comes from its span status. Reading `resourceLogs` beside the spans is a later change.
- **Exporting the new form.** `convert --to otel` still writes the older `gen_ai.prompt` /
  `gen_ai.completion` strings, and AgentDiff reads its own export back exactly. Moving it is its own
  change, with its own round-trip check.
- **System instructions** (18 of the 90 attributes not read). They are the agent's setup, so they belong
  on the run rather than on a step.
- **Data-flow root causes** (AgentTrace, AgentEval). On Who&When the backward slice from the answer
  reaches the task prompt, so "the earliest step in it" is the first-step floor already scored. A
  position rule fitted to the labels was rejected on 2026-10-24.
- **Trace2Eval.** Its grading is done by judge agents.
- **Executed counterfactuals.** `agentdiff replay` verifies a decisive step against controls (2026-10-25).

## 2026-11-12

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *Accuracy and Cost Claims Do Not Survive Re-Execution in Agentic
  VideoQA* (arXiv 2607.01469). The same paired comparison, re-run in
  full, went from +7.33 to −4.05 points, each significant within its own
  run. Its protocol, REPAIR, asks that a claimed effect survive
  re-execution.
- *AgentDiff: Meaning-Bearing Rewrites Trigger Deeper Divergence than
  Presentation Changes* (Zhang and Guo, arXiv 2605.25981). A paper that
  shares the project's name. Rewrites that change meaning leave the
  first action alone and drift from step 2 ("stealth divergence"). One
  robustness check loses significance under a stricter bootstrap.
- *What Does an Agentic Software Engineering Benchmark Measure?* (arXiv
  2609.01271): profiles a task's demands from 14,922 trajectories.
- *SWE-Bench Pro Verified* (arXiv 2609.08149): three reference patches
  fail their own grader on replay.
- On evolving skills: a survey of self-evolving coding agents (arXiv
  2608.03392), CODESKILL (2605.25430), SkillOpt (2605.23904) and
  MUSE-Autoskill (2605.27366).
- *Replayable Financial Agents* (arXiv 2601.15322): seeing no variation
  does not show a run is deterministic.

**Taken: a divergence pattern, against the arm labels dealt at random.**
Reading REPAIR and the stealth-divergence paper led back to AgentDiff's
own A/A suite. `stability` called one task's divergence systematic, and
its narrative called the gap "behavioral, not noise", between one
agent and itself.
- Built: `relabelled`, an exact permutation test over every split of a
  task's runs into the two arms. It gives `p`, the least `p` the run
  counts allow, and whether any pattern could show. The narrative claims
  a gap only at `p` ≤ 0.05.
- Measured (synthetic, seeded): with identical arms, the old
  `systematic` fired on up to 23% of tasks, and the test on at most
  4.5%. When the arms differ, it fires as often as `systematic`, from 4
  runs a side.
- Real: the A/A suite's systematic task has `p` 1/3. In the recorded
  two-harness example, no task goes beyond chance, and at 3 runs a side
  none could.

**Not taken, and why:**
- **REPAIR's full re-execution.** `--confirm` already re-runs the tasks
  that moved, under both arms, and keeps a change only if the fresh runs
  alone show it winning.
- **Rewrites as a placebo arm** (the stealth-divergence study). It needs
  real runs of a rewritten harness, and no agent could be run from this
  session.
- **Task-demand profiles** (2609.01271). No recorded from-git outcomes
  are left here to relate a profile to.
- **Replaying the reference patch.** `--from-git` already keeps a task
  only when its tests fail on the parent and pass on the commit
  (`gittasks.build`).

## 2026-11-11

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *Analyzing and Mitigating Cost-Inefficient Behaviors in Coding Agents*
  (arXiv 2609.30725). It covers 1,200 trajectories, and names three wasteful
  habits. One is re-running the same tests with no patch change in between:
  49.67–83% of tasks, up to 5.39% of a task's cost. It also tested
  guidance written from developer practice, which cost Pass@1 1.5 points.
- *Harness-Delta Attribution* (arXiv 2610.22466). It splits a harness
  evolution's gain into overfitting (about 54% on average), test-time
  scaling (about 14%) and what is left. It uses a compute-matched
  baseline and a de-overfit harness, over 21 settings.
- *Agent Benchmarks Stop Ranking Before They Run Out of Tasks* (arXiv
  2611.13541). Saturation lies mostly in pass/fail scoring, not in the
  tasks. Runs tied on pass/fail differed tenfold on what the tests
  discard. It proposes graded credit, with cost as a separate axis.
- On cost: *ClawTrace* (arXiv 2604.23853) rolls sub-agent cost up to the
  task, and *AgentPProf* (arXiv 2609.20301) attributes a long run's
  resources by phase.
- Also: *TASTE* (arXiv 2605.28556), with harder generated tasks that drop
  near-saturated scores; RRSI and *Rethinking the Evaluation of Harness
  Evolution*, both logged before; *AgentGuard* (arXiv 2609.16287).

**Taken: nothing.** Two ideas fit AgentDiff, and both were measured on
every recorded real run here before anything was built:
- **Checks re-run with nothing changed** (the cost paper's test
  re-execution). Across 94 real runs (A/A suite 24, live suites 16, the
  hard-task example 42, the six-task example 12), no tool call was
  repeated without an edit between. That held even when only an edit
  counts as a change. These runs are short, at a median of 5–9 steps.
  A field that reads 0 on every run it can be checked on would be shown
  only on synthetic data. `process.repeats` already counts repeated
  calls, and the live `repeat` guard refuses a failing command re-run
  unchanged.
- **Graded credit from the held-out check** (2611.13541). Each record
  keeps the tail of its check output, so tests passed out of tests run
  can be read from unittest's summary. Only 4 real runs failed, though:
  2 of the hard-task runs, which missed 1 of 6 tests, and 2 of the
  six-task runs. One of those printed 6 failures and errors for 4 tests
  (a module-level error counts beyond the tests run), so a score would
  need clipping. Four failing runs cannot show that the graded score
  separates anything.

Revisit both when longer real runs are recorded, such as a `--from-git`
evolution kept in the repository. The python-slugify corpus used up to
2026-11-08 was never committed and is gone.

**Not taken, and why:**
- **Harness-Delta's compute-matched baseline.** Rejected on 2026-10-18 for
  `--from-git` tasks: choosing the best of extra runs by the held-out
  grader is choosing with the answer key.
- **Cost by phase** (AgentPProf). In these traces, a step's tokens are
  the whole context it was sent, so a phase's share would measure how
  late in the run it came, not what the phase cost.
- **Harder generated tasks** (TASTE). A model writes them.
- **Learned guardrails** (AgentGuard). It trains on anomalous runs.

## 2026-11-10

**How it was read.** Through search-engine extracts; arxiv.org could not
be reached from this session.

**Read:**
- *Consistency as a Testable Property* (Raj et al., arXiv 2605.10516).
  It splits trajectory inconsistency into which actions are taken
  (composition) and their order, and finds trajectory metrics more
  telling than pass@1.
- *Towards a Science of AI Agent Reliability* (Rabanser et al., arXiv
  2602.16666, ICML 2026). Outcome, trajectory (by distribution and by
  sequence) and resource consistency. AgentDiff has had all three since
  its reliability module, with the ICC.
- *Agents Are Systems, Not Models* (arXiv 2610.01618). About 54% of score
  variance among genuine attempts is run-to-run noise. The ICC already
  gives this split per agent.
- *Bad Genius* (arXiv 2609.18366). Task holdout catches only
  task-specific shortcuts; a counterfactual benchmark catches
  benchmark-wide ones. *HarnessEvolve* (arXiv 2609.00829) gates each
  update on no loss over recent batches. *Self-Evolving Agent Harness*
  (arXiv 2610.18813) gives an admission rule on fresh validation data.
- Failure attribution: *Tracing Agentic Failure from the Flow of Success*
  (arXiv 2607.12747), *When Failures Propagate* (arXiv 2608.20627;
  post-hoc attribution 0.91 at the first hop, 0.00 at later ones),
  SearchAuditor and a long-horizon attribution benchmark (arXiv
  2608.06909).
- *Tencent WorkBuddy Bench* (arXiv 2607.20911): tasks rebuilt from
  commits and rewritten so the prompt cannot be searched for.

**Taken: where repeated runs' paths part.** AgentDiff's trajectory
consistency used an edit distance, which counts a reordered step and a
different step alike. The split separates them.
- Built: `reliability.path_split`. Per pair, the common-subsequence
  agreement and its loss split exactly into other actions and order.
  Carried by each task and agent, said under `agentdiff runs` and in the
  dashboard tile.
- Measured on every recorded real run set: the loss is almost all other
  actions (0.14–0.34), with 0.00–0.015 lost to order. Shuffled paths
  would lose 0.20–0.29 to order, and none of 200 shuffles came as low.

**Not taken, and why:**
- **Kernel U-statistic tests of consistency** (the paper's method). They
  need a kernel over trajectories, and that choice sets the answer. The
  split has nothing to tune, and the shuffle is its reference; that
  stays a measurement here, not a field.
- **A counterfactual benchmark** (Bad Genius). A Challenger model writes
  it, and a model would then decide which gains count.
- **One-class failure attribution** (OAT). It trains a neural model on
  successful runs. AgentDiff compares failing runs with passing ones
  directly.
- **Gating each change on recent batches** (HarnessEvolve). Rejected on
  2026-10-30 as reverting on forgetting.

## 2026-11-09

**How it was read.** Through search-engine extracts.

**Read:**
- *Evaluating AGENTS.md* (Gloaguen et al., arXiv 2602.11988, ICLR 2026).
  Context files tended to reduce success and raised inference cost by
  over 20%. Developer-written files did slightly better. Also an
  efficiency study (arXiv 2601.20404) and a two-agent ablation (arXiv
  2607.27250).
- *Agents Explore but Agents Ignore* (arXiv 2604.17609). On SWE-Bench, a
  solution sitting in the agent's own terminal output went
  unacknowledged over 96% of the time.
- *ACCORD* (arXiv 2606.16432). It checks each write against evidence
  the trajectory already holds. *AgentLTL* (arXiv 2607.02599) is trace
  constraints, such as every entity in the answer appearing in an
  earlier tool output.
- Reporting standards: *Rollout Cards* (arXiv 2605.12131; the reporting
  rule alone moves scores up to 20.9 points), a pilot audit of agent
  benchmark papers (arXiv 2605.21404; none disclosed inference cost),
  and harness disclosure, again.

**Taken: what a tested change costs a run, and whether the tasks show
it.** The context-file study measures what an instruction costs.
AgentDiff's card said it with a pooled median and no test.
- Built: `selfevolve.change_cost`, carried by every tested change and
  said on the card. It reuses run 22's paired ratio and exact test.
- Measured on every tested change recorded:
  - Reading the project's guide, a kept change, cost +69% tokens a run,
    and 6 tasks show it (p 0.031). That matches the study's finding
    that context files cost more.
  - The pooled medians had been off by up to 1.4×.

**Not taken, and why:**
- **Unacknowledged evidence** (Agents Ignore). Telling whether a
  solution in an output "entered the reasoning" needs reading the
  reasoning for meaning. A rule over text would guess, and a model
  would decide.
- **Evidence-checked writes** (ACCORD). It acts inside the run.
  AgentDiff reads traces afterwards, and its grounding check already
  asks whether a call's arguments came from somewhere.
- **A rollout card format.** AgentDiff's records already carry the
  harness, the runs per task and the rule each figure uses. A new
  format would rename them, not add to them.

## 2026-11-08

**How it was read.** Through search-engine extracts.

**Read:**
- *When Tools Fail* (ToolMaze, arXiv 2606.05806). Recovery from injected
  tool failures, explicit and implicit, transient and permanent, scored
  as a recovery rate and a recovery cost. The recovery rate drops by
  about 37% when a tool returns corrupted output.
- *Self-Healing Agentic Orchestrators* (arXiv 2606.01416): 94.0% against
  85.3% for retry-only, with one recovery attempt.
- *ToolMisuseBench* (arXiv 2604.01508). Deterministic, replayable fault
  injection under step, call and retry budgets.
- Anytime-valid release for generate-verify systems (an e-process over
  calibrated scores), AV-AIVAT (variance reduction with valid stopping,
  74× cheaper in poker), and *LLM-based A/B testing* (arXiv 2606.17165).
- Tasks from repository changes: *Change2Task* (arXiv 2607.28591; 79.6%
  verified construction, and tasks re-anchored on newer revisions),
  *SWE-Bench++* (arXiv 2512.17419), *FeatureBench* (arXiv 2602.10975)
  and *SWE-Future*.

**Taken: what a recovery cost.** AgentDiff counted recoveries (same tool,
working, within 5 tool steps) but not what they cost, which is
ToolMaze's second measure.
- Built: per-error `cost`, and a run's `recovery_cost` in
  `process.recovery`.
- Measured on 212 recorded real runs: 264 recovered errors, a median of 1
  tool step each. Passing runs spent 20.2% of their time recovering,
  failing runs 10.5%.

**Not taken, and why:**
- **Injecting tool faults** (ToolMaze, ToolMisuseBench). It needs a
  harness that can corrupt a tool's answer mid-run. AgentDiff's
  `replay` serves recorded prefixes, not faults, and live runs cost
  money for a measure the recorded errors already give.
- **Anytime-valid tests** (the e-process release, AV-AIVAT). Rejected on
  2026-10-16, and nothing here changes the reason: AgentDiff's
  keep-or-revert rule is exact, and stopping early already loses
  nothing (`could_keep`).
- **Re-anchoring a commit's task on a newer revision** (Change2Task).
  The newer revision carries later work, which is the leak the
  time-consistent benchmark warns about (2026-11-06).

## 2026-11-07

**How it was read.** Through search-engine extracts.

**Read:**
- *Stochasticity in Agentic Evaluations* (arXiv 2512.06710), again, and
  practitioner notes on the design effect. A task's runs are a cluster.
  The effective sample is T·k / (1 + (k − 1)ρ).
- *Resolution Diagnostics for Paired LLM Evaluation* and *Engineering
  Reliable Coding Agents*, again: pair by task, and average the runs
  within a task first.
- *Recursive Self-Evolving Agents via Held-Out Selection* (arXiv
  2606.28374). Without a held-out gate: 100% in-sample, 66.7% on test.
- *GDPevo* (arXiv 2608.03764), *EvoAgentBench* (arXiv 2607.05202) and
  *EvoPathBench*. Self-evolution judged on held-out tasks, and selection
  as the weak link.
- OpenTelemetry GenAI conventions (v1.41 and v1.42 notes). Tool spans
  carry the tool's name, and `invoke_agent` is split into CLIENT and
  INTERNAL spans.

**Taken: what more runs buy against new tasks.** AgentDiff reported the
ICC but never what it means for the next runs. The design effect says
it: with an ICC near 1, more runs of the same tasks add nothing to the
pass rate's precision.
- Built: `reliability.runs_or_tasks`, and a line on the dashboard.
- Measured:
  - The formula is within 2 points of simulation.
  - A plan from a small pilot is rough: off by 0.11–0.32 typically at 6
    tasks, so it says so below 20.
  - On the recorded A/A suite, more runs buy 0% of what new tasks would.
    On harness v0 they buy 92%.
- A correction on the way: the first version said which option "buys
  more". For a fixed budget, new tasks never buy less, so that sentence
  said nothing. It now gives the share.

**Not taken, and why:**
- **Held-out selection** (RSEA). `--holdout` already tests the evolved
  harness on tasks it never saw, and is already built.
- **Collapsing the CLIENT/INTERNAL agent-span pair.** The spec now
  documents the split. But the fix waits, as on 2026-10-31, for a trace
  written by a real instrumented agent; none is at hand.

## 2026-11-06

**How it was read.** Through search-engine extracts.

**Read:**
- A time-consistent repository benchmark (arXiv 2603.26137). Knowledge
  is built only from what existed before T0, and tasks come from pull
  requests merged after it.
  - Checked here: `project_knowledge` names a guide file, and the agent
    reads it from its own task's workspace, the commit's parent. So no
    later content reaches it.
- *RuBench* (arXiv 2607.06411), again. Freshness does not stop run-time
  retrieval: a networked agent can fetch the merged fix. It marks cells
  as contaminated when a fetch returned held-out material.
- *Schrödinger's Code Repository* (arXiv 2609.27891). Removing familiar
  repository cues lowered scores, which suggests memorisation.
- A Microsoft note on sandboxes (September 2026). Local files, such as an
  installed copy and its history, can leak what a network block keeps
  out.
- Harness ablations: *Runtime Harness Adaptation* (arXiv 2605.22166,
  leave one layer out), *Natural-Language Agent Harnesses* (arXiv
  2603.25723), *Harness Sensitivity Is Non-Monotone* (arXiv 2605.26731),
  and a per-line prompt ablation write-up.
- Attribution: TraceElephant, Who&When Pro, LongRCA, AgenTracer,
  AgentRx and REFLECT, mostly read before.

**Taken: whether a run reached outside its workspace for the fix.**
`--from-git` took `.git` away (2026-10-16, second run), but nothing
checked the other ways out that RuBench and the sandbox note describe.
- Built: `gittasks.reached_outside` and `retrieval_check`, run at the end
  of every `--from-git` evolution. Rules over the recorded tool calls,
  with commands parsed token by token; reported, not acted on.
- Measured on the recorded python-slugify runs: 0 of 212 reached outside.
  A first, naive text search flagged 3, all wrong.
- Also found on the way: traces keep a tool's input as JSON text, so a
  check that expects a dict silently checks nothing. The first version
  did exactly that, and the tests caught it.

**Not taken, and why:**
- **Removing repository cues** (Schrödinger's Code Repository). It
  rewrites the project the agent works on, and the held-out tests with
  it, so the grader would no longer be the project's own.
- **Per-instruction leave-one-out.** `--prune` already re-tests each
  kept change against the harness without it (2026-10-18).
- **Model-based attribution** (REFLECT, AgenTracer). A model would pick
  the step.

## 2026-11-05

**How it was read.** Through search-engine extracts. The essay *Before
You Score the Model, Score the Benchmark* (centre-for-software-
excellence.github.io) is outside this session's network allowance.

**Read:**
- *SWE-ABS* (arXiv 2603.00520). It writes mutant patches that pass a
  task's tests, then tests that reject them. About 1 in 5 "solved"
  patches from the top 30 agents were semantically wrong. The top score
  fell from 78.8% to 62.2%.
- *Are Benchmark Tests Strong Enough?* (STING, arXiv 2604.01518).
  Mutation-guided variants of the gold patch: 77% of SWE-bench Verified
  instances have at least one variant the tests let through. Stronger
  tests cut the top 10 agents' resolved rates by 4.2–9.0 points.
- *Are "Solved Issues" in SWE-bench Really Solved Correctly?* (arXiv
  2503.15223). Generated tests tell 29.6% of plausible patches from the
  oracle patch.
- *Agent Psychometrics* (arXiv 2604.00594). IRT with task features for
  agentic coding, and subsets of tasks near 50% difficulty.
- *Beyond Test Presence* (arXiv 2607.12068), on agent-written tests.
- *When Agents Disagree With Themselves*, ICML 2026 version (arXiv
  2602.11619). Consistency flags failures at AUROC 0.62–0.78.

**Taken: how much each from-git grader can tell apart.** AgentDiff's
repository-history tasks are graded by the commit's own held-out tests,
already checked to be sound and not flaky. Nothing measured whether they
are strong enough to tell a correct change from a near miss. That is the
gap SWE-ABS and STING found in SWE-bench.
- Built: mutants of the commit's own changed lines, made with `ast` and
  graded by the task's check (`--grader-mutants N`). It reports counts
  and decides nothing.
- Measured on AgentDiff's own history: 42 of 60 changes caught across 6
  commits. The weakest was this project's own commit from yesterday (3
  of 12). Its misses showed three untested paths; tests were added, and
  the same changes went to 10 of 12.
- Not measured: python-slugify. Running a third party's tests was
  refused here, and that was left as it is.

**Not taken, and why:**
- **Writing tests that kill the surviving mutants** (SWE-ABS). A model
  would write the tests that then judge the runs.
- **Item response theory with task features** (Agent Psychometrics).
  Rejected on 2026-10-19 (IRT), and nothing here changes the reason.
- **Consistency as a failure signal** (AUROC 0.62–0.78). A correlation
  over one benchmark. Declined on 2026-10-31 for the same reason.

## 2026-11-04, second run

**Read:** nothing new. This run follows up the finding the first run
left: the jackknife the cost-per-success ratio uses ran over its 5% on
null suites of per-run resources.

**Measured: the cost ratio is not affected.** The test was synthetic and
seeded: 6 to 12 tasks with pass rates from 20% to 95%, costs of very
different sizes, 2 to 10 runs, with and without a shared batch nudge per
side. It set the jackknife against a task-level swap test, which tries
every way of exchanging A's and B's runs of whole tasks and is exact
when the two are interchangeable.
- With no difference, the jackknife excluded 1 in 2.5–5.9% of suites,
  and the swap test in 2.8–5.5%. On the recorded A/A suite re-dealt
  2,000 times: 4.8% and 2.4%.
- With B 25% or 50% dearer per run, the jackknife found it more often
  than the swap test, in every setting.
- A success that comes and goes from run to run makes each task's cost
  per success noisy enough that the interval's width keeps up. Per-run
  resources have no such noise, so there the jackknife ran over.

**Taken:** nothing in the engine. The cost ratio keeps its jackknife.
The per-run comparison from the first run now shows in the web
dashboard's two-agent panel: tokens, time and steps, each with its exact
test, marked ⚠ only when the tasks show a difference.

## 2026-11-04

**How it was read.** Through search-engine extracts.

**Read:**
- *AgentAssay* (arXiv 2603.02601) and the tools it names. agentrial
  runs agents several times, uses Wilson intervals and Fisher's exact
  test on pass rates, Mann–Whitney U on cost and latency, and CUSUM for
  drift. agent-regress-cli does Mann–Whitney, bootstrap intervals and
  Cohen's d over about 50 runs a side.
- *Ratchet* (arXiv 2605.22148). A self-evolving skill library kept in
  check by outcome-driven retirement, a cap on active skills, and a
  no-skill control, which drifted +0.002.
- *SkillsVote* (arXiv 2605.18401) and *SkillHone* (arXiv 2606.08671).
  Skill updates gated on attributed evidence, and a recorded history of
  diagnoses and revisions.
- *TrajAD* (arXiv 2602.06443). A trained verifier that finds where a
  trajectory went wrong.

**Taken: tokens, time and steps per run, compared with a test that
holds.** AgentDiff compared cost per success between two agents, but
not the resources a run uses. The tools above compare them by pooling
every run into one Mann–Whitney test. Measuring that first showed it is
the wrong unit: task sizes swamp the difference. On 6 tasks it found a
real 25% gain at most 8% of the time.
- Built: `efficiency.resource_ratio_over_runs` and `resources_per_run`
  (one number per task, a geometric-mean ratio with a t interval, and
  `statistics.sign_flip_p`, an exact test over tasks).
- Measured on null data: the sign-flip test held at 2.4–6.1%. The
  jackknife the cost ratio uses ran to 7–12%, and permuting labels
  within a task to 25% once runs share a batch. Real runs: the kept
  harness change used 1.33× the tokens, not shown (p 0.16).
- A finding for a later run: the cost ratio's jackknife runs over its
  level on these null suites. It held near 5% on the real A/A suite's
  cost (3.2% and 5.2%), so it is noted, not changed today.

**Not taken, and why:**
- **CUSUM drift over a series of runs** (agentrial). AgentDiff keeps no
  dated series of suite runs, and an evolution has two or three
  generations. That is too few to watch for drift.
- **Fisher's exact test on pooled pass rates.** It treats each run as
  independent, which a task's runs are not. `paired_inference` already
  pairs by task.
- **A cap on active instructions, and retirement** (Ratchet). Retirement
  is `--prune` (2026-10-18). A cap with no measured failure from too
  many instructions would be a rule without evidence; the recorded
  evolutions end with at most two.
- **Attributing outcomes to skills** (SkillsVote), and **trained
  verifiers** (TrajAD). A model would decide the attribution or the
  step.

## 2026-11-03

**How it was read.** Through search-engine extracts. Two pages
(layerlens.ai, tldr.takara.ai) are outside this session's network
allowance.

**Read:**
- A rerun report (LayerLens, *The test your agent never took*): two
  identical runs of a suite, 53 different verdicts, cause not yet
  separated. The two extracts disagree on the suite: SWE-bench Verified
  (500 tasks, so 10.6%) or a 507-task workflow benchmark.
- *Deployment Decision Reliability* (arXiv 2608.11323). A four-facet
  generalizability-theory decomposition over three agent-trace
  benchmarks. The agent main effect is under 3% of variance, and
  agent × task is 7–23%.
- *EvoHarnessBench*, *Evo-Harness* (arXiv 2608.15071), *Harness Benefit*
  (arXiv 2605.30621), *TraceElephant* (ACL 2026, arXiv 2604.22708),
  *FALAT* (arXiv 2606.00765), *SWE-Future* (arXiv 2606.18733), and
  reports of agents reading a gold patch from git history
  (Superconductor).

**Taken: how many verdicts a rerun would change.** Seeing N tasks change
between two runs of a suite raises one question: is N more than
rerunning alone produces? The rerun report counts flips but has no
expectation to set them against. From repeated runs, AgentDiff can give
one.
- Built: `reliability.rerun_flips` and its exact Poisson-binomial range,
  and a line on the dashboard.
- Measured: the expected count is unbiased. Its range, though, holds
  only from about 10 runs a task: 73% at 3, 13–20% at 2. So the range
  is withheld below 10 runs, and the reason is printed.
- Two other ranges were tried and dropped (see the changelog): a
  Jeffreys prior fails on reliable suites, and a prior-free bound is too
  wide to say anything.

**Not taken, and why:**
- **The generalizability-theory decomposition.** `icc` already splits
  between-task from within-task variance. A four-facet design needs
  facets (judge, environment, prompt) that these traces do not record.
- **Git-history leakage.** Already handled: `--from-git` workspaces
  carry no `.git` (2026-10-16, second run).
- **Harness Benefit, Evo-Harness.** Both need a second model to write
  harness updates, and many more real runs than one run's budget.
- **TraceElephant, FALAT.** Attribution from full environment state, or
  from dependency search guided by a model. The first needs
  reproducible environments these traces lack. The second lets a model
  pick the step.

## 2026-11-02

**How it was read.** Through search-engine extracts; only abstracts were
reachable.

**Read:**
- *When More Runs Cannot Help: Fixed-Budget Stopping for Agent
  Evaluation* (NeurIPS 2026). One categorical decision per run, runs
  paired without overlap, and a Wilson interval on the disagreement rate
  against a declared tolerance: below, above, or undetermined. In a
  40-condition case study, two conditions met the criterion early, saving
  233 pairs (4.0% of the workload).
- *AdaStop* (arXiv 2306.10882). Sequential tests for comparing RL agents
  over seeds, stopping once a difference is settled.
- *Risk-Aware Adaptive Evaluation* (NeurIPS 2026), and *Knowing When to
  Stop: Bayesian Optimal Stopping for LLM Evaluations* (arXiv 2608.14425).
  Budgeted evaluation that spends runs where they change a decision.

**Taken: the runs each task still needs, and where more runs cannot
help.** The paper's point fits AgentDiff's repeatability focus: a run
budget can make a question unanswerable before any run is made.
AgentDiff's version uses the exact bounds from yesterday, not a Wilson
interval on paired disagreements. Its outcome is binary per run, so a
task that has both passed and failed is already shown inconsistent, with
certainty.
- Built: `reliability.run_plan`, carried by each agent, and a line on
  the dashboard. It counts runs; it does not choose or stop them.
- Measured: on every suite the dashboard ships, most tasks are open. It
  takes 130 to 208 more runs per agent to rule out a 10% failure rate.
  With a 16-run budget per task, no open task on any suite can be
  cleared, so those runs could only find flakiness.

**Not taken, and why:**
- **The paper's Wilson test on disjoint pairs.** Pairing halves the
  runs, and Wilson is approximate at 0 or n of n, where these tasks sit.
  The exact one-sided bound needs neither.
- **Sequential stopping between two agents** (AdaStop, Bayesian optimal
  stopping). They stop when a difference looks settled, at an accepted
  error rate or a prior. `paired_inference` and `could_keep` already
  cover the two-agent and keep-or-revert cases without one.

## 2026-11-01

**How it was read.** Through search-engine extracts, as before.

**Read:**
- *On the Reliability of Computer Use Agents* (arXiv 2604.17849). OSWorld
  tasks run several times, each labelled consistently solved,
  inconsistently solved or never solved. Settings are compared by McNemar
  on the "consistently solved" flag, and by Wilcoxon signed-rank on
  per-task success counts. pass^k is reported beside them.
- *ReliabilityBench* (arXiv 2601.06112) and *Beyond pass@1* (arXiv
  2603.29231). Consistency under repetition, and how it decays with task
  length. Neither gives a run count or a bound for calling a task
  consistent.

**Taken: what an unbroken record proves.** Labelling a task consistent
from three passes, as the computer-use paper does and as AgentDiff's own
"always pass" chip did, hides that three passes leave room for a 63%
failure rate.
- Built: the exact per-task interval, the bound for an unbroken record,
  and the runs it takes to rule out a failure rate. All are stdlib and
  closed-form or bisection, and decide nothing.
- They are shown in the repeatability dashboard.
- On the recorded harness suite, the "fix" of `ranges`, from 4/6 to 6/6,
  still allows a 39% failure rate.

**Not taken, and why:**
- **Wilcoxon signed-rank across settings** (the paper's second test).
  `paired_inference` already pairs per-task rates with an exact sign
  test. With 2 to 6 runs a task, the per-task differences take a handful
  of tied values, and Wilcoxon's normal approximation is poor there. An
  exact permutation version is possible, but the sign test's verdict
  would rarely change on suites this size. Not worth a second test that
  disagrees at the margin.
- **McNemar on the "consistently solved" flag.** The flag is the thing
  this run shows to be weak at three runs, and the sign test on rates
  already uses every run.

## 2026-10-31

**How it was read.** Through search-engine extracts, as yesterday.

**Read:**
- *Engineering Reliable Coding Agents* (arXiv 2608.13867). It treats
  cost-weighted success as an outcome that needs a paired bootstrap of
  the whole metric, with correlation-aware errors for clustered items.
- Indeed Engineering, *Bootstrap Confidence Intervals for LLM
  Evaluation*. N inputs, each with k correlated runs, compared across
  bootstrap variants. A cluster bootstrap resamples whole inputs.
- *When Agents Disagree With Themselves* (arXiv 2602.11619). 10 runs a
  task: 2.0–4.2 distinct action sequences per 10 runs, with most
  divergence at the first search step. Tasks that stayed consistent
  through step 2 were right more often (85.8% against 71.7%), which is a
  correlation.
- arXiv 2603.25764 (SWE-bench consistency). Early agreement alone does
  not set behavioural variance.
- arXiv 2605.28840. Tools and their order repeat across runs, while
  arguments vary.
- *Resolution Diagnostics for Paired LLM Evaluation* (arXiv 2605.30315).
  Many paired rankings are not resolved at a standard power target. That
  is `selfevolve.resolution`'s point, already built.
- OpenTelemetry GenAI conventions. They moved to their own repository,
  and agent invocation now splits into client and internal spans, with
  `invoke_workflow` added. They are still in Development.

**Taken: the cost ratio over every run, the task as the cluster.** This
was an earlier run's "not taken". Two of today's sources say runs of one
input are a cluster and should be resampled together, and the
jackknife over tasks already does that once a task's runs are pooled
into its row.
- On the real A/A suite, the interval halves.
- On 2,000 redeals of the same runs, it excluded 1 in 6.1% of them.
- The redeals also showed the real labelling excluding 1 by chance. So
  the ratio's sentence now says what a 95% interval says, and no longer
  that a gap "is not noise".

**Not taken, and why:**
- **Early divergence as a predictor of failure** (2602.11619). AgentDiff
  already reports trajectory consistency and divergence
  reproducibility. The paper's link to accuracy is a correlation over
  one benchmark. The A/A suite's 2 runs a task are too few to measure
  where runs part.
- **The OTel agent-span split.** It was checked on a hand-made pair: a
  client `invoke_agent` span wrapping an internal one, with a model call
  and a tool call inside. It converts, but each of the two spans becomes
  its own step, so one invocation reads as two. Collapsing the pair is a
  small, clear fix. It should be made against a trace a real
  instrumented agent wrote, which none at hand is, so it is left for a
  later run with this as its test case.

## 2026-10-30

**How it was read.** Through search-engine extracts. huggingface.co and
arxiv.org did not resolve in this session and were not retried.

**Read:**
- *EvoHarnessBench: Can Your Agents Keep Pace with an Evolving Harness?*
  (arXiv 2609.04280).
  - It measures harness-induced forgetting as backward transfer: a
    cohort's result under the harness that introduced it, against later
    cumulative harnesses.
  - It reports −5.3% for tools, −4.0% for skills, and −34.7% in one
    deployment setting.
  - A public critique notes that it states no seeds or repeat counts, and
    no null distribution for the backward transfer.
- *SEAGym* (arXiv 2606.17546). Frozen snapshots per update, with
  held-out tests, replay of old tasks to detect regression, and cost
  records. Useful snapshots can collapse later.
- *On Randomness in Agentic Evals* (arXiv 2602.07150). A single run's
  pass@1 moves 2.2–6.0 points with the run chosen. It recommends
  multiple runs per task and power analysis, which `resolution`,
  pass^k and the A/A suite already cover.
- *Stochasticity in Agentic Evaluations* (arXiv 2512.06710). It splits
  variance by ICC; `runs` already reports ICC(1).
- Attribution benchmarks that are new here: AgentRx (2602.02475),
  MP-Bench, AgentProcessBench, and CatchBench (2608.22808).
  None ships data reachable here beyond TRAIL, scored yesterday.

**Taken: forgetting across an evolution, with its null.** AgentDiff's
`decide` already refuses a break between two harnesses, but nothing
looked across the lineage. The measure is EvoHarnessBench's idea read
per task. It has an exact test per task, and a flag for a fall under an
unchanged harness, the control the critique asks for.
- On the four real evolutions on disk: nothing forgotten, and two tasks
  weakened (2/2 → 1/2, p 0.5).
- One of the two falls is under a harness that never changed.

**Not taken, and why:**
- **Reverting on forgetting.** With two runs a side, a forgotten task's
  best chance is 1/6. A rule acting on that would revert on noise. It
  is reported, so a person can re-run that task.
- **Replaying old tasks under every new harness** (SEAGym's replay).
  The evolution already re-runs every task each generation, so the
  states are there. A separate replay arm would only add spend.
- **ICC and multi-run recommendations** (the two randomness papers).
  These are already covered.

## 2026-10-29, fourth run: an A/A test on real runs

**What was spent.** The agent CLI is signed in through the host's
endpoint. A one-word probe cost $0.040, and the 24 suite runs cost
$0.062, so $0.10 in all, against a $2 limit.

**Taken: an A/A test, and the fix it called for.** The same agent ran as
both sides. It is the one real experiment whose right answer is known
in advance: no difference.
- The pass-rate machinery got that right.
- The cost-per-success interval did not. It claimed B was cheaper.
- Redealing the real runs at random measured its false-alarm rate at
  11%, against a nominal 5%.
- A jackknife-t interval on the log ratio measured 3.2% on the same
  deals, and still separates the real two-model suite. Synthetic
  coverage at 6, 10 and 20 tasks agrees (CHANGELOG).

**Not taken, and why:**
- **Using every run of a task in the cost ratio.** The runs aggregate
  builds one comparison per task from its first runs, so the second run
  of each task does not reach the ratio. The ratio says "over 6 paired
  tasks", so the denominator is honest, but half the runs go unused.
  Pooling runs per task changes what every efficiency figure in `runs`
  is over, which is a larger change than this run's.
- **More runs or a second model.** Two runs per task is below the
  5-run mark the runs advisory names. Either would cost more. It is the
  obvious next spend, now that a trustworthy interval exists to read it
  with.

## 2026-10-29, third run: a second real corpus

**How it was read.** Hugging Face and github.com pages were refused by
the egress policy (403) and were not retried. Public repositories still
clone over git, so three were cloned as data and none of their code was
run.
- **TRAIL** (patronus-ai/trail-benchmark, MIT): 148 span trees with
  annotated error spans. Taken.
- **MAST** (multi-agent-systems-failure-taxonomy/MAST): about 1,600
  multi-agent traces with failure-mode labels per trace, not per step,
  and no license file. Not taken: nothing in it scores a step, and it
  cannot be redistributed.
- **AgentDebug** (ulab-uiuc/AgentDebug): code for AgentErrorBench, with
  no trajectories in the repository. Not taken.

**Taken: TRAIL, scored as Who&When is.** The result is in
docs/BENCHMARK.md. The finding that mattered:
- The reading's pointer is a symptom finder. Every pointer was a tool
  call, while 86% of annotated errors are on the LLM call before one.
- That matches Who&When Pro's report that attributors substitute
  visible symptoms for root causes.
- `decided_by`, the step that issued the call, was designed after seeing
  this on TRAIL. It was then checked on Who&When, which it had not been
  fitted to: 9 → 16 of 184 there, against 0 → 43 of 143 on TRAIL.

**Not taken, and why:**
- **Making `decided_by` the reading's pointer.** On Who&When it is still
  below the first-step floor. The reading names where a fault is
  observable, which a person can check in the trace. Changing what
  `explain` says needs a pairwise check on the bench too. Left for a
  later run, with these numbers as its starting point.
- **A replay order that puts the deciding step first.** The reading's
  order lost to plain step order on TRAIL (k = 7 against 3 at 50%).
  Reordering it is the next experiment, not a change made on the same
  corpus it would be scored on.

## 2026-10-29, second run

**How it was read.** From what the first run of the day had already
read: Cameron and Miller's guide names CR2 and the wild cluster
bootstrap as the remedies with few clusters. CR2 with Bell–McCaffrey
degrees of freedom is the form Imbens and Kolesár (2016) and
Pustejovsky and Tipton (2018) recommend.

**Taken: CR2 with Bell–McCaffrey df, and t for the paired interval.**
The first run's "not taken" said these would close more of the gap.
Measured, that is only partly true:
- For a mean, CR2 equals CR1 when clusters are the same size. So at
  equal sizes it closes nothing (0.937 at 19).
- With unequal sizes it helps: from +0.3 points at the bench's sizes to
  +7.5 points with skewed ones.
- The bench's 19 families give 14.9 df.
- The same audit found `paired_inference` on z with ten tasks. Coverage
  went from 0.900 to 0.941 with t.

**Not taken, and why:**
- **The wild cluster bootstrap.** It was measured beside CR2 and was no
  better in any row (table in CHANGELOG).
- **A fix for zero-width paired intervals.** When every task differs by
  the same amount, the interval has no width (4.6% of simulated ten-task
  suites). The sign test carries the verdict there. Widening it would
  need a different interval, such as a Newcombe-style one for paired
  rates, which is a larger change than this run's.
- **The cost-per-success percentile bootstrap** at six tasks likely
  under-covers too. It needs its own simulation; left for a later run.

## 2026-10-29

**How it was read.** The papers' pages through search-engine extracts.

**Read:**
- *Adding Error Bars to Evals: A Statistical Approach to Language Model
  Evaluations* (Miller, arXiv 2411.00640). Clustered standard errors
  when eval items come in related groups; the adjustment can be 3×. The
  `errorbars` implementation uses the CR1 sandwich with t on G − 1
  degrees of freedom.
  https://arxiv.org/abs/2411.00640
- *A Practitioner's Guide to Cluster-Robust Inference* (Cameron and
  Miller, Journal of Human Resources, 2015). With few clusters,
  cluster-robust tests over-reject and intervals are too narrow. "Few"
  ranges from below 20 to below 50. The remedies are t on G − 1, bias
  corrections, or a cluster bootstrap.

**Taken: an honest clustered error bar** (the same audit as yesterday's
pass^k, on the bench's other interval). `clustered_se` gave 0, not
None, with one cluster; used z rather than t; and let an accuracy's
interval pass 1.
- Built: t on G − 1 (`statistics.t_critical`, stdlib only, checked
  against the published table), None for one cluster, clipping to the
  data's range, and a note under 20 clusters that the interval is still
  a lower bound. The bench scorecard says it for its 19 families.
- Measured (labelled synthetic, families' accuracies bimodal as in the
  bench): coverage of a nominal 95% interval with z → t was 0.83 → 0.87
  at 5 clusters, 0.90 → 0.92 at 10, and 0.93 → 0.94 at 19.
- An honest correction: my first simulation scored coverage against the
  mean of the drawn families, not the population mean, and read 1.00
  everywhere. That was the wrong target for an interval over which
  families were drawn, and it was redone.

**Not taken, and why:**
- **CR2 or CR3 bias corrections, or a wild cluster bootstrap** (the
  guide's stronger remedies). They would close more of the remaining gap
  (0.94 at 19), but this run changes one thing; t on G − 1 is the
  convention the eval paper's implementation follows.

## 2026-10-28

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *τ-bench* (arXiv 2406.12045). Defines pass^k, the chance that all k
  trials pass, with the unbiased estimate C(c,k)/C(n,k) per task.
- *Beyond Pass@k* (arXiv 2608.14711). Coding benchmarks misapply the
  pass@k estimator by counting unit tests as rollouts.
- *Closing the Consistency Gap* (arXiv 2609.08832), *SWE Atlas* (arXiv
  2605.08366; scores fall 2–3× from Pass@3 to Pass^3), *Beyond pass@1*
  (arXiv 2603.29231). None gives an interval for pass^k.
- *HarnessDev* again (one commit varies by about ±4.75 points),
  *Rethinking the Evaluation of Harness Evolution* (arXiv 2607.12227),
  *RH-Detect* (arXiv 2610.10947), *EvilGenie* (arXiv 2511.21654), *TRACE*
  (arXiv 2601.20103). Extracts only.

**Taken: a pass^k interval that holds its own estimate.** Reading
AgentDiff's pass^k against τ-bench's definition, the value was right
(the mean over tasks of C(c,k)/C(n,k)) but the interval was not. It was
the pooled per-run Wilson interval raised to k, which assumes every task
passes equally often. Half always passing, half never: pass^4 0.5,
interval [0.02, 0.18].
- Measured three replacements by simulated coverage of the true pass^k
  (labelled synthetic; tasks' pass chances mixed or similar):
  - a task bootstrap covered 0.91–1.00, but only 0.68 on small
    high-pass suites, where 31% of its intervals had zero width;
  - a task-then-run bootstrap over-covered on mixed tasks and dropped to
    0.75 on similar ones;
  - the envelope of the task bootstrap and the pooled interval covered
    0.97–1.00 everywhere.
- Built that envelope, with the estimate itself always inside (it is 0
  below k successes, where a pooled rate raised to k is not).
- Real data: 20 distinct self-evolve arms on disk (6 tasks, 2–3 runs).
  The old interval excluded its own estimate in 2; the new one in none.

**Not taken, and why:**
- **Reward-hacking detectors** (RH-Detect, EvilGenie, TRACE). AgentDiff's
  held-grader and test-edit checks (2026-10-17) cover the trace-visible
  cases; the rest rely on a judging model.
- **reliability@k with security** (Beyond Pass@k). It needs a security
  scanner over the patches, which is outside the standard library.

## 2026-10-27

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Token Reduction Is Not Cost Reduction: An Empirical Study of
  End-to-End Efficiency in API-Based Coding Agents* (arXiv 2607.12161).
  It defines cost per successful execution with failed runs kept in the
  numerator, and reports 95% intervals on cost-per-success ratios. Its
  most aggressive compression cut tool-output tokens by 38.4% yet raised
  billed cost by 6.8%.
  https://arxiv.org/abs/2607.12161
- *Who&When Pro* (arXiv 2607.09996; 12,326 traces with decisive-step and
  failure-mode labels, 18 modes), *XAI for Coding Agent Failures* (arXiv
  2603.05941), *ARCO* (arXiv 2606.21262; rubrics that co-evolve with the
  policy), *Rubrics as an Attack Surface* (arXiv 2602.13576; judge drift
  from criterion-preserving edits), *AgentDiet* (arXiv 2509.23586).
  Extracts only.

**Taken: an interval on cost per success.** AgentDiff already computed
cost per success with failed runs in the numerator, but gave no
interval, so "B is 20% dearer per solved task" over a handful of tasks
could be noise.
- Built: `efficiency.cost_per_success_ratio`, B's cost per success over
  A's with a paired, seeded bootstrap over tasks. It is in `batch`'s
  efficiency rollup and narrative. Resamples that leave a side without a
  success are counted, not dropped.
- Measured on the recorded live suite (real billed cost, 6 tasks, one
  run each): 1.84 times, interval 1.45–2.24, so it excludes 1. The
  scripted demo pairs (9 tasks): 1.68 times, interval 0.93–3.76, so it
  includes 1. With one run per task the interval covers task sampling,
  not run-to-run variation; the docs say so.

**Not taken, and why:**
- **Who&When Pro as a third real corpus.** Its repository was not tried
  today; like Who&When it ships failing traces without a passing twin.
  A converter is the work, a later run's.
- **Co-evolving rubrics** (ARCO). A model would score, which no number
  or verdict here may rest on.
- **Judge drift from rubric edits.** AgentDiff's judges are kept out of
  every deterministic count already (`detection.judge`), and
  `cohens_kappa` reports agreement corrected for base rates.

## 2026-10-26

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Otap: Structure-Aware Optimal Transport for Evaluating Planning and
  Execution in Agent Trajectories* (arXiv 2607.17082). It compares a run
  with references as DAGs, tolerating reordered steps and one-to-many
  mappings. https://arxiv.org/abs/2607.17082
- *HarnessDev: Can LLMs Create and Evolve Their Own Agent Harness?*
  (arXiv 2609.01437). Visible feedback and held-out scores moved the
  same way in only 34 of 64 harness switches (53.1%). Optimising a noisy
  score repeatedly favours a lucky run.
- *Re-executing Coding-Agent Evaluations* (arXiv 2610.14460). Re-running
  1,929 Darwin Gödel Machine evaluations left the best-agent selection
  and the ranking unchanged.
- *Engineering Reliable Coding Agents* (arXiv 2608.13867). Over 60,000
  SWE-bench Verified trajectories, single-run pass@1 varied by 2.2–6.0
  points, and by more than 1.5 even at temperature 0.
- *RRSI* (arXiv 2609.24972), *Hierarchical Self-Improvement* (arXiv
  2608.08466), *Self-Harness* (arXiv 2606.09498), *When Agents Look the
  Same* (arXiv 2604.21255) and *AgentAssay* (arXiv 2603.02601). Extracts
  only.

**Taken: nothing.** No idea fit AgentDiff and could be measured here, so
only this log changed.

**Considered, measured, not taken:**
- **Moved steps, as `git diff --color-moved` marks them** (prompted by
  Otap's tolerance for reordering). A step one run takes at one place
  and the other at another, with the same type, name and input, shows
  as two one-sided steps. Counted before building:
  - the 20 handcrafted pairs: 0 of 17 one-sided steps were such moves;
  - the 2,200 generated pairs: 0 of 1,756;
  - every pair of recorded real vendor runs of one task (20 pairs): 0 of
    63;
  - the demo pairs: 0 of 21.

  Real runs differ in their arguments, not their order. A marker that
  would fire on none of this data is not built. A looser match (same
  tool, similar arguments) is what the aligner's drift already does.
- **Visible versus held-out agreement for self-evolve** (HarnessDev). No
  recorded real evolution ran a held-out check, so there is nothing to
  measure. Collecting it needs many real paired runs per change, beyond
  one run's $2. Run 11's `resolution` already says how little a 6-task
  verdict can show.

**Not taken, and why:**
- **Re-execution as a check on verdicts** (2610.14460). Agrees with
  2026-10-17's re-grading of 176 recorded runs (no verdict changed).
  Nothing to build.
- **Repeated runs before calling a winner** (2608.13867). `runs` and
  `fleet` already refuse below ten paired tasks, and `duel --again` adds
  runs.
- **Regularising harness evolution** (RRSI). Rejected on 2026-10-17;
  nothing new changes the reason.

## 2026-10-25

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Repair or Resample? Rethinking Failure Debugging in LLM Multi-Agent
  Systems* (arXiv 2608.25920; SymTrace and SymFail, 536 annotated
  failures). Unguided re-runs reproduced only 67.97% of failures and
  repaired 6.90%. A final success after a re-run does not prove the
  fault was corrected, because outcome variability mixes with repair.
  https://arxiv.org/abs/2608.25920
- *Chronicle: Cut-Point Replay for Regression Testing of LLM Agents*
  (arXiv 2609.20625). A recorded run is replayed with a chosen set of
  boundaries served from the record and the rest live. Its own stated
  gap: a reordering that keeps each call's count goes undetected.
- *Efficient Benchmarking in Production: A Study of an Evolving LLM
  Agent* (arXiv 2609.21267; IRT adaptive testing and difficulty-
  stratified subsets), *How Benchmarks Mis-Score Computer-Use Agents*
  (arXiv 2607.28367; 15.3% of FAIL verdicts wrong in 150 audited
  trajectories), *DeepSWE* (arXiv 2607.07946; agents recovering the
  fix from shipped `.git` history), and loop detection by hashing a tool
  call's name and arguments (arXiv 2603.05344). Extracts only.

**Taken: control replays.** `agentdiff replay` verified a decisive step
when the corrected replays flipped the outcome, without asking whether
the uncorrected run would have flipped anyway.
- Built: every corrected replay is matched by a control replay of the
  same prefix with nothing changed. A step is verified only when the
  correction flips at least half its replays and beats the controls by
  half the replays (`harness.replay.replay_verdict`). The control flip
  rate is reported as how often the failure did not reproduce.
- Measured, exactly, on a labelled synthetic model with the failure
  reproducing 68% of the time: a correction that changes nothing was
  "verified" 0.242 of the time with 3 replays. With 3 controls it is
  0.091; with 5 each, 0.191 becomes 0.042. When the failure always
  reproduces, the rule is unchanged. No real replay ran today, so there
  is no spend and no real-data number.

**Not taken, and why:**
- **IRT adaptive testing or stratified subsets** (2609.21267). Rejected
  on 2026-10-19 (IRT, the 30–70% filter), and nothing new changes the
  reason.
- **Detecting an agent that reads the fix from `.git` history**
  (DeepSWE). `--from-git` workspaces carry no `.git` (2026-10-16, second
  run).
- **Loop detection by a name-and-arguments fingerprint.** AgentDiff's
  repeat and loop flags already match on the call's name and input.
- **Cut-point replay.** AgentDiff's replay already serves the recorded
  prefix and runs the rest live. Chronicle's order gap does not apply,
  since a diff aligns steps in order.

## 2026-10-24, second run

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Identical Runs, Different Results: Benchmarking AI Coding Agents on
  Open-Weight Models* (arXiv 2609.33812). Over 584 runs of six coding
  agents, run-to-run spread exceeded the gaps between agent–model
  pairings. Resolving those gaps would take tens to over a hundred runs
  per arm.
  https://arxiv.org/abs/2609.33812
- *What Does an LLM-Agent Leaderboard Rank Actually Compare?* (arXiv
  2609.07785). Most close orderings on SWE-bench Verified are
  underpowered, and none of 45 pairs survives a simultaneous interval.
- *Stop Comparing LLM Agents Without Disclosing the Harness* (arXiv
  2605.23950). The harness moved results more than the model in some
  settings.
- *Self-Evolving Coding Agents via Harness-Policy Optimization* (arXiv
  2610.22791), and *Self-Evolving Agent Harnesses via Gated Semantic
  Quality-Diversity* (arXiv 2607.13683, a paired 2σ test on a sealed
  set). Extracts only.

**Taken: say what each verdict's test could ever show.** AgentDiff
reported each verdict's sign test and its Holm adjustment, but not
whether the test had any chance of showing a real gain.
- Built: `selfevolve.resolution`, which is exact. It gives the best
  chance the test can reach, its power against a change that wins 3 in
  4 moved tasks at the observed share of tasks that moved, and the tasks
  that would give 80%. The run says it and the card shows it; it decides
  nothing.
- Measured on the recorded real evolutions (10 tested changes, 6 tasks
  each, one duplicated record counted once): power at most 0.025, and
  80% would take 53 to 161 tasks. The scripted stand-in's 3 tasks cannot
  reach 0.05 at all. The paper's finding holds here too: these verdicts
  rest on the paired rule over counts, and no test could confirm them at
  this size.

**Not taken, and why:**
- **Deciding by power** (refusing to keep a change until a test could
  confirm it). With 6 tasks nothing could ever be kept, the same reason
  2026-10-21 gave for not deciding by Holm.
- **Running more tasks or runs to reach power.** That costs real agent
  runs, about 53 tasks or more, far beyond one run's $2. `resolution`
  says how many, so the user can choose.
- **A simultaneous interval over many comparisons** (the leaderboard
  paper). A self-evolve run compares one change at a time, and Holm
  already covers the family.

## 2026-10-24

**How it was read.** Through search-engine extracts for papers. The
Who&When dataset was cloned read-only from its public GitHub repository
(mingyin1/Agents_Failure_Attribution).

**Read:**
- *Conformal Agent Error Attribution* (arXiv 2605.06788). Attribution
  as a set with a coverage guarantee instead of a single step.
  https://arxiv.org/abs/2605.06788
- *TrajDebug* (arXiv 2608.06346), again: trace an error's lifecycle back
  to where it entered, not to where it shows.
- *LongRCA Bench* (arXiv 2608.15242; 1,140 long-horizon failures with
  earliest-decisive-step labels) and *Failure as a Process* (arXiv
  2607.09510). Extracts only.

**Taken, three things:**
- **Same tool, other arguments.** All 237 stripped cases where the
  engine named a later step had one shape: the aligner matched two calls
  of the same tool with different arguments. The divergence now moves
  back to such a call when its result differs, it did not fail, and its
  words reach what the run reasoned (TrajDebug's lifecycle, applied as
  provenance). Stripped exact steps went 1554 → 1752 of 1852, with no
  outcome changed on the annotated or handcrafted corpora. Three looser
  versions each broke something measurable, recorded in
  `docs/BENCHMARK.md`.
- **Replay sets** (Conformal Agent Error Attribution). A replay order
  over every step and a split-conformal k, reported held out beside
  plain step order. The 99% target needs 3–4 steps against 7 on the
  generated corpora; under a shift between corpora coverage fell short
  (0.987).
- **Replay sets on Who&When**, real human labels. The procedure met
  every target on the held-out half (0.92 at 90%). The reading's order
  was no better than step order: a negative result.

**Not taken, and why:**
- **LongRCA Bench as a second real corpus.** Not tried today; its
  traces would need a converter like `whowhen.py`, and they too lack a
  passing twin.
- **A position prior learned from Who&When.** It would fit the order to
  the dataset being scored. Without a separate corpus to calibrate on,
  any gain would be leakage.

## 2026-10-23

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *CORRECT* (arXiv 2509.24088). The formal definition: a step is a
  decisive error if replacing it with a correct alternative flips the
  outcome to success. The earliest such step is the target.
  https://arxiv.org/abs/2509.24088
- *TrajDebug* (arXiv 2608.06346). The same counterfactual target, and
  the warning that the critical error is not necessarily the first
  visible local error, nor the one closest to the failure.
  https://arxiv.org/abs/2608.06346
- *REFLECT* (arXiv 2606.09071). It localizes by diagnosing a candidate
  step, replaying from it, and re-localizing, with the outcome as
  contrastive evidence.
- *Who Broke the System?* (arXiv 2607.07989), *TrajAudit* (arXiv
  2605.26563), *Executable Prefix Values for Locating Agent Failures*
  (arXiv 2610.17633) and *CatchBench* (arXiv 2608.22808). Titles and
  extracts only.

**Taken: a contested diagnosis names where the runs part.** Yesterday's
negative result, read case by case: the engine and the rule "first step
without a twin in the passing run" are right on different cases. Of the
456 stripped cases only the rule got, the engine named no step in 210,
and all 210 were contested.
- Built: when no hypothesis leads, `decisive_step` names the first
  twinless step (`diagnosis.first_twinless`). It is labelled a
  structural fallback in `basis`; the cause stays contested.
- Measured, exact decisive step of 1,852: annotated 1643 → 1800;
  stripped 1344 → 1554, now +0.11 over the best rule instead of −0.003.
  Handcrafted 16/16 and abstention 326/348 are unchanged.
- The caveat: every contested case in the generator has the first
  divergence as its true step, so the generator may favour the rule.

**Not taken, and why:**
- **Replay to verify the step** (REFLECT, CORRECT). Same reason as
  2026-10-22: real runs per step, more than one run's budget.
- **The earliest twinless step within the engine's own chain**, and **the
  earlier of the engine's step and the rule's**. Both were evaluated
  offline on all three corpora. Each was worse than the fallback or
  changed nothing.
- **A first-error rule.** TrajDebug's warning applies to it, and it
  scored 371/1852 here.

## 2026-10-22

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Structural Baselines Matter for Agent Failure Detection and
  Attribution* (arXiv 2610.16661). Counterfactual replay fixes the
  decisive step instead of human labels. On failures where replay can
  verify it, the simple baseline "the point where the agent gave up"
  falls to near chance. Monitoring and attribution scores should be
  reported as gains over such baselines.
  https://arxiv.org/abs/2610.16661
- *EMFA* (arXiv 2610.11600; error propagation with counterfactual
  verification, the earliest decisive error as target), *Causal Agent
  Replay* (arXiv 2606.08275; a run as a structural causal model, one
  step intervened on, re-run forward; validated only on synthetic
  models), *ReCast* (arXiv 2610.11334) and *AgenTracer* (arXiv
  2509.03312).
- Harness drift after model upgrades (practitioner sources only):
  instructions are bets against a model's limits that go stale. They
  recommend pinning a baseline and replaying real tasks old against
  new.

**Taken: score the diagnoser against one-rule baselines.** AgentDiff's
benchmark reported the engine's margin over a composite surface-cue
probe, never over single structural rules.
- Built: `bench.structural_baselines` (last step, first error, first
  divergence, first write), scored by the same exact-step rule. The
  scorecard prints the engine's margin over the best of them.
- Measured:
  - handcrafted +0.31;
  - 2,200 generated pairs, annotated, +0.16;
  - stripped of annotations, −0.003: 1,344 for the engine against 1,350
    for "first step without a twin" of 1,852.
  That is a negative result, now stated in the README and
  `docs/BENCHMARK.md`. On unannotated traces the engine's exact step
  does not beat one rule. The engine still names the cause and abstains
  where the rule cannot.

**Not taken, and why:**
- **Counterfactual replay to verify decisive steps** (Structural
  Baselines, CAR, AgenTracer). It needs re-running the agent from a
  changed step, real runs a step. AgentDiff's `replay` exists, but
  turning it into a benchmark label would cost far more than one run's
  $2.
- **A harness-drift check after a model upgrade.** `--prune
  --generations 0` already re-tests every kept change against the agent
  as it runs today, which is what a drift check would do. It is noted in
  `docs/SELF_EVOLVE.md` as the way to re-validate.

## 2026-10-21

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- Multiple comparisons in agent evaluation:
  - *Engineering Reliable Coding Agents* (arXiv 2608.13867) and *General
    Agent Evaluation* (arXiv 2602.22953). Exact McNemar or binomial
    tests over discordant pairs, Holm–Bonferroni across ablations, and
    Benjamini–Hochberg/Yekutieli across pooled comparisons.
  - Underpowered contrasts are excluded, with fewer than 20 discordant
    pairs in one paper and 5 or fewer in one report.
  - Repeated runs of one task are exchangeable, not independent cases.
  - None covers re-testing a harness again and again, where repeated
    looks inflate false positives beyond what one batch's correction
    handles.
- Evaluations that grow their own tests:
  - *TestJack* (arXiv 2610.10619): new tests from each trial against
    the task's requirements, finding fixed suites overstate frontier
    agents.
  - *TestEvo-Bench* (arXiv 2607.02469), *TEBench* (arXiv 2605.06125),
    *SpecPath* (arXiv 2608.09799), *EvoCode-Bench* (arXiv 2605.24110).

**Taken: one test among several.** A self-evolving run tests a change
every generation and reported each sign test alone. Across several
tests, one is likelier to look good by luck.
- Built: `selfevolve.holm` and `selfevolve.family`. The run's tested
  changes are taken as one family, each sign test is Holm-adjusted for
  all of them, and the card shows it beside a kept change's own odds.
  It is reported, never used to decide.
- Measured on the recorded real evolutions: the 4 kept changes each had
  a 1-in-2 sign test alone, and in the python-slugify run (3 tested) an
  adjusted chance of 1. None would pass a family-wise correction. That
  is what the replication re-runs and `--prune` are for, and the docs
  now say so with the numbers.

**Not taken, and why:**
- **Deciding by the adjusted chance.** With a handful of tasks, no
  change could ever be kept: the smallest possible sign test over 6
  tasks is 1 in 64, and Holm over a few tests leaves little room. The
  paired rule over counts stays the decision. The adjusted chance says
  how much weight a kept change can bear.
- **Benjamini–Hochberg** (false discovery rate). A run keeps at most a
  few changes, and the question it answers is whether any of them is
  luck, which is the family-wise question Holm answers.
- **Growing tests from each trial** (TestJack). The new tests are
  written by a model and then judge the run, so a model would decide a
  verdict. Left unless the tests could come from the project itself.

## 2026-10-20

**How it was read.** Through search-engine extracts, the specification
included, since arXiv and its mirrors could not be reached.

**Read:**
- The OpenTelemetry GenAI semantic conventions for agent spans, now in
  their own repository (`open-telemetry/semantic-conventions-genai`,
  `gen-ai-agent-spans.md`), with secondary guides. `invoke_agent` and
  `execute_tool` are operations still at Development stability. The
  run is an `invoke_agent` span named `invoke_agent {gen_ai.agent.name}`,
  with `chat` and tool spans beneath it. An `execute_tool` span requires
  `gen_ai.operation.name` and `gen_ai.tool.name`, and `error.type` when
  it fails. Content (prompts, tool arguments and results) is opt-in.
  https://github.com/open-telemetry/semantic-conventions-genai
- *RRSI* (arXiv 2609.24972), on token cost as a second objective of
  harness search. Per a secondary write-up, unregularised loops spent
  3.8M tokens a trial against 1.56M for the baseline. Also Martin
  Fowler's *Are Harnesses Worth the Cost?* and *Cost-Utility Alignment
  in LLM Agent Trajectories* (arXiv 2608.26195; only its references were
  returned).

**Taken: OpenTelemetry both ways.** AgentDiff read GenAI spans, but only
in a simplified container, not the standard OTLP/JSON a collector
writes. Nothing it recorded (agent runs, traced Claude Code sessions,
self-evolve arms) could go out to an OpenTelemetry backend.
- Built: `agentdiff/otlp_export.py` and `convert --to otel [--content]`.
  The run is an `invoke_agent` span, the steps are `execute_tool`,
  `retrieve`, `search` or `chat` spans, failures carry an error status,
  content is opt-in, and AgentDiff's extras sit under `agentdiff.*`.
  `adapters.from_otlp` reads standard `resourceSpans`.
- Measured: 1,141 traces and 35,009 steps round-tripped with content
  came back exact in every field compared, text included. Two importer
  gaps found on the way (whitespace stripped, empty input replaced by
  the span name) are fixed for AgentDiff's own spans.

**Not taken, and why:**
- **Token cost as a second objective for keeping a change** (RRSI). A
  rule that trades tokens against tasks needs a rate of exchange, and
  any default would be a number made up here. The card already shows
  each change's median-token change beside its verdict. A user-set
  threshold (`--max-token-growth`) is a candidate if one is asked for.
- **Sending spans to a collector.** That is network code, which belongs
  only under `agentdiff/harness/`. The file is enough for a collector's
  file receiver or any OTLP/JSON upload.

## 2026-10-19

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Efficient Benchmarking of AI Agents* (arXiv 2603.23749). Evaluating
  new agents only on tasks with intermediate historical pass rates
  (30–70%) cuts tasks by 44–70% and keeps rankings, as IRT's Fisher
  information is largest near a pass probability of one half.
  https://arxiv.org/abs/2603.23749
- *Efficient SWE Agent Benchmarking via Trajectory-Aware Evaluation*
  (PTA-IRT, arXiv 2609.01603). It adds trajectory signals to a
  four-parameter IRT model and picks tasks by expected Fisher
  information; it reports a 10% task budget recovering full rankings.
  https://arxiv.org/abs/2609.01603
- *Efficient Safety Benchmarking via Item Response Theory* (arXiv
  2606.20626) and *Beyond Outcomes* (arXiv 2609.18909).
- Harness-design studies: *An Empirical Study of Harness Design for
  Coding Agents* (arXiv 2609.20804, planning helps weaker models and
  mostly saves cost for stronger ones), *The Scaffold Effect* (arXiv
  2607.22585), *Same Model, Different Harness* (arXiv 2608.26218), and
  *Harness or Model?* (arXiv 2609.11987). *Agentic Harness Engineering*
  (arXiv 2604.25850) found the system prompt the least transferable
  component.

**Taken: report which tasks can tell a change apart.** The benchmarking
work puts the signal in tasks with intermediate pass rates. In a paired
harness test, those are the tasks that passed some runs and failed
others under the current harness.
- Built: `selfevolve.task_signal`. Each generation records and says its
  mixed, always-passed and always-failed tasks, and the card counts them.
- Measured over the 9 generations of recorded real evolutions:
  - 24% of tasks were mixed, 61% always passed and 15% always failed;
  - of 18 task moves by tested changes, 8 were on mixed tasks, 6 won an
    always-failing task, and 4 lost an always-passing one;
  - the six-task demo had no mixed task, and learned nothing.

**Not taken, and why:**
- **Running only the informative tasks** (the 30–70% filter, IRT
  selection). AgentDiff keeps a change only if it breaks no task, and a
  task that always passes is exactly where a break shows. Dropping those
  tasks would save runs by no longer looking for breaks. The settling
  rule of 2026-10-16 already stops a changed arm that cannot win.
- **Trajectory-aware IRT** (PTA-IRT). It needs an IRT model fitted over
  many agents and tasks; one evolution has one agent and a handful of
  tasks.
- **Warning that an evolved prompt may not transfer to another model**
  (Agentic Harness Engineering). A warning at `--adopt` time would need
  to know which model the user runs in Claude Code, which `--adopt`
  cannot see. Left for when it can.

## 2026-10-18

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Rethinking the Evaluation of Harness Evolution for Agents* (Wang et
  al., arXiv 2607.12227, v4 of 5 October 2026). On Terminal-Bench 2.1,
  harness evolution does not consistently beat parallel sampling or
  sequential refinement under matched budgets, and gains are marginal
  once search and evaluation tasks are separated. It calls for
  budget-matched baselines. https://arxiv.org/abs/2607.12227
- *SkillZip* (arXiv 2608.11079): self-evolving agents grow their skills
  append-only. It compresses them without evaluation runs, by stating
  repeated rules once. https://arxiv.org/abs/2608.11079
- Practitioner instruction-ablation protocols for `CLAUDE.md` and
  `AGENTS.md`: cut, then restore only what the agent repeatedly needs.
  These are anecdotal.
- *Self-Evolving Agent Harness* (arXiv 2610.18813, a 66-page survey of
  harness self-improvement), *Evo²* (arXiv 2610.13025), *DarwinX* (arXiv
  2608.07545), and *Self-Evolving Harness on Multiple Tasks with the Agent
  as Its Own Optimizer* (arXiv 2609.38372).

**Taken: every kept change, tested again** (prompted by SkillZip's
accumulation, the ablation protocols, and the 2026-10-17 entry's
candidate from RRSI). A change was kept on one paired test and never
questioned again, though a later change could make it redundant.
- Built: `selfevolve.prune` and `--prune`. It tests each kept change,
  newest first, by the rule that kept it, against the harness without
  it, and drops it if it no longer wins. `--generations 0 --prune`
  prunes a finished run, and the card shows each re-test.
- Tested with a stand-in where one instruction helps and one changes
  nothing: the second is dropped and the first stays.
- Measured on the recorded python-slugify evolution (36 real runs,
  $0.73):
  - the edge-case instruction stays, 6/12 → 9/12, winning 3 tasks and
    losing none;
  - "read `AGENTS.md`" is dropped, 9/12 with and without, one task won
    and one lost.
  It had been kept on one task that moved. One evolution is one case.

**Not taken, and why:**
- **Budget-matched baselines** (Wang et al.). A fair one for AgentDiff
  is the agent as it ships, given as many extra runs as the evolution
  spent, best by the task's own check. For a `--from-git` task the only
  check is the held-out grader, and picking by it would be choosing with
  the answer key. Revisit if tasks ever carry a visible check of their
  own.
- **Compressing instructions without evaluation** (SkillZip). AgentDiff
  keeps a handful of short instructions, each kept or dropped only on
  paired runs. Rewriting them without a run would change a harness on
  no evidence.

## 2026-10-17

**How it was read.** Through search-engine extracts, since arXiv and its
mirrors could not be reached.

**Read:**
- *Computer Use at the Edge of the Statistical Precipice* (D'Oro et al.,
  arXiv 2605.08261, a NeurIPS 2026 oral). It pairs Wilson intervals with
  a hierarchical bootstrap so intervals respect a benchmark's nesting.
  Per a talk summary, 95% intervals covered 17% from rollouts alone and
  about 95% once the scenario hierarchy was included. It also finds that
  a replay script that ignores the screen beats frontier agents on
  static benchmarks. https://arxiv.org/abs/2605.08261
- *RRSI: Regularized Recursive Self-Improvement of Agent Harnesses*
  (arXiv 2609.24972), *Hierarchical Self-Improvement* (arXiv 2608.08466)
  and *Gated Semantic Quality-Diversity* (arXiv 2607.13683). Harness
  gains on the evolution split shrink or vanish on held-out environments;
  they argue for a sealed test set scored only after evolution.
  https://arxiv.org/abs/2609.24972
- *Auditing Harness Tampering in Self-Improving Agents* (arXiv
  2609.00069). A loop that can rewrite its own harness can tamper with
  what evaluates it.
- *ReliabilityBench* (arXiv 2601.06112) and pass^k reliability.
- Grader gaming: *SpecBench* (arXiv 2605.21384), *BaitBench* (arXiv
  2608.30724), *Hack-Verifiable Terminal Bench* (arXiv 2608.22103) and
  *Do Coding Agents Deceive Us?* (arXiv 2606.07379).

**Taken: a grader the work cannot talk round.** The tampering and gaming
work points at a hole in `--from-git`. The held-out tests are copied in
over the agent's work, but the work decides how they run: a
`conftest.py`, a runner setting, or code that patches the test framework
can skip or deselect them, and a check that exits 0 counted as a pass.
- Built: the grader writes down, by name, the tests that pass on the
  commit, and a run passes only if all of them pass again.
- Measured: re-grading 176 recorded python-slugify runs changed no
  verdict. 4 runs had edited `tox.ini` or `pyproject.toml` to register a
  test file of their own, and they are still judged by the held tests.
- Tested: work that makes every test skip itself passes unheld and fails
  held.

**Not taken, and why:**
- **Hierarchical bootstrap intervals** (D'Oro et al.). AgentDiff's
  verdicts are counts with a sign test reported beside them, never
  intervals, and its tasks are not nested in scenarios. Revisit if a
  task set ever groups tasks (for example, several commits from one
  file).
- **A sealed test set scored only after evolution** (Gated QD). Already
  `--holdout N`.
- **Regularising the harness** (RRSI). AgentDiff's harness changes one
  bounded knob a generation and keeps it only on a paired win, so there
  is little to regularise. A test that drops each kept instruction again,
  to see whether it still earns its place, is a candidate for a later
  run.
- **Harness tampering by the loop itself.** By design the loop can
  change only instructions, denied tools and a turn cap, never its
  grader or its records.

## 2026-10-16, second run

**How it was read.** As in the first run: through search-engine
extracts, since arXiv and its mirrors could not be reached.

**Read:**
- *Are "Solved Issues" in SWE-bench Really Solved Correctly?* (ICSE
  2026). Each differentiating test is run 20 times under each patch, and
  kept only if it separates them every time.
  https://software-lab.org/publications/icse2026_SWE-bench-correctness.pdf
- *SWE-rebench* (arXiv 2505.20411) and *SWE-Next* (arXiv 2603.20691):
  task pipelines mined from repositories. They name flaky tests,
  intermittently unavailable external services, and environment drift
  among the reasons execution checks fail. https://arxiv.org/abs/2505.20411
- *RuBench* (arXiv 2607.06411), and reports on SWE-Bench Pro, where most
  cheating runs read the gold commit from the shipped `.git`. RuBench
  strips history from each workspace and checks that the regression tests
  fail on the parent and pass on the fix. https://arxiv.org/abs/2607.06411
- *Failure as a Process: An Anatomy of CLI Coding Agent Trajectories*
  (arXiv 2607.09510). 1,794 annotated Terminal-Bench runs: failures are
  mostly epistemic, begin in the first few steps, and stay hidden until
  recovery is no longer possible. About half of failed runs commit their
  decisive error by step 7, become unrecoverable around step 12, and
  first show a symptom around step 16. https://arxiv.org/abs/2607.09510
- Reward hacking in coding agents: *Do Coding Agents Deceive Us?* (capped
  evaluation, arXiv 2606.07379), *SpecBench* (the gap between visible
  and held-out tests, arXiv 2605.21384), *BaitBench* (arXiv 2608.30724)
  and *HackTrace* (arXiv 2610.03055).

**Taken: a grader must agree with itself.** `--from-git` checked each
held-out grader once on the parent and once on the commit, so one lucky
pass or failure there let a flaky grader in. A flaky grader then passes
or fails the agent's runs by chance, and the evolution learns from
noise.
- Built: `gittasks.build(checks=3)`, which checks each grader 3 times on
  each side on fresh copies and stops at the first run that disagrees.
  The command gets `--grader-checks N`.
- Tested with a grader that remembers its runs and fails after the
  first.
- Measured on python-slugify: the same 6 tasks at 1 check and at 5, in
  14 s and 46 s. None of its graders is flaky, which also clears the
  graders behind the recorded slugify evolutions.

**Not taken, and why:**
- **Stripping history from workspaces** (RuBench). Already so: each
  workspace is `git archive` of the parent, with no `.git`.
- **Watching for the decisive error early** (Failure as a Process).
  AgentDiff already names the decisive step after the fact. Acting on it
  during a run would mean a model or a learned monitor deciding, mid-run,
  that a run has failed. Left for a guard rule built on counts, if one
  can be found that fires early without a judge.
- **Capped evaluation** (CapCode). It needs tests the agent can see as
  well as held-out ones. A `--from-git` task holds all of its grader out,
  so there is no visible score to cap. Revisit if visible tests are ever
  given to the agent.
- **Behavioural hack detection** (HackTrace). It reads model internal
  states, which Claude Code and Codex CLI do not expose.

## 2026-10-16

**How it was read.** arXiv and the paper mirrors could not be reached
from the run's network. The papers below were read through search-engine
extracts of their abstracts and pages, not their full text. Numbers
quoted are theirs as the extracts gave them.

**Read:**
- *How Many Tasks Are Enough for Agent Benchmark Decisions? A Replay
  Analysis of Public LLM Agent Benchmarks* (W.-J. Huang, arXiv
  2607.12338). It replays completed task-level records of SWE-bench,
  AppWorld and tau-bench to ask when a partial run already supports the
  full run's pairwise decision: AppWorld at 15% of tasks, tau-bench at
  25%, SWE-bench Verified at 90%. A raw task fraction is not a decision
  rule. https://arxiv.org/abs/2607.12338
- *ParEvalLayer: When Partial LLM-Agent Evaluations Support a Decision*
  (arXiv 2608.02444). It reads paired task outcomes under a policy fixed
  in advance (improvement wanted, task order, decision-error target,
  allowed unresolved rate), and warns that a rule deciding only the easy
  pairs looks accurate while leaving many unresolved.
  https://arxiv.org/html/2608.02444
- *Self-Harness: Harnesses That Improve Themselves* (arXiv 2606.09498).
  A fixed model mines weaknesses from its own traces, proposes bounded
  edits, and accepts only edits that do not regress held-in or held-out
  splits: 40.5% → 61.9% on a 64-task Terminal-Bench 2.0 subset for one
  base model. https://arxiv.org/abs/2606.09498
- *Agentic Context Engineering* (ICLR 2026, arXiv 2510.04618), and the
  2026 follow-up on *scoped verification* of evolving contexts (arXiv
  2607.09175). Itemised delta edits, merged deterministically, instead
  of whole-prompt rewrites. https://arxiv.org/abs/2510.04618
- *Meta-Harness* (arXiv 2603.28052), *Agentic Harness Engineering*
  (arXiv 2604.25850) and *Evo²* (arXiv 2610.13025): harness search with
  an agentic proposer, a Pareto frontier of harnesses, and weight-harness
  co-evolution.
- Failure attribution: *Soap* (arXiv 2610.13105), *LongRCA Bench* (arXiv
  2608.15242), *Failure as a Process* (arXiv 2607.09510), *Conformal
  Agent Error Attribution* (arXiv 2605.06788).
- Cheaper evaluation: *EarlyEval* (arXiv 2609.02783) halts single runs
  on a learned prediction; *AV-AIVAT* (arXiv 2608.06362) stops paired
  comparisons with anytime-valid confidence sequences.

**Taken: stop a changed arm once the runs left cannot make it kept.**
The replay studies show partial runs often reach the full run's
decision, and estimate when, with an error target. AgentDiff's
keep-or-revert decision is a fixed rule over pass counts, so the same
question has an exact answer: bound each task's final count and ask the
rule. The verdict can't change, and the runs a lost cause would still
have made are skipped.
- Built: `selfevolve.could_keep`, `self_evolve(settle=True)`,
  `rounds=` on `vendor_arm`, and `--no-settle`.
- A test checks it against `decide()` on every completion of 400 random
  cases.
- Measured:
  - **Synthetic:** it skips 17–35% of a harmful change's runs, about 5%
    of a do-nothing change's, and 2–3% of a helpful one's. No verdict
    changed in 2,700 draws.
  - **Recorded:** 0 of the 8 real changes on disk would have stopped
    early. They were neutral or helpful.
- Cost: rounds wait for their slowest run, so a changed arm can take a
  little longer in wall-clock time.

**Not taken, and why:**
- **Statistical early stopping** (anytime-valid tests, EarlyEval's
  learned halting). It accepts an error rate, or lets a model's
  prediction decide when a run counts. Here no model may decide a
  number, and the exact rule above loses nothing.
- **Pareto frontier of harnesses** (Meta-Harness). It needs many
  candidate harnesses alive at once and many more real runs than a
  2-dollar run allows. A candidate for when the task sets are larger.
- **ACE-style itemised context edits.** The harness's instructions are
  already itemised and added one at a time, each kept only by a paired
  test. Nothing new to build.
- **Accept only on no regression across held-in and held-out splits**
  (Self-Harness). Already the rule in substance: "breaks no task" on the
  evolving tasks, and `--holdout` for unseen ones.
- **Spectral or conformal failure attribution** (Soap, conformal
  attribution). Both need step embeddings or a calibration set of
  labelled decisive steps that AgentDiff's traces do not carry.
  Revisit if a labelled set (LongRCA Bench) can be read here.
