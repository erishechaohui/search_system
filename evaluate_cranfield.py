# Title: Cranfield Retrieval Evaluation
# Author: Chaohui He
# Last Modified By: Chaohui He

from pathlib import Path

from document_loader import load_document
from inverted_index import build_inverted_index
from prepare_cranfield import parse_cranfield_documents
from search import build_idf_weights, rank_documents, score_documents
from text_processing import count_collection_term_frequencies, tokenize


def load_relevant_documents(qrels_path):
    relevant_documents = {}

    for line in qrels_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue

        query_number, document_id, relevance = map(int, line.split())
        if 1 <= relevance <= 4:
            relevant_documents.setdefault(query_number, set()).add(f"{document_id}.txt")

    return relevant_documents


def evaluate_ranking(index, queries, relevant_documents, idf_weights=None):
    total_precision = 0.0
    total_recall = 0.0
    total_reciprocal_rank = 0.0

    # Relevance labels use query order, not the non-consecutive .I identifiers.
    for query_number, lines in enumerate(queries.values(), start=1):
        terms = tokenize(" ".join(lines))
        ranked = rank_documents(score_documents(index, terms, idf_weights))
        names = [document_name for document_name, score in ranked]
        relevant = relevant_documents[query_number]

        total_precision += len(set(names[:5]) & relevant) / 5
        total_recall += len(set(names[:10]) & relevant) / len(relevant)

        for rank, document_name in enumerate(names, start=1):
            if document_name in relevant:
                total_reciprocal_rank += 1 / rank
                break

    query_count = len(queries)
    return (
        total_precision / query_count,
        total_recall / query_count,
        total_reciprocal_rank / query_count,
    )


def main():
    project_dir = Path(__file__).resolve().parent
    raw_dir = project_dir / "data" / "cranfield_raw"

    documents, errors = load_document(project_dir / "data" / "cranfield_docs")
    queries = parse_cranfield_documents(raw_dir / "cran.qry")
    relevant_documents = load_relevant_documents(raw_dir / "cranqrel")

    if (
        errors
        or len(queries) != 225
        or set(documents) != {f"{i}.txt" for i in range(1, 1401)}
    ):
        raise ValueError("Expected 1,400 Cranfield documents and 225 queries.")
    if set(relevant_documents) != set(range(1, len(queries) + 1)):
        raise ValueError("Cranfield queries and relevance labels do not match.")

    document_frequencies = count_collection_term_frequencies(documents)
    index = build_inverted_index(document_frequencies)
    idf_weights = build_idf_weights(index, len(documents))

    print("Documents:", len(documents))
    print("Queries evaluated:", len(queries))

    for label, weights in [("TF", None), ("TF-IDF", idf_weights)]:
        precision, recall, mrr = evaluate_ranking(
            index, queries, relevant_documents, weights
        )
        print(f"\nRanking: {label}")
        print(f"Mean Precision@5: {precision:.4f}")
        print(f"Mean Recall@10: {recall:.4f}")
        print(f"MRR: {mrr:.4f}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Cranfield data error: {error}") from error
