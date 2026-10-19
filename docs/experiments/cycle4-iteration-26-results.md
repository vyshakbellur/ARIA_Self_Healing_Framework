# Cycle4 iteration26 — available implementation audit and reuse gate

## Decision

Do not claim new code-aware RCA, evidence cards, service-to-source routing, bounded
exploration or iterative verification. Primary implementation inspection confirms
substantial overlap. This iteration inspected code, not reproduced native methods.
No API inference, installation, deployment or large persistent download occurred.

## PRAXIS: released source inspected

The [paper](https://arxiv.org/html/2512.22113v3) links its
[released artifact](https://doi.org/10.5281/zenodo.19247887). The concept record19163486
resolved to version19247887. Its950,447-byte `dsn26-praxis-ae.zip` was read in memory
and checked against published MD5 `8da2e642753b810a10145a5385df96e5`.
No archive code was executed or extracted into the workspace.

Inspected `praxis-ae/src/praxis/agent/rca_langgraph_v2.py` workflow lines492–566:
bootstrap, summarization, optional change-event analysis, entity selection,
code-enhanced subgraph analysis, deferred resolution and report generation are
already explicit workflow nodes. Inspected `agent/code_mini_agent.py` lines211–276:
service names map to declared technology source paths; code traversal uses a stack,
visited context, depth and state limits. `configs/code_context_config.py` sets
maximum depth10 and states100. These are not equivalent to our API-call budget.

Source SHA256s: main agent
`8ee15c016ba8ac48a1c4fa722db4bae013251de0f9fca889b8d4bec15c35460f`;
mini-agent `b8467dd57028f1849987b2fce270612ba7e236d016d483702ae875d5d42ae056`.
This is targeted inspection, not a whole-repository safety or correctness audit.

Reuse candidate: its native code/cloud benchmark and graph-guided investigator,
subject to environment feasibility and equal-evidence comparison. Do not label a
checklist on RootCauseBench a PRAXIS reproduction. The reviewed service-name lookup
alone does not demonstrate request-to-deployed-revision validation; neither does
its absence from that function prove absence throughout the framework.

## EviRCA: pinned source inspected

At commit `bc11c06932717751f68b8ed7da6d31f5c23c952c`, read
[pipeline.py](https://github.com/yuhao541/EviRCA/blob/bc11c06932717751f68b8ed7da6d31f5c23c952c/pipeline.py),
[runner.py](https://github.com/yuhao541/EviRCA/blob/bc11c06932717751f68b8ed7da6d31f5c23c952c/agent/runner.py),
[config.py](https://github.com/yuhao541/EviRCA/blob/bc11c06932717751f68b8ed7da6d31f5c23c952c/common/config.py), and
[log_views.py](https://github.com/yuhao541/EviRCA/blob/bc11c06932717751f68b8ed7da6d31f5c23c952c/common/log_views.py).

Pipeline builds deterministic metric/log/trace evidence, call graph and log views
before LLM reasoning. Default agent budget is16 steps. On exception/exhaustion it
falls back to top-N evidence entries, with fault-count reconciliation; ARIA's unknown
abstention therefore cannot be compared as if both contracts had identical coverage.
Saved tool-result excerpts in the runner are truncated to500 characters even though
full result content enters model messages: that trajectory alone is insufficient
to reconstruct all delivered context. Log views compare window frequency with
whole-day expectation and retain up to6 samples of160 characters per log type.

Reuse its deterministic extraction concept/adapter boundaries before inventing a
replacement. Native OpenRCA execution must precede an adapted benchmark comparison.
Whole-day baselines require an explicit availability policy for alert-time use;
they are not automatically pre-incident-only. The inspected tree lacks a LICENSE
file, so source redistribution/reuse permissions need clarification before copying.

## RCAFlow and OpsHarness: availability boundary

The [RCAFlow publisher page](https://ojs.aaai.org/index.php/AAAI/article/view/36991)
describes workflow-guided hierarchical planning. Its page did not identify a code
link, and targeted search did not verify an author-maintained repository. A found
third-party summary/pseudocode is not its implementation. Availability remains
unverified; no claim of absence or reproduction.

The [OpsHarness official site](https://opsharness.org/) still states Code Coming
Soon and presents usage previews. Its verified evolution workflow is prior art,
but preview commands are not an executable artifact audit. Do not invent a native
implementation or equate our manually reviewed iterations with its method.

## Scientific consequence and acceptance gate

The question was whether the observed retrieval problem justifies a new framework.
The inspected sources instead justify reuse and a narrower hypothesis. A potential
study would compare request/deployment-applicability checks at matched coverage,
cost and evidence against strong ordinary, checklist and eligible native/adapted
prior methods. This remains unproven and may already overlap other work.

Before a confirmatory experiment: establish native baseline reproduction; freeze
temporal availability and full-repository evidence contracts; use independent fault
families with non-code controls; compare a clearly isolated intervention. No more
paid tuning on the five exposed cases in this campaign. Next iteration writes an
honest paper narrative and claim-to-evidence map; checkpoint28 stops the campaign.

Documentation skill used for inspection/reproduction distinctions. Budget unchanged:
$2.140835 estimated spend plus$0.13 reservations. No new software-test count.
