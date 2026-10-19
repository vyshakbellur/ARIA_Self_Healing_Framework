"""Evaluate completed follow-up artifacts; never summarize a partial model run."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

from aria.experiments.analysis import _cluster_sign_flip, _exact_mcnemar, _percentile, holm_adjust


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cluster_effect(values, clusters, iterations=10000, seed=29):
    """Case-weighted mean of signed differences, resampling complete clusters.

    Values can be paired accuracy differences (-1,0,1) or paired differences
    of treatment effects (-2..2). The latter tests the size interaction directly.
    """
    if not values or set(values) != set(clusters):
        raise ValueError("effect and cluster case sets must match exactly")
    if iterations < 1:
        raise ValueError("positive bootstrap iterations required")
    grouped = defaultdict(list)
    for case_id in sorted(values):
        grouped[clusters[case_id]].append(values[case_id])
    names = sorted(grouped)
    sums = {name: sum(grouped[name]) for name in names}
    sizes = {name: len(grouped[name]) for name in names}
    rng = random.Random(seed)
    samples = []
    for _ in range(iterations):
        selected = [rng.choice(names) for _ in names]
        samples.append(100 * sum(sums[n] for n in selected) / sum(sizes[n] for n in selected))
    samples.sort()
    p, flips = _cluster_sign_flip([sums[n] for n in names], samples=iterations, seed=seed)
    return {"pairs": len(values), "clusters": len(names),
            "difference_pp": 100 * sum(values.values()) / len(values),
            "ci_low_pp": _percentile(samples, .025), "ci_high_pp": _percentile(samples, .975),
            "cluster_sign_flip_p": p, "sign_flip_samples": flips,
            "bootstrap_iterations": iterations, "seed": seed,
            "estimand": "case-weighted mean signed difference"}


def paired(left, right, clusters):
    if set(left) != set(right):
        raise ValueError("paired case mismatch")
    result = cluster_effect({c: int(left[c]) - int(right[c]) for c in left}, clusters)
    b = sum(left[c] and not right[c] for c in left)
    c = sum(right[k] and not left[k] for k in left)
    result.update(left_only=b, right_only=c,
                  both_correct=sum(left[k] and right[k] for k in left),
                  neither_correct=sum(not left[k] and not right[k] for k in left),
                  mcnemar_exact_p=_exact_mcnemar(b, c))
    return result


def size_interaction(large_faithful, large_control, small_faithful, small_control, clusters):
    maps = (large_faithful, large_control, small_faithful, small_control)
    if any(set(m) != set(clusters) for m in maps):
        raise ValueError("interaction requires all four outcomes for every case")
    values = {c: int(large_faithful[c]) - int(large_control[c])
              - int(small_faithful[c]) + int(small_control[c]) for c in clusters}
    return cluster_effect(values, clusters)


def correct(rows, treatment=None, outcome="service_correct"):
    selected = [r for r in rows if treatment is None or r["treatment"] == treatment]
    mapping = {r["case_id"]: r[outcome] for r in selected}
    if len(mapping) != len(selected):
        raise ValueError("duplicate case outcomes")
    return mapping


def adjust(results):
    for key, value in holm_adjust({k: v["cluster_sign_flip_p"] for k, v in results.items()}).items():
        results[key]["holm_p"] = value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-directory", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    runs = repo / "experiments/runs"
    split = json.loads((repo / "experiments/artifacts/context_fidelity_split_v1.json").read_text())
    manifest = json.loads((repo / "experiments/artifacts/rcaeval_manifest_afeacb11.json").read_text())
    ids = set(split["confirmatory_case_ids"])
    if len(ids) != 400:
        raise ValueError("expected frozen 400-case set")
    cases = {c["case_id"]: c for c in manifest["cases"]}
    clusters = {c: cases[c]["system"] + ":" + cases[c]["root_cause_service"] for c in ids}
    inputs = {}

    def load(path):
        inputs[str(path.relative_to(repo))] = hashlib.sha256(path.read_bytes()).hexdigest()
        return [json.loads(line) for line in path.read_text().splitlines()]

    primary = {}
    for path in sorted((runs / "context-fidelity-confirmatory-v1").glob("*.results.jsonl")):
        rows = load(path)
        if len(rows) != 1600 or len({(r["case_id"], r["treatment"]) for r in rows}) != 1600:
            raise ValueError("incomplete primary matrix")
        for treatment in ("faithful", "shuffled", "telemetry_only", "labels_only"):
            if set(correct(rows, treatment)) != ids:
                raise ValueError("wrong primary selection")
        primary[rows[0]["model"]] = rows
    if set(primary) != {"gemma3:4b", "qwen3:8b"}:
        raise ValueError("expected frozen primary models")
    baseline_path = runs / "canonical-baro-v1/results.jsonl"
    baseline = load(baseline_path)
    baseline_spec = json.loads((baseline_path.parent / "spec.json").read_text())
    expected_spec_hash = baseline_spec.pop("spec_sha256")
    if digest(baseline_spec) != expected_spec_hash:
        raise ValueError("baseline specification hash mismatch")
    if len(baseline) != 800 or len({(r["case_id"],r["method"]) for r in baseline}) != 800:
        raise ValueError("incomplete BARO artifact")
    for row in baseline:
        if row["spec_sha256"] != expected_spec_hash:
            raise ValueError("baseline row specification mismatch")
        if row["service_correct"] != (row["predicted_service"] == cases[row["case_id"]]["root_cause_service"]):
            raise ValueError("baseline correctness mismatch")
    selected = [r for r in baseline if r["method"] == "baro_prompt20_metric_series"]
    baro = correct(selected)
    if set(baro) != ids:
        raise ValueError("baseline case set mismatch")
    evidence = {r["case_id"]: r["telemetry_context_sha256"] for r in selected}
    comparisons = {}
    for model, rows in primary.items():
        if any(r["telemetry_context_sha256"] != evidence[r["case_id"]] for r in rows):
            raise ValueError("baseline/LLM evidence mismatch")
        for treatment in ("telemetry_only", "faithful"):
            key = f"{model}:{treatment}-minus-BARO-selected20"
            comparisons[key] = paired(correct(rows, treatment), baro, clusters)
    adjust(comparisons)
    report = {"analysis_kind": "post-confirmation exploratory follow-up",
              "baseline_comparisons": comparisons,
              "multiplicity": "Holm across four selected20 BARO-versus-LLM service contrasts",
              "model_size_replication": {"status": "pending_complete_artifact"}}
    large_paths = list((runs / "context-fidelity-gemma12b-replication-v1").glob("*.results.jsonl"))
    if large_paths:
        if len(large_paths) != 1:
            raise ValueError("expected one final 12B artifact")
        large = load(large_paths[0])
        if len(large) != 1600 or len({(r["case_id"], r["treatment"]) for r in large}) != 1600:
            raise ValueError("incomplete 12B matrix")
        expected_digest = "sha256:f4031aab637d1ffa37b42570452ae0e4fad0314754d17ded67322e4b95836f8a"
        if {r["model_digest"] for r in large} != {expected_digest}:
            raise ValueError("12B digest mismatch")
        small = primary["gemma3:4b"]
        original = {(r["case_id"],r["treatment"]):r for r in small}
        for row in large:
            prior = original[(row["case_id"],row["treatment"])]
            for field in ("prompt_sha256", "telemetry_context_sha256", "context_sha256", "graph_sha256",
                          "selection_sha256", "case_metadata_sha256", "execution_order"):
                if row[field] != prior[field]:
                    raise ValueError(f"cross-size invariant mismatch: {field}")
        interactions = {}
        within = {}
        for comparator in ("labels_only", "shuffled"):
            within[comparator] = paired(correct(large,"faithful"),correct(large,comparator),clusters)
            interactions[comparator] = size_interaction(correct(large,"faithful"),correct(large,comparator),
                                                       correct(small,"faithful"),correct(small,comparator),clusters)
        adjust(within)
        adjust(interactions)
        accuracies = {}
        secondary = {}
        for treatment in ("telemetry_only", "labels_only", "faithful", "shuffled"):
            accuracies[treatment] = {}
            for outcome in ("service_correct", "fault_type_correct", "joint_correct"):
                outcomes = correct(large, treatment, outcome)
                if set(outcomes) != ids:
                    raise ValueError("12B denominator mismatch")
                accuracies[treatment][outcome] = {"correct": sum(outcomes.values()), "total":len(outcomes)}
        for outcome in ("fault_type_correct", "joint_correct"):
            for comparator in ("labels_only", "shuffled"):
                secondary[f"{outcome}:faithful-minus-{comparator}"] = paired(
                    correct(large,"faithful",outcome), correct(large,comparator,outcome), clusters)
        report["model_size_replication"] = {"status":"complete", "within_12b":within,
                                            "accuracies":accuracies,
                                            "exploratory_secondary":secondary,
                                            "size_interactions":interactions,
                                            "multiplicity":"separate Holm families for two within-12B contrasts and two size interactions"}
    report["input_sha256"] = inputs
    report["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["analysis_sha256"] = digest(report)
    out = args.output_directory.resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out / "analyzer_source.py").write_text(Path(__file__).read_text())
    (out / "analysis.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    lines = ["# Follow-up evaluation", "", "Post-confirmation exploratory comparisons; failures count as incorrect.",
             "LLM minus BARO using the 20 selected metric series. BARO sees raw series; LLMs see summaries.", "",
             "| Comparison | Difference (pp) | 95% cluster CI | LLM only / BARO only | Holm p |",
             "|---|---:|---|---|---:|"]
    for name,value in comparisons.items():
        lines.append(f"| {name} | {value['difference_pp']:+.2f} | [{value['ci_low_pp']:+.2f}, {value['ci_high_pp']:+.2f}] | "
                     f"{value['left_only']} / {value['right_only']} | {value['holm_p']:.4f} |")
    lines += ["", "12B replication status: " + report["model_size_replication"]["status"],
              "", "No partial 12B results are analyzed. A nonsignificant contrast does not establish equivalence.",
              "The existing ARIA LLM treatments do not replace an independent published LLM-framework baseline.",
              "Raw p-values, exact McNemar sensitivities and full paired counts are in analysis.json."]
    if report["model_size_replication"]["status"] == "complete":
        lines += ["", "## Size replication", "",
                  "| Contrast | Difference (pp) | 95% cluster CI | Holm p |",
                  "|---|---:|---|---:|"]
        for family in ("within_12b", "size_interactions"):
            for key, value in report["model_size_replication"][family].items():
                lines.append(f"| {family}: {key} | {value['difference_pp']:+.2f} | "
                             f"[{value['ci_low_pp']:+.2f}, {value['ci_high_pp']:+.2f}] | {value['holm_p']:.4f} |")
    (out / "README.md").write_text("\n".join(lines)+"\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
