# Title: Command Line Tests
# Author: Chaohui He
# Last Modified By: Chaohui He

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from inverted_index import build_inverted_index
from search_cli import input_path, load_collection, read_top_k, run_search_loop
from text_processing import count_collection_term_frequencies


class CommandTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.documents = {
            "one.txt": "New York City. New York. New.",
            "two.txt": "New and York City.",
        }
        self.index = build_inverted_index(
            count_collection_term_frequencies(self.documents)
        )

    def session(self, *commands):
        output = io.StringIO()
        with (
            patch("builtins.input", side_effect=[*commands, ":quit"]),
            redirect_stdout(output),
        ):
            run_search_loop(self.root, self.documents, 9, self.index)
        return output.getvalue()

    def test_phrase_and_term_modes(self):
        output = self.session(
            '"NEW    York"', "1", "new york city", "1", ":terms new york", "2"
        )
        self.assertIn("1. one.txt: 2", output)
        self.assertIn("1. one.txt: 1", output)
        self.assertIn("1. one.txt: 5", output)
        self.assertIn("2. two.txt: 2", output)
        self.assertEqual(output.count("Ranking mode: PHRASE"), 2)

    def test_phrase_independent_of_term_ranking(self):
        output = self.session(":rank tf-idf", "new york", "1", "new", "1", ":rank tf")
        self.assertIn("1. one.txt: 2", output)
        self.assertIn("1. one.txt: 3.000", output)

    def test_empty_stop_words_and_unknown_commands(self):
        output = self.session(
            "", "   ", "!!!", "the", "中文", "😀", ":bad", ":terms", ":rank bad"
        )
        self.assertEqual(output.count("Please enter at least one"), 6)
        self.assertIn("Unknown command", output)
        self.assertIn("Usage: :terms", output)
        self.assertIn("Usage: :rank", output)

    def test_invalid_top_k_then_default(self):
        with (
            patch("builtins.input", side_effect=["0", "-1", "1.5", "abc", ""]),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(read_top_k(), 5)

    def test_no_matches_clear_saved_ranking(self):
        output = self.session(":save", "new", "1", "missing", ":save")
        self.assertEqual(output.count("No results to save"), 2)
        self.assertFalse((self.root / "search_results.csv").exists())

    def test_export_all_even_when_display_limited(self):
        output = self.session("new", "1", ":save", ":save")
        self.assertIn("File already exists", output)
        self.assertIn("2,two.txt,1", (self.root / "search_results.csv").read_text())

    def test_stats_and_open(self):
        output = self.session(":stats", ":open one.txt", ":open missing", ":help")
        self.assertIn("Total terms: 9", output)
        self.assertIn(self.documents["one.txt"], output)
        self.assertIn("Document not found", output)
        self.assertIn(":benchmark", output)

    def test_path_formats(self):
        for value in ['"test folder"', "'test folder'", r"test\ folder", "test folder"]:
            self.assertEqual(input_path(self.root, value), self.root / "test folder")
        with self.assertRaises(ValueError):
            input_path(self.root, "a\x00b")

    def test_invalid_and_empty_folders_retry(self):
        (self.root / "empty").mkdir()
        folder = self.root / "测试 folder"
        folder.mkdir()
        (folder / "test.txt").write_text("success", encoding="utf-8")
        paths = ["missing", "empty", "测试 folder/test.txt", f'"{folder}"']
        with patch("builtins.input", side_effect=paths), redirect_stdout(io.StringIO()):
            documents, _ = load_collection(self.root)
        self.assertEqual(documents, {"test.txt": "success"})

    def test_invalid_benchmark_returns_to_search(self):
        output = self.session(
            ":benchmark",
            "~comp4147_nonexistent_user",
            ":benchmark",
            "missing",
            "new",
            "999999999",
        )
        self.assertIn("Invalid benchmark query path", output)
        self.assertIn("Could not read benchmark queries", output)
        self.assertIn("Showing 2 of 2", output)

    def test_benchmark_empty_invalid_and_repeated(self):
        (self.root / "empty.txt").write_text("the\n!!!\n")
        (self.root / "bad.txt").write_bytes(b"\xff")
        (self.root / "queries.txt").write_text("new york\ncity\n")
        output = self.session(
            ":benchmark",
            "empty.txt",
            ":benchmark",
            "bad.txt",
            ":benchmark",
            "queries.txt",
            ":benchmark",
            "queries.txt",
        )
        self.assertIn("No valid benchmark queries", output)
        self.assertIn("Could not read benchmark queries", output)
        self.assertEqual(output.count("Rankings match for all queries."), 2)
        self.assertEqual(output.count("Queries per method: 6"), 2)

    def test_case_numeric_and_long_queries(self):
        output = self.session("nEw", "1", "NEW", "1", "1993", "a" * 10000)
        self.assertEqual(output.count("1. one.txt: 3"), 2)
        self.assertEqual(output.count("No matching documents found."), 2)
