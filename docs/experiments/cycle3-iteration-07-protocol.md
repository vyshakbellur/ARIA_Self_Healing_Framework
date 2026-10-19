# Iteration7: OpenAI tool/structured-output feasibility

User resumed campaign. Question: can current available model complete a bounded
read-only evidence-tool round trip and strict diagnosis output? Alternatives:
provider failure, adapter/schema failure, or unsupported causal attribution.
Fixed synthetic undeployed-commit example; expected exclusion of bbb, unknown
positive cause, citationsE1/E2 and useful next check. Not an efficacy comparison.
First call forces one no-argument evidence tool; second receives its result and
strict JSON schema. Thus this does NOT test autonomous tool selection or repository
investigation. No live service, repair, or human-time claim.
Max2calls; each16k serialized input bytes/1024 output tokens, reserve$0.08 each,
same shared$5 ledger. No automatic retries. Test boundary/schema validators first.
Success requires completed/accounted responses, exact allowed tool and arguments,
valid JSON and evidence-grounded exclusion. On failure inspect which layer failed;
never label an unavailable/incomplete model response a wrong diagnosis.
