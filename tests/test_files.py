# Title: File Handling Tests
# Author: Chaohui He
# Last Modified By: Chaohui He

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from document_loader import load_document
from result_export import save_results


class FileTests(unittest.TestCase):
    def test_same_filename_in_different_folders(self):
        with TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / "a").mkdir()
            (folder / "b").mkdir()
            (folder / "a" / "same.txt").write_text("Solar energy", encoding="utf-8")
            (folder / "b" / "same.txt").write_text("Wind energy", encoding="utf-8")
            documents, errors = load_document(folder)

        self.assertEqual(
            documents,
            {"a/same.txt": "Solar energy", "b/same.txt": "Wind energy"},
        )
        self.assertEqual(errors, {})

    def test_empty_document_is_loaded_and_invalid_utf8_is_skipped(self):
        with TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / "empty.txt").write_text("", encoding="utf-8")
            (folder / "invalid.txt").write_bytes(b"\xff")
            documents, errors = load_document(folder)

        self.assertEqual(documents, {"empty.txt": ""})
        self.assertIn("invalid.txt", errors)

    def test_csv_contains_expected_rows(self):
        with TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "results.csv"
            save_results(output_path, [("solar,wind.txt", 3), ("energy.txt", 1)])

            with output_path.open(encoding="utf-8", newline="") as output_file:
                rows = list(csv.reader(output_file))

        self.assertEqual(
            rows,
            [
                ["Rank", "Document Name", "Score"],
                ["1", "solar,wind.txt", "3"],
                ["2", "energy.txt", "1"],
            ],
        )

    def test_csv_does_not_overwrite_existing_file(self):
        with TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "results.csv"
            save_results(output_path, [("solar.txt", 3)])
            original_data = output_path.read_bytes()

            with self.assertRaises(FileExistsError):
                save_results(output_path, [("energy.txt", 1)])

            self.assertEqual(output_path.read_bytes(), original_data)

    def test_numeric_html_and_hidden_files(self):
        with TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / "123").write_bytes(b"caf\xe9")
            (folder / "a.HTML").write_text("<p>New</p><script>skip</script>York")
            (folder / ".hidden").mkdir()
            (folder / ".hidden" / "private.txt").write_text("ignored")
            (folder / "other.pdf").write_bytes(b"unsupported")
            documents, errors = load_document(folder)
        self.assertEqual(documents, {"123": "café", "a.HTML": "New York"})
        self.assertIn("other.pdf", errors)

    def test_bad_html_does_not_stop_loading(self):
        with TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / "bad.html").write_text("<![bad[]]>")
            (folder / "valid.txt").write_text("text")
            documents, _ = load_document(folder)
        self.assertEqual(documents["valid.txt"], "text")

    def test_read_permission_error_is_reported(self):
        with TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / "restricted.txt").touch()
            with patch.object(Path, "read_text", side_effect=PermissionError("denied")):
                documents, errors = load_document(folder)
        self.assertEqual(documents, {})
        self.assertIn("denied", errors["restricted.txt"])
