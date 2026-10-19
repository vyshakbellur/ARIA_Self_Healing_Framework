# Iteration18: clean Git-backed authored source preparation

Create separate worktree/branch from pinned public revision; preserve dirty existing
source. Commit recorded lab Dockerfile first, then exact price mutation as a second
clearly synthetic author commit. No invented business requirement or upstream PR.
Compare Git blobs to archived contexts; prepare a new build script that reads
ONLY committed objects. Next build/deployment must be fresh; old images/captures
remain working-tree provenance. No remote push or private upload. If identities
or hashes differ unexpectedly, stop rather than relabel. No inference.
