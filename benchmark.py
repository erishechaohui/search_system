# Title: Search Performance Benchmark
# Author: Chaohui He
# Last Modified By: Chaohui He

from time import perf_counter

from search import rank_documents, score_documents, score_documents_by_scan
from text_processing import tokenize


def average_query_ms(score_function, source, prepared_queries, repeats):
    started = perf_counter()
    for _ in range(repeats):
        for query_terms in prepared_queries:
            scores = score_function(source, query_terms)
            rank_documents(scores)
    elapsed_ms = (perf_counter() - started) * 1000
    query_count = repeats * len(prepared_queries)
    return elapsed_ms / query_count


def run_benchmark(documents, index, query_path):
    try:
        query_text = query_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"Could not read benchmark queries: {error}")
        return

    prepared_queries = []
    for line in query_text.splitlines():
        query_terms = tokenize(line)
        if query_terms:
            prepared_queries.append(query_terms)

    if not prepared_queries:
        print("No valid benchmark queries found.")
        return

    for query_terms in prepared_queries:
        index_results = rank_documents(score_documents(index, query_terms))
        scan_results = rank_documents(score_documents_by_scan(documents, query_terms))

        if index_results != scan_results:
            print("Benchmark stopped. Rankings differ for:", query_terms)
            return

    print("Benchmark: TF term search (including ranking)")
    print("Queries:", ", ".join(" ".join(terms) for terms in prepared_queries))
    repeats = 3
    index_ms = average_query_ms(score_documents, index, prepared_queries, repeats)
    scan_ms = average_query_ms(
        score_documents_by_scan, documents, prepared_queries, repeats
    )

    print("Rankings match for all queries.")
    print("Queries per method:", repeats * len(prepared_queries))
    print(f"Average index query time: {index_ms:.3f} ms")
    print(f"Average linear scan query time: {scan_ms:.3f} ms")
