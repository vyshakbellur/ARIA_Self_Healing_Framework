# Iteration 19: cross-case audit changes the next experiment

## Finding

All six local development trajectories ended with tools disabled after4–5 API
requests, although the nominal cap was10. The shared serialized-context safeguard,
not the turn cap, ended further investigation. This qualifies any claim that a
model simply chose to stop verifying. It does NOT prove that more context would
improve an answer. The three mechanism assessments remain correct for both arms.

| Case | Arm | Calls | Trace queries | Final payload bytes | Tools on final |
|---|---|---:|---:|---:|---|
| Code | Ordinary | 5 | 2 | 43,923 | No |
| Code | Checklist | 5 | 2 | 42,820 | No |
| Data | Ordinary | 5 | 0 | 49,759 | No |
| Data | Checklist | 4 | 2 | 46,653 | No |
| Configuration | Ordinary | 4 | 1 | 38,912 | No |
| Configuration | Checklist | 4 | 0 | 37,318 | No |

Numbers generated directly from frozen trajectories by
`scripts/audit_cycle4_crosscase.py`; hashes, complete rows and limitations saved in
`experiments/runs/cycle4-iteration19-crosscase-v1/`. Each pair had identical library
bytes and the same model/reasoning setting. Evidence shape and report contracts
changed between cases, so these six runs are not a pooled controlled efficacy study.
The common36KB trigger can result in a larger final payload after tool responses;
all observed payloads remained below the60KB hard bound.

Question: are uncompleted identity chains evidence of a novel reasoning failure,
or confounded by acquisition and budget? Both are possible; the measured cutoff is
a concrete confound. Code: both complete observed chains. Data: checklist completes
the chain, ordinary does not. Config: neither completes the failing chain; both
acknowledge uncertainty. No evidence supports universal checklist superiority.
No new model calls, no artifact rewriting, no charge, no VM usage. This is an offline
trajectory census, not six additional experiments or new software-test successes.

## Prior-art check and rejected shortcuts

[PRAXIS](https://arxiv.org/abs/2512.22113) already integrates program analysis and
observability for code/configuration incidents. [EviRCA](https://arxiv.org/abs/2609.19825)
already separates compact deterministic evidence extraction from reasoning.
[DiagGuard](https://arxiv.org/abs/2608.21310) already examines diagnostic process
quality beyond endpoint correctness. These primary-source descriptions were
rechecked; no canonical implementation was reproduced in this iteration.

Therefore: reducing JSON overhead, adding verification, and detecting correct
answers with incomplete explanations are not newly established ARIA contributions.
Search did not establish that deployment applicability is absent from the literature;
absence of a matching search result is not a novelty proof. The earlier code case
already involved mixed instances. Simply adding another mixed rollout would not
by itself isolate a new mechanism or create independent replication.

## Decision: prospective external expansion, not manufactured local difficulty

Before inspecting further evaluator truth or model answers, select RootCauseBench
case007,008,009,010, in that order, for an ordinary-agent-only external development
batch. These IDs follow the previously LLM-developed001–006 rather than selecting
on expected difficulty or labels. All36 cases have earlier developer/deterministic
exposure: call this current-hosted-model-unattempted expansion, NOT pristine heldout,
real production replication, or a full-repository repair benchmark.

First verify historical hosted trajectories contain no prior attempt on these IDs;
if they do, stop and report exposure, not silently replace IDs. Freeze selection,
adapter/runner, output contract, resource bounds and visible hashes before calls.
Preserve the prior external results and native grader unchanged. Keep primary strict
full-commit and service assessment separate from native grade and prose/action
contract issues. Each complete answer requires operational and evidence review.
Any uncertain/no-code response must not be auto-translated into a confident cause.

Use the same gpt-6-sol/low model, read-only external adapter and per-case caps. Retain
the current2USD evaluation reserve floor and existing5USD total authorization;
current estimates1.022002USD plus0.13USD reserved leave3.847998USD available. Abort
at any budget gate rather than complete the batch by raising limits. No retries for
better answers. No model receives evaluator files or another case's answer.

Only add a checklist/intervention comparison if this batch identifies a credible
failure not explained solely by a malformed packet, unsupported grader shortcut,
or API/harness error. That follow-up would be development, not an independent test
of a policy tuned on its own failure. If all are straightforward successes, report
that and reserve remaining iterations for independent validation design and honest
synthesis, not more orchestration. A publishable framework remains an aspiration,
not a result of the iteration counter.

Testing-strategy guided separating failure layers and preselecting cases without
truth; documentation records the negative decision and explicit falsification route.
