# Iteration 3/25 — external RootCauseBench contracts audited

## Outcome

The pinned external artifact is now locally available for a controlled adapter
and baseline implementation, not yet for a claimed native LLM replication.
**Zero model calls, zero upstream code executions, zero containers.**

Source: [RootCauseBench at the pinned commit](https://github.com/edgedelta/root-cause-bench/tree/7e91ecdde0cb682673254dbaef2ed726f4808b18).
[Generated contract inventory](../../experiments/external/rootcausebench-contract-audit-v2/README.md)
covers 36 scenarios and 183 text artifacts (474,884 bytes); the
[harness supplement](../../experiments/external/rootcausebench-harness-audit-v1/README.md)
adds eight native configuration/helper files. Every downloaded byte sequence was
checked against its pinned Git blob identifier; SHA-256 hashes and source snapshots
are retained. The tree is untruncated. All 36 graders are byte-identical as well
as AST-identical; all 36 Dockerfiles and all 36 verifier scripts are identical.
There are two instruction variants (24 standard, 12 adversarial).

The first acquisition stopped before fetching contracts because its mode guard
rejected executable regular text files. It is retained as failed v1. The corrected
collector accepts regular 100644/100755 files, never symlinks, and saves them as
unexecuted bytes in a new v2 directory. This was an acquisition fix, not a model
retry or discarded prediction. Thirteen new tests cover allowed contracts,
oracle/data exclusion, unsafe paths and content/size binding. Full suite:
**316 passed, 1 skipped**, 25.77 seconds. No previously frozen experiment changed.

## Confirmed native scoring semantics

The single shared [grader](https://github.com/edgedelta/root-cause-bench/blob/7e91ecdde0cb682673254dbaef2ed726f4808b18/datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py)
normalizes commit strings and accepts exact culprit equality OR a prefix of at
least seven characters. Contrary to its unambiguous-prefix comment, it does not
check uniqueness against candidate commits. Decoy blame is exact set membership,
not prefix-resolved. Thus a short decoy can avoid that penalty; this is a static
code finding across all 36 graders, not a claim of observed model exploitation.

Native binary pass and graded reward must remain separate. Graded reward is 1
for a correct commit, 0 for an exact decoy, otherwise up to 0.5, weighted by service,
blast-radius Jaccard and exact remediation string equality. It does not evaluate
reasoning.md, code entailment, business invariants, or an executed remedy. A correct
commit can receive graded 1 despite wrong service or mitigation. The unused
VALID_REMEDIATIONS constant does not restrict outputs; nonempty text is accepted.

Another static failure path needs differential reproduction before generalizing:
schema validity and commit matching are independent pytest tests. A schema-invalid
answer can still reach the second test and emit graded 1 for a correct commit while
the overall pytest binary reward is 0. Preserve both signals and explicit schema
validity; do not treat graded 1 as proof of a valid complete answer.

Native no-code output is the string `"none"`, not JSON null. ARIA's null currently
also represents uncertainty; mapping every null to `"none"` would conflate unknown
with an asserted non-code cause. Use an explicit decision distinction and a
documented output adapter. First-failing-service and causal-origin semantics also
need alignment rather than a blind field rename. No-code controls are not healthy
controls: an incident can exist without a causal code change.

## Input boundaries and provenance

The Apache-2.0 license is present and pinned. Keep the upstream attribution/license
with reused code. Public documentation says 28 code-cause and eight no-code cases;
that split is not independently verified from oracle contents in this iteration.
The documentation describes a mixture of injected faults and fictional incident-
class reconstructions, not 36 captured real production incidents. No runtime image
or source-deployment authenticity is established by a frozen text snapshot.

Tree metadata shows every scenario has alert, logs, metrics, traces, patterns,
commits, deploys and flags files. Three also have `status_feed.json`; an eight-file
adapter would silently omit potentially useful evidence. Visible data total
114,368,060 bytes; individual scenarios range from 19,110 to 27,050,125 bytes.
These are tree sizes, not inspected telemetry contents. No visible-data payloads
or ground-truth/solution files were acquired in this iteration.

**Repository-wide retrieval is unsafe for evaluation.** The dataset README spells
out scenario causes and decoys; task tags and directory names identify fault
classes. Those, graders, solutions and result tables must be outside the model's
evidence surface. The reviewer necessarily saw answer-bearing public descriptions
during this audit; disclose developer exposure and do not call this an unseen or
blind holdout. The agent should receive only the native instruction and frozen
environment/data under opaque case identifiers, with no repository navigation.

The standard instruction declares all flags distractors and internal timestamp
consistency; the adversarial variant removes those assumptions and warns that data
can be large. Preserve native variants for replication. An ARIA rewrite is a
separate adapted experiment. Do not infer complete topology from these file lists.

## Native execution and reproducibility gaps

Upstream uses Harbor's terminus-2 shell agent. The reviewed Dockerfile copies only
environment/data into /workdir; tests are intended to be injected at verification.
Actual mounts and process isolation still require runtime validation. The image
uses an unpinned python:3.12-slim tag, apt packages and a network-installed verifier;
Harbor itself is not version-pinned in the acquired contracts. Do not run the
upstream test.sh on the host: it performs package installation and network shell
execution. It was read only.

Native task manifests allow 600 seconds, while the leaderboard config overrides
to 1800 seconds and reruns AgentTimeoutError trials. That config explicitly lists
24 base tasks, not all 36; adversarial runs are separate. These differ from ARIA's
bounded no-retry protocol and local models. Native-policy and adapted-policy
results must be labeled separately, with timeout handling and denominator stated.
No OpenRouter keys, paid APIs or model downloads were requested.

Six upstream deterministic baselines are available for reuse. Their policy inputs
are alert, commits and deploys; oracle loading occurs separately in the script's
evaluation layer. Its `_pre_onset` helper actually filters against alert fired_at,
not independently inferred incident onset. Preserve that behavior in replication.
Do not cite the README baseline scores as locally reproduced scores.

## Next bounded iteration

1. Acquire pinned visible inputs and separately stored evaluator truth with strict
   tree/path/hash validation; never include README, task tags, solutions or oracle
   data in model packets. Inventory the optional status feeds and budget large files.
2. Reuse the reviewed native deterministic policies and grader in an isolated
   evaluation adapter, not a renamed ARIA heuristic. Before real scores, reproduce
   synthetic grader edge cases: short decoy, ambiguous prefix, none versus null,
   invalid schema with correct commit, and incorrect service with correct commit.
   Keep native outputs intact; any stricter full-hash/unique-prefix audit is extra.
3. Run the six native non-LLM baselines across the declared population, with oracle
   access restricted to scoring after prediction generation. Record actual counts.
   This can advance external replication without new model calls or a VM.
4. Then freeze a compatible local LLM protocol. A bounded ARIA retrieval adapter is
   not native Harbor/terminus-2 replication. Audit a feasible local runtime before
   claiming parity; do not start simultaneous VM/large-model work on this host.

The live action-interface positive control and original 12B v2 control evaluation
remain pending. The code-review skill focused this iteration on scoring/boundary
correctness, testing on acquisition integrity, and documentation on explicit
native-versus-adapted claims. This audit advances readiness but adds no diagnosis
accuracy or publication-efficacy result. Ledger: 3/25 complete.
