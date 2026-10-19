# Iteration9: phase-local identity audit

Question: missing identity at source or dropped by projection? Read only the known
request trace IDs in each frozen phase; never count cumulative/background spans
as phase evidence. Summarize observed catalog resource keys/values, missing fields
and multiplicity. Zero inference, zero runtime changes. Full container identity or
instance identity plus recorded runtime/image mapping is needed for revision joins;
release strings and hostname resemblance alone are insufficient. Findings choose
between projection repair and additional capture metadata. Prior artifacts unchanged.
