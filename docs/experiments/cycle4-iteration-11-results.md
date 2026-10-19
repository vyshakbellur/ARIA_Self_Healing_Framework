# Iteration 11: external development gate and exposure audit

Outcome: reuse the existing pinned RootCauseBench evidence adapter and native
grader; do not relabel previously exposed cases as independent confirmation.
Next selection is frozen as case-001 and case-002 in opaque-ID order. No new
hosted calls or case oracle parsing in this gate; no VM started.

Question: can the existing external artifact support a fair bounded hosted-agent
development test? Competing concern: benchmark exposure, grader semantics or tool
boundaries could make a nominal success misleading. Read prior exposure reports,
inspect adapter/runner code, revalidate selected case manifests, deny evaluator and
cross-case paths, and execute synthetic native-grader controls before any new score.

Evidence: earlier deterministic evaluation covered all36 cases; earlier local LLM
development covered001–006. All36 were acquired/audited and public developer exposure
was already disclosed. We cannot call007–036 pristine merely because this campaign
has not run them. External-source diversity is not the same as blinded validation.

Current gate: both selected cases load through the immutable allowlisted adapter;
6 evaluator/cross-case/README requests denied;9 synthetic grader controls executed;
35 focused adapter/contract/native-grader tests passed. The gate does not prove
resistance to every prompt injection or filesystem race. The model must only receive
the request interface, not the Python object or repository shell.

Case001 has8 visible files, including7584 commit-context characters,11662 log
characters and9570 metric characters. Case002 has8 files, including11472 commit
characters,42665 log characters and58887 metric characters. These are character
counts, not token counts. A catalog plus model-selected read/search is appropriate;
do not stuff all data into a prompt or silently truncate the later context.

Native grader controls reaffirm that prefix matches can pass, no-code literal
`none` differs from null, and correct-commit reward can coexist with wrong service
or remediation. Preserve native grading, but separately report strict full-SHA,
service/action correctness, evidence support and useful coverage. A schema-valid
answer or high native score alone is insufficient evidence of operational utility.

Artifact: `experiments/runs/cycle4-iteration11-external-gate-v1/`, with selection,
catalogs, denial audit, synthetic control results and exact gate/adapter/grader source.
Reproducer: `scripts/cycle4_external_gate.py` refuses overwriting that output.
Protocol for the next inference experiment: `cycle4-iteration-12-protocol.md`.

Decision: proceed to a hosted ordinary-agent feasibility pilot on these two exposed
controls. Do not claim canonical Harbor replication, controlled model-size benefit,
ARIA efficacy, executed repair or new blind evidence. A checklist comparison is
only justified after classifying any observed ordinary-agent failure. Existing
native policy/scorer reproduction is reused rather than rewritten.

Documentation and testing-strategy skills keep exposure, boundary tests and score
semantics explicit. This gate used0 model calls and0 additional API spend.
