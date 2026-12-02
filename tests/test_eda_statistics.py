"""Kiểm chứng thống kê độc lập, chạy: python -m unittest discover -s tests -v."""

from pathlib import Path
import unittest

import numpy as np
import pandas as pd
from scipy import stats

from src.eda import correlation_analysis, normality_tests
from src.mcar import little_mcar_test


class LittleMCARTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.air = pd.read_csv(Path(__file__).parent / "fixtures" / "airquality.csv", index_col=0)

    def test_published_airquality_result(self):
        original = self.air.copy(deep=True)
        result = little_mcar_test(self.air)
        self.assertAlmostEqual(result.statistic, 35.1, delta=0.06)
        self.assertEqual(result.df, 14)
        self.assertEqual(result.n_patterns, 4)
        self.assertAlmostEqual(result.p_value, 0.00142, delta=0.00002)
        self.assertTrue(result.converged)
        self.assertGreaterEqual(result.history.observed_loglik.diff().dropna().min(), -1e-7)
        pd.testing.assert_frame_equal(original, self.air)

    def test_two_variable_closed_form(self):
        # X được quan sát đầy đủ, Y thiếu ở một nhóm. Mean pattern Y chỉ lệch
        # theo hồi quy X; Little statistic rút thành between-group SS / MLE var(X).
        x = np.array([-3., -2., -1., 0., 1., 2., 3., 4., 5., 6.])
        y = np.array([1., 3., 2., 5., 4., 7., np.nan, np.nan, np.nan, np.nan])
        frame = pd.DataFrame({"x": x, "y": y})
        observed = np.isfinite(y)
        statistic = sum(group.sum() * (x[group].mean() - x.mean()) ** 2
                        for group in (observed, ~observed)) / x.var(ddof=0)
        result = little_mcar_test(frame)
        self.assertAlmostEqual(result.statistic, statistic, places=5)
        self.assertEqual(result.df, 1)
        self.assertAlmostEqual(result.p_value, stats.chi2.sf(statistic, 1), places=7)

    def test_affine_invariance_and_all_missing_rows(self):
        reference = little_mcar_test(self.air)
        transformed = self.air * np.array([0.01, 2., 10., 0.1, 100., 3.]) + 17
        result = little_mcar_test(transformed)
        self.assertAlmostEqual(reference.statistic, result.statistic, places=6)
        with_empty = pd.concat([self.air, pd.DataFrame(np.nan, index=[999], columns=self.air.columns)])
        result = little_mcar_test(with_empty)
        self.assertEqual(result.n_all_missing, 1)
        self.assertAlmostEqual(reference.statistic, result.statistic, places=7)

    def test_invalid_inputs_and_nonconvergence(self):
        for frame in (
            self.air.assign(constant=1.), self.air.assign(empty=np.nan),
            self.air.assign(category="a"), self.air.fillna(0),
            self.air.assign(Ozone=np.inf),
        ):
            with self.subTest(columns=list(frame.columns)):
                with self.assertRaises(ValueError):
                    little_mcar_test(frame)
        with self.assertRaises(RuntimeError):
            little_mcar_test(self.air, max_iterations=1)


class EDATests(unittest.TestCase):
    def test_normality_boundary_and_invalid_features(self):
        rng = np.random.default_rng(42)
        frame = pd.DataFrame({
            "n5000": np.r_[rng.normal(size=5000), np.inf, np.nan],
            "n5001": np.r_[rng.normal(size=5001), np.nan],
            "constant": np.ones(5002),
            "too_short": np.r_[1., 2., np.full(5000, np.nan)],
        })
        result = normality_tests(frame)
        self.assertEqual(result.loc["n5000", "n_hợp_lệ"], 5000)
        self.assertEqual(result.loc["n5000", "kiểm_định"], "Shapiro–Wilk")
        self.assertEqual(result.loc["n5001", "kiểm_định"], "D’Agostino–Pearson")
        self.assertEqual(result.loc["n5000", "số_vô_cực"], 1)
        self.assertTrue(np.isnan(result.loc["constant", "p_value"]))
        self.assertTrue(np.isnan(result.loc["too_short", "p_value"]))
        invalid_only = normality_tests(pd.DataFrame({"constant": np.ones(5)}))
        self.assertTrue(invalid_only["p_value"].isna().all())
        self.assertTrue(invalid_only["p_Holm"].isna().all())
        with self.assertRaises(ValueError):
            normality_tests(pd.DataFrame({"category": ["a", "b"]}))

    def test_pairwise_counts(self):
        frame = pd.DataFrame({"a": [1., 2., 3., 4.], "b": [2., 4., np.nan, 8.]})
        matrices, counts, pairs = correlation_analysis(frame)
        self.assertEqual(counts.loc["a", "b"], 3)
        self.assertEqual(pairs.iloc[0]["n_cặp"], 3)
        self.assertAlmostEqual(matrices["pearson"].loc["a", "b"], 1.)


if __name__ == "__main__":
    unittest.main()
