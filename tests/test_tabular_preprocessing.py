import unittest

import numpy as np
import pandas as pd

from src.preprocessing import vif_details
from src.tabular import CATEGORICAL, categorical_matrices


class TabularPreprocessingTests(unittest.TestCase):
    def test_target_encoding_does_not_use_its_own_fold_labels(self):
        train = pd.DataFrame({col: ["a", "a", "b", "b", "a", "b", "b", "a"] for col in CATEGORICAL})
        y = pd.Series(["Action", "Sports", "Action", "Sports", "Action", "Sports", "Action", "Sports"])
        kept, held = np.arange(4), np.arange(4, 8)
        folds = [(kept, held), (held, kept)]
        new = pd.DataFrame({col: ["unseen"] for col in CATEGORICAL})
        regular, new_encoded, _ = categorical_matrices(train, new, y, "Target OOF", folds)
        changed = y.copy()
        changed.iloc[held[0]] = "Sports"
        alternate, _, _ = categorical_matrices(train, new, changed, "Target OOF", folds)
        pd.testing.assert_frame_equal(regular.iloc[held], alternate.iloc[held])
        self.assertFalse(regular.iloc[kept].equals(alternate.iloc[kept]))
        np.testing.assert_allclose(new_encoded, 0.5)

    def test_vif_separates_redundant_constant_and_independent_columns(self):
        x = np.array([-1, -1, 1, 1])
        z = np.array([-1, 1, -1, 1])
        result = vif_details(pd.DataFrame({"x": x, "twice_x": 2*x, "z": z, "constant": 1}))
        self.assertTrue(np.isinf(result["x"]) and np.isinf(result["twice_x"]))
        self.assertAlmostEqual(result["z"], 1)
        self.assertTrue(np.isnan(result["constant"]))
