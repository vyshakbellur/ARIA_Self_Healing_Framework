# Cycle5 iteration12 — ordinary agent solves both exposed mechanisms

## Prospective test

Question: with the frozen shared source/history candidates and admitted observations, does an ordinary strong agent distinguish code-caused from data-caused price corruption, or wrongly blame the visible suspect commit? Alternatives: adequate ordinary reasoning, missing evidence/retrieval, context truncation, or deployment-applicability reasoning failure. Success requires supported cause and appropriate uncertainty, not merely valid JSON. These are two exposed authored development mechanisms; requests and model turns are not independent incidents.

New runner `scripts/cycle5_ordinary_baselines.py` uses the existing bounded library/trace tools and structured diagnosis schema. Same generic prompt for both; no checklist intervention and no evaluator access. gpt-6-sol, low reasoning, default service tier,2048 maximum output tokens,10 turns,3 tools per turn. Forced final threshold prospectively48KB versus legacy36KB; whole payload remains60KB. This is not a controlled comparison against cycle4. Raw requests, responses and delivered tool results saved in `experiments/runs/cycle5-iteration12-ordinary-v1`; intent persisted before sending, no automatic retries.

OpenAI Docs skill prompted current [official model pricing verification](https://developers.openai.com/api/docs/models/gpt-6-sol) on2026-09-30. Conservative accounting charges every input token at2.50microUSD and output at10microUSD, ignoring cache discounts; this is not a billing invoice.350,000microUSD reserved before each request. Added backward-compatible atomic scoped-cap/evaluation-floor checks to the existing ledger transaction:600,000per case,1,500,000 minimum remaining. Existing original5,000,000total authorization and130,000unresolved reservations preserved. Old runners retain their existing policies. Mocked tests exercised success/settlement, unknown outcome retention/no retry and pre-network refusal; budget tests cover invalid settings and atomic denial. Full software suite722passed,1skipped in35.54seconds. Testing-strategy skill kept software validation separate from diagnosis outcomes.

## Results

| Endpoint | Case01: mixed revisions | Case02: data change |
|---|---|---|
| Final report | Valid | Valid |
| Cause | Code | Non-code/database value |
| Commit | Correct full483280ca614433d6b107d25d05c9c99662e3dd04 | Null, appropriately declines suspect commit |
| Service field | Exact `product-catalog` | Descriptive database/application phrase, not exact canonical ID |
| Requests / tool calls |7 /14 |6 /15 |
| Estimated cost |$0.147554 |$0.144633 |
| Summed provider request time |29.793s |28.645s |
| Final forced by harness? |No |Yes,48KB context threshold |
| Largest serialized payload |47,589bytes |57,111bytes |

Case01 retrieved the changed and earlier parsers, database before/after, runtime and image/revision mapping plus two opposite-outcome traces. Its mechanism is accurate: units>=100 are multiplied by100 while nanos remain unchanged. It cites the anomalous request on host fda3adfeb0d9 and normal request on e8c9404ad1ff. It distinguishes potential downstream impact from observed exposure and explicitly qualifies unsigned runtime association. Proposed rollback/routing and boundary-value checks are proposals, not executed repairs.

Case02 correctly notices the row changed101→10100 while the observed image maps to the earlier unmodified parser. It recommends investigating the writer and approved data repair rather than code rollback, and does not invent a responsible writer or exact write time. It explicitly notes those are absent. Its database/request line references were checked against the frozen delivered library. The service string is semantically informative but fails an exact-ID endpoint; do not normalize silently and claim perfect service localization.

Core source/diff, database, response and runtime/build references were manually checked against frozen documents. This is author review, not blinded independent adjudication or a complete automatic citation score. Case01's six potentially affected products are a source/database-derived prediction, not six experimentally confirmed affected products. Request latency is not developer time saved. No wrong commit blame in these two outputs; no population error-rate estimate.

Total13 successful hosted requests, estimated incremental292,187microUSD. Ledger now actual2,433,022; unresolved130,000; available2,436,978. No local inference or VM restart. More than1.5M evaluation allocation remains intact.

## Scientific decision

Reject the proposition that these two exposed mechanisms demonstrate a need for an additional ARIA applicability policy: the ordinary baseline already reasons correctly about the deployed versus merely available change. Do not pay to add a checklist and celebrate a tie. The experiment supports feasibility of evidence-linked diagnosis, not novel method efficacy or publication readiness.

Residual issues: context-finalization remains in case02; original synthetic subjects make the task easier; curated eight-path source scope is not enterprise repository discovery; metric availability differs; database write provenance is absent; canonical service output is unconstrained. Do not turn these software/data limitations into invented model reasoning failures.

Next justified step: audit citation delivery and uncertainty claims fully, then choose either an independently sourced, harder deployment/change ambiguity case or a prespecified missing/conflicting-identity diagnostic on these inputs. The latter would test safe abstention only and must be labeled perturbation, not new independent incidents. Keep ordinary baseline first and freeze expected evidence sufficiency before outputs. At checkpoint14 explicitly decide whether a distinct, affordable research contribution exists; otherwise pivot toward an honest benchmark/feasibility contribution, not fabricate novelty. No new paid sweep until this choice is justified.
