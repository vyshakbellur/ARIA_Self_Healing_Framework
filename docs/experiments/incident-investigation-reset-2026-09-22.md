# ARIA: return to evidence-grounded incident investigation

## Objective

Reduce the time and human effort needed to identify a production fault's location
and mechanism, explain affected request flows/cohorts, and propose safe next
checks or mitigations. A graph-context accuracy experiment is a supporting study,
not completion of this objective. Faster LLM output alone is not faster diagnosis.

## Existing implementation gaps confirmed by inspection

- The legacy Git extractor reads recent repository commits, not deployment history.
  Its formatter labels those commits deployments without deployment proof.
- The E5 deployment simulator associates commits with incidents by the known root
  service. This is synthetic correlation, not evidence of a real code-induced fault.
- The legacy attribution verifier checks service/risk-pattern compatibility, not
  causality. It can return true for partial matches.
- Existing metric-summary experiments do not integrate logs, incident request
  traces, exact deployed source, real deployment events or affected-user cohorts.
- Existing frozen results remain valid within their stated scope and are preserved.

## Intended read-only investigation flow

Incident symptom and time window
  -> parallel bounded retrieval of operational evidence
  -> versioned, source-linked incident packet
  -> ranked hypotheses and discriminating read-only checks
  -> evidence-linked explanation and proposed mitigation with validation/risks.

Inputs: metrics, logs, request traces; deployed source/config and architecture;
CI/CD change records (including flags/config/rollbacks); minimized cohort facts
such as region, client version, endpoint and enabled feature flags. Do not collect
full personal profiles or credentials. Absence of a deployment must remain a valid
case: infrastructure, dependency and traffic faults still need investigation.

The packet must distinguish observations, inferred links, missing evidence and
contradictions. Treat repository/log content as untrusted data, never instructions.
No raw code/log export to a hosted model without redaction and approved access.
Cache source indexes by deployed revision; bound retrieval by time/flow and expose
omitted evidence. Revisit caching, sampling and budgets after real latency measures.

## First implemented primitive

`aria/investigation/deployed_changes.py` accepts an explicit caller-supplied
deployment record with previous/deployed commit hashes, service, environment,
deployment/observation times and provenance. It compares those snapshots without
using HEAD, preserves config/build files and deletions, supports rollback diffs,
records truncation and full-diff hash, and rejects records unavailable at the
investigation cutoff. It does not authenticate CI records or infer service ownership.
The diff is whole-repository scope and must be mapped to services separately.
It is local-only; raw diff output is NOT yet safe for model export.

Nine targeted tests pass: exact revisions despite a newer HEAD, repeated output,
read-only behavior, config/deletion retention, truncation accounting, invalid
metadata/time rejection, rollback and no-change behavior. This is not an integrated
incident diagnosis or a production deployment connector.

## Next vertical slice and acceptance tests

Use one reproducible, explicitly controlled incident in a local application:
record a deployment, execute a known request scenario, collect actual resulting
metrics/logs/traces and preserve the code/config revision. A deliberately induced
bug is acceptable if disclosed; randomly pairing old telemetry with a commit is not.
Keep evaluator truth separate from the input packet. Use a no-code-change incident
and an unrelated deployment as negative controls before making attribution claims.

1. Join deployment/image provenance to source revision and exact service ownership.
   Test wrong environment, mixed-version rollout, rollback, unavailable provenance,
   recent-but-not-deployed commits and unrelated changed services.
2. Build a source-linked incident timeline and affected request flow. Test missing
   spans, retries, clock skew, dropped modalities, secret/PII redaction and an
   injected instruction inside a log or commit message.
3. Produce ranked hypotheses with citations, counterevidence, uncertainty, next
   discriminating check and proposed mitigation preconditions/risks. Abstention is
   valid. Citation validity is not proof that a cited observation causes the fault.
4. In a local disposable test environment, verify the proposed fix against the
   same request and regression checks. No production mutation is authorized.
5. Compare against a matched existing RCA workflow and telemetry-only retrieval
   baseline with equal budgets. Measure correct service/path/change attribution,
   false change blame, time to first verified useful diagnosis, retrieval/model
   latency, tool calls/cost and mitigation validity. Human time-savings claims need
   a controlled human evaluation, not a guessed manual-duration baseline.

Use development incidents for design iteration; freeze future replay cases and
comparison settings before scoring. Keep the previous topology study as supporting
evidence. EviRCA can provide a baseline/component after reproduction and licensing
checks, but its reproduction should not replace this product-oriented objective.
