# Cycle 2 iteration 15 protocol

Offline trace delivery diagnosis across preserved phase snapshots. Compute coverage
matrix for each phase's request IDs in every snapshot; do not rewrite original scores
or use later arrivals as earlier evidence. Add bounded per-phase trace coverage polling
before service replacement, with host availability timestamp and complete-line snapshot.
Test partial tails, delayed coverage, timeout and missing services with fake clocks.
No inference or VM startup. Next live run must use a new output path/protocol.
