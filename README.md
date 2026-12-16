<!--
Title: Document Search System
Author: Chaohui He
Last Modified By: Chaohui He
-->

# Document Search System

A Python command-line search system that builds an inverted index and ranks
English documents using phrase frequency, term frequency (TF), or TF-IDF.
It uses the Python standard library and was tested with Python 3.9.6.

## Quick Start

From the project directory, run `python3 main.py`. If you created a virtual
environment at `.venv` on macOS, you can use `./.venv/bin/python main.py`.

1. Extract the instructor's 20 Newsgroups archive, including the inner
   `20_newsgroups.tar.gz` if present. The same collection is available from
   [UCI](https://archive.ics.uci.edu/dataset/113/twenty+newsgroups).
2. At the folder prompt, paste the path of the extracted `20_newsgroups`
   directory or any folder of English documents. Relative paths are resolved
   from the project directory. Quoted paths and spaces are supported.
   Enter selects `data/20_newsgroups` or, if present instead, `data/sample`.
   Datasets are local and are not bundled with the repository.
3. Type `new york`, then press Enter to see the top five results. Compare with
   `:terms new york` to search for either word. Use `:quit` to exit.

The loader reads subfolders and uses relative paths as document IDs. It
skips hidden paths and symbolic links. It accepts UTF-8 text, HTML
(`.txt`, `.html`, `.htm`) and numeric filenames without extensions.
Numeric files fall back to Latin-1 if UTF-8 decoding fails. An empty or
unreadable folder prompts for another path.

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
phrase contains an indexed term. It starts with the rarest indexed word and
checks that the other indexed words are present before examining the text.
Phrases with only stop words require scanning the entire collection.

Query punctuation separates words. In a document, spaces, tabs and line
breaks can connect phrase words, but punctuation and intervening words
cannot. For example, `New York City` matches `new york`, while `New-York`
and `New and York` do not. Overlapping occurrences count separately.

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

The 31 tests cover normalization, index entries, scoring and ties, repeated
query terms, queries with no matches, TF-IDF weighting, exact phrase
matching, file loading, CLI validation, benchmark input and CSV export.
See [test output](evidence/automated_tests.txt). Tests use temporary fixtures
and do not require the full datasets.

## 20 Newsgroups Performance Experiment

Start `main.py` and enter the extracted `20_newsgroups` folder supplied by
the instructor. Enter `:benchmark`, then `data/newsgroups_queries.txt`.

The run loaded 19,997 documents and indexed 203,893 distinct terms. Each
method ran five queries three times. Both methods returned identical rankings
for all five queries. The benchmark uses TF term queries regardless of the
interactive ranking mode. Phrase timings are separate.

[Full run and sample output](evidence/20_newsgroups_run.txt)

| Input | Matching documents | Highest score |
|---|---:|---:|
| `new york` | 559 | 17 |
| `new york city` | 47 | 3 |
| `:terms new york` | 3,921 | 80 |

| Measurement | Time (ms) |
|---|---:|
| Document load | 3058.242 |
| Index construction from prepared term frequencies | 1041.654 |
| Total preparation including loading, tokenization, counting, and indexing | 6060.107 |
| Mean indexed query | 0.714 |
| Mean linear-scan query | 1814.117 |

Measurements were taken with Python 3.9.6 on an Apple M1 Pro. Query timings
use prepared query terms and include scoring and ranking. The linear scan
tokenizes the loaded document text for each query. The inverted index reuses
term frequencies computed during preparation. Preparation includes counting
terms for statistics and releasing the per-document frequency dictionaries.
Times vary across runs and machines.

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

Preparation extracts the .W sections and checks existing files before reuse.
Two records have empty .W sections. They remain in the collection.
[Evaluation output](evidence/cranfield_evaluation.txt)

The experiment used 1,400 documents and 225 queries. Relevance grades 1–4
were treated as relevant.

| Ranking | Mean Precision@5 | Mean Recall@10 | MRR |
|---|---:|---:|---:|
| TF | 0.1689 | 0.2123 | 0.3624 |
| TF-IDF | 0.2018 | 0.2639 | 0.4279 |

TF-IDF improved all three measured retrieval metrics on Cranfield.
