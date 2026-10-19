# Iteration 8 protocol: distinguish stored corruption from transformation

Status: specified, not executed. Public local development benchmark only.

## Question and minimal experiment

Can the evidence support distinguishing the same HTTP200 wrong-price symptom
arising from different causes? Compare the existing code-fault capture with a fresh
baseline/data-fault/recovery capture; do not pretend their different collection
times form a randomized causal experiment.

Use the recorded baseline image built from Git revision
`eb3fd1f7c0a3a65c59128a97ae644811369f6b1a` throughout. Keep the recent transform
commit `483280ca614433d6b107d25d05c9c99662e3dd04` available as source context but
undeployed. No fabricated deployment events. Verify actual image/instance bindings.

Baseline target OLJCESPC7Z: USD101.96. Change only that product's stored price_units
from101 to10100, retaining nanos960000000, so the correct baseline code returns
USD10100.96. Control L9ECAV7KIM remains USD21.95. Restore the exact original row.
This is a reversible, tightly scoped mutation of the disposable local benchmark DB.

## Safety and admission before any diagnosis

1. Require the exact lab Docker context/project, one catalog and database instance,
   baseline image, expected target/control rows and productCatalogFailure off.
2. Save original relevant rows before mutation. Use a transaction with a guarded
   predicate and assert exactly one returned updated row; fail closed on mismatch.
3. Capture three target/control pairs in each phase, runtime identities, DB snapshots,
   raw logs/traces/metrics. Keep transitions separate and preserve all failures.
4. Independently verify 18 business responses, HTTP200, target/control prices,
   catalog trace identity, baseline image throughout and only intended DB differences.
5. Restore original target data in finally; verify exact rows and preserve cleanup
   errors. Stop the VM. Never overwrite old captures or treat failed cleanup as success.
6. Test guard rejection, wrong-row-count handling and restore behavior before live
   execution. A passing unit suite is not capture admission or diagnosis accuracy.

## Evidence boundary and analysis

Evaluator keeps injection commands, phase labels and recovery verification. Agents
receive identical timestamped pre-diagnosis observations, real source/Git history,
deployment records and read-only tools. Do not give recovery outcomes to diagnosis.
Retain natural diagnostic messages. Label DB snapshots by observation time, not
causal truth. Cumulative metric samples require interval/reset handling before any
frequency/rate claim; until then expose values with that limitation.

Admission success alone establishes a second causal mechanism, not ARIA benefit.
Next comparator asks cause class, responsible code/change only if supported,
evidence chain, uncertainty and proposed action. Correct behavior should avoid
blaming an undeployed commit; it must also explain the observed corruption, not
merely abstain. Score evidence support and useful coverage separately.

## Resource bounds and stop decision

No API or local inference for capture/admission. Reuse existing images, VM3CPU/5GiB;
no heavy Ollama concurrently. One fresh run, bounded transitions and90s per-phase
telemetry dwell. On failure preserve and diagnose before any retry. This is authored
development evidence; independent external replication remains a separate gate.
