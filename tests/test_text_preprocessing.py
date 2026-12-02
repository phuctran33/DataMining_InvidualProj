import unittest

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.metrics import mutual_info_score

from src.text_preprocessing import clean_text, special, whitespace
from src.text_experiments import binary_word_mi, collision_details, row_cosines


class TextPreprocessingTests(unittest.TestCase):
    def test_cleaning_keeps_content_boundaries_and_numbers(self):
        raw = "  <b>Prices</b> @desk: #Market &#36;20! https://example.com/story. "
        clean = clean_text(raw)
        self.assertEqual(clean, "prices market 20! .")
        self.assertEqual(clean_text(clean), clean)
        self.assertEqual(whitespace(special(clean, keep_digits=False)), "prices market ! .")

    def test_binary_mi_matches_independent_reference(self):
        counts = np.array([[2, 1, 0], [1, 0, 0], [0, 1, 0], [0, 0, 0]])
        labels = np.array(["World", "World", "Sports", "Sports"])
        expected = [mutual_info_score(labels, counts[:, col] > 0) for col in range(counts.shape[1])]
        np.testing.assert_allclose(binary_word_mi(csr_matrix(counts), labels), expected, atol=1e-12)

    def test_collision_rates_use_different_denominators_of_effect(self):
        result = collision_details({"dog", "dogs", "bird"}, lambda t: t.rstrip("s"))
        self.assertAlmostEqual(result["collision_pct"], 200 / 3)
        self.assertAlmostEqual(result["vocab_reduction_pct"], 100 / 3)

    def test_sparse_and_dense_cosines_agree(self):
        matrix = np.array([[1., 1.], [1., 0.], [0., 0.]])
        pairs = np.array([[0, 1], [1, 1], [1, 2]])
        expected = [np.sqrt(.5), 1., 0.]
        np.testing.assert_allclose(row_cosines(matrix, pairs), expected)
        np.testing.assert_allclose(row_cosines(csr_matrix(matrix), pairs), expected)
