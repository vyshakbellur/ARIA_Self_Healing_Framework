# Iteration 6/25 — live action-interface positive controls

Question: can the installed Gemma 4B and 12B models request an unavailable fact
through the existing request/diagnosis union and copy it only after retrieval?
This tests instructed interface capacity, not spontaneous investigation or RCA.

Two synthetic opaque fixtures each hold a random token in context/commits.json.
Neither initial prompt nor response schema contains the token. Both require the
first response to request inspect_deployment for service api; the host maps this
to an allowlisted read through ExternalEvidence. Then require an unknown diagnosis,
null origin/commit, no failure locations, evidence_ids [E6], and the token exactly
in mechanism. The other explanatory fields use 'Interface control only'.

Compare the unchanged v1 union supplied only as provider format versus that same
union also printed in the system prompt. Both arms receive explicit first-request
instructions, so this is not an exact replay of previous incident prompts.
Counterbalance arm order across the two fixtures. Repeat unchanged jobs for 4B then
12B. Temperature 0, seed 29, context 16384, max output 600 tokens, top_p 1, top_k 40.
Use local /api/chat, no native function-calling API claim.

Eight jobs, at most two calls per job (16 total), 60-second per-call timeout,
12-minute global start-call deadline; no retries. Stop the entire batch on a
transport timeout/error to avoid overlapping a possibly still-running request.
Keep every failed/incomplete/not-run job in denominators. Unload after each call.
Capture request before sending, raw response before validation, finish reasons,
model digests, token counts, timing and evidence audit. Freeze fixtures, sources
and spec before calls. No external ground-truth data or incident evaluation.

Pass stages separately: valid first JSON; correct requested action; correct
allowlisted retrieval; valid final JSON; exact copied marker and consistency.
Unit-test orchestration and failures; run full suite. A pass opens the next
integration-design gate, not an external efficacy or model-size claim.
