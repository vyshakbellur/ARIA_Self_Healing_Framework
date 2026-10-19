# Iteration 6/25 — live retrieval works; schema text changes behavior

## Outcome and audit qualification

Eight jobs completed with 14 calls, no retries/timeouts, 702 generated tokens,
146.10 seconds total call span, maximum observed prompt count 779 tokens and
unchanged model digests. The [generated descriptive table](../../experiments/runs/live-action-controls-analysis-v1/README.md)
shows decoder-only exact passes 2/2 for each model; schema-in-prompt exact passes
0/2 for each. **Do not treat this as a passed provenance gate.**

Independent verification caught a request-logging defect: the recorded request
body referenced the mutable conversation list. After the first response, adding
the tool result also changed that earlier record. Six saved first-request records
therefore contain evidence appended later. The source serializes and sends the
first request before retrieval, so this is evidence of audit mutation, not proof
of actual initial-prompt leakage. Nevertheless the final artifact alone cannot
certify the original on-wire boundary, and the gate remains closed.

The original run, sources, hashes and outputs are preserved. The runner now
deep-copies request bodies, with a regression test for both nested content edits
and appended messages. No inference was rerun after this fix. Next iteration must
replicate the controls with clean snapshots before any external pilot. This is an
implementation/provenance failure, not a falsification of the RCA hypothesis.

## Interpretation

Subject to the audit qualification, the existing JSON request/diagnosis union can carry a live request, an actual
allowlisted evidence read and a grounded final answer. The earlier absence of
model-selected tool requests is therefore **not proof of an unusable tool
transport or a universally unsupported union schema**. These controls explicitly
instruct the first request; they do not show spontaneous evidence selection in
ambiguous incidents.

Printing the same schema in the prompt changes behavior adversely in this small
control. 4B requests inspect_signals instead of the instructed inspect_deployment.
12B requests correctly and copies the returned token, but adds api to the required
empty failure_locations. These failures are instruction/selection and consistency
failures respectively, not missing evidence or failed tool execution. An enum-
ordering explanation is plausible but untested; do not claim its cause is proven.

## Design and limitations

See the [prospective protocol](attribution-iteration-06-protocol.md). Two synthetic
fixtures contain different randomly generated hidden tokens. The initial prompt
and decoder schema contain neither token. The host serves context/commits.json
only after the requested action, using the iteration-5 verified evidence adapter.
The same v1 union is used in both conditions; only prompt visibility differs.
All raw first responses, requests, tool audits and incomplete/failing outcomes
are retained. No truth-based repairs or retries are allowed.

The two fixtures have identical initial prompts within each condition; with
deterministic decoding those first steps are repeated controls, **not independent
statistical samples**. Distinct second-stage tokens test copying separate values.
No confidence interval, significance test, RCA improvement or general model-size
claim is appropriate. Serving a file through a host-mapped JSON action is not
native Ollama function calling or Harbor/terminus-2 replication.

## Verification and next gate

Full suite after the audit fix: **342 passed, 1 skipped in 25.05 seconds**.
Ledger: 6/25 complete; live clean-provenance gate pending.

Four new unit tests verify missing-token exclusion, request/result/answer flow,
early termination on a wrong action, preserved transport failure and immutable
request snapshots. The testing-strategy skill separated
orchestration correctness from live model behavior. Code-review and documentation
kept failure stages and evidence limitations explicit. Prior frozen runs are intact.

After a clean provenance rerun, freeze an adapted external development pilot using the decoder-only schema
presentation as a provisional engineering choice, not a universally superior
prompt. Reuse the bounded evidence adapter with native case evidence, explicit
known-no-code versus uncertainty, source hashes and a small fixed call budget.
Validate the external action-to-answer loop offline, then run the predeclared
pilot with all failures retained. Do not use pilot cases as an untouched holdout.
External diagnosis accuracy, attribution support and mitigation safety remain
unestablished; ARIA is not submission-ready.
