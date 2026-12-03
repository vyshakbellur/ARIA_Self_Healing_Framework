# ARIA — LLM-assisted incident investigation research

**Author:** Vyshak Athreya Bellur Keshavamurthy
**Handoff updated:** 2026-12-03
**Status:** research harness and development pilots; not a validated autonomous recovery product.

## Research question

Can an LLM-assisted workflow help an engineer reach a correct, safe resolution of
a running microservice incident using telemetry, infrastructure health, deployed
source and change history? Does a specific structured intervention improve
verified recovery over a capable ordinary agent with the same tools and budget?

The contribution is **not yet established**. Generic parallel agents, logs plus
Git, evidence packaging, or deploying CRUD services are not sufficient novelty.
We will first observe reproducible ordinary-agent failures, then test one justified
intervention on independent incidents. See [active study](docs/ACTIVE_STUDY.md).

## Start here for a joining developer

The separate [AIOpsLab feasibility handoff](docs/research/AIOPSLAB_FEASIBILITY_20261203.txt)
records the live benchmark admission criteria, local setup and recovery checks.
It does not incorporate the Kaggle manuscript audit or replace frozen results.
One adapted HotelReservation incident now has verified ordinary-agent recovery;
the same pilot exposed a readiness-check false positive before recovery. This is
feasibility evidence, not an ARIA superiority result.

1. Read [current study and repository map](docs/ACTIVE_STUDY.md).
2. Read [engineering review and reproduction limitations](docs/DEVELOPER_HANDOFF.md).
3. Read [research decision](docs/research/cycle5-final-handoff.md) and
   [claim register](aria_paper/cycle5_claim_register.md).
4. Run the offline checks below before attempting containers or paid inference.
5. Pick an open task below; keep frozen results unchanged.

## Run locally (no API key, GPU or cloud required)

Use Python 3.11 or 3.12. From a terminal:

```sh
git clone --branch codex/research-handoff-20261019 https://github.com/vyshakbellur/ARIA_Self_Healing_Framework.git
cd ARIA_Self_Healing_Framework
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m aria.cli simulate --scenario timeout --system portfolio
python -m pytest -q
```

The simulation is a synthetic heuristic demonstration, **not an LLM investigation
or live recovery experiment**. Tests cover software behavior; tests requiring
unpublished historical captures explicitly skip when those captures are absent.
See the handoff for the clean-checkout test result.

For historical RCAEval experiments, install `.[benchmark,llm]` separately and
follow [experiment documentation](docs/ACTIVE_STUDY.md). This is not part of the
quick start: data, model configuration and campaign-specific artifacts are needed.
Do not start paid runners by copying old command lines. The approved cumulative
API cap is $10, while the legacy ledger enforces $5 pending a tested migration.
Never initialize a replacement ledger to circumvent recorded spend.

## Progress: established versus missing

| Area | Current evidence / limitation |
|---|---|
| Software | Offline source, evidence, output-contract, budget and regression tests |
| Development incidents | Selected code-price, database-price and PostgreSQL-lock investigations; not representative coverage |
| Ordinary agent | Identified selected mechanisms; no demonstrated ARIA superiority |
| Recovery | Evaluator-run controls distinguish correct recovery from faster errors; not general agent-executed repair |
| Topology experiments | Historical separate study; no general conclusion that dependency edges are useless |
| Publication | Existing drafts require claim reconciliation; not submission-ready |
| Access-boundary study | Deferred; D01 is our label, four pilot cells were two incidents × two evidence views, not four completed incidents |

## Repositories and their roles

External projects retain their own licenses. Links do not mean code is vendored,
that a baseline was reproduced, or that an integration is complete.

