"""Paired statistical analysis for context-fidelity outcomes."""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from itertools import product

from aria.experiments.runner import TreatmentResult

_OUTCOMES = {"service_correct", "fault_type_correct", "joint_correct"}


@dataclass(frozen=True)
class PairedComparison:
    """Discordant counts, effect size, and paired uncertainty for two treatments."""

    outcome: str
    reference_treatment: str
    comparator_treatment: str
    pairs: int
    both_correct: int
    reference_only: int
    comparator_only: int
    neither_correct: int
    reference_accuracy: float
    comparator_accuracy: float
    difference_percentage_points: float
    mcnemar_exact_pvalue: float
    cluster_sign_flip_pvalue: float
    cluster_sign_flip_samples: int
    cluster_sign_flip_seed: int
    estimand: str
    bootstrap_clusters: int
    bootstrap_iterations: int
    bootstrap_seed: int
    ci_low_percentage_points: float
    ci_high_percentage_points: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _exact_mcnemar(reference_only: int, comparator_only: int) -> float:
    discordant = reference_only + comparator_only
    if discordant == 0:
        return 1.0
    tail = min(reference_only, comparator_only)
    probability = sum(math.comb(discordant, k) for k in range(tail + 1))
    return min(1.0, 2.0 * probability / (2**discordant))


def _percentile(sorted_values: Sequence[float], probability: float) -> float:
    position = (len(sorted_values) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return sorted_values[lower]
    weight = position - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def _cluster_sign_flip(
    cluster_effects: Sequence[int], *, samples: int, seed: int
) -> tuple[float, int]:
    """Two-sided randomization test that preserves dependence within clusters."""
    observed = abs(sum(cluster_effects))
    cluster_count = len(cluster_effects)
    if cluster_count <= 16:
        statistics = (
            abs(sum(sign * effect for sign, effect in zip(signs, cluster_effects)))
            for signs in product((-1, 1), repeat=cluster_count)
        )
        extreme = sum(statistic >= observed for statistic in statistics)
        total = 2**cluster_count
        return extreme / total, total
    rng = random.Random(seed)
    extreme = 0
    for _ in range(samples):
        statistic = abs(
            sum(rng.choice((-1, 1)) * effect for effect in cluster_effects)
        )
        extreme += statistic >= observed
    return (extreme + 1) / (samples + 1), samples


def _validate_result_identity(results: Sequence[TreatmentResult]) -> None:
    if not results:
        raise ValueError("paired comparison requires result rows")
    if len({result.experiment_sha256 for result in results}) != 1:
        raise ValueError("all paired results must share one experiment")
    if len({result.model_digest for result in results}) != 1:
        raise ValueError("all paired results must share one model digest")


def compare_paired_treatments(
    results: Sequence[TreatmentResult],
    *,
    reference_treatment: str,
    comparator_treatment: str,
    outcome: str = "service_correct",
    cluster_by_case: Mapping[str, str],
    bootstrap_iterations: int = 10_000,
    bootstrap_seed: int = 0,
) -> PairedComparison:
    """Compare treatments using exact McNemar and cluster bootstrap intervals."""
    if outcome not in _OUTCOMES:
        raise ValueError(f"unsupported paired outcome: {outcome!r}")
    if bootstrap_iterations < 1:
        raise ValueError("bootstrap_iterations must be positive")
    _validate_result_identity(results)

    indexed = {}
    for result in results:
        key = (result.treatment, result.case_id)
        if key in indexed:
            raise ValueError(f"duplicate treatment result: {key}")
        indexed[key] = result

    reference_cases = {
        case_id for treatment, case_id in indexed if treatment == reference_treatment
    }
    comparator_cases = {
        case_id for treatment, case_id in indexed if treatment == comparator_treatment
    }
    if reference_cases != comparator_cases or not reference_cases:
        raise ValueError("paired treatments must contain the same non-empty case set")
    missing_clusters = reference_cases - set(cluster_by_case)
    if missing_clusters:
        raise ValueError(f"missing cluster labels for cases: {sorted(missing_clusters)}")

    pairs = []
    for case_id in sorted(reference_cases):
        reference = bool(getattr(indexed[(reference_treatment, case_id)], outcome))
        comparator = bool(getattr(indexed[(comparator_treatment, case_id)], outcome))
        pairs.append((case_id, reference, comparator))

    both = sum(reference and comparator for _, reference, comparator in pairs)
    reference_only = sum(reference and not comparator for _, reference, comparator in pairs)
    comparator_only = sum(not reference and comparator for _, reference, comparator in pairs)
    neither = sum(not reference and not comparator for _, reference, comparator in pairs)
    count = len(pairs)

    grouped: dict[str, list[tuple[bool, bool]]] = {}
    for case_id, reference, comparator in pairs:
        grouped.setdefault(cluster_by_case[case_id], []).append((reference, comparator))
    clusters = sorted(grouped)
    cluster_effects = [
        sum(reference - comparator for reference, comparator in grouped[cluster])
        for cluster in clusters
    ]
    sign_flip_pvalue, sign_flip_samples = _cluster_sign_flip(
        cluster_effects, samples=bootstrap_iterations, seed=bootstrap_seed
    )
    rng = random.Random(bootstrap_seed)
    bootstrap_differences = []
    for _ in range(bootstrap_iterations):
        sample = [rng.choice(clusters) for _ in clusters]
        sampled_pairs = [pair for cluster in sample for pair in grouped[cluster]]
        difference = sum(ref - comp for ref, comp in sampled_pairs) / len(sampled_pairs)
        bootstrap_differences.append(difference * 100)
    bootstrap_differences.sort()

    return PairedComparison(
        outcome=outcome,
        reference_treatment=reference_treatment,
        comparator_treatment=comparator_treatment,
        pairs=count,
        both_correct=both,
        reference_only=reference_only,
        comparator_only=comparator_only,
        neither_correct=neither,
        reference_accuracy=round((both + reference_only) / count, 6),
        comparator_accuracy=round((both + comparator_only) / count, 6),
        difference_percentage_points=round((reference_only - comparator_only) / count * 100, 3),
        mcnemar_exact_pvalue=round(_exact_mcnemar(reference_only, comparator_only), 12),
        cluster_sign_flip_pvalue=round(sign_flip_pvalue, 12),
        cluster_sign_flip_samples=sign_flip_samples,
        cluster_sign_flip_seed=bootstrap_seed,
        estimand="case-weighted accuracy difference",
        bootstrap_clusters=len(clusters),
        bootstrap_iterations=bootstrap_iterations,
        bootstrap_seed=bootstrap_seed,
        ci_low_percentage_points=round(_percentile(bootstrap_differences, 0.025), 3),
        ci_high_percentage_points=round(_percentile(bootstrap_differences, 0.975), 3),
    )


def holm_adjust(pvalues: Mapping[str, float]) -> dict[str, float]:
    """Return Holm family-wise-error adjusted p-values."""
    if any(value < 0 or value > 1 for value in pvalues.values()):
        raise ValueError("p-values must lie in [0, 1]")
    ordered = sorted(pvalues.items(), key=lambda item: (item[1], item[0]))
    adjusted = {}
    running = 0.0
    total = len(ordered)
    for rank, (name, value) in enumerate(ordered):
        candidate = min(1.0, (total - rank) * value)
        running = max(running, candidate)
        adjusted[name] = running
    return {name: adjusted[name] for name in pvalues}
