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
    output_dir.mkdir()

    empty_count = 0
    for document_id, lines in documents.items():
        if not lines:
            empty_count += 1

        output_path = output_dir / f"{document_id}.txt"
        with output_path.open("x", encoding="utf-8") as file:
            file.write("\n".join(lines))

    print("Documents written:", len(documents))
    print("Empty documents:", empty_count)


if __name__ == "__main__":
    main()