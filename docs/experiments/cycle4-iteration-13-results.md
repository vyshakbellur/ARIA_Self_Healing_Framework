# Iteration 13: trace-link integrity audited without repairing evidence

Question: is the case001 propagation claim supported by trace identity, or only by
an apparent parent-ID association? Audit the two already-selected visible trace
files; no evaluator labels, new cases or paid diagnosis calls.

Results: case001 has3 records:2 declared roots and1 child whose referenced parent
appears only in another trace. Case002 has11 records:4 declared roots and7 observed
same-trace parent links. Neither file was rewritten. The case001 trace claim from
iteration12 remains unsupported as a verified same-trace link; other evidence still
supports its correct commit diagnosis. This does not invalidate the whole case or
prove the benchmark author intended a literal trace identifier rather than shorthand.

Implementation: `aria/investigation/trace_integrity.py` reports source pointers,
same-trace candidates, cross-trace candidates, duplicate identities, missing versus
unspecified parents, self-links and cycle members. It retains opaque benchmark span
IDs rather than imposing a production wire-format rule on symbolic IDs. Missing
parents can be sampling artifacts. Resolved structural links do not establish
causal propagation, temporal validity or responsible code. No links are repaired.

Tests:29 focused integrity/evidence cases passed; full suite611passed1skipped in24.08s. New coverage includes unchanged
inputs, valid links, cross-trace-only candidates, duplicate parents/children,
span-ID reuse in different traces, self-links, cycles, missing IDs and malformed
input shape. Artifact: `experiments/runs/cycle4-iteration13-trace-audit-v1/`, generated
by `scripts/cycle4_trace_integrity_audit.py`, with exact source and original trace
hashes matching the pinned manifest. Originals and native/model scores preserved.

Acceptance/falsification: if case001 had an unambiguous same-trace parent, the
suspected conflict would be falsified. It does not. Case002 acts as a small positive
structural control, not independent evidence of a novel method's accuracy.

Decision: keep this as benchmark/evidence hygiene. If exposed in a later model
comparison, provide the same raw evidence and integrity tool to both arms. Compare
a policy only after separating information access from reasoning changes; do not
compare an augmented ARIA packet to an unaugmented baseline and attribute the gain
to orchestration. No new paid rerun justified solely by this audit.

Future output contract, separate from the trace mechanism: action must be one
canonical category plus a separate explanation; impacted service IDs must be a
separate list from descriptive impact prose; no-code and unknown remain distinct.
Freeze the category and blast-radius definition before a future run. Do not recode
iteration12 answers or replace their native scores retrospectively.

Next iteration14 is the scheduled scientific checkpoint: distinguish practical
integrity checks from novelty already covered by prior extraction/verification
work. Decide whether to pursue a falsifiable applicability intervention or pivot
toward a reproducible evaluation contribution. No publication claim follows from
detecting this single malformed trace. Testing-strategy and documentation guided
the distinction between structural checks, semantic evidence and model benefit.
