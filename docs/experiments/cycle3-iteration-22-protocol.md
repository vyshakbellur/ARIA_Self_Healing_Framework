# Iteration22: ordinary-agent feasibility pilot (not efficacy evaluation)

Use the frozen iteration20 observation and iteration21 read-only library.
GPT-6 Sol, low reasoning, default service tier, store=false. At most10 API requests,
2048 output tokens/request,60000 serialized request bytes,3 tool calls/response.
No hidden history, server-side tools, retries, repairs or production access.
Reserve300000 microUSD before each request against the existing total$5 ledger;
unknown charges retain reservations. At60000 bytes, conservatively60000 input tokens
plus2048 output is below$0.30 even at$4/$15 per million long-context rates.
Record usage-based standard-rate estimates ($2/$10 per million, uncached upper estimate).
Halt on noncompleted/unaccounted response, cap, or malformed tool calls.

Ordinary investigator prompt, no ARIA checklist. Final report must identify cause,
source file, commit, affected instance(s), evidence references, uncertainty and
proposed mitigation. Score manually against capture without feeding labels back.
Inspect citations for actually retrieved support, distinguishing plausible code
hypotheses from request-to-instance evidence. Do not infer repair success.

One authored, obviously described synthetic defect; no statistical test, accuracy
percentage, human-time saving, or claim that this represents a full coding agent.
This is a scoped API tool-agent comparator, not Windsurf/Claude/Codex reproduction.
If it succeeds, accept baseline strength rather than making the case artificially harder.
