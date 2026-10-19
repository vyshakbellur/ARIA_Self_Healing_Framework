# Iteration 3/25: pinned external artifact audit

Before acquisition: audit RootCauseBench commit
7e91ecdde0cb682673254dbaef2ed726f4808b18. No LLM calls, no upstream code execution,
no containers. Retrieve its complete Git tree and bounded text-only contract
artifacts (license, READMEs, instructions, task manifests, Dockerfiles, graders).
Verify raw bytes against pinned Git blob identifiers and record SHA-256 hashes.
Keep graders/oracle paths evaluator-only. Do not acquire ground-truth contents,
solutions, telemetry or leaderboard predictions in this iteration.

Inventory all scenario/grader contracts, group identical source implementations,
inspect every distinct grader implementation and environment boundary. Report
missingness, actual native metric semantics, potential leakage and mismatches.
Do not change upstream metrics or report a static audit as benchmark accuracy.
Implement tested safe artifact selection/hash checks; generate the inventory from
artifacts. End with a bounded adapter/native-replication plan and explicit remaining
gates. This is prerequisite progress even if it identifies further problems.
