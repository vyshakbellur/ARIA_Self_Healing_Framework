# External service-level input scope, 2026-09-14

Development policy only: no external population, split, prompts, or evaluation
has been frozen. Existing RCAEval experiments remain unchanged.

## Identity and input policy

Learn namespace-scoped exact resource-to-service associations from explicit
service names in normal-window telemetry only. Never learn associations from
fault labels or infer ownership by trimming Kubernetes name suffixes. Conflicts
remain ambiguous, including conflicts involving an explicit service name.

Partition every metric row into either unambiguously service-mapped input or an
audit-only record carrying its original row and unresolved/ambiguous status.
The proposed service-level experiment uses the mapped partition. Audit-only
rows are not model input; they are retained for coverage reporting. This is an
explicit modality/scope limitation, not evidence that these signals are useless.
Never remove a case solely because some infrastructure rows are unresolved.
Any later eligibility exclusions require a separate policy and counted reasons.

Build the graph from pre-fault traces, then add all normal-metric service
candidates absent from that graph as nodes without invented edges. Such nodes
mean unobserved topology, not proven operational isolation. Abnormal-only service
names require a separately declared candidate policy before model execution.

The reserved development case has 49 explicitly named metric services and 30
trace services. Exact resource associations resolve 8,136 additional metric rows
per window. The remaining 2,280 rows comprise 2,256 ReplicaSet available/desired
rows and 24 namespace-phase rows. ReplicaSet metric rows have neither pod nor
deployment owner fields, and normal traces expose no ReplicaSet field. Keep
these unresolved rather than fabricating an ownership relationship. These
observations apply to this development case only.

The pinned upstream adapter coalesces container/deployment/statefulset/service
names and fills missing values. This policy instead uses explicit associations
and no imputation. Comparisons must report these input adaptations; they are not
an exact reproduction of upstream preprocessing.

## Test plan and completion gates

- Unit: namespace isolation, conflicting identities, no suffix guessing,
  timestamp boundaries, row conservation and preservation of untraced nodes.
- Development integration: match archived member hashes; report mapped and
  audit-only counts by window; demonstrate that graph edges are unchanged.
- Population validation: apply declared contracts to every case, retaining
  per-case errors and coverage; do not use diagnostic accuracy for eligibility.
- Evaluation barrier: freeze candidate policy, metric summary/budget, modality
  scope, split membership, topology provenance and scoring before inference.

Passing unit or development tests does not complete the population/evaluation
gates. The missing official split correspondence, license for redistribution,
and 1,430-paper versus 1,422-deposit difference remain open.
