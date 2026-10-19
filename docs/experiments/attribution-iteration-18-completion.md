# Iteration18 — recovery replication halted; schedule paused

## Outcome

No new efficacy comparison. The exact iteration17 control was replicated once
under a command-scoped idle-sleep inhibitor. The first request succeeded; the
second response exceeded the wall-time limit and was retained but rejected.
Remaining three jobs were not run. No diagnosis was accepted; do not report
missing answers as incorrect diagnoses or claim the packet intervention failed.

Protocol: [iteration18](attribution-iteration-18-protocol.md).
Run: `experiments/runs/evidence-mechanism-control-v2`.
[Generated verified table](../../experiments/runs/evidence-mechanism-control-v2-analysis-v1/README.md).

## Checks and runtime evidence

No overlapping inference batch or VM was observed. Inventory/model digest and all
frozen source hashes matched before launch. Entire specs and all synthetic fixture
files, including evaluator files, are byte-identical across v1/v2. No source,
prompt, model options or case selection changed. Prior failed artifacts preserved.

Used `/usr/bin/caffeinate -i -t 900` attached to the runner; macOS assertions showed
PreventUserIdleSystemSleep on behalf of its Python process with a bounded timeout.
No permanent power configuration, restart or extra inference probe was performed.

Call1:9.474seconds wall,9.473seconds monotonic,provider9.462seconds; accepted.
Call2:77.267seconds wall,7.420seconds monotonic,provider7.417seconds; rejected
against60second per-call bound. Batch wall86.764seconds. The approximately69.85second
wall/monotonic discrepancy persists despite idle-sleep inhibition. This supports
an environment/timing interruption concern, not proof of a particular sleep cause.
The safety guard worked: raw late data preserved, batch closed, no later calls.
Do not relax the deadline or accept the late response to obtain a favorable result.

Artifact/fixture/request/prediction-freeze hashes verify. Both sent dynamic schemas
and message budgets reconstruct; the accepted response schema validates. Late raw
response is excluded from inference scoring. No useful acquisition-versus-reasoning
conclusion follows from one accepted retrieval request.

## Software tests and pause

After inference ended, ran the complete suite separately under a120second
command-scoped idle-sleep inhibitor: **409 passed,1 skipped in24.95seconds**.
Iteration17's empty Git-fixture failure remains preserved and unexplained; a green
rerun does not prove its cause was fixed. No speculative unrelated code edit made.

Automation `aria-novelty-watch` was updated via the app tool to **PAUSED**, preserving
its name, prompt, schedule and target task. Tool confirmed statusPAUSED. Ledger
closes18 substantive iterations, seven remaining to hard cap25. Pause is due to
repeated runtime interruption, not publication success or a negative hypothesis.

Resume prerequisite: a reliably awake local runtime (or a separately authorized
stable execution environment), with no overlapping model batch. Ask the user once
to confirm an uninterrupted awake window; do not launch repeated failed batches
on subsequent wakes. Keep frozen mechanism controls and evaluate them only after
this runtime issue is addressed. Paper remains not submission-ready.

Debugging separated environmental failures from efficacy. Testing-strategy kept
software validation independent of inference; documentation records the non-result.
OpenAI Docs guided use of the app's existing scheduled-task controls; see
[official scheduled-task documentation](https://learn.chatgpt.com/docs/automations?surface=app).
