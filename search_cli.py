# Title: Search Commands and Input Handling
# Author: Chaohui He
# Last Modified By: Chaohui He

from pathlib import Path
from time import perf_counter

from benchmark import run_benchmark
from document_loader import load_document
from result_export import save_results
from search import (
    build_idf_weights,
    rank_documents,
    score_documents,
    score_phrase_documents,
)
from text_processing import split_words, tokenize


def input_path(project_dir, value):
    """Accept pasted paths, including Finder paths with escaped spaces."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1]
    if not value or "\x00" in value:
        raise ValueError("Please enter a valid path.")
    return project_dir / Path(value.replace(r"\ ", " ")).expanduser()


def print_collection_stats(document_count, total_terms, index):
    average_terms = 0.0
    if document_count > 0:
        average_terms = total_terms / document_count

    print("Collection statistics:")
    print("Documents:", document_count)
    print("Total terms:", total_terms)
    print("Unique indexed terms:", len(index))
    print(f"Average terms per document: {average_terms:.2f}")


def read_top_k():
    while True:
        raw_value = input("How many results would you like to see? (Enter for 5): ")
        try:
            top_k = int(raw_value.strip() or "5")
        except ValueError:
            print("Please enter a whole number.")
        else:
            if top_k > 0:
                return top_k
            print("Please enter a number greater than 0.")


def load_collection(project_dir):

    default = "data/20_newsgroups"
    if not (project_dir / default).is_dir():
        default = "data/sample"
    if not (project_dir / default).is_dir():
        default = ""

    while True:
        prompt = "Enter a document folder"
        if default:
            prompt += f" (Enter for {default})"
        folder_input = input(prompt + ": ").strip()
        folder_input = folder_input or default
        try:
            document_dir = input_path(project_dir, folder_input)
            load_started = perf_counter()
            documents, read_errors = load_document(document_dir)
        except (OSError, RuntimeError, ValueError) as error:
            print(f"Could not load documents: {error}")
            continue

        load_ms = (perf_counter() - load_started) * 1000
        for file_name, message in read_errors.items():
            print(f"Skipped {file_name}: {message}")
        if not documents:
            print("No readable documents found. Please choose another folder.")
            continue
        print(f"Document folder: {document_dir}")
        print("Documents loaded:", len(documents))
        return documents, load_ms


def run_search_loop(project_dir, documents, total_terms, index):

    last_results = []

    ranking_mode = "tf"
    idf_weights = None

    while True:
        query = input("\nSearch (:help for commands) > ").strip()
        command = query.lower()

        if command == ":help":
            print("Type two or more words to search for an exact phrase.")
            print(":terms <query>     Search for individual terms")
            print(":stats             Show collection statistics")
            print(":open <file name>  View a document")
            print(":save              Save the latest ranked results")
            print(":benchmark         Compare indexed and linear search using TF")
            print(":quit              Exit the program")
            print(":rank tf|tf-idf    Select the term ranking method")
            continue

        if command == ":quit":
            print("Goodbye!")
            break

        if command == ":stats":
            print_collection_stats(len(documents), total_terms, index)
            continue

        if command == ":benchmark":
            default = "data/newsgroups_queries.txt"
            query_file = input(f"Query file (Enter for {default}): ").strip()
            try:
                query_path = input_path(project_dir, query_file or default)
            except (RuntimeError, ValueError, OSError) as error:
                print(f"Invalid benchmark query path: {error}")
            else:
                run_benchmark(documents, index, query_path)
            continue

        command_parts = query.split(maxsplit=1)
        if command_parts and command_parts[0].lower() == ":rank":
            if len(command_parts) == 1:
                print(f"Current ranking mode: {ranking_mode.upper()}")
                print("Usage: :rank tf or :rank tf-idf")
                continue

            requested_mode = command_parts[1].strip().lower()
            if requested_mode not in {"tf", "tf-idf"}:
                print("Usage: :rank tf or :rank tf-idf")
                continue

            if requested_mode == "tf-idf" and idf_weights is None:
                idf_weights = build_idf_weights(index, len(documents))

            ranking_mode = requested_mode
            print(f"Ranking mode: {ranking_mode.upper()}")
            continue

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

        if command == ":save":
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

        use_term_search = False
        if command_parts and command_parts[0].lower() == ":terms":
            if len(command_parts) == 1:
                print("Usage: :terms <query>")
                continue
            query = command_parts[1]
            use_term_search = True
        elif query.startswith(":"):
            print("Unknown command. Type :help for a list of commands.")
            continue

        phrase_words = split_words(query)
        phrase_search = len(phrase_words) > 1 and not use_term_search
        query_terms = [] if phrase_search else tokenize(query)

        if not phrase_search and not query_terms:
            print("Please enter at least one search term.")
            continue

        search_started = perf_counter()
        if phrase_search:
            scores = score_phrase_documents(documents, index, phrase_words)
            result_mode = "PHRASE"
        else:
            active_weights = idf_weights if ranking_mode == "tf-idf" else None
            scores = score_documents(index, query_terms, active_weights)
            result_mode = ranking_mode.upper()

        ranked_documents = rank_documents(scores)
        search_ms = (perf_counter() - search_started) * 1000
        last_results = ranked_documents

        print(f"Query: {query}")
        print(f"Ranking mode: {result_mode}")
        print(f"Search time: {search_ms:.3f} ms")

        if not ranked_documents:
            print("No matching documents found.")
            continue

        top_k = read_top_k()
        visible_documents = ranked_documents[:top_k]
        print(
            f"Showing {len(visible_documents)} of "
            f"{len(ranked_documents)} matching documents."
        )
        print("Ranked results (document ID and score):")
        for rank, result in enumerate(visible_documents, start=1):
            document_name, score = result
            score_text = f"{score:.3f}" if result_mode == "TF-IDF" else str(score)
            print(f"{rank}. {document_name}: {score_text}")
