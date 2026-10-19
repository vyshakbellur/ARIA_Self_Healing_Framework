# Iteration 5 results and campaign review

Sixteen offline tests passed (budget, providers and safe error-enum filtering).
Single diagnostic retries: OpenAI429 with error.type insufficient_quota (1.530s),
Gemini200 completed (3.389s), usage6 input/1 output, rounded estimated9 microUSD.
No response body or credentials recorded. Gemini content was not checked by this
access probe, so this is not an output-contract or diagnosis pass.
Artifact: critique/hosted-access-diagnostic-v2.jsonl (thread workspace).
Four cumulative hosted attempts, zero local calls. Budget:9 microUSD usage estimate,
60000 microUSD unresolved reservations,4939991 microUSD unreserved. Not an invoice.

Decision: stop OpenAI until account quota/billing corrected. Gemini recovered,
so continue immediately with bounded adapter and synthetic output-contract gate.
Campaign checkpoint5: broad novelty remains contradicted by prior art; narrow
applicability hypothesis provisional; no cycle3 agent efficacy or repair result.
Do not count access success as scientific benefit. No need to change codebase or
weaken baseline simply to fill the25 iterations. Preserve all earlier results.
Official error semantics: https://developers.openai.com/api/docs/guides/error-codes
