import numpy as np
import pytest

from unhinged.experiment import mean_ci, paired_differences, report, run, t95


def test_t95_lookup():
    assert t95(1) == pytest.approx(12.706)
    assert t95(11) == pytest.approx(2.228)  # falls back to the nearest smaller df
    assert t95(100) == pytest.approx(1.96)


def test_mean_ci():
    mean, half = mean_ci([1.0, 2.0, 3.0])
    assert mean == pytest.approx(2.0)
    assert half == pytest.approx(4.303 * 1.0 / np.sqrt(3))
    assert np.isnan(mean_ci([5.0])[1])


def test_paired_differences_cancel_shared_noise():
    per_seed = {
        "base": [{"m": 10.0}, {"m": 50.0}, {"m": 90.0}],
        "better": [{"m": 12.0}, {"m": 52.0}, {"m": 92.0}],
    }
    mean, half = paired_differences(per_seed, "base", "m")["better"]
    assert mean == pytest.approx(2.0)
    assert half == pytest.approx(0.0)


def test_end_to_end_report_small():
    per_seed = run(users=300, days=4, seeds=[0, 1], strategies=["random", "reciprocal_capacity"])
    text = report(per_seed, baseline="random")
    assert "Couples who left together" in text
    assert "Difference vs `random`" in text
