# Document Search System

## Project Goal

Build a document search system using Python and the Python Standard Library.
The system will load English text documents, build an inverted index,
accept search queries, and return ranked results.

## Development Environment

- Editor: Visual Studio Code
- Python version: 3.9.6
- Virtual environment: .venv

## Functional Acceptance Checklist

- [ ] Load multiple .txt files from a selected folder and uniquely identify each document.
- [ ] Apply consistent case, punctuation, and whitespace processing to documents and queries.
- [ ] Report document count, total terms, unique terms, and average document length.
- [ ] Build an inverted index containing document IDs and term frequencies.
- [ ] Search the index without rereading every original document for each query.
- [ ] Support single-term and multi-term queries, matching at least one query term.
- [ ] Calculate scores using a documented formula and sort results by descending score.
- [ ] Apply a consistent ordering rule when scores are equal.
- [ ] Support configurable top-K results and display match count and query time.
- [ ] Allow users to view the original text of a retrieved document.
- [ ] Export search results or statistics to a text or CSV file.
- [ ] Handle invalid paths, empty or unreadable files, empty queries, and invalid user input.
- [ ] Clearly indicate when no documents match a query.

## Testing and Evaluation Checklist

- [ ] Check term frequencies, index entries, and rankings using small, manually calculated examples.
- [ ] Test normal inputs, boundary cases, and invalid inputs.
- [ ] Compare linear scanning and inverted-index search under consistent conditions.
- [ ] Save actual measurements and discuss the results and limitations.
- [ ] Evaluate the final system using the prescribed datasets and final benchmark.

## Completed Setup

- [x] Create the project folder.
- [x] Create and activate the virtual environment.
- [x] Select the project interpreter in VS Code.
- [x] Run main.py and verify the Python interpreter path.

## Text Processing Tests

| Test ID | Purpose | Result |
|---|---|---|
| TP01 | Handle mixed case, punctuation, and hyphens | Passed |
| TP02 | Preserve repeated terms | Passed |
| TP03 | Handle spaces, tabs, and newlines | Passed |
| TP04 | Handle an empty string | Passed |
| TP05 | Handle punctuation-only input | Passed |
| TP06 | Preserve letters and digits | Passed |

## File Reading Tests

| Test ID | File | Expected total terms | Expected unique terms | Result |
|---|---|---|---|---|
| FR01 | doc01.txt | 5 | 4 | Passed |
| FR02 | doc02.txt | 6 | 5 | Passed |
| FR03 | doc03.txt | 4 | 4 | Passed |

## 20 Newsgroups Performance Experiment

- Dataset: Instructor-provided 20 Newsgroups corpus.
- Queries: `data/newsgroups_queries.txt` (5 queries, 3 repeats each).
- Correctness: Both methods returned identical rankings for all five queries.
- Mean indexed-query time: 0.689 ms.
- Mean linear-scan query time: 1800.499 ms.
- Timing scope: Scoring and ranking with prepared query terms. Document
  loading and index construction were outside the query timing.
- Index construction from prepared term frequencies:856.653ms

## Cranfield Retrieval Quality Evaluation

- Dataset: Cranfield, 1,400 documents and 225 queries.
- Relevance rule: Grades 1–4 were treated as relevant.
- Mean Precision@5: 0.1689.
- Mean Recall@10: 0.2123.
- Mean Reciprocal Rank: 0.3624.
- To reproduce: Run `.venv/bin/python evaluate_cranfield.py` after
  preparing the document files with `prepare_cranfield.py`.