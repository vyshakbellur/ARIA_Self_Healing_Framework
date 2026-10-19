# Cycle 2 iteration 5 protocol

Persist new executable-pair captures and perform at most four gemma3:4b calls:
two runtime smoke requests requiring {"ok":true}, then one diagnosis per fault arm
only if both smoke requests complete correctly. No retries. Temperature 0,
num_ctx 8192, num_predict 512, keep_alive 0; dual-clock 60-second call/300-second
batch limit using existing DeadlineGate. No benchmark VM alongside inference.

Freeze packets and module sources before inference; preserve raw requests/responses
and timing. Diagnosis asks origin (producer/validator/unknown), evidence IDs and
explanation; no oracle or implementation variant labels enter messages. Treat
citations as reference validity, not support. Freeze predictions before scoring.
Compare against private predeclared labels only after inference; both cases enter
denominator, including unrun/failed cases. Smoke success is a short-run prerequisite,
not proof of sustained reliability. Two easy authored cases are development tests,
not generalization, human-time savings or publication confirmation.
