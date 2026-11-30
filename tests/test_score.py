import pytest

from croprec.crops import Range
from croprec.score import score_range


@pytest.mark.parametrize(
    "val, expected",
    [
        (3, 0),
        (5, 0),
        (10, 0.5),
        (15, 1),
        (20, 1),
        (23, 1),
        (25, 0.5),
        (27, 0),
        (30, 0),
    ],
)
def test_score_regular_range(val, expected):
    assert score_range(val, Range(5, 15, 23, 27)) == pytest.approx(expected)


@pytest.mark.parametrize(
    "val, test_range, expected",
    [
        (9, Range(10, 10, 12, 15), 0),
        (10, Range(10, 10, 12, 15), 1),
        (20, Range(10, 15, 20, 20), 1),
        (21, Range(10, 15, 20, 20), 0),
        (5, Range(5, 5, 5, 5), 1),
        (6, Range(5, 5, 5, 5), 0),
    ],
)
def test_score_equal_value_edges(val, test_range, expected):
    assert score_range(val, test_range) == expected
