import unittest

from wordfreq.counter import count_text, tokenize


class TokenizeTest(unittest.TestCase):
    def test_splits_on_punctuation(self):
        self.assertEqual(list(tokenize('Env audit: PATH, HOME.')), ['env', 'audit', 'path', 'home'])

    def test_min_length_filters_short_tokens(self):
        self.assertEqual(list(tokenize('a bb ccc', min_length=2)), ['bb', 'ccc'])

    def test_case_sensitive_keeps_case(self):
        self.assertEqual(list(tokenize('Path path', case_sensitive=True)), ['Path', 'path'])

    def test_strips_surrounding_quotes(self):
        self.assertEqual(list(tokenize("don't 'quoted'")), ["don't", 'quoted'])


class CountsTest(unittest.TestCase):
    def test_ranked_orders_by_count(self):
        counts = count_text('b a a c c c')
        self.assertEqual([word for word, _ in counts.ranked()], ['c', 'a', 'b'])

    def test_ties_keep_first_seen_order(self):
        counts = count_text('zebra apple mango')
        self.assertEqual([word for word, _ in counts.ranked()], ['zebra', 'apple', 'mango'])

    def test_ties_stay_stable_after_merge(self):
        left = count_text('beta alpha')
        right = count_text('alpha beta')
        left.merge(right)
        self.assertEqual(left.totals, {'beta': 2, 'alpha': 2})
        self.assertEqual([word for word, _ in left.ranked()], ['beta', 'alpha'])

    def test_limit_and_min_count(self):
        counts = count_text('a a a b b c')
        self.assertEqual(counts.ranked(limit=1), [('a', 3)])
        self.assertEqual([word for word, _ in counts.ranked(min_count=2)], ['a', 'b'])

    def test_len_tracks_unique_words(self):
        self.assertEqual(len(count_text('one two two')), 2)
