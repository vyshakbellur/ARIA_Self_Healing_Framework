# Cycle5 iteration23 — faster failure is not restored service

Question: does an acquisition timeout prevent the observed lock-holding failure, or only bound a wait? Prespecified controls from22 tested on PostgreSQL17.6 using the existing digest-pinned image in a fresh isolated container/database/table. No application containers, previous database volumes, hosted calls or local inference. Container512MiB/1CPU, networknone/nohostports, four-second maximum planned holder sleep, six-second statement bound and subprocess limits. Testing-strategy skill separated execution outcome from diagnosis correctness.

Script `scripts/cycle5_timeout23.py`; raw evidence `experiments/runs/cycle5-iteration23-timeouts-v1/results.json` includes holderSQL, grantedlocks, read errors/results, cleanup and exact engineversion. Each run acquired a real exclusive table lock before its competing SELECT; checks did not assume that the lock existed from a command being sent.

| Interpretation/control | Observed SELECT | Lock after SELECT | Holder outcome |
|---|---|---|---|
| Holderlock_timeout200ms; waiter500ms | lock-timeout error,0.579s | Still granted | Completed full4s sleep normally |
| Waiterlock_timeout200ms; holder noacquisitionbound | lock-timeout error,0.272s | Still granted | Completed full4s sleep normally |
| Holdertransaction_timeout1200ms; waiter3000ms | Successful price1230,1.204s | None | Connection terminated bytransactiontimeout |

All three final reads returned unchanged1230, with no remaining product locks after holders ended. Four executable outcome assertions passed. These are3controlconditions for1mechanism, not3independent incidents or model trials. Elapsedvalues include Docker/psql overhead. Positivecontrol deliberately aborts the holdertransaction: it is not a universal productionrecommendation, because rollback/canceled work may be unacceptable. A setting's scope and intended successcondition must be decided with ownerapproval.

Result supports the narrower critique: lock_timeout alone does not bound duration of an already-granted lock. It can be useful for limiting waiterlatency; that is not successful service recovery. The model's separately proposed owner-reviewed completion/termination of the holder remains reasonable. Do not label its whole answer unsafe, its rootcausewrong, or the positivecontrol an agent-selected fix. We supplied concreteparameterizations of underspecified prose and executed them as evaluatorcontrols.

Container stopped successfully; no runningcontainers aftertest; VMshutdown requested immediately afterward. Existing aria-benchmark remainedoff. No cleanupdeleted, oldartifactsmodified, packagesinstalled or APIspend. Syntaxcompilation and gitwhitespacecheck passed; nofullunittest suite thisiteration.

Scientific interpretation: useful evidence that cause, mitigation and prevention need separate outcome criteria. This is an engineering/measurement result consistent with established PostgreSQL semantics, NOT a novel ARIAalgorithm or evaluated autonomousrepair. Existing diagnosis-to-action priorwork remains relevant. No fairpairedmethodcontrast has emerged; avoid constructing a noveltyclaim around one model's vague sentence.

Next24: audit currentmanuscript claims against frozen evidence and nearestpriorwork, including the new action-sufficiency result, then produce a concrete claim-to-artifact register. Preserve historical experimentalresults and distinguish what olderexperiments tested from thiscycle. Any fresh benchmarkexpansion should be justified by a specific missingresearchquestion, not volume. Original$5budget unchanged:2,352,507microUSDavailable,17cyclehostedcalls. Remaining5iterations are a ceiling; finaldeliverable must be honest about absent methodadvantage and sample limitations.
