# Iteration16: bounded lossless observation access

Question: can all approved observation sections be retrieved within6KBresponse
bounds, without filesystem/evaluator access or silent truncation? Alternatives:
escaping breaks bound, fragmentation drops data, mutable backing data changes
between calls, or invalid sections/cursors leak data. Freeze JSON serialization,
allowlisted sections, explicit continuation/size/checksum and fragment semantics.
Test Unicode/escaping, mutation isolation, invalid types/cursors/sections, and
reconstruct every section from the real observation snapshot. No inference or VM.
Passing is retrieval plumbing only. Pagination does not provide source/Git tools
or prove token-budget adequacy; full API request still needs its own size bound.
