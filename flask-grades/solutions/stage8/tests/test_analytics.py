"""Our own algorithms are checked against Python's trusted statistics module."""
import pathlib
import random
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pytest

import analytics


def test_frequency():
    assert analytics.frequency([1, 2, 2, 3, 3, 3]) == {1: 1, 2: 2, 3: 3}


def test_mean_simple():
    assert analytics.mean([2, 4, 6]) == 4


def test_median_odd_and_even():
    assert analytics.median([5, 1, 3]) == 3
    assert analytics.median([4, 1, 3, 2]) == 2.5


def test_mode_single_and_ties():
    assert analytics.mode([1, 2, 2, 3]) == [2]
    assert analytics.mode([1, 1, 2, 2, 3]) == [1, 2]


@pytest.mark.parametrize("fn", [analytics.mean, analytics.median, analytics.mode])
def test_empty_data_raises(fn):
    with pytest.raises(ValueError):
        fn([])


def test_matches_statistics_module_on_random_data():
    rng = random.Random(1)            # fixed seed so the test is repeatable
    for _ in range(200):
        data = [rng.randint(0, 100) for _ in range(rng.randint(1, 40))]
        assert analytics.mean(data) == pytest.approx(statistics.mean(data))
        assert analytics.median(data) == statistics.median(data)
        assert analytics.mode(data) == sorted(statistics.multimode(data))


def test_grade_bands_cover_every_value_once():
    data = [0, 9, 10, 55, 89, 90, 100, 100]
    bands = analytics.grade_bands(data)
    assert sum(b["count"] for b in bands) == len(data)
    assert bands[0]["label"] == "0-9" and bands[0]["count"] == 2
    assert bands[-1]["label"] == "90-100" and bands[-1]["count"] == 3


def test_describe_empty():
    d = analytics.describe([])
    assert d["count"] == 0 and d["mean"] is None


def test_no_mode_when_all_values_are_different():
    assert analytics.describe([10, 20, 30])["mode"] == []
    assert analytics.describe([10, 20, 20])["mode"] == [20]
