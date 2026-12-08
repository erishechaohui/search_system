from pathlib import Path

from document_loader import load_document
from inverted_index import build_inverted_index
from prepare_cranfield import parse_cranfield_documents
from search import rank_documents, score_documents
from text_processing import count_term_frequency, tokenize


def load_relevant_documents(qrels_path):
    relevant_documents = {}

    for line in qrels_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue

        query_number, document_id, relevance = map(int, line.split())
        if 1 <= relevance <= 4:
            relevant_documents.setdefault(query_number, set()).add(
                f"{document_id}.txt"
            )

    return relevant_documents


def main():
    project_dir = Path(__file__).resolve().parent
    raw_dir = project_dir / "data" / "cranfield_raw"
    documents, errors = load_document(project_dir / "data" / "cranfield_docs")
    queries = parse_cranfield_documents(raw_dir / "cran.qry")
    relevant_documents = load_relevant_documents(raw_dir / "cranqrel")

    if not documents or errors or not queries:
        raise ValueError("Could not load the Cranfield documents and queries.")
    if set(relevant_documents) != set(range(1, len(queries) + 1)):
        raise ValueError("Cranfield queries and relevance labels do not match.")

    document_frequencies = {}
    for document_name, text in documents.items():
        document_frequencies[document_name] = count_term_frequency(tokenize(text))
    index = build_inverted_index(document_frequencies)

    total_precision = 0.0
    total_recall = 0.0
    total_reciprocal_rank = 0.0

    for query_number, lines in enumerate(queries.values(), start=1):
        terms = tokenize(" ".join(lines))
        ranked = rank_documents(score_documents(index, terms))
        names = [document_name for document_name, score in ranked]
        relevant = relevant_documents[query_number]

        total_precision += len(set(names[:5]) & relevant) / 5
        total_recall += len(set(names[:10]) & relevant) / len(relevant)

        for rank, document_name in enumerate(names, start=1):
            if document_name in relevant:
                total_reciprocal_rank += 1 / rank
                break

    query_count = len(queries)
    print("Documents:", len(documents))
    print("Queries evaluated:", query_count)
    print(f"Mean Precision@5: {total_precision / query_count:.4f}")
    print(f"Mean Recall@10: {total_recall / query_count:.4f}")
    print(f"MRR: {total_reciprocal_rank / query_count:.4f}")


if __name__ == "__main__":
    main()