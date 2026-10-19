# Iteration23: terminal headroom regression

Competing explanation for missing report: model incapable versus harness unable
to admit a report request. Iteration22 preflight proves the latter failure occurred;
the former remains untested. Reserve terminal capacity based on complete serialized
history, not turn count alone. Above36000bytes, remove future retrieval capability
and request final diagnosis with existing evidence unchanged. Before admitting each
tool result, validate the eventual final envelope; return an explicit retrieval-budget
error instead of unseen truncation if needed. Keep total60000byte cap and paid limits.

Test exact boundaries and replay all saved iteration22 prefixes offline; ensure
terminal scheduling occurs before the observed failure. No paid calls in this fix.
Do not rewrite old artifacts or call a resumed final a result from the original run.