| Repository | Role in this research |
|---|---|
| [RCAEval](https://github.com/phamquiluan/RCAEval) | Historical diagnosis benchmark; optional Python dependency pinned to 1.6.0 |
| [OpenTelemetry Demo](https://github.com/open-telemetry/opentelemetry-demo) | Catalog/source/telemetry development setting; per-run revisions belong in capture manifests |
| [Coroot RCA Lab](https://github.com/coroot/rca-lab) | External development investigation, including database contention |
| [Online Boutique](https://github.com/GoogleCloudPlatform/microservices-demo) | Historical architecture/benchmark context |
| [Train Ticket](https://github.com/FudanSELab/train-ticket) | Historical architecture/benchmark context |
| [Sock Shop](https://github.com/microservices-demo/microservices-demo) | Historical context, not the proposed new primary benchmark |
| [AIOpsLab](https://github.com/microsoft/AIOpsLab) | Candidate reusable deployment/fault/workload/evaluation platform; not yet integrated |
| [MicroRemed](https://github.com/LLM4AIOps/MicroRemed) | Remediation prior work; inspect before designing another repair benchmark |
| [HolmesGPT](https://github.com/HolmesGPT/holmesgpt) | Competent tool-using investigation baseline/reference, not a reproduced comparison |

## Prior work and differentiation

| Work | What it already addresses | Implication |
|---|---|---|
| [PRAXIS](https://arxiv.org/abs/2512.22113) | Program analysis plus observability for RCA | Source context alone is not our novelty |
| [EviRCA](https://arxiv.org/abs/2609.19825) | Decouples evidence extraction from reasoning | Evidence packaging needs stronger differentiation |
| [RCAFlow](https://ojs.aaai.org/index.php/AAAI/article/view/36991) | Hierarchical multi-agent RCA workflows | Multi-step coordination alone is not new |
| [OpsHarness](https://arxiv.org/abs/2608.25661) | Agent harness work for operations | Compare mechanisms, not merely agent counts |
| [MicroRemed](https://arxiv.org/abs/2511.01166) | Microservice remediation and iterative verification | Diagnosis-to-action and verification are prior art |
| [AIOpsLab](https://github.com/microsoft/AIOpsLab) | Interactive fault-injected microservice evaluation | Reuse infrastructure; do not claim it as a new method |

These are overlap summaries, not independent reproductions or evidence that every
paper solves our exact task. See [research notes](docs/research/) for dated audits.
Only evidence-backed differences belong in a future contribution statement.

## Paper drafts

- [v3 submission draft](aria_paper/paper_v3_submission.md) — historical, **do not submit as-is**.
- [v4 template](aria_paper/paper_v4_template.md) — prospective structure, not finished results.
- [cycle5 claim register](aria_paper/cycle5_claim_register.md) — what current evidence permits.
- [ARR readiness assessment](aria_paper/ARR_READINESS.md) — historical venue-specific assessment.

No accepted publication is claimed. Keep diagnosis, attribution, action quality,
executed recovery and human time savings distinct.

## Next tasks and open questions

1. **Reproducibility:** package a small licensed capture release with revisions,
   checksums and retrieval instructions; distinguish local-only replay tests.
2. **Incident admission:** six development mechanisms plus healthy controls, each
   with repeatable fault/reset/recovery and an independent business-function check.
3. **Baseline:** ordinary agent gets the same source, telemetry, tools, parallel
   tool capability and total budget as ARIA. Do not weaken it artificially.
4. **Intervention gate:** which repeated failure remains after fixing tools and
   missing evidence? If none, report feasibility rather than invent superiority.
5. **Evaluation:** freeze specifications; use unseen families and another app;
   report failures, unsafe actions, cost and time to verified recovery.
6. **Safety:** review campaign launchers and executors before live use; generic
   automatic YAML mutation is disabled. Approval alone does not prove safety.
7. **Publication:** decide whether evidence supports a method, benchmark or
   failure-analysis paper. Human MTTR claims need a separate human study.

## Layout and data policy

`aria/` is the Python implementation; `scripts/` contains campaign-specific tools;
`tests/` contains regressions; `experiments/config` and `experiments/artifacts`
contain small research specifications/manifests. `docs/` holds dated notes;
`aria_paper/` holds drafts.

Large captures, cloned third-party repositories, virtual environments, credentials
and budget databases are not part of the source handoff. Some historical note links
therefore point to local-only artifacts. Do not use `git add .` to publish those.
No production credentials or customer logs should enter the repository.
See [contributing](CONTRIBUTING.md). MIT applies to original project code, not
automatically to external datasets or third-party projects.
