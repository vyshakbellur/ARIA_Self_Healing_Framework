# Acquisition cycle completion — September 24, 2026

## Outcome

Implemented, tested and completed two bounded development experiments without
per-iteration approval. **10 inference calls**, five authored cases in total,
with the new directional control kept separate from the original four-case run.
All recorded responses were retained. No container VM, paid API, production system
or automatic remediation was used.

### Main comparison

Generated table: `experiments/runs/acquisition-comparison-development-v1/README.md`.
Both deterministic acquisition and model-selected acquisition produced accepted
diagnoses on 4/4 cases, correct origins on **3/4**, and **0/1 causal-commit hits**.
Both raised a latency-based incident on the healthy control despite the task's
explicit functional-only scope. Model-selected acquisition made **zero tool
requests**; the deterministic controller performed 12 checks across the fault cases.

The deterministic condition delivered code, signals and deployment evidence and
described the `amount`/`total` incompatibility in the pricing regression. The
model-selected condition named pricing without retrieving that evidence. Origin
accuracy alone therefore does not establish successful causal investigation.

Consumed resources were not equal: deterministic inputs totaled 16,403 tokens,
versus 7,724 for model-selected; outputs totaled 1,042 versus 798 tokens. Recorded
case runtimes totaled approximately 243 versus 174 seconds. These are sequential
local measurements, with prompt caching and host-load effects, not an isolated
latency comparison or a developer-time-saving estimate. There is **no demonstrated
accuracy advantage** for deterministic acquisition in this run.

The task definition changed relative to the September 24 earlier runs. Improvement
from those old 0/4 results cannot be attributed to acquisition: the matched
model-selected condition also improved. The new task and evidence-use wording
are development choices, not a confirmation result.

### Directional control

The original three fault cases all originated in pricing, so we collected a new
checkout-origin contract regression. A real checkout code commit reads `total`
where unchanged pricing returns `amount`. Collection performed 12 baseline,
12 incident and 12 predefined-recovery requests. All incident checkout requests
returned 500 while pricing returned 200. Baseline and recovery requests returned
the expected **1250 USD total**. Recovery observations remained evaluator-only;
this was a predefined intervention, not a model-selected fix.

Collection: `experiments/runs/directional-control-collection-v1`.
Evaluation: `experiments/runs/acquisition-directional-control-v1/README.md`.
Both policies identified checkout (**1/1**) and both left the causal commit null
(**0/1**). The controller made four checks; the model selected none. This refutes
a literal always-pricing explanation of these particular outputs, but does NOT
show that code retrieval caused the correct answer. The affected cohorts differ
from the pricing regression; it is not an observationally matched twin.

Manual review found a continuing reasoning problem: the deterministic answer
treated successful pricing responses as proof of contract correctness and referred
to a new quote structure, even though the changed consumer assumption was the
fault. Some mitigation text references the deployed commit while the structured
causal-commit field remains null. Strict scores are unchanged; explanatory text
does not silently override the preregistered output field.

## Implementation and verification

- Added `acquisition.py`: a transparent error-count/service-map rule and explicit
  functional task. It uses no evaluator labels, fault-class names or diff contents
  to choose evidence. Ties and truncation order are explicit. Controller retrievals
  are labeled as controller actions, not fabricated model tool calls.
- Added matched, counterbalanced comparison execution with per-call capture, input
  character/output token/call ceilings, model-specific control checks and before/
  after inventory digest checks. Transport failures stop further inference rather
  than triggering automatic retries.
- Added offline reconstruction of exact requests, model options, budgets and scores;
  generated tables and analysis hashes. Coarse citation validation remains distinct
  from semantic entailment, action safety and source authenticity.
- Added checkout-direction data collection with actual HTTP traces and explicit
  business-output recovery checks. No changes to old frozen observations.
- Final full suite: **288 passed, 1 skipped** (34.07 seconds). All four earlier
  bounded-workflow artifact audits also still pass. Tracked diff whitespace check
  passes. Scripted tests do not substitute for inference evaluation.

Both completed experiment directories passed artifact and trajectory audit and
had unchanged before/after model inventory digests. This is not continuous or
cryptographically attested provider identity. The source snapshots and actual
requests make the limited checks reproducible.

## Next iteration, chosen from these failures

1. Add an **observationally matched directional pair**, not more repetitions of
   easy cases: upstream removal of a response field versus downstream removal/
   misuse of that field, same affected cohorts and equivalent visible failure
   pattern. Preserve raw telemetry; any canonicalized comparison view must have
   an explicit, independently tested projection. Confirm equivalence before model
   calls. Such authored stress tests are development data, not external confirmation.
2. Separate supported observations, causal-commit hypotheses and action proposals.
   Reject unsupported claims rather than silently changing predictions to the
   evaluator's answer. Test healthy/no-evidence/unsupported-latency outputs and
   business-invariant violations. Do not force every incident to have a code cause.
3. Audit and reuse the pinned external framework contracts before a larger run.
   RootCauseBench overlap still prevents claiming generic telemetry-plus-commit
   diagnosis as novel. External container/code provenance and held-out evaluation
   remain open publication gates.

Do not claim a statistically supported effect, agentic investigation capability,
safe remediation or publication readiness from these results.

## Unattended continuation

[The working agreement](autonomous-research-workflow.md) records routine autonomy,
scope, budgets, escalation conditions and reporting rules. Scheduling has not
been enabled: the four-hour cadence awaits the user's one-time choice, and the
repository currently has only a turn-scoped write grant. No approval is needed
for each ordinary in-scope iteration once those persistent execution prerequisites
are configured. A scheduler cannot bypass sandbox restrictions.
