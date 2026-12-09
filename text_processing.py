"""Document and text search system for COMP4147."""

import re

STOP_WORDS = {
    "a", "an", "the",
    "am", "is", "are", "was", "were", "be", "been", "being",
    "i", "me", "you", "he", "him", "she", "her", "it", "we", "they", "them",
    "my", "your", "his", "its", "our", "their",
    "this", "that", "these", "those",
    "do", "does", "did", "has", "have", "had",
    "of", "to", "in", "on", "at", "by", "for", "from", "with",
    "and", "or", "but",
}

def tokenize(text):
    normalized_text = text.lower()
    terms = re.findall(r"[a-z0-9]+", normalized_text)
    return [term for term in terms if term not in STOP_WORDS]

def count_term_frequency(terms):
    frequency = {}
    for term in terms:
        word_count = frequency.get(term, 0)
        frequency[term] = word_count + 1
    return frequency

def count_collection_term_frequencies(documents):
    document_frequencies = {}
    for document_name, text in documents.items():
        terms = tokenize(text)
        document_frequencies[document_name] = count_term_frequency(terms)
    return document_frequencies