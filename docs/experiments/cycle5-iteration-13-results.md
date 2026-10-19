# Cycle5 iteration13 — delivered citations and trace timing caveat

Question: do ordinary-baseline explanations rely on retrieved evidence, or merely cite unseen locations and overstate trace chronology? Alternatives: citation-access failure, semantic misreading, adequate evidence use, or telemetry precision/instrumentation limitations. Offline audit only; no new provider calls or ground-truth changes.

Reused the existing line-citation audit and added a trace-pointer delivery audit. Case01:8 parsed line-citation groups and6 distinct pointers; case02:7 groups and4 pointers. All referenced lines in the parsed groups and all10 distinct pointers were delivered. This proves access, not entailment; regex coverage is not a universal natural-language citation parser. Pointer matches were checked against actual returned tool objects, not request intents. Artifacts: `cycle5-iteration13-support-audit-v1`, followed by additive v2 containing interval diagnostics; preserve both.

Semantic review supports the main mechanism and applicability explanations from iteration12. Case01 identifies the changed parser, stable DB, opposite request outcomes and corresponding runtime candidates. Case02 identifies the changed DB row and earlier image/revision; writer/exact write time remain unknown as the output says. No fabricated commit attribution found. This is author review, not independent blinded grading.

One wording caveat: case02 says SQL query and GetProduct occur “before the frontend API route.” The pointers establish nested request relationships, not that literal start-time order. Frontend route initiates the downstream request; response propagation is the reverse direction. Do not promote this phrase into a validated chronological explanation.

Further inspection found parent-child interval excursions:

| Capture | Parent-linked edges | Child outside parent interval | Cross-service edges / excursions | Largest excursion |
|---|---:|---:|---:|---:|
|Case01|60|16|12 /1|679,303ns|
|Case02|84|29|24 /20|867,317ns|

These are sub-millisecond discrepancies. They do not establish a particular clock/instrumentation bug: asynchronous semantics, timestamp precision or cross-process clock behavior require separate investigation. They also do not invalidate span-ID/parent-ID associations. The stricter window-admission check from iteration11 checks incident-window inclusion, not parent containment, so it did not test this property. No timestamp repairs, historical artifact rewriting, or blanket claim that all traces are invalid. Future evaluation must distinguish logical trace relationships from precise chronological claims.

Verification:3 targeted citation/interval tests pass, including rejection of duplicate span IDs and ignoring pointers that appeared only in a request intent. Last full suite722pass1skip from iteration12; not rerun here. No API spending; balance remains2,436,978microUSD including retained130,000unsettled reserve. VM remains off.

Decision: the main ordinary-baseline successes stand with qualified explanation quality. Citation delivery and a chronology wording issue do not demonstrate an ARIA contribution. No paid repair/checklist run justified.

Next checkpoint14 should choose a harder independently sourced case or explicitly conclude that a distinct contribution is not established. A missing-identity perturbation is only a secondary diagnostic: removing runtime image IDs would prevent direct deployment verification, but the matching code mechanism and observed response pattern could still justify a likely commit hypothesis. Therefore demanding null commit would impose an invalid oracle. If run, prespecify the endpoint as unsupported claims of verified deployment, allow qualified hypotheses, hold source/history unchanged, and label the output perturbation as non-independent. Do not manufacture false certainty errors through an overly strict rubric. Prefer a real ambiguity case with competing applicable changes and recorded deployment evidence before spending the remaining development allocation936,978microUSD.
