"""Statistics written from scratch.

We deliberately do NOT use the statistics module here. The tests compare our
answers against it, which is how you prove your algorithm is correct.
"""
import math


def frequency(data):
    """Return a dictionary of value -> how many times it appears."""
    counts = {}
    for value in data:
        counts[value] = counts.get(value, 0) + 1
    return counts


def mean(data):
    if len(data) == 0:
        raise ValueError("mean of empty data")
    total = 0
    for value in data:
        total += value
    return total / len(data)


def median(data):
    if len(data) == 0:
        raise ValueError("median of empty data")
    ordered = sorted(data)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def mode(data):
    """Return a sorted LIST of the most common value(s). Ties give more than one."""
    if len(data) == 0:
        raise ValueError("mode of empty data")
    counts = frequency(data)
    highest = max(counts.values())
    return sorted(value for value, n in counts.items() if n == highest)


def mode_or_none(data):
    """If every value appears exactly once there is no mode, so return an empty list."""
    modes = mode(data)
    return [] if frequency(data)[modes[0]] == 1 else modes


def grade_bands(data, width=10):
    """Group 0 to 100 into bands: [{'label': '0-9', 'count': 2}, ... {'label': '90-100', ...}]"""
    bands = []
    for start in range(0, 100, width):
        end = start + width - 1
        if start + width >= 100:         # the final band includes 100
            end = 100
        count = sum(1 for value in data if start <= value <= end)
        bands.append({"label": f"{start}-{end}", "count": count})
    return bands


def describe(data):
    """Everything the dashboard needs in one dictionary."""
    if len(data) == 0:
        return {"count": 0, "mean": None, "median": None, "mode": [],
                "minimum": None, "maximum": None, "bands": grade_bands([])}
    return {
        "count": len(data),
        "mean": round(mean(data), 1),
        "median": median(data),
        "mode": mode_or_none(data),
        "minimum": min(data),
        "maximum": max(data),
        "bands": grade_bands(data),
    }


def pearson(xs, ys):
    """Correlation coefficient r, from -1 (perfect opposite) through 0 (none) to +1 (perfect)."""
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("need two lists of the same length, at least 2 values")
    mx, my = mean(xs), mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        raise ValueError("one of the lists never changes, so r is undefined")
    return sxy / math.sqrt(sxx * syy)


def linear_fit(xs, ys):
    """Least squares line y = slope * x + intercept. Returns (slope, intercept)."""
    mx, my = mean(xs), mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise ValueError("all x values are the same")
    slope = sxy / sxx
    return slope, my - slope * mx
