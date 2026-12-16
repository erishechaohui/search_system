# Title: Search Tests
# Author: Chaohui He
# Last Modified By: Chaohui He

import unittest

from inverted_index import build_inverted_index
from search import (
    build_idf_weights,
    rank_documents,
    score_documents,
    score_documents_by_scan,
    score_phrase_documents,
)
from text_processing import count_collection_term_frequencies, split_words, tokenize


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.documents = {
            "c.txt": "Wind energy",
            "a.txt": "Solar energy energy",
            "b.txt": "Solar power",
        }
        term_frequencies = count_collection_term_frequencies(self.documents)
        self.index = build_inverted_index(term_frequencies)

    def test_tokenize_removes_stop_words_and_punctuation(self):
        terms = tokenize("THE Solar-energy, is here!")
        self.assertEqual(terms, ["solar", "energy", "here"])

    def test_index_stores_document_term_frequencies(self):
        self.assertEqual(self.index["energy"], {"c.txt": 1, "a.txt": 2})

    def test_multi_term_search_ranks_scores_and_ties(self):
        query_terms = tokenize("solar energy energy")
        ranked = rank_documents(score_documents(self.index, query_terms))
        self.assertEqual(ranked, [("a.txt", 3), ("b.txt", 1), ("c.txt", 1)])

    def test_unknown_term_returns_no_results(self):
        scores = score_documents(self.index, tokenize("quantumbanana"))
        self.assertEqual(scores, {})

    def test_indexed_scores_match_linear_scan(self):
        query_terms = tokenize("solar energy")
        indexed_scores = score_documents(self.index, query_terms)
        scanned_scores = score_documents_by_scan(self.documents, query_terms)
        self.assertEqual(indexed_scores, scanned_scores)

    def test_idf_gives_more_weight_to_rarer_terms(self):
        weights = build_idf_weights(self.index, len(self.documents))

        self.assertGreater(weights["power"], weights["energy"])
        self.assertAlmostEqual(weights["power"], 1.693, places=3)

    def test_tfidf_scores_ignore_repeated_query_terms(self):
        weights = {"solar": 2.0, "energy": 1.5}
        query_terms = ["solar", "energy", "energy"]

        scores = score_documents(self.index, query_terms, weights)

        self.assertEqual(scores, {"a.txt": 5.0, "b.txt": 2.0, "c.txt": 1.5})

    def test_phrases_match_whole_words_in_order(self):
        documents = {
            "matches.txt": "NEW YORK, New York City, and new\nyork city.",
            "separated.txt": "New and York City. York New. New, York.",
            "substrings.txt": "New Yorker. Renew York.",
        }
        index = build_inverted_index(count_collection_term_frequencies(documents))

        two_words = score_phrase_documents(documents, index, split_words("new york"))
        three_words = score_phrase_documents(
            documents, index, split_words("new york city")
        )

        self.assertEqual(two_words, {"matches.txt": 3})
        self.assertEqual(three_words, {"matches.txt": 2})

    def test_phrase_keeps_stop_words(self):
        documents = {"matches.txt": "It is time.", "separated.txt": "It often is."}
        index = build_inverted_index(count_collection_term_frequencies(documents))

        scores = score_phrase_documents(documents, index, split_words("it is"))

        self.assertEqual(scores, {"matches.txt": 1})

    def test_repeated_phrase_words_can_overlap(self):
        documents = {"matches.txt": "New new new."}
        index = build_inverted_index(count_collection_term_frequencies(documents))

        scores = score_phrase_documents(documents, index, split_words("new new"))

        self.assertEqual(scores, {"matches.txt": 2})

    def test_phrase_separators_and_boundaries(self):
        documents = {"a": "New-York. New,York. NewYork. New  \tYork! New and York."}
        index = build_inverted_index(count_collection_term_frequencies(documents))
        self.assertEqual(
            score_phrase_documents(documents, index, ["new", "york"]), {"a": 1}
        )
        self.assertEqual(score_phrase_documents(documents, index, ["york", "new"]), {})

    def test_unknown_and_long_phrases(self):
        for words in ([], ["wind", "absent"], ["unknown"] * 10000):
            self.assertEqual(
                score_phrase_documents(self.documents, self.index, words), {}
            )
