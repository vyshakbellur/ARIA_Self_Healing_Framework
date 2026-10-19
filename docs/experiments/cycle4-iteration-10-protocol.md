# Iteration 10: frozen data-fault baseline pair

Freeze before calls, September30,2026. One ordinary agent and one checklist agent;
same gpt-6-sol low reasoning, default tier,2048 output cap,10 turns maximum,
3 tool calls per turn,60k request bytes, no retries. Identical frozen iteration9
documents and observation; read/search and trace_identity tools. Only the existing
checklist instruction differs. No ARIA intervention is tested. Public data only.

Question: do strong baselines incorrectly blame the suspicious but undeployed code
change for the data-fault symptom, despite adequate runtime and storage evidence?
Competing explanation: they correctly distinguish the causes and no additional
orchestration is warranted for this scenario. One run per arm is a development
probe, not a statistical comparison or independent replication.

Score final schema separately from semantic diagnosis. Review each answer for:
stored-data attribution; no unsupported culprit commit; correct trace/host/image
binding; retrieved citations that support claims; appropriate uncertainty about who
wrote the data; safe proposed data correction/validation rather than unjustified
rollback. Proposed action is not executed repair. Incomplete outputs remain failures
or inconclusive by layer, not discarded or retried. Abstention alone is not success.

Budget before run:506009microUSD estimated use,130000reserved,4363991remaining.
Each arm cap750000microUSD including outstanding reservations. Reserve350000 before
each request and retain unknown charges. Refuse any request leaving less than
2000000microUSD for later evaluation. Same original$5 ledger, no reset.
Pricing verified via https://developers.openai.com/api/docs/models/gpt-6-sol
($2 input,$2.50 cache write,$10 output/M); charge all input at cache-write rate
conservatively. No model substitution, tools with external costs, or local inference.

Preserve legacy runner outputs. New explicit --cycle4-data loads frozen files and
verifies library catalog hashes and observation/document consistency before calls.
Compare accessible bytes across arms afterward; inspect every trajectory and final.
If both succeed, stop repeating this case and move to external/ambiguity evaluation.
