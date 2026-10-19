# Cycle5 iteration2 — visible-record retrieval feasibility

## Question and test

Can a visible-only commit navigation interface remove arbitrary text-window friction, and do existing native baseline artifacts already supply the strong comparator? Alternatives: records too large for bounded retrieval, missing diffs, large index overhead, or an adequate existing native investigator. Read-only inspection of the existing native policy source/results and JSON structure of exposed cases011–015; no ground-truth files loaded, no model calls, no baseline rerun. Accept feasibility only if records have unique IDs and bounded sizes. This is interface feasibility, not an efficacy test.

## Results

All12 hashes declared by the native baseline artifact status were recomputed and matched. Existing results contain216 deterministic predictions: six policies across36 cases,0 model calls. Policies are latest commit, always-none, latest deploy, earliest deploy, alert-service deploy and keyword-scored scripted RCA. The existing README explicitly excludes Harbor/LLM replication. Their full-population scores must not be compared numerically with our five-case LLM subset.

The visible JSON inspection produced:

|Exposed case|Records / unique IDs|Source characters|Index characters*|Largest serialized record|Empty/missing diff|
|---|---:|---:|---:|---:|---:|
|011|45 /45|14555|6374|1439|41|
|012|41 /41|13060|5593|933|33|
|013|39 /39|13207|5347|986|30|
|014|267 /267|109985|36174|882|0|
|015|33 /33|14360|4547|777|0|

*Index is Python default JSON serialization of every record's sha,timestamp,files_changed. Lengths are characters, not token counts or API payload estimates. Source lengths count decoded Unicode characters. Largest record uses default JSON serialization. Empty/missing diff means `not record.get('diff')`, not absent source evidence in every modality.

Each record has fields from author,diff,files_changed,message,sha,timestamp. Every inspected record fits within4096 serialized characters; the whole case014 index alone exceeds36000 characters before prompt/history/wrappers. Therefore a naive full-index injection is not a viable solution under the old serialized-context rule. Paginated metadata selection and exact-ID record lookup are feasible without oracle labels. Missing diffs must be represented explicitly, never synthesized.

## Failure-layer analysis and decision

Confirmed navigation feasibility, not improved diagnoses. Small individual records do not prove that the right record is discoverable from telemetry. Filtering only by alerting service would risk excluding downstream causes, and filtering only deployed changes assumes deployment coverage. Keep unrestricted paging and explicit missing/ambiguous responses. Do not privilege known culprit positions or a case-specific keyword list.

Next: implement a separately versioned, visible-only paginated index and exact-record lookup with source-span provenance. Unit-test duplicate IDs, missing diffs, Unicode offsets, bounded pagination and oracle exclusion; replay on exposed cases without inference. Offer the eventual tool to all strong comparator arms. Treat this as baseline strengthening, not novelty. No change to frozen cycle4 adapters/results. Then choose a small prospective retrieval/budget diagnostic before paid execution.

No active experiment process was found in the targeted process check. Resource use:0 paid calls,0 local inference, no downloads/deployments. Budget unchanged; no new software-test claim. Native PRAXIS/EviRCA reproduction remains outstanding and must be feasibility-gated separately.
