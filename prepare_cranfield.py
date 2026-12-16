# Title: Cranfield Document Preparation
# Author: Chaohui He
# Last Modified By: Chaohui He

from pathlib import Path


def parse_cranfield_documents(source_path):
    documents = {}
    document_id = None
    section = ""

    for raw_line in source_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if line.startswith(".I "):
            document_id = line.split()[1]
            documents[document_id] = []
            section = ""
        elif line in {".T", ".A", ".B", ".W"}:
            section = line
        elif document_id is not None and section == ".W" and line:
            documents[document_id].append(line)

    return documents


def main():
    project_dir = Path(__file__).resolve().parent
    source_path = project_dir / "data" / "cranfield_raw" / "cran.all.1400"
    output_dir = project_dir / "data" / "cranfield_docs"

    documents = parse_cranfield_documents(source_path)
    if set(documents) != {str(i) for i in range(1, 1401)}:
        raise ValueError("Expected the 1,400 numbered Cranfield documents.")
    output_dir.mkdir(exist_ok=True)
    written = 0

    empty_count = 0
    for document_id, lines in documents.items():
        if not lines:
            empty_count += 1

        output_path = output_dir / f"{document_id}.txt"
        if output_path.exists():
            if output_path.read_text(encoding="utf-8") != "\n".join(lines):
                raise ValueError(f"Existing document differs: {output_path}")
            continue
        with output_path.open("x", encoding="utf-8") as file:
            file.write("\n".join(lines))

        written += 1

    print("Documents written:", written)
    print("Empty documents:", empty_count)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Cranfield data error: {error}") from error
