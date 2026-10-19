# Iteration19: fresh Git-object builds

Question: can pinned synthetic Git trees produce runnable candidate images without
working-tree source ambiguity? Build2contexts from6committed blobs each using
recorded digest-pinned recipe. Record context/blob hashes, build exits and image
inspect. Up to600s per build; stop after first failure, no automatic retries.
No deployments or inference. Stop VM afterward. Build success only admits later
fresh runtime capture; hashes/build success do not prove diagnosis or recovery.
