# External eligibility and overlap gate

Decision: **conditional candidate, not approved replication or demonstrated novelty**.
Audit date27September2026; no inference or held-out case contents read. Documentation
skill guided decision-first structure and links to authoritative sources.

## Cloud-OpsBench feasibility

Pinned commit `d79f1526a4c3315004c09457fbec588eb257dd1c`, unchanged from prior review.
Captured tree,README,LICENSE and five interface files with hashes under
`experiments/runs/cycle2-iteration24-cloudops-audit-v1`. GitHub tree not truncated;
independent tree count754metadata entries:550Boutique,204Train-Ticket. Benchmark
blob sizes sum3,802,505,760bytes (not download/archive/working-set prediction).
Only tree and interface files acquired; five interface hash checks passed.

The [repository](https://github.com/LLM4Ops/Cloud-OpsBench) supplies snapshot-based
diagnosis, native tools and component/fault/process metrics. Its MIT license is
present; retain notices and audit third-party source terms before redistribution.
This license observation is not a comprehensive legal clearance. The README identifies
metadata as answer-bearing and code availability as Boutique-only. The current
[paper](https://arxiv.org/abs/2603.00468) explicitly evaluates correctness versus
evidence-grounded process; that distinction is already prior art, not ARIA novelty.

Interface inspection at the pin:

- [run.py](https://github.com/LLM4Ops/Cloud-OpsBench/blob/d79f1526a4c3315004c09457fbec588eb257dd1c/agents/cloudops_agent/run.py): lines96–120 load metadata then select query/namespace and retain category in host state. This does not prove label leakage; trace exactly which fields reach model context before adapting.
- [snapshot.py](https://github.com/LLM4Ops/Cloud-OpsBench/blob/d79f1526a4c3315004c09457fbec588eb257dd1c/agents/cloudops_agent/tools/snapshot.py): lines658–718 restrict source inspection to supported Boutique services and listed relative paths. Reuse native semantics. Lexical path checks alone are not a complete sandbox; no adversarial execution test performed.
- [evaluation interfaces](https://github.com/LLM4Ops/Cloud-OpsBench/blob/d79f1526a4c3315004c09457fbec588eb257dd1c/agents/cloudops_agent/evaluation_utils/README.md): milestone establishment and dependency constraints already have a native evaluator. Keep annotations/golden trajectories evaluator-only and preserve native metrics.

Go for metadata/interface feasibility work. No-go for calling ARIA externally
replicated: native dependencies/provider/tool execution and scorer not yet run;
label/path/cache leakage boundaries not tested; no grouped development/holdout split
or deduplication audit; no complete source/deployment/flag coverage inventory.
Case counts are not independent mechanisms or a power calculation. Benchmark can
support diagnosis/process evidence, not by itself verified human-time or safe-repair
claims. Do not fabricate native PR intent or business recovery labels.

## Renewed overlap

This is a bounded primary-source refresh, not an exhaustive systematic review.
Author claims are not reproduced results or comparable leaderboard measurements.

| Work | Existing overlap | Consequence |
|---|---|---|
| [PRAXIS](https://arxiv.org/abs/2512.22113),v3,DSN2026 acceptance stated | Service/program dependency reasoning for code/configuration incidents | Source-aware traversal is not a new ARIA contribution |
| [EviRCA](https://arxiv.org/abs/2609.19825),September2026 preprint | Deterministic evidence extraction separated from read-only reasoning; reports failures judging surfaced evidence | Our extraction-success/synthesis-failure observation overlaps directly and needs broader controlled replication |
| [RCAFlow](https://ojs.aaai.org/index.php/AAAI/article/view/36991),AAAI2026 | Workflow-informed hierarchical multi-agent planning | Adding specialist agents/runbooks is not sufficient novelty |
| [OpsHarness](https://arxiv.org/abs/2608.25661),August2026 preprint,newly added to this review | Reuses general agents and evolves RCA harnesses from diagnosis trajectories with verification gates | Iterative improvement and harness design are already studied; do not claim first evidence-driven evolution |

No reviewed source establishes ARIA priority. Incident-time deployed identity,
contradictory/missing intent, cohort/flag state and independently tested business-safe
mitigation remain a candidate *evaluation question*, not proven distinct contribution.
Need a feature-by-feature artifact comparison before claiming a gap in those papers.

## Current publication decision

Not ready for a paper claiming an effective production investigator. Current cycle
has one live authored mechanism, small reused development prompts and no correct
supported final causal report on that live case. Qwen's service localization is
separate from mechanism/mitigation. The source/observation boundary infrastructure and
negative results are useful engineering evidence, not broad validation.

Unresolved gates: explicit flag/config evidence, historical/source availability,
frontend image linkage, provider role-template control, end-to-end read-only retrieval,
strong matched-access/equal-budget baselines, external grouped confirmation, semantic
adjudication, multiple mechanisms/protocols and independently verified proposed fixes.
Human benefit requires a distinct study. A careful limitation-study direction is
possible but not ready from one case, and now must compare with EviRCA/Cloud-OpsBench.

Next action under current authorization is iteration25 synthesis and automatic stop,
not another unbounded experiment campaign. Any follow-on needs a separately agreed
scope/budget and predeclared acceptance gates.
