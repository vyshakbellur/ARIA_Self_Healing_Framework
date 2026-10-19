# Cycle5 iteration1 — is the experiment answering the intended question?

## Question, competing explanations and test

Does cycle4 justify a larger efficacy campaign, or does it first require a validity intervention? Competing explanations for missed attribution: inadequate navigation, restrictive budget, missing evidence, model reasoning failure, or an ineffective checklist. Minimal test: inspect the frozen matched summary, runner, evidence adapter and baseline-reproduction entry point; compare their capabilities to the intended real-repository investigation. No new inference or mutation of historical artifacts.

Acceptance for immediate efficacy scaling would require an isolated treatment, adequate task representation, independent cases and a credible comparator. Failure of these criteria mandates a design pivot, not another paid batch.

## Findings

1. `cycle4_external_matched.py` compares a generic checklist with ordinary prompting. It does not instantiate a distinct ARIA algorithm. Both arms3/5 exact attribution and5/5 localization in the generated five-case summary.
2. `external_evidence.py` exposes an allowlist of alert, telemetry, patterns, commits, deployments, flags and optional status-feed files. Read operations cap at4096 Unicode characters; literal case-sensitive search returns at most10 small match windows. No repository browsing, git tree or arbitrary source-file tool exists in this adapter. Therefore this pilot does not evaluate the full workflow requested by the user.
3. `cycle4_external_hosted.py` finalizes at step10 OR36,000 bytes of serialized final-payload context. This is a harness cost/context rule, not evidence of the model's native context limit. Nine of ten finalizations in the summary disabled tools. Higher budget alone is an untested alternative explanation.
4. All five matched cases have canonical code causes. Zero wrong code attributions in this set cannot establish resistance to blaming code for data/config/dependency faults. Historical local controls must not be pooled as though they were the same study.
5. The five cases are developer-exposed, one trajectory per arm. A larger count of calls/tests/requests cannot fix the independent-incident sample size or exposure problem.
6. Existing `replicate_rootcausebench_baselines.py` has pinned native policy/grader reuse machinery. Inspect its existing outputs before duplicating it. This is not automatically a PRAXIS or EviRCA reproduction.
7. Current budget verified from the live ledger:2,140,835microUSD actual estimate,130,000 reserved,2,729,165 available. Initial summary invocation used a string where the function requires Path; corrected read succeeded. No paid call occurred.

## Decision

The experimentation is appropriate for development and harness validation, but insufficient for the intended scientific efficacy claim. Pivot first to offline retrieval/observability measurement and native-baseline feasibility. Then use a small predeclared diagnostic comparison to separate navigation from reasoning; do not buy a broad sweep. An oracle excerpt, if used, is a diagnostic upper bound only. Existing source-byte checks remain reproducibility hygiene, not a contribution.

Next iteration: establish the exact native baseline/data capabilities and retrieveability of whole commit records on exposed cases, using no new paid calls. Identify whether an index can be constructed solely from visible evidence without oracle guidance. This supplies an implementation choice and measurable test before model experimentation.

Resource use:0 hosted calls,0 local model calls. No new software regression claim. Cycle4 results unchanged. See [cycle5 charter](../research/cycle5-charter.md) for gates, outcomes, constraints and stopping rules.
