# Iteration 14/25 — compact cross-service retrieval, offline validated

## Outcome

New paged deployment_index and exact-hash inspect_change operations reuse the
verified in-memory evidence adapter. They retain all services rather than filtering
to the alert service, and return source hashes, offsets, missing/overflow flags
and canonical full-record serialization without semantic summaries. Zero model
calls; no diagnosis improvement or new contribution claim.

The [all-case visible-only audit](../../experiments/external/cross-service-index-audit-v2/summary.json)
retains all 36 cases: **34 supported, 2 contract errors**. Supported cases expose
386 deployment records and 339 unique-within-case available deployed commit
records, reconstructed across pages and verified against serialization hashes.
These are records, not independent incidents or inference trials.

Initial catalog+alert+first index page+existing system text measures 3816–4788
serialized message bytes. Future new-tool instructions add bytes, and full live
conversation growth is not tested. Case-005 starts at 4606 bytes with 36 deployments
and 34 available unique commits accessible by pagination; the first page is clearly
marked incomplete. Offline exhaustive validation uses elevated audit budgets, not
the future agent's six-inference-call budget. Reachability does not mean the agent
will find the right change within its budget.

## Native contract exceptions

Case-019 and case-034 each contain a **41-character** native commit identifier.
The current exact-hash component requires 40 lowercase hexadecimal characters and
rejects those case snapshots. No padding/trimming, answer repair, case replacement
or hidden exclusion occurs. A future native-ID adapter needs an explicit contract
decision before evaluating these cases; do not assume every benchmark identifier
is an authentic Git SHA. The first audit stopped at case-019; its failed v1 is
preserved. V2 records per-case failures and continues the inventory. No oracle files
were read for this coverage check.

## Verification and decisions

Eight new tests cover all-service inclusion, exact lookup/pagination, missing
records, malformed requests, byte accounting and duplicate hash rejection.
The initial tests exposed missing timestamps in the reused synthetic fixture;
the fixture was corrected to match the required native record shape, not the
production validation weakened. Full suite: **402 passed, 1 skipped in 21.43
seconds**. Output artifact hashes verify. Ledger: 14/25 complete.

The [prospective protocol and ADR](attribution-iteration-14-protocol.md) records
trade-offs. Architecture guided reuse of the existing provenance adapter rather
than introducing embedding dependencies or ranking; testing verified boundaries;
documentation distinguishes offline coverage from live effectiveness. Existing
Git-diff collection requires actual deployment/repository provenance and is not
substituted for the benchmark's supplied records. No old policy defaults changed.

## Next iteration

Integrate this API as a separately versioned acquisition package, keeping v3
diagnosis semantics/settings fixed. New tool descriptions/action schemas are part
of that package and must be disclosed, not described as identical prompts. Freeze
the initial-packet and per-turn budgets, test the loop with scripted clients, and
evaluate case-003 through case-006 without replacing failures or selecting favorable
orders. Use dual-clock safeguards and at most 24 calls. Compare against preserved
iteration-12 outcomes with its timing deviation disclosed; do not make latency
claims or treat this as confirmation. No oracle-informed retrieval ranking.
