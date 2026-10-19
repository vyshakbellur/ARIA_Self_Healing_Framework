# Iteration 4/25: native deterministic external replication

Before acquisition/prediction: reuse pinned RootCauseBench commit
7e91ecdde0cb682673254dbaef2ed726f4808b18. Acquire all 36 scenarios' environment/data
and separate tests/ground_truth.json, verified against the prior pinned tree.
Allow at most 32 MB/file and 150 MB total. No solutions, README or task metadata
inside visible inputs. Opaque case IDs; scenario mapping/oracles evaluator-only.
No LLM calls, containers, package installation, upstream shell scripts or paid API.

Reuse already reviewed upstream Python baseline policy/score functions unchanged,
with source-byte verification before import. Generate all six policies' predictions
from alert/commits/deploys only and freeze them BEFORE opening acquired oracle
contents. Evaluate every scheduled prediction including errors. Report native
commit passes and exact decoy hits; no fabricated service/action predictions.
Compare published reference counts only AFTER generating all predictions.

Separately execute the reviewed grader's two native Python test functions on
synthetic inputs, redirecting its file constants exclusively to temporary files.
Do not invoke main, test.sh, installation, shell or Harbor. Predeclare controls:
full culprit, short culprit, ambiguous culprit prefix, full/short decoy, none/null,
invalid schema with correct commit, correct commit with wrong service/remediation.
Preserve binary schema-and-commit pass separately from graded reward. This tests
native functions, not full Harbor runtime behavior. Do not silently repair metrics.

Freeze hashes and generated tables; retain failed attempts. Next LLM execution
requires a separate adapter, context budget, live tool-interface controls and
declared native-versus-adapted scope. Public developer exposure is disclosed.
