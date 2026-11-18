"""Document and text search system for COMP4147."""

import re

def tokenize(text):
    normalized_text = text.lower()
    terms = re.findall(r"[a-z0-9]+", normalized_text)
    return terms
