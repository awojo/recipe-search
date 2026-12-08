# Individual Contributions

Name: Andrew Wojciechowski
Team: The Search Party

## Dataset Preparation

- Implemented reproducible reservoir sampling of
  10,000 recipes from the RecipeNLG dataset.
- Preserved original recipe identifiers.
- Used a fixed random seed to ensure consistent
  samples across team members and experiments.

## Text Processing

- Implemented text normalization, including lowercase
  conversion, accent removal and apostrophe normalization.
- Implemented whitespace and regex tokenization.
- Integrated optional stopword removal using the
  198-word NLTK English stopword list.
- Integrated NLTK Porter stemming.
- Applied consistent preprocessing to documents
  and search queries.

## Retrieval System Architecture

- Designed and implemented the Python recipe search engine.
- Implemented an inverted index containing recipe
  identifiers and term frequencies.
- Indexed recipe titles, ingredients and cooking directions.
- Applied triple weighting to recipe titles.
- Implemented document length and vector normalization.
- Implemented deterministic ordering for tied scores.

## Ranking Methods

- Implemented logarithmic term frequency weighting
  and cosine similarity.
- Implemented TF-IDF ranking.
- Implemented Okapi BM25 with term frequency saturation
  and document length normalization.
- Added BM25 as experimental configuration E06.
- Investigated title weighting, direction indexing
  and term frequency scaling using development queries
  separate from the final evaluation set.

## Experiment Integration

- Developed the command-line recipe search program.
- Implemented the experimental ranking generation utility.
- Generated ranking files in the shared evaluation format.
- Developed the pooled judging sheet generation utility.
- Established the retrieval components used by the team's
  final six-configuration experimental evaluation.

## Testing and Verification

- Developed 28 automated tests covering preprocessing,
  retrieval, ranking, sampling and experiment utilities.
- Verified all 28 tests passed.
- Compared ranking scores with an independent implementation
  using scikit-learn and NumPy.
- Verified numerical differences below 1e-14.

## Documentation

- Documented system architecture and implementation.
- Documented ranking formulas and design decisions.
- Prepared search engine execution instructions.
- Documented retrieval limitations.
- Prepared presentation content covering the system,
  preprocessing and ranking methods.

## Development Tools

Python, NLTK, NumPy, scikit-learn, Git, GitHub and unittest.

## AI Assistance

Claude Code assisted with implementation, test development,
and documentation at my direction.
