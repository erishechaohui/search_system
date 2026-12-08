from text_processing import count_term_frequency, tokenize

def score_documents(index,query_terms):
    scores = {}
    for term in sorted(set(query_terms)):
        matches = index.get(term,{})
        for document_name,count in matches.items():
            previous_score = scores.get(document_name,0)
            scores[document_name] = previous_score + count
    return scores

def rank_documents(scores):
    def ranking_key(result):
        document_name, score = result
        return (-score, document_name)
    return sorted(scores.items(),key = ranking_key)

def score_documents_by_scan(documents,query_terms):
    scores = {}
    unique_terms = set(query_terms)
    for document_name,text in documents.items():
        frequencies = count_term_frequency(tokenize(text))
        score = 0
        for term in unique_terms:
            score += frequencies.get(term,0)
        if score > 0:
            scores[document_name] = score
    return scores