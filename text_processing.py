"""Document and text search system for COMP4147."""

import re

def tokenize(text):
    normalized_text = text.lower()
    terms = re.findall(r"[a-z0-9]+", normalized_text)
    return terms

def count_term_frequency(terms):
    frequency = {}
    for term in terms:
        word_count = frequency.get(term, 0)
        frequency[term] = word_count + 1
    return frequency
