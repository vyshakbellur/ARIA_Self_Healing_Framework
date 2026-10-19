# Cycle5 iteration6 — baseline task fit and local repository capability

Question: is EviRCA a feasible native comparator for the intended repository-aware investigation, and can the existing local stack support that task? Alternatives: drop-in native comparator, explicit telemetry-only comparison, or a missing repository-access layer. Minimal read-only inspection of public documentation, pinned runner source and existing local source/build interfaces. No inference, installs, downloads to disk or deployment.

## EviRCA: lighter interface, different endpoint

Opened the [author repository](https://github.com/yuhao541/EviRCA) and inspected run.py at `bc11c06932717751f68b8ed7da6d31f5c23c952c`. README defines fault time/component/reason from closed candidates and a supplied fault count. It runs within OpenRCA, requiring its scorer and telemetry files; deterministic mode avoids an LLM. Native outputs do not constitute exact Git-change attribution. Thus it is a potential telemetry baseline, not a drop-in full-workflow comparator.

Pinned runner prebuilds per-day metric/log/trace stores before processing cases. It reads record.csv for diagnostic truth and query.csv for instructions/scoring. Inspected work() passes the evidence package, adapter, store and log views to run_agent, then scores the formatted answer afterward. Truth being loaded into the process is not by itself evidence that it enters the model prompt. A reproduction needs an explicit input/output isolation audit; no leakage accusation or clean-boundary proof is made from this partial inspection.

The [official OpenRCA README](https://github.com/microsoft/OpenRCA) recommends80GB storage/32GB memory for its dataset/RCA-agent workflow. This is not a measured EviRCA minimum: a single-day subset may be viable, but subset availability and peak memory have not been established. Scoped local search in repos found no query.csv/record.csv. Do not infer absence across the entire Mac. No bulk telemetry download was started. Earlier source audit found no license file at the pinned EviRCA tree; source redistribution remains unresolved.

## Existing local capability

OTel checkout resolves to `b74a7bc7bbe66099c61951f42b24dab8b6f02d18` and is shallow. Existing cycle3 git-backed worktree and build manifest record baseline `eb3fd1f7c0a3a65c59128a97ae644811369f6b1a` and mutant `483280ca614433d6b107d25d05c9c99662e3dd04`, source hashes and image identities. These are authored experimental history, not representative long enterprise history. Existing configuration capture also constructs an experiment-owned configuration history.

`cycle3_agent_pilot.py` explicitly tells the model source access is restricted to catalog build inputs/catalogued files. This confirms a model-access gap despite local source availability. `collect_deployed_changes` already supports full-repository snapshot diff between explicit revisions and checks deployment/observation/as-of time ordering. Its output explicitly states deployment association is not causality and source is unauthenticated. Reuse it rather than writing a second diff collector. It does not provide general revision-scoped tree/file navigation or request-to-revision proof.

## Decision

Retain OTel as the development system; do not replace it merely because native comparators have different contracts. At checkpoint7 choose a bounded revision-scoped read-only repository interface plus a controlled request/deployment applicability experiment, contingent on novelty review. Full-history realism and an independent second stack remain limitations. Native EviRCA feasibility should be pursued via a small genuine data subset and deterministic smoke only after source/data access and memory/licensing checks; synthesized inputs cannot be called native reproduction.

Acceptance outcome: neither alternative is currently a drop-in complete comparator. Local source/build/history foundation exists, but agent access is narrower than the user's intended task. This is a task-validity finding, not improved RCA performance. Cost0, last software regression unchanged at688pass1skip. No historical artifacts changed.

Next checkpoint should resolve the main research direction and explicit falsifiers, not add more snapshot navigation plumbing or claim a gap merely because a comparator uses another output schema.
