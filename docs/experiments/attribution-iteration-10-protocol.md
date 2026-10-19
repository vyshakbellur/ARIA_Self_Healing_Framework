# Iteration 10/25 — decoder-only consistency/citation guard

Repeat the two exposed development cases with joined acquisition, installed 4B
digest, system prompt and settings unchanged from pilot-v2. Change only decoder
schema/validation. Keep v1 default and all frozen results unchanged.

V2 has separate code/no_code/unknown diagnosis branches. Code requires a full
40-character hexadecimal hash; the other branches require null. Citation enums
contain only IDs of delivered successful nonempty text, nonempty search snippets
or nonempty structured join entries. Empty searches remain in the conversation
but cannot be cited as positive evidence. This is a conservative reference rule,
not an entailment checker; it also prevents citing empty results for legitimate
negative claims, a limitation to disclose. No restriction to oracle-correct commits.

Offline tests cover all branches, empty/error exclusion, negative-result retention,
original schema immutability and v1 compatibility. Freeze sources and spec before
inference. Maximum 12 calls (six per case), 60-second timeout, 12-minute start-call
deadline; no retries or repair. Freeze predictions before scoring with unchanged
native grader. Compare validity, native commit/service scores, calls and manual
support against pilot-v2, without claiming independent samples or efficacy.
