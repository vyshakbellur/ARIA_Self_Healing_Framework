# Iteration 12: external commit success hides incomplete diagnostic quality

Two preselected, previously exposed RootCauseBench development controls, ordinary
gpt-6-sol agent. Both first predictions frozen before loading either case truth.
No retries, local inference, VM or executed repair.

| Case | Requests/tools | Estimated USD | Native/strict commit | First service | Blast Jaccard | Action-label match |
|---|---:|---:|---|---|---:|---|
|001|5/12|0.085422|pass/pass|correct|0.0|false|
|002|5/10|0.084011|pass/pass|correct|0.6|false|

Case001 identifies removal of predefined-agent registration, distinguishes a
contemporaneous lookup-handler change and notes limits of runtime attribution.
Case002 identifies removal of JWT expiry leeway rather than the coincident audience
flag, and retains uncertainty about clock skew and the validity of individual tokens.
Both are useful commit-level diagnoses; neither is a complete validated RCA.

## Layered analysis

Output contract: the hosted schema allowed prose remediation and free-form blast
radius strings. The native metrics compare exact action/service labels. Case002's
rollback suggestion is semantically compatible with the native action despite a
false literal match. Case001 proposes rollback OR restoration; native expects
roll-forward. Do not silently normalize either score or claim those actions were
executed/safe. Descriptive service strings and inclusion of the origin/front-end
also impair exact blast scoring. This is partly harness contract mismatch, not
proof of an underlying diagnosis failure. Future versions need action enums plus
separate explanatory prose and clearly defined blast-radius semantics.

Evidence access: all15 cited character ranges are within delivered material. This
does NOT guarantee entailment. Direct inspection reveals case001's failing child
span b1 has trace_id literally `same`, while parent a1 has a full different trace
ID. Parent_id refers to a1, but the record does not establish a valid same-trace
join. The answer calls it a child span without flagging this conflict. Preserve the
upstream artifact; do not interpret a placeholder as a verified trace identity.
Logs and source still support the broad diagnosis, but trace-chain confidence is
overstated. Its traces[0:605] citation also ends before the cited earlier successful
lookup is fully shown. Case002's commit[6070:6720] range shows removal of leeway
but ends before the120-second definition; that detail was available in broader
retrieved context. Citation access and precise citation support are separate checks.

Operational interpretation: case002 explicitly avoids disabling token expiry and
proposes checking issuer/verifier clocks. Case001 recommends normal change control
and post-change validation. Neither supplies executed recovery or human time saved.
The unsupported trace linkage deserves an evidence-integrity test, not a broad
claim that general agents cannot diagnose these cases.

## Verification and budget

35 focused tests passed before launch; full suite602passed1skipped in22.69s.
The existing ExternalEvidence adapter is unchanged. Ten HTTP200 requests completed,
all raw responses/tool deliveries retained. Predictions are hash-frozen separately
from grading. Native grader copied and strict fields reported without patching it.
Artifact: `experiments/runs/cycle4-iteration12-external-v1/`; scripts
`cycle4_external_hosted.py` and `grade_cycle4_external.py`.

Pair estimate169433microUSD; API seconds21.854/22.992, not end-to-end human time.
Shared ledger872480estimated +130000unresolved reserves,3997520remaining of$5.
Pricing rechecked through [official documentation](https://developers.openai.com/api/docs/models/gpt-6-sol).
OpenAI Docs, testing-strategy and documentation guided pricing, boundary checks and
explicit separation of score semantics from operational claims.

Decision: no ARIA efficacy or blinded replication claim. Next offline iteration:
audit trace-link integrity across the selected external cases and specify an
evidence-integrity representation available equally to all arms. Fix future output
contract separately. Do not rerun these originals or transform their native scores.
At iteration14 revisit whether this is a genuine method question or only essential
benchmark/harness hygiene already covered by prior grounding/verification work.
