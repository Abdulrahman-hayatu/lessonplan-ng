import math

import pytest

from lessonplan.agreement import exact_agreement, quadratic_weighted_kappa, spearman, within_one


def test_perfect_agreement():
    a = [1, 2, 3, 4, 5, 3]
    assert quadratic_weighted_kappa(a, a) == pytest.approx(1.0)
    assert spearman(a, a) == pytest.approx(1.0)
    assert exact_agreement(a, a) == 1.0


def test_reversed_ratings_are_worse_than_chance():
    a = [1, 2, 3, 4, 5]
    assert quadratic_weighted_kappa(a, list(reversed(a))) < 0
    assert spearman(a, list(reversed(a))) == pytest.approx(-1.0)


def test_qwk_matches_reference_value():
    # Expected value from sklearn's cohen_kappa_score(weights="quadratic").
    a = [1, 2, 3, 3, 4, 5]
    b = [1, 3, 3, 4, 4, 4]
    assert quadratic_weighted_kappa(a, b) == pytest.approx(0.8235294, abs=1e-6)


def test_within_one_and_exact():
    a = [1, 3, 5, 2]
    b = [2, 3, 3, 2]
    assert exact_agreement(a, b) == 0.5
    assert within_one(a, b) == 0.75


def test_spearman_handles_ties():
    # Expected value from scipy.stats.spearmanr.
    assert spearman([1, 1, 2, 3], [1, 2, 2, 3]) == pytest.approx(0.8333333, abs=1e-6)


def test_constant_ratings_give_nan_spearman():
    assert math.isnan(spearman([3, 3, 3], [1, 2, 3]))


def test_mismatched_lengths_raise():
    with pytest.raises(ValueError):
        exact_agreement([1, 2], [1])
