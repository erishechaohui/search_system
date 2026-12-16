# Title: CSV Result Export
# Author: Chaohui He
# Last Modified By: Chaohui He

import csv


def save_results(output_path, ranked_documents):
    with output_path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Rank", "Document Name", "Score"])
        for rank, result in enumerate(ranked_documents, start=1):
            document_name, score = result
            writer.writerow([rank, document_name, score])
