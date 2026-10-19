# Iteration 5/25 — external read-only evidence boundary

Prospective scope: implement and test a bounded adapter over the frozen iteration-4
visible inputs. Zero model calls. Live tool-action controls are the next gate, not
part of this infrastructure iteration. Do not inspect oracle labels to tune it.

Allow exactly the eight core native files plus optional status_feed.json under
opaque case IDs. Verify the input manifest against the frozen status hash and
each selected visible file against its SHA-256 before copying text into memory.
Reject symlinks, missing core files, duplicate entries, unsafe paths and changed
bytes. The model receives only catalog/read/literal-search operations on the
in-memory snapshot, never filesystem or shell capability. This is an application
capability boundary, not an OS sandbox for arbitrary code execution.

Bound each session to 16 operations and 131072 serialized response bytes;
individual reads to 4096 characters; search to ten snippets with explicit
truncation. Character/byte budgets are not exact model token budgets. Record
source hash, offsets and action outcomes. No native data rewriting or summaries.

Unit tests: traversal/oracle/cross-case rejection, symlink and mutation detection,
optional feeds, read pagination, literal search and exhaustion. Integration:
initialize all 36 cases, cover all 291 visible files, and record manifest-only
coverage and selected bounded responses without evaluating diagnosis. Run full
suite, preserve artifacts in a new directory, update ledger and report limitations.
