# Cycle5 checkpoint21 — ordinary agent solves the external operational case

## Decision

No distinct ARIA method benefit demonstrated. The ordinary investigator correctly identified database lock contention, separated the gateway/catalog symptoms, declined code-commit attribution, and bounded its blast-radius claim. Do not add a checklist treatment merely to reproduce this success. This external-source case was diagnosable from operational evidence alone; source and metrics were available but not retrieved, so it provides no evidence that either improved diagnosis.

## Prospective run and safeguards

One developer-exposed case, frozen `cycle5-iteration20-bundle-v2`, output `experiments/runs/cycle5-iteration21-ordinary-v1/case-03`. Before execution, fixed10turns,3calls/turn,48KB forced-final threshold,60KB request ceiling,2048outputtokens, low reasoning, gpt-6-sol, standard/default service tier, storefalse.600,000microUSD case reservation cap,350,000perrequest reservation,1,500,000evaluation floor; existing original$5ledger unchanged. No retry or additional arm.

OpenAI Docs skill required current pricing check. [Official model page](https://developers.openai.com/api/docs/models/gpt-6-sol), fetched October1UTC, lists$2input,$2.50cachewrite,$10output per million short-context tokens. Existing conservative accounting charges all input at$2.50, not cached discounts; estimates are not invoices. Original credential read only at runtime, not copied or printed. All delivered inputs public/synthetic.

Preflight found two compatibility issues before network: older loader assumed pretty JSON arrays, whilev2 usesJSONL; older trace_identity expected resource/runtime fields absent here. New entrypoint validates frozen catalog and uses existing retrieve-only interface; does not expose the incompatible trace helper. Payload/runner configuration checks and boundary tests:11passed. No claim of same tool set as iteration12's extra trace helper, nor a controlled cross-case comparison. Older runner defaults preserved; new reservation prefix avoids collisions with12.

## Actual result

-4hosted calls,9retrieval calls; every APIresponse200 and final schema valid.
-Final forced by context at50,121serialized bytes, not voluntary completion. Request sizes7,655/19,805/37,103/50,121bytes.
-Estimated cost84,471microUSD ($0.084471); total ledger2,517,493estimatedactual plus130,000unsettledreserve,2,352,507remaining.
-Call wall times2.715+2.446+3.561+6.561=15.283seconds; this is API elapsed sum, not measured support-worker time saved.
-Answer: PostgreSQL products AccessExclusiveLock holder runningpg_sleep; catalog SELECTs block, gateway times out; no_code andnullcommit; session owner unknown; no claims of traffic-wide impact.

Retrieved requests, logs, limitations, database snapshots, selected spans, runtime and window. No application source, Git history or metrics read. The observed SQL includes the real holding statement, so success is not proof of difficult causal discovery. It is still legitimate database observation, not hidden scenario metadata. Correctly recognizing such evidence is useful operationally but not novel.

## Evidence audit and qualifications

All cited document lines were delivered. Database snapshots3–5 show absent preceding locks, granted exclusive lock byPID150 and four blockedSELECT sessions. Span46 shows30.026-secondSELECT cancellation and span51 catalogHTTP500; line41 is a reset-session span, superfluous but not the sole support. Requests1–8 and logs10–15 support four30-second504responses. Limitations6–8 support restrictedsource/history/trafficcoverage. Main mechanism and sampled scope supported.

The first_failing_service field is descriptive prose rather than a canonical identifier; distinguish semantic localization from strict output normalization. Proposed mitigation is cautious owner review, stopping/completing holder ifsafe, then checkingwaiters and replayingrequests. No action executed. Recommendation to apply lock_timeout is not by itself a complete prevention for an already-granted lock held during sleep: that setting bounds lock acquisition, not total lock-holding time. Do not score the whole remediation as independently validated. The captured experiment's manual cleanup/recovery is not an agent repair.

## Scientific checkpoint

Three selected development mechanisms now have plausible ordinary-agent diagnoses: earlier localcode/data cases and this adapted externaloperational case. Do NOT pool as3/3benchmark accuracy: selected developer-exposed cases, differing schemas/tools/prompts, smallcluster count, and context-forced finals. No pairedARIAarm, no untouched family evaluation, no humancomparison, no nativepriorwork agentperformance replication. AgentRCABench native report reproduction remains a separate reproducibility accomplishment.

Closest-work overlap identified at14 still applies; no new technique has emerged merely from improving source access, trace coverage, evidence boundaries or cost accounting. Current justified output is a transparent feasibility/measurement artifact, not a publication-ready superior diagnosis framework. Code-aware contribution remains unproven; external case lacks application change history.

Next: consolidate claim-level supported/unsupported outcomes across these frozen trajectories and decide whether there is a falsifiable, affordable method question left. Keep reserve intact; do not spend on a repeat/special-policy arm without a demonstrated failure and prespecified contrast. Remaining7iterations are a ceiling, not a requirement to manufacture tasks. If no defensible contrast emerges, end with an honest negative-method result and a scoped publication plan instead of padding experiments. Both VMs remain off; cycle hostedcalls now17, localcalls0.
