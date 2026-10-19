# Cycle4 iteration21 — scientific checkpoint and bounded recovery

## Decision

Continue development, not a publication-ready claim. Ordinary agents already solve
the three local cause mechanisms. External iteration20 has three primary-correct
reports and one missing diagnosis, not four successful diagnoses. A new recovery
policy must not overwrite that failure or be presented as an RCA contribution.

## Question and competing explanations

Case010 stopped when five tool calls exceeded the three-call limit. This is a
harness/model-protocol interaction; it provides no evidence that the incident was
too difficult to diagnose. In contrast, case007's service field and all three
completed reports' prose action/blast fields expose an evaluation-contract mismatch.
Case009's rollback-first recommendation versus canonical roll-forward is also a
substantive operational disagreement, not merely a formatting error.

## Minimal intervention and acceptance criteria

Added opt-in `recover_excess_tools` to the external runner; the default remains
unchanged. Reject the entire excessive batch, return an explicit error for every
call, and allow replanning within the original ten turns. Execute zero rejected
reads. Duplicate, reused, missing, oversized IDs and oversized rejection envelopes
fail closed. Final-turn calls still terminate. No new API calls or budget incurred.

Tests cover atomic rejection, malformed IDs, history reuse, final-only mode,
context limits, normal batches, and mocked end-to-end repeated over-limit replies.
The integration tests require default termination after one attempt and opt-in
termination after at most ten, with only the initial catalog/alert read in either.
These are software tests, not independent incidents or model accuracy evidence.
Full regression: **655 passed, 1 skipped in 25.84 seconds**. No paid requests.

## Canonical contract review

The pinned RootCauseBench `config-fanout-sampled-traces/instruction.md` defines
first-failing service separately from downstream blast radius and requires short
action categories, with prose explanation separate. Our free-text schema did not
fully communicate this contract. Future evaluations should fix the public contract
prospectively for all arms, not normalize old predictions using known labels.
External origin, first failing internal service, and downstream impact must remain
distinct. A category match does not establish that the proposed action is safe.

## Prior-art checkpoint

Rechecked primary abstracts on September30:

- [PRAXIS](https://arxiv.org/abs/2512.22113): service/program dependency traversal
  for code/config diagnosis; combining observability and code is not our novelty.
- [EviRCA](https://arxiv.org/abs/2609.19825): deterministic multimodal evidence
  extraction and read-only reasoning; structured evidence alone is not our novelty.
- [LATS-RCA](https://arxiv.org/abs/2605.03505): reflection-guided hypothesis tree
  search and production evaluation; hypothesis exploration alone is not our novelty.

This is a scope check, not canonical code reproduction. Their reported results
cannot be compared numerically with our different cases and budgets.

## Next discriminating work

1. One separately frozen case010 development retry under recovery, with unchanged
   diagnosis contract, isolates recovery from schema changes. Preserve iteration20.
2. Then freeze canonical field semantics for every comparator before new cases.
3. Evaluate evidence-applicability only if ordinary-baseline failures persist with
   equal access and adequate budgets. Measure false blame, abstention and coverage.
   Do not deliberately starve the baseline to manufacture an advantage.
4. Reserve iterations through28 for external comparison and critical synthesis;
   do not count repeated positive-control requests as independent incidents.

No demonstrated method advantage, executed agent repair, human time savings or
publication readiness follows from this checkpoint. Hard stop28 remains in force.
