# EviRCA reproduction readiness and next experimental gates

Status: initial source/adapter smoke audit complete; native data reproduction and
external model evaluation NOT complete. No paid model calls, frozen result edits,
or third-party source vendoring were performed.

## Pinned source and observed checks

- Paper: https://arxiv.org/abs/2609.19825 (v1, September 17, 2026).
- Repository: https://github.com/yuhao541/EviRCA
- Inspected HEAD: `bc11c06932717751f68b8ed7da6d31f5c23c952c`.
- Temporary inspection checkout: `/tmp/aria-evirca-audit-8LlSqs/evirca`.
- No license file, dependency lockfile, or test suite appears in this revision's
  tracked-file inventory. Clarify redistribution terms before integrating source
  into ARIA's release. Citation does not establish code reuse permission.
- Using ARIA's existing Python environment, BankAdapter, TelecomAdapter and
  MarketAdapter each returned an empty `validate()` issue list, and each
  `Pipeline(adapter)` constructed with `llm=None`. Candidate counts: Bank 14;
  Telecom node/pod/service 22/8/13; Market node/pod/service 6/40/10.
- Standalone `python -m evirca.run --help` failed at `from main.evaluate import
  evaluate` with `ModuleNotFoundError: No module named 'main'`. This is an unmet
  OpenRCA checkout dependency documented by upstream, not evidence that its
  prescribed setup is broken.
- No native OpenRCA data run, evidence determinism check, scorer reproduction,
  or published-accuracy reproduction has been completed.

## Comparison constraints discovered in source

`common/series_store.py` computes whole-day baselines before window filtering.
This is not ARIA's pre-fault-only baseline contract. Preserve it for native
reproduction; label any pre-fault adaptation as a separate method. Do not claim
whole-day access is a prospective online diagnosis protocol.

Adapters include fault-reason mappings, thresholds, and system-specific guidance
as well as schemas and topology. For example, Telecom maps resource types to
closed fault reasons and uses a co-located latency rollup. These are part of the
baseline's knowledge budget, not neutral file-format conversion. Their presence
alone does not establish label leakage; provenance and development exposure need
checking before transfer claims.

Node/pod deployment relations and service-call edges are different relation
types. A call-edge corruption experiment must not silently corrupt deployment
ownership. Raw traces may reveal relationships even without an additional map.

## Decision and test-gated sequence

Reproduce and cite the existing approach before proposing another generic
multimodal architecture. Reuse compatible components only with clarified terms.
The candidate contribution remains controlled structural-context evaluation;
a new mechanism is justified only by a demonstrated, generalizable failure.

1. Native reproduction prerequisites: pin OpenRCA scorer, resolve data access,
   record checksums and dependency versions, clarify source licensing. Completion:
   one native development case yields source-linked evidence and a scorer-valid
   deterministic prediction on two runs with identical evidence hashes. This is
   a smoke reproduction, not reproduction of headline accuracy.
2. Evidence contract: use reserved development data only; unit-test time units,
   boundaries, missing modalities, duplicate records and label independence.
   Completion: changing evaluator labels leaves packet/candidate/graph hashes
   unchanged; every retained item has source provenance and truncation accounting.
3. Treatment validity: keep operational evidence and inventory constant; vary
   correct observed, omitted, corrupted and incomplete supplied maps. Completion:
   evidence hashes match, achieved perturbation strength is recorded across seeds,
   and constructed graph-dependent positive controls pass predeclared checks.
   Controls are not counted as operational cases. Preserve graphs that cannot be
   strongly perturbed and report the limitation rather than select by outcomes.
4. Development pilot: measure runtime, errors, repeat variability and ambiguity
   score behavior; fix implementation defects only on development cases. Freeze
   a feasible call budget, primary contrast, meaningful effect size, cluster-aware
   precision analysis, moderator definitions and multiplicity families.
5. Confirmation: freeze eligible external cases and immutable inputs before model
   calls. Retain all outcomes, errors and nulls. New hypotheses after inspection
   require a new holdout or explicit exploratory labeling; do not rerun the same
   test population until significance appears.
6. Separate follow-up: topology-dependent extraction changes the evidence itself.
   Evaluate that end-to-end effect separately from fixed-evidence graph context.
   Only then consider a targeted architectural contribution supported by failures.

The detailed external-data gates in `external-multimodal-design-v1.md` still apply,
including split provenance, propagation annotations, scoring and redistribution.
No positive result, submission readiness, or acceptance is guaranteed by this plan.

## Existing shuffle interpretation

The frozen diagnostic reports Online Boutique 9 observed directed edges: 7 retained
and 2 replaced (22.2% replacement). Both maps still have 9 edges; their symmetric
difference therefore contains 4 edges. The root's immediate incoming/outgoing
neighborhood is unchanged in 127/199 cases, which does not establish unchanged
multi-hop paths. Train Ticket replaces 35/55 edges. These are properties of the
executed controls, not of every possible shuffle or the complete real topology.
Do not modify frozen experiments to strengthen them retrospectively.
