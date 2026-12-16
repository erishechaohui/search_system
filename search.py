# Title: Document Scoring and Ranking
# Author: Chaohui He
# Last Modified By: Chaohui He

import re
from math import log

from text_processing import count_term_frequency, tokenize


def build_idf_weights(index, document_count):
    idf_weights = {}

    for term, postings in index.items():
        document_frequency = len(postings)
        idf_weights[term] = log((document_count + 1) / (document_frequency + 1)) + 1

    return idf_weights


def score_documents(index, query_terms, idf_weights=None):
    if idf_weights is None:
        idf_weights = {}

    scores = {}
    for term in sorted(set(query_terms)):
        matches = index.get(term, {})
        weight = idf_weights.get(term, 1)

        for document_name, count in matches.items():
            previous_score = scores.get(document_name, 0)
            scores[document_name] = previous_score + count * weight

    return scores


def score_phrase_documents(documents, index, phrase_words):
    """Count contiguous occurrences of the phrase in the loaded text."""
    if not phrase_words:
        return {}

    indexed_words = tokenize(" ".join(phrase_words))
    candidate_names = documents
    if indexed_words:
        rarest_word = min(indexed_words, key=lambda word: len(index.get(word, {})))
        candidate_names = index.get(rarest_word, {})

    if not candidate_names:
        return {}

    phrase_text = r"\s+".join(re.escape(word) for word in phrase_words)
    # Look ahead without consuming words so repeated phrases can overlap.
    pattern = re.compile(rf"\b(?={phrase_text}\b)")

    scores = {}
    for document_name in candidate_names:
        # Skip documents that lack any required indexed word.
        if any(document_name not in index[word] for word in indexed_words):
            continue
        count = len(pattern.findall(documents[document_name].lower()))
        if count > 0:
            scores[document_name] = count

    return scores


def rank_documents(scores):
    def ranking_key(result):
        document_name, score = result
        return (-score, document_name)

    return sorted(scores.items(), key=ranking_key)


def score_documents_by_scan(documents, query_terms):
    scores = {}
    unique_terms = set(query_terms)
    for document_name, text in documents.items():
        frequencies = count_term_frequency(tokenize(text))
        score = 0
        for term in unique_terms:
            score += frequencies.get(term, 0)
        if score > 0:
            scores[document_name] = score
    return scores
