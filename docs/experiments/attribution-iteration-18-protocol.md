# Iteration18 — bounded recovery replication

Replicate iteration17 once, preserving its failed artifact. No model restart,
prompt adjustment, case replacement, or retry until positive. Same authored
fixtures, source modules, job order, Gemma3:4b digest/options,24call limit,
60second call/720second batch dual-clock guards and12000message-byte cap.
Verify source hashes against the frozen v1 before launch and all regenerated
fixture bytes/settings against v1 after completion. No separate inference probe:
the first experimental call is also the only runtime smoke check; failure halts.

Read-only prerequisite checks: no other inference batch/VM, installed model
inventory reachable, and caffeinate available. Launch the unchanged runner under
`caffeinate -i -t 900` (command-scoped; no permanent power setting). This mitigates
idle sleep only, not closed-lid/forced sleep. Do not claim the prior time gap was
proved to be sleep. Keep full-suite checking separate from inference; retain any
test failure without pretending a subsequent pass explains its cause.

Analyze the two-case/two-arm attribution and evidence acquisition only if actual
responses arrive within bounds. No external efficacy claim. Explicit packet
contains all small logs/commits independent of answer, as specified in iteration17.
Endpoint failure/not-run jobs are not incorrect diagnostic decisions. Stop at25.
