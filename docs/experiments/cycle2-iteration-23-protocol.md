# Iteration23 protocol

Audit /api/version and /api/show template/system/parameters for installed Gemma4B
and Qwen8B, recording outputs without changing models. Then Qwen3:8b nonthinking
(think=false) same selected packet as22,32Kctx/768output/temp0,120s call480s batch.
Two smoke calls followed by baseline and structured prompts, at most4 generation
calls; stop on first failure, no retry. No model download/VM/paidAPI.
This changes model family,size,template and reasoning mode; not size-only comparison.
Record all requests/raw responses and freeze predictions before assessment.
No staged extraction for Qwen this iteration. Selected raw input must equal22baseline.
Gemma template maps system messages to user turns; this is a configuration observation,
not established cause of earlier failures. Do not silently change historical requests.
