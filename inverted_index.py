def build_inverted_index(document_frequencies):
    index = {}
    for document_name, frequencies in document_frequencies.items():
        for term, count in frequencies.items():
            if term not in index:
                index[term] = {}
            index[term][document_name] = count
    return index
