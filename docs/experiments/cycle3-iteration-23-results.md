# Iteration23: terminal scheduling fix validated offline

29 selected unit cases pass (request/answer/headroom9, library10, budget10).
All seven saved request prefixes replay through the revised builder offline.
The revised policy forces finalization at prefix6, before the original limit failure.
No evidence history is removed. Declined oversized retrievals return explicit errors.
This is a harness regression result, not proof of diagnostic improvement.

Pricing review also found explicit cache-write rates in current official pricing.
New accounting conservatively charges every input token at$2.50/M and output$10/M,
ignoring discounts; reservation$0.35 covers60000 tokens at$5/M plus2048 at$15/M.
Add a separate$0.05 unresolved pricing cushion for earlier estimates; do not rewrite
their ledger settlements or describe the cushion as money actually spent.

Next: one development pair using the same v2 harness/library, ordinary versus a
simple checklist. This is not a new ARIA-method efficacy evaluation or DiagGuard reproduction.
