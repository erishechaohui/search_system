# from text_processing import tokenize

# text = "Renewable-energy, SOLAR energy!"
# terms = tokenize(text)

# print("original text:", text)
# print("terms:", terms)
# print("total terms:", len(terms))
# print("unique terms:", len(set(terms)))

from pathlib import Path
from time import perf_counter

from benchmark import run_benchmark
from document_loader import load_document
from inverted_index import build_inverted_index
from result_export import save_results
from search import rank_documents, score_documents, score_documents_by_scan  # noqa: F401
from text_processing import count_term_frequency, tokenize


def print_collection_stats(document_frequencies, index):
    document_count = len(document_frequencies)
    total_terms = 0

    for frequencies in document_frequencies.values():
        total_terms += sum(frequencies.values())

    average_terms = 0.0
    if document_count > 0:
        average_terms = total_terms / document_count

    print("Collection statistics:")
    print("Document:", document_count)
    print("Total terms:", total_terms)
    print("Unique indexed terms:", len(index))
    print(f"Average terms per document: {average_terms:.2f}")


def read_top_k():
    while True:
        raw_value = input("How many results would you like to see?")
        try:
            top_k = int(raw_value)
        except ValueError:
            print("Please enter a whole number.")
        else:
            if top_k > 0:
                return top_k
            print("Please enter a number greater than 0.")


project_dir = Path(__file__).resolve().parent
folder_input = input("Enter a document folder (press Enter for data/sample):").strip()
if folder_input:
    document_dir = project_dir / Path(folder_input).expanduser()
else:
    document_dir = project_dir / "data" / "sample"
print(f"Document folder: {document_dir}")
try:
    documents, read_errors = load_document(document_dir)
except (FileNotFoundError, NotADirectoryError) as error:
    print(f"Could not load documents: {error}")
else:
    print("Documents loaded:", len(documents))
    for file_name, message in read_errors.items():
        print(f"Skipped {file_name}: {message}")
    if not documents and not read_errors:
        print("No .txt documents found in the folder.")
    document_frequencies = {}
    for document_name, text in documents.items():
        terms = tokenize(text)
        frequency = count_term_frequency(terms)
        document_frequencies[document_name] = frequency


    build_started = perf_counter()
    index = build_inverted_index(document_frequencies)
    build_ms = (perf_counter() - build_started) * 1000
    print(f"Index build time: {build_ms:.3f} ms")
    print("Inverted index:", len(index))

    last_results = []

    while True:
        query = input("Enter a query, :open <file name>, :save, :stats, or :quit: ")
        if query.strip().lower() == ":quit":
            print("Goodbye!")
            break

        if query.strip().lower() == ":stats":
            print_collection_stats(document_frequencies, index)
            continue

        if query.strip().lower() == ":benchmark":
            if documents:
                query_file = input(
                    "Query file (press Enter for data/benchmark_queries.txt):"
                ).strip()
                if query_file:
                    query_path = project_dir / Path(query_file).expanduser()
                else:
                    query_path = project_dir / "data" / "benchmark_queries.txt"
                run_benchmark(documents, index, query_path)
            else:
                print("Load at least one document before running the benchmark.")
            continue

        command_parts = query.split(maxsplit=1)
        if command_parts and command_parts[0].lower() == ":open":
            if len(command_parts) == 1:
                print("Usage: :open <file name>")
                continue
            document_name = command_parts[1].strip()
            if document_name in documents:
                print(f"Document: {document_name}")
                print(documents[document_name])
            else:
                print(f"Document not found: {document_name}")
            continue

        if query.strip().lower() == ":save":
            if not last_results:
                print("No results to save.")
                continue
            output_path = project_dir / "search_results.csv"
            try:
                save_results(output_path, last_results)
            except FileExistsError:
                print(f"File already exists: {output_path}")
            except OSError as error:
                print(f"Could not save results: {error}")
            else:
                print(f"Results saved to: {output_path}")
            continue
        query_terms = tokenize(query)

        if not query_terms:
            print("Please enter at least one search term.")
        else:
            index_started = perf_counter()
            scores = score_documents(index, query_terms)
            ranked_documents = rank_documents(scores)
            index_ms = (perf_counter() - index_started) * 1000

            # scan_started = perf_counter()
            # scan_scores = score_documents_by_scan(documents, query_terms)
            # scan_ranked_documents = rank_documents(scan_scores)
            # scan_ms = (perf_counter() - scan_started) * 1000

            last_results = ranked_documents

            print(f"Index time: {index_ms:.3f} ms")
            # print(f"Linear scan time: {scan_ms:.3f} ms")
            # print(f"Scan agrees with index:", scan_ranked_documents == ranked_documents)

            if not ranked_documents:
                print("No matching documents found.")
            else:
                top_k = read_top_k()
                visible_documents = ranked_documents[:top_k]
                print(
                    f"showing {len(visible_documents)} of "
                    f"{len(ranked_documents)} matching documents."
                )
                print("Ranked  results:")
                for rank, result in enumerate(visible_documents, start=1):
                    document_name, score = result
                    print(f"{rank}. {document_name}: {score}")
