# Cycle 2 iteration 7 protocol

Compare neutral free-explanation output versus claim-level schema on frozen iteration05
packets. Same neutral system prompt, gemma3:4b/options/budgets; schema only treatment.
Two smoke calls then a neutral, a claims, b claims, b neutral. Six calls maximum,
60s each/300s batch, no retries, VM stopped. Preserve failed/unrun denominators.

Claims: observed quantity, validator accepted, producer matches requested quantity,
validator decision matches positive-quantity rule, then origin/references/explanation.
Independently score claim truth against captured execution and pre-authored requirement
after prediction freeze. This scorer is fixture-specific, not a generic semantic judge.
Check origin consistency with model's own compliance claims, without repairing it.
Ground-truth origin is still scored separately. Two reused development cases cannot
establish statistical significance, broad RCA performance or user time savings.
