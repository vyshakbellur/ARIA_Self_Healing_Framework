# Cycle 2 iteration 6 protocol

Compare original asymmetric versus role-neutral system wording on exact iteration05
packets. Model, schema and options unchanged. Two smoke requests then four diagnoses:
case-a original, case-a neutral, case-b neutral, case-b original. Six calls maximum,
60s/call and 300s total. No retries. Verify source packet hashes against prior spec.
Preserve source artifacts and score only after prediction freeze; retain failures.

Neutral replacement sentence: “Distinguish the component violating the requirement
from components merely detecting or propagating its effects.” No other prompt change.
No structured-reasoning or model-size treatment. Two familiar synthetic cases permit
mechanism debugging only, not statistical significance or external generalization.

Before live run add mocked transport tests: failed smoke halts diagnoses, completed
predictions frozen before scores, both cases remain in denominator, packet tampering
rejected, requests differ only in the declared sentence. VM must remain stopped.
