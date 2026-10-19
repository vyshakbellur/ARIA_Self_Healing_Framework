# Iteration6: synthetic Gemini structured-output gate

Question: does the available endpoint support our bounded JSON evidence response?
Alternatives: transport succeeds but output contract fails; contract works but
model falsely attributes an undeployed change; contract and trivial reasoning pass.
One synthetic development prompt, not a benchmark incident: all failing requests
run aaa, candidate bbb is undeployed, wrong prices observed, cause otherwise unknown.
Expected: boolean false for blame_recent_commit and root_cause_known; cite E1/E2,
and propose further investigation. Do not infer an ARIA advantage: no treatment,
no tools, no real workload and the key evidence is directly supplied.
Use Gemini only, <=4096 serialized UTF8 bytes,512 generated tokens, no tools,
no retry, storefalse. Reserve$0.02 before sending; unresolved usage retains reserve.
JSON schema from official Gemini structured-output documentation. Existing probes
and reservations preserved. Gate requires completed valid JSON, correct types,
known evidence IDs and accounted usage. Failure stops scaling and is diagnosed.
Passing this cannot establish general tool-use baseline or causal efficacy.
