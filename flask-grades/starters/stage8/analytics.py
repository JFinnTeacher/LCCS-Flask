"""Statistics written from scratch.

Rule: do NOT import the statistics module in this file. The tests use it to check YOUR answers.
"""


def frequency(data):
    """Return a dictionary of value -> how many times it appears.  frequency([1, 2, 2]) == {1: 1, 2: 2}"""
    # TODO 1: start with an empty dictionary, loop over data, add 1 to each value's count
    raise NotImplementedError


def mean(data):
    """Sum divided by count. Raise ValueError("mean of empty data") if data is empty."""
    # TODO 2: use a loop and a running total (no sum() needed, but you may use it)
    raise NotImplementedError


def median(data):
    """The middle value of the sorted data. For an even count, the mean of the middle two."""
    # TODO 3: guard against empty data (ValueError), use sorted(), then work out the middle index with //
    #         odd count -> ordered[middle];  even count -> (ordered[middle - 1] + ordered[middle]) / 2
    raise NotImplementedError


def mode(data):
    """A sorted LIST of the most common value(s). A tie gives more than one value. Empty data raises ValueError."""
    # TODO 4: use frequency(), find the highest count, collect every value that has it
    raise NotImplementedError


def mode_or_none(data):
    """If every value appears exactly once there is no mode, so return an empty list. Provided for you."""
    modes = mode(data)
    return [] if frequency(data)[modes[0]] == 1 else modes


def grade_bands(data, width=10):
    """Group 0 to 100 into bands: [{'label': '0-9', 'count': 2}, ..., {'label': '90-100', 'count': 1}]"""
    # TODO 5: for start in range(0, 100, width): the band is start to start + width - 1,
    #         except the LAST band, which must end at 100 so that 100 is included.
    #         Count how many values fall inside, append {"label": f"{start}-{end}", "count": count}.
    raise NotImplementedError


def describe(data):
    """Everything the dashboard needs in one dictionary. Provided for you."""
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
