# Cycle 2 iteration 8 completion

Run: `experiments/runs/cycle2-iteration08-order-v1`. Six calls completed in 87.05s,
including two smoke requests; no retries/deadline failures. 87 focused tests passed.
Exact wire text is persisted. Semantic request equivalence and field-order differences
were unit-tested before inference. Returned order matched the treatment in both cases:
four claim fields preceded origin in the ordered arm; baseline was alphabetical.

Both arms: **1/2 correct origins, 0/2 self-consistent origins**. All claims correct:
alphabetical 1/2, ordered 0/2. The ordered downstream answer wrongly marked the valid
producer as not matching the requested quantity. Thus enforcing output order did not
repair attribution on this pair and changed one compliance claim adversely. This is
an output-order observation, not proof of internal reasoning order or statistical harm.
Valid references again did not guarantee support. Raw answers are retained unchanged.

Next: stop narrow formatting tuning. Predeclare a same-family 4B/12B comparison on
the same evidence, neutral prompt and one fixed schema with matched context/output
budgets. Evaluate runtime/resource feasibility first; keep VM stopped, retain failures
and do not expand deadlines retrospectively. If local larger model cannot run reliably,
continue benchmark integration/offline work and report the compute constraint. The
two-case mechanism control remains development-only; do not claim publication progress
from additional repeated rows or infer human time savings.
