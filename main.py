# Title: Document Search System
# Author: Chaohui He
# Last Modified By: Chaohui He

from pathlib import Path
from time import perf_counter

from inverted_index import build_inverted_index
from search_cli import load_collection, run_search_loop
from text_processing import count_collection_term_frequencies

if __name__ == "__main__":
    try:
        project_dir = Path(__file__).resolve().parent
        documents, load_ms = load_collection(project_dir)
        processing_started = perf_counter()
        document_frequencies = count_collection_term_frequencies(documents)

        build_started = perf_counter()
        index = build_inverted_index(document_frequencies)
        index_ready = perf_counter()

        build_ms = (index_ready - build_started) * 1000
        total_terms = sum(
            sum(counts.values()) for counts in document_frequencies.values()
        )
        del document_frequencies  # The index now holds the counts needed for searches.
        preparation_ms = load_ms + (perf_counter() - processing_started) * 1000

        print(f"Document load time: {load_ms:.3f} ms")
        print(f"Index build time: {build_ms:.3f} ms")
        print(f"Total preparation time: {preparation_ms:.3f} ms")
        print("Indexed terms:", len(index))
        print("Multiple words search for a phrase. Use :terms for individual words.")

        run_search_loop(project_dir, documents, total_terms, index)
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
