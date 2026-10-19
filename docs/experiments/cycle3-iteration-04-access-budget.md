# Cycle 3 iteration 4: authorized hosted access and budget gate

User approved $5 total across OpenAI/Gemini and explicitly authorized locating keys
in local projects on September 28. No other provider or paid tool is authorized.
Question: can both proposed models be accessed and can local accounting refuse
overspend, duplicate settlement, missing ledgers and ambiguous request outcomes?
Acceptance: metadata access succeeds; isolated budget tests pass before generation.
No research dataset/private content sent in access probes. Any smoke is a fixed
non-sensitive prompt, no tools, no retries and strictly bounded output.

Credential search found both provider entries in the Infinitus project's .env.
Values are not printed, copied into ARIA, or recorded in artifacts. Both requested
model metadata endpoints returned HTTP200 (gpt-6-sol, gemini-3.8-flash). Metadata
access does not establish generation permissions, quota, reasoning quality or cost.

Implemented SQLite reservation ledger in aria/experiments/paid_budget.py. Ten tests
passed, including parallel reservations, missing-file refusal, duplicate calls,
ambiguous-outcome retention and overrun freeze. Adapters MUST bound actual requests
and use this shared ledger; the ledger alone cannot control provider billing or
other applications using the same keys. No silent ledger reset permitted.

This protocol was recorded after the metadata checks and initial implementation;
those are exploratory engineering checks, not preregistered efficacy evaluation.
New authorization supersedes the charter's no-paid-API/no-key-discovery restriction
only for this $5 pilot and the requested local project credential discovery.

Fixed generation probes: OpenAI HTTP429 in 2.529s; Gemini HTTP503 in 0.910s.
Neither returned successful generation. Error bodies were not logged; exact error
subcodes unknown, so distinguish rate limiting/quota uncertainty from invalid keys.
No automatic retries. Two hosted attempts, zero local inference calls. Budget
ledger reports no verified usage charges and retains $0.04 for unknown outcomes;
$4.96 remains unreserved. This is local conservative accounting, not an invoice.
Artifact: /Users/vyshakathreya/Documents/Codex/2026-08-25/critique/hosted-access-smoke-v1.jsonl.
Next: after cooldown, at most one new diagnostic attempt per provider with a new
reservation and safe error-code-only reporting; pause a persistently unavailable
provider. Do not start efficacy runs until generation and accounting gates pass.
