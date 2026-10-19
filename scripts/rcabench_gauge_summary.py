"""Development gauge summary; no labels, interpolation, or service-name parsing.

Aggregate accepted observations by median at exact service/metric/timestamp,
then take window medians and normal-window MAD. This is a descriptive service
summary, not a physical sum or an exact reproduction of upstream mean-pivot.
"""
import math
from collections import defaultdict
from statistics import median


def service_series(accepted):
    samples = defaultdict(lambda: defaultdict(list))
    for group in accepted:
        row, service = group["row"], group["resolved_service"]
        if not isinstance(service, str) or not service:
            raise ValueError("explicit resolved service required")
        metric, value = row["metric"], row["value"]
        if not isinstance(metric, str) or not metric or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError("invalid accepted metric/value")
        samples[(service, metric)][row["time"]].append(value)
    return {key: [median(values[t]) for t in sorted(values)] for key, values in samples.items()}


def summarize_gauges(normal, abnormal, *, max_metrics=20):
    if type(max_metrics) is not int or max_metrics < 1:
        raise ValueError("positive integer metric budget required")
    before, after = service_series(normal), service_series(abnormal)
    summaries = []
    for service, metric in sorted(before.keys() & after.keys()):
        pre, post = before[(service, metric)], after[(service, metric)]
        a, b = float(median(pre)), float(median(post))
        mad = float(median(abs(v - a) for v in pre))
        delta = b - a
        # Same formula as ARIA median-mad-relative-floor/v2, explicit identities.
        scale = max(1.4826 * mad, abs(a) * .01, max(abs(a), abs(b), 1.0) * 1e-6)
        effect = abs(delta) / scale
        if not all(math.isfinite(v) for v in (a, b, mad, delta, scale, effect)):
            raise ValueError("nonfinite derived summary")
        summaries.append({"service": service, "metric": metric, "pre_median": a,
                          "post_median": b, "delta": delta, "robust_effect": effect,
                          "normal_timestamps": len(pre), "abnormal_timestamps": len(post)})
    summaries.sort(key=lambda r: (-r["robust_effect"], r["service"], r["metric"]))
    return {"policy": "service-exact-time-median_then-window-median/v1",
            "scale_policy": "median-mad-relative-floor/v2", "max_metrics": max_metrics,
            "imputation": "none", "comparable_series": len(summaries),
            "selected": summaries[:max_metrics], "omitted_by_budget": max(0, len(summaries)-max_metrics),
            "normal_only_series": [list(k) for k in sorted(before.keys()-after.keys())],
            "abnormal_only_series": [list(k) for k in sorted(after.keys()-before.keys())]}
