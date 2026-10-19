# Iteration 5: bounded provider diagnosis and campaign review

Question: are generation failures transient or persistent account/service gates?
Competing explanations: temporary rate/service failure, persistent quota/access
restriction, or request-contract failure. Metadata200 cannot distinguish them.
Smallest test: one fixed READY request per provider after cooldown, same models,
256 output tokens, no tools/retries, new $0.02 reservation each. Only allowlisted
error enums can be recorded. Preserve old artifacts and uncertain reservations.
First run offline tests of enum filtering and existing budget/provider tests.
Acceptance: successful generation with usage is necessary, not sufficient, for
efficacy experiments; content/tool-contract gates must still pass. A repeat error
stops that provider. Quota code requests account action; unavailable code establishes
only observed service unavailability, not invalid credentials. No automatic third
attempt. Review campaign at iteration5: no comparative efficacy claim is possible
until a capable baseline works; pause rather than build policy around weak models.
Ceiling: two hosted requests, zero local inference; $0.04 new reservations maximum.
