"""Size, formulation, and runtime metrics for instances and runs."""

from statistics import mean, median


def instance_size(instance):
    """Return the canonical complexity parameters of an instance."""
    return {
        "n": instance.n,
        "m": instance.m,
        "nnz": instance.nnz,
        "bits": instance.encoding_length(),
        "max_abs_coeff": instance.max_abs_coeff(),
        "family": instance.family,
        "name": instance.name,
    }


def formulation_size(formulation):
    """Return the canonical size parameters of a formulation."""
    return {
        "kind": formulation.kind,
        "rows": formulation.rows,
        "cols": formulation.cols,
        "nnz": formulation.nnz,
        "max_abs_coeff": formulation.max_abs_coeff,
    }


def summarize_scaling(runs, size_key="n", metric_key="time_ns"):
    """Group run records by a size key and summarize a metric.

    Accept an iterable of dicts exposing size_key and metric_key.
    Return a sorted list of (size, count, mean, median, max) tuples,
    which supports later growth-rate analysis.
    """
    groups = {}
    for run in runs:
        groups.setdefault(run[size_key], []).append(run[metric_key])
    out = []
    for size in sorted(groups):
        values = groups[size]
        out.append((size, len(values), mean(values),
                    median(values), max(values)))
    return out
