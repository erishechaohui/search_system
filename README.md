# Document Search System

A Python command-line search system that builds an inverted index and ranks
English documents using phrase frequency, term frequency (TF), or TF-IDF.
It uses the Python standard library and was tested with Python 3.9.6.

## Quick Start

From the project directory, run `python3 main.py`. If you created a virtual
environment at `.venv` on macOS, you can use `./.venv/bin/python main.py`.

Press Enter at the folder prompt to use `data/sample`, or enter the path to
another document folder. The loader searches subfolders and uses relative
paths as document IDs. It supports UTF-8 `.txt`, `.html`, and `.htm` files.
It also accepts numeric filenames without extensions, as used in
20 Newsgroups, and falls back to Latin-1 for those files when UTF-8 decoding
fails.

With the three sample files included in the repository, search for
`solar energy` to find that phrase once in `doc001.txt`. For a term search,
enter `:terms solar energy` and request two results. In TF mode,
`doc001.txt` scores 3 and `doc002.txt` scores 1.

| Command | Action |
|---|---|
| `:help` | Show available commands |
| `:stats` | Show collection statistics |
| `:open <document ID>` | View the loaded text of a document |
| `:terms <query>` | Search for the individual query words |
| `:rank` | Show the current ranking mode for term searches |
| `:rank tf` / `:rank tf-idf` | Select the ranking method for term searches |
| `:save` | Export the latest complete ranking to `search_results.csv` |
| `:benchmark` | Compare indexed and linear search using TF |
| `:quit` | Exit the program |

## Search and Ranking

Queries with two or more words search for a phrase by default. The words
must occur consecutively, in order, with whitespace between them. Phrase
matching ignores case and preserves stop words. Each occurrence adds one
point to the score. The system uses the index to select candidates when the
phrase contains an indexed term.

Single-word queries and the `:terms` command use term search. Documents and
queries are lowercased, split into sequences of ASCII letters and digits,
and filtered using the same English stop-word set. The inverted index
maps terms to document IDs and their frequencies. A document matches a
term query when it contains at least one query term.

- **TF** sums the frequencies of the distinct query terms in each document.
- **TF-IDF** multiplies each term frequency by
  `ln((N + 1) / (df + 1)) + 1` before summing. `N` is the number of documents
  and `df` is the number of documents containing the term.

Results are sorted by descending score, with ties broken by ascending
document ID. The selected top K limits the display. CSV export includes the
full ranking and preserves any existing output file.

## Automated Tests

```bash
python3 -m unittest discover -s tests -v
```

The 14 tests cover normalization, index entries, scoring and ties, repeated
query terms, queries with no matches, TF-IDF weighting, exact phrase
matching, file loading, and CSV export.

## 20 Newsgroups Performance Experiment

Start `main.py` and enter the extracted `20_newsgroups` folder supplied by
the instructor. Enter `:benchmark`, then `data/newsgroups_queries.txt`.

The run loaded 19,997 documents and indexed 203,893 distinct terms. Each
method ran five queries three times. Both methods returned identical rankings
for all five queries.

| Measurement | Time (ms) |
|---|---:|
| Document load | 2629.515 |
| Index construction from prepared term frequencies | 900.954 |
| Total preparation including loading, tokenization, counting, and indexing | 5393.036 |
| Mean indexed query | 0.698 |
| Mean linear-scan query | 1805.202 |

Measurements were taken with Python 3.9.6 on an Apple M1 Pro. Query timings
use prepared query terms and include scoring and ranking. The linear scan
tokenizes the loaded document text for each query. The inverted index reuses
term frequencies computed during preparation.

## Cranfield Retrieval Quality Evaluation

Extract the Cranfield archive and place `cran.all.1400`, `cran.qry`, and
`cranqrel` in `data/cranfield_raw/`. [University of Glasgow Cranfield collection](https://ir.dcs.gla.ac.uk/resources/test_collections/cran/)

On the first run, prepare the documents and run the evaluation:

```bash
python3 prepare_cranfield.py
python3 evaluate_cranfield.py
```

If `data/cranfield_docs/` has already been prepared, run the evaluation
command directly.

The experiment used 1,400 documents and 225 queries. Relevance grades 1–4
were treated as relevant.

| Ranking | Mean Precision@5 | Mean Recall@10 | MRR |
|---|---:|---:|---:|
| TF | 0.1689 | 0.2123 | 0.3624 |
| TF-IDF | 0.2018 | 0.2639 | 0.4279 |

TF-IDF improved all three measured retrieval metrics on Cranfield.
