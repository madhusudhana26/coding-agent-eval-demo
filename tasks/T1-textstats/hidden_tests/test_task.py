import unittest

from textstats import avg_word_length, split_sentences, word_count


class SplittingTests(unittest.TestCase):
    def test_final_sentence_without_period_retained(self):
        self.assertEqual(
            split_sentences("First one. Second one"),
            ["First one.", "Second one."],
        )

    def test_trailing_period(self):
        self.assertEqual(split_sentences("One. Two."), ["One.", "Two."])

    def test_empty_input(self):
        self.assertEqual(split_sentences("   "), [])


class StatsTests(unittest.TestCase):
    def test_word_count_unchanged(self):
        self.assertEqual(word_count("alpha beta gamma"), 3)

    def test_avg_word_length_implemented(self):
        self.assertAlmostEqual(avg_word_length("the quick brown fox"), 4.0)

    def test_avg_word_length_empty(self):
        self.assertEqual(avg_word_length(""), 0.0)


if __name__ == "__main__":
    unittest.main()
