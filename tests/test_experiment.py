import numpy as np
import pytest

from unhinged.experiment import mean_ci, paired_differences, report, run, t95

# True two-sided 95% t critical values (scipy.stats.t.ppf(0.975, df)).
TRUE_T95 = {1: 12.706, 2: 4.303, 5: 2.571, 9: 2.262, 11: 2.201, 14: 2.145, 25: 2.060, 29: 2.045,
            31: 2.040, 45: 2.014, 60: 2.000, 100: 1.984, 150: 1.976, 1000: 1.962}


def test_t95_is_exact_on_table_and_never_too_small():
    assert t95(1) == pytest.approx(12.706)
    assert t95(9) == pytest.approx(2.262)
    for df, true in TRUE_T95.items():
        assert t95(df) >= true - 1e-3, df
    assert np.isnan(t95(0))


def test_mean_ci():
    mean, half = mean_ci([1.0, 2.0, 3.0])
    assert mean == pytest.approx(2.0)
    assert half == pytest.approx(4.303 * 1.0 / np.sqrt(3))
    assert np.isnan(mean_ci([5.0])[1])


def test_mean_ci_ignores_nans():
    mean, half = mean_ci([1.0, np.nan, 3.0])
    assert mean == pytest.approx(2.0)
    assert half == pytest.approx(12.706 * np.sqrt(2) / np.sqrt(2))
    assert all(np.isnan(v) for v in mean_ci([np.nan, np.nan]))


def test_paired_differences_cancel_shared_noise():
    per_seed = {
        "base": [{"m": 10.0}, {"m": 50.0}, {"m": 90.0}],
        "better": [{"m": 12.0}, {"m": 52.0}, {"m": 92.0}],
    }
    mean, half = paired_differences(per_seed, "base", "m")["better"]
    assert mean == pytest.approx(2.0)
    assert half == pytest.approx(0.0)


def test_paired_differences_drop_whole_pair_on_nan():
    per_seed = {
        "base": [{"m": np.nan}, {"m": 50.0}, {"m": 90.0}],
        "other": [{"m": 1000.0}, {"m": 51.0}, {"m": 93.0}],
    }
    mean, _ = paired_differences(per_seed, "base", "m")["other"]
    assert mean == pytest.approx(2.0)  # (1 + 3) / 2; the NaN seed is dropped entirely


@pytest.fixture(scope="module")
def small_run():
    return run(users=300, days=4, seeds=[0, 1], strategies=["random", "reciprocal_capacity"])


def test_end_to_end_report_small(small_run):
    text = report(small_run, baseline="random")
    assert "Couples who left together" in text
    assert "Difference vs `random`" in text


def test_parallel_matches_serial(small_run):
    parallel = run(users=300, days=4, seeds=[0, 1], strategies=["random", "reciprocal_capacity"], jobs=2)
    for name in small_run:
        for a, b in zip(small_run[name], parallel[name]):
            for key in a:
                assert (np.isnan(a[key]) and np.isnan(b[key])) or a[key] == b[key]


def test_duplicate_seeds_rejected():
    with pytest.raises(ValueError):
        run(users=100, days=1, seeds=[0, 0], strategies=["random"])


def test_report_single_seed_says_no_ci():
    per_seed = run(users=200, days=3, seeds=[0], strategies=["random", "reciprocal"])
    text = report(per_seed, baseline="random")
    assert "no confidence intervals" in text
    assert "Difference vs" not in text


def test_report_missing_baseline_says_so(small_run):
    text = report({"reciprocal_capacity": small_run["reciprocal_capacity"]}, baseline="random")
    assert "was not among the strategies run" in text


def test_report_only_baseline_has_no_broken_table(small_run):
    text = report({"random": small_run["random"]}, baseline="random")
    assert "Difference vs" not in text
    for line in text.splitlines():
        assert "|  |" not in line
