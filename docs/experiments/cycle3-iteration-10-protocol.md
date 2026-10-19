# Iteration10: runtime mapping capture feasibility and review

Question: can we record a stable explicit container/hostname/image mapping during
the existing sequential healthy/fault/recovery workload? Alternative: runtime
identity missing or container replacement invalidates linkage. Add opt-in allowlist
capture, excluding environment/secrets; fail on missing/stopped/changed runtime.
Run software tests then a fresh live capture, never modify old results. Existing
restoration logic retained. Single isolated VM, no local inference, no paid calls.
Live gate requires all18 known requests plus per-phase stable identities and exact
hostname match in raw catalog resources. Not simultaneous mixed-version validation,
not authenticated Git attribution, not agent-efficacy or remediation success.
At checkpoint10 decide whether this primitive is sufficient for a separate mixed
rollout design; preserve broad novelty rejection and ordinary-agent comparator.
