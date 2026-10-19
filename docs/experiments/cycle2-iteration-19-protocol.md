# Iteration19 prospective pilot protocol

One known development incident, fixed order baseline then structured, no generalization
or significance claim. Same frozen66,359byte packet, gemma3:4b, temperature0,
num_ctx32768, num_predict768, keep_alive0, at most4 calls: two JSON smoke calls then
two diagnoses.120s per call,480s batch; increased deadline/context for larger source
input is a new workload, not comparable latency to earlier synthetic runs. VM stopped.
Stop on first runtime/schema/context failure, no selective retry or answer repair.
Preserve raw responses including failures before any assessment. No12B attempt.

Full selected-context packet used unchanged, no fault-line selection or truncation.
Both prompts request origin, mechanism, evidence, alternative, proposed mitigation
and unknowns. Structured arm adds explicit observation-versus-hypothesis and business
verification requirements. Same output schema. Smoke success alone does not establish
full-packet capacity. Require reported prompt tokens plus output ceiling < context
limit; near-limit counts fail closed. This is not independent proof of backend input
completeness. Actual received context is an additional provider limitation.

Endpoints: completion, origin, arithmetic mechanism, DB/upstream alternative,
citation validity and proposed mitigation qualifications. Source assertion support
review separate from syntactic citations. No model-proposed repair executed here.
Freeze predictions before manual rubric assessment. This single selected case and
fixed order cannot establish a treatment effect or human time savings.
