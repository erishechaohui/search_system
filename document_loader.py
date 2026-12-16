# Title: Document Loader
# Author: Chaohui He
# Last Modified By: Chaohui He

from html_text import read_html_text


def read_numbered_text(document_path):
    data = document_path.read_bytes()
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def load_document(folder):
    if not folder.exists():
        raise FileNotFoundError(f"Path does not exist: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Expected a folder: {folder}")
    documents = {}
    read_error = {}

    for document_path in sorted(folder.rglob("*")):
        relative_path = document_path.relative_to(folder)
        if any(part.startswith(".") for part in relative_path.parts):
            continue
        document_id = relative_path.as_posix()

        try:
            if document_path.is_symlink() or not document_path.is_file():
                continue
        except OSError as error:
            read_error[document_id] = str(error)
            continue

        suffix = document_path.suffix.lower()
        is_txt = suffix == ".txt"
        is_numbered_text = document_path.name.isdigit()
        is_html = suffix in {".html", ".htm"}

        if not (is_txt or is_numbered_text or is_html):
            read_error[document_id] = "Unsupported file type"
            continue

        try:
            if is_numbered_text:
                text = read_numbered_text(document_path)
            elif is_html:
                text = read_html_text(document_path)
            else:
                text = document_path.read_text(encoding="utf-8")
        except (OSError, ValueError) as error:
            read_error[document_id] = str(error)
        else:
            documents[document_id] = text

    return documents, read_error
