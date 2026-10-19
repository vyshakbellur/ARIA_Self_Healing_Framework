# Cycle 2 iteration 9 protocol

Same-family gemma3:4b versus gemma3:12b on exact frozen iteration05 packets. Neutral
prompt, alphabetic claim schema, temperature 0, context8192/output512, keep_alive0.
Two smoke calls per model, then a4B,a12B,b12B,b4B (8 calls maximum). 60s/call,
300s batch, no retry or deadline expansion. Stop entire batch on runtime/schema
failure and retain all assigned diagnoses in denominator. Models never loaded
concurrently by this runner; VM confirmed stopped and Ollama ps empty before start.
Host has16GiB RAM: availability does not guarantee12B inference fits reliably.

Freeze both installed digests and request bodies; verify output model identity.
Score origins, fixture claims and self-consistency after prediction freeze. Report
runtime, completion and quality independently. Model size remains confounded with
the pretrained checkpoints; this is not a universal scaling law or external result.
After this diagnostic, resume observable-system integration rather than further
optimizing these two development cases. Test model plumbing before inference.
