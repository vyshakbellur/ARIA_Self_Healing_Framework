# Cycle4 iteration24 — harder external expansion, opposing wins and shared abstention

## Outcome

Ordinary and checklist each identify the exact culprit on1/3 cases, abstain on2/3,
and correctly localize the first failing service and downstream service set on3/3.
All six reports are valid; none names an incorrect culprit commit. Abstention is
not a successful full diagnosis. No checklist advantage across this batch.

| Case | Ordinary | Checklist | Main observed limitation |
|---|---|---|---|
|013 gRPC deadline|unknown / investigate|correct commit / rollback|Ordinary retrieves culprit SHA but not its diff|
|014 partition skew|correct commit / rollback|unknown / investigate|Checklist never retrieves culprit diff|
|015 flush scheduling|unknown / investigate|unknown / investigate|Neither retrieves culprit diff or incident resource curves|

These are three incident clusters, not six independent incidents. Together with
iteration23's two same-protocol cases, both arms are3/5 exact-commit correct.
This small developer-exposed selection does not establish equivalence or population
accuracy. No new ARIA policy was evaluated.

## Design and resource bounds

Cases013/014/015 were selected sequentially in report23 before outcome inspection.
Recorded-exposure scan examined34 files and103 prior budget IDs without matching
model attempts. Developer/deterministic exposure remains. No case substitution.
Same prompts, schema, model, evidence adapter, context cutoff, recovery and per-case
budget as23; alternate arm order by case. Sources/spec frozen before calls and both
prediction sets frozen before native grading. All28requests succeeded; cost$0.516390.

Artifacts: `experiments/runs/cycle4-iteration24-matched-v1`.
18 focused software tests passed; full regression657 passed,1 skipped in24.11s.
The testing-strategy skill guided unchanged defaults and paired-order checks.

## Failure-layer analysis

**013:** ordinary understood caller deadline expiry versus catalog cancellation,
but its culprit search returned metadata around character2873, not the actual diff.
It correctly left attribution unknown and proposed inspecting the right commit.
Checklist read0–4096 of commits, including the timeout change, and attributed it.
The ordinary first response requested4tools; all were explicitly rejected, with
zero evidence reads. It replanned within3/call and produced a final report in6turns.
This is live bounded-recovery evidence, not proof recovery improves RCA accuracy.

**014:** ordinary retrieved the producer diff around82793 and identified changed
partitioning from device to tenant. It appropriately says skew is not conclusively
established and conditions rollback on ordering safety. Checklist retrieved only
the beginning of the109,985-byte commit document and abstained. Logs are20.65MB,
metrics6.08MB; sequential excerpts and literal search are restrictive at this scale.
Neither arm measured the incident per-partition skew from the metrics. The cited
trace topology is a healthy historical example, not observed fault propagation.

**015:** culprit record begins around6981; ordinary read7900–11300 and checklist
read0–4096 plus8500–12596, missing the relevant diff. Both queried only baseline
metric prefixes. They identify the affected read path but do not diagnose buffering,
memory growth and restart mechanism. Checklist's baseline-looking flush-pattern
entry does not establish continued healthy incident flushes: patterns lack a time
series. Ordinary's rejection of one10:40 deployment does not exclude older changes.

All six reports were forced final by the shared context cutoff, well before the
ten-turn ceiling. The difference on013/014 reflects evidence actually retrieved,
not a clean test of reasoning with identical delivered context. Equal available
tools do not guarantee identical observations. Do not claim larger models, more
agents or a novel policy are the remedy from this experiment.

## Benchmark-mechanism reservation

The015 evaluator narrative calls `pending/ratePerMin * time.Second` a units error
and proposes dividing by a per-second rate instead. That substitution would make
the computed interval larger (up to60-fold before the30-second minimum), not restore
the fixed30-second cadence. This is a dimensional-analysis reservation, not an
executed disproof of the benchmark. The backlog-dependent scheduling can still
produce long intervals. Do not copy its suggested computation as a verified repair;
the canonical rollback target and the explanatory mechanism must be judged separately.

## Evidence audit

Returned text exactly matches source bytes. The current parser recognized seven
explicit `chars` ranges in checklist013, all delivered; it misses other forms.
Manual interval inspection finds ordinary015 cites logs264685–265158 as one range
although delivered search snippets have gaps264861–264872 and265048–265078. This is
an overbroad citation, not evidence that its whole claimed passage was read.
Ordinary014's commit citation ends before the complete diff although a larger chunk
was delivered; distinguish weak citation precision from unavailable evidence.
No blanket faithful-explanation pass is claimed. No repair was executed.

## Decision

Stop paid expansion for now. Next, generate comparable tables from frozen artifacts
and audit whether failures reflect missing evidence, unsupported inference, context
limits or benchmark realism. Do not pool local captures, earlier schema variants,
or retries into a larger accuracy denominator. A narrow retrieval/applicability
contribution remains a hypothesis requiring stronger prior-work comparisons and
independent evaluation, not a result established here.

Cumulative estimated spend$2.140835; reservations$0.13; available$2.729165.
Cycle4 hosted attempts104. VM remains unused; hard stop28 unchanged.
