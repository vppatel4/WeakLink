"""Tests on tiny made-up data where the answer is known."""
import numpy as np
import pandas as pd
import pytest

from impact_estimate import fewer_late_orders, fewer_low_reviews
from stats_tests import compare_means, compare_ranks, compare_rates


def test_compare_means_known_answer():
    # Both groups have variance 1 and 3 values, so the standard error is sqrt(2/3),
    # there are 4 degrees of freedom, and the 95% t value is 2.776.
    result = compare_means(np.array([4, 5, 6]), np.array([1, 2, 3]))
    margin = 2.7764 * (2 / 3) ** 0.5
    assert result["difference"] == 3
    assert result["ci_low"] == pytest.approx(3 - margin, abs=0.001)
    assert result["ci_high"] == pytest.approx(3 + margin, abs=0.001)


def test_same_groups_show_no_difference():
    scores = np.array([1, 2, 3, 4, 5])
    assert compare_means(scores, scores)["p_value"] == pytest.approx(1)
    assert compare_ranks(scores, scores)["chance_a_higher"] == 0.5


def test_compare_ranks_when_one_group_always_wins():
    assert compare_ranks(np.array([4, 5]), np.array([1, 2]))["chance_a_higher"] == 1


def test_compare_rates_known_answer():
    # Every expected count is 15, so chi-square = 4 * (5 * 5 / 15) = 6.667.
    result = compare_rates(pd.DataFrame([[10, 20], [20, 10]]))
    assert result["chi2"] == pytest.approx(6.667, abs=0.001)
    assert result["degrees_of_freedom"] == 1


def test_compare_rates_when_rates_are_equal():
    assert compare_rates(pd.DataFrame([[90, 10], [180, 20]]))["chi2"] == pytest.approx(0)


def test_impact_arithmetic():
    # 100 orders going from 30% late to 10% late means 20 fewer late orders.
    assert fewer_late_orders(100, 0.30, 0.10) == pytest.approx(20)
    # If 60% of late and 10% of on-time orders get low reviews, 20 fewer late = 10 fewer low.
    assert fewer_low_reviews(20, 0.60, 0.10) == pytest.approx(10)
