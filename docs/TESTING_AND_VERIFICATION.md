# Testing and Verification

## Verified Results as of December 7, 2026

| Verification | Result |
|---|---|
| Evaluation unit tests | 17 passed |
| Search engine and integration unit tests | 28 passed |
| Total unit tests | 45 passed |
| Dataset fingerprint | 52539e807936 |
| Corpus size | 10,000 |
| Evaluation queries | 30 |
| Experimental configurations | 6 |
| Retrieval entries | 1,800 |
| Unique relevance judgments | 613 |
| Relevant judged pairs | 151 |
| Irrelevant judged pairs | 462 |
| Missing judgments | 0 |
| Extra judgments | 0 |
| Duplicate judgment pairs | 0 |
| Individual query evaluation records | 180 |
| Aggregate metric consistency checks | 18 passed |
| Experimental graphs generated | 6 |
| Git whitespace validation | Passed |

## Known Limitations

- Relevance judgments are limited to the pooled results.
- Initial model judgments may contain errors.
- Statistical significance was not tested.
- Ingredient exclusions are not explicitly enforced.
- Graph generation was verified, but visual inspection
  remains a separate verification task.

## Reproduction

See docs/evaluation_guide.md for execution instructions.

## Web Application

Application verification results will be added
after implementation.

## Web application verification

December 7, 2026

Original automated tests: 45 passed.
Additional application tests: 12 passed.
Total: 57 passed.

Verified:

- Homepage and static asset delivery.
- Application health and configuration availability.
- Invalid request handling.
- BM25 retrieval over 10,000 recipes.
- Experimental configuration comparison.
- Evaluation data for 30 queries and six configurations.
- Q5 individual metric accuracy.
- Binary relevance labels and relevant recipe counts.
- Browser navigation and recipe detail dialogs.
- Interactive metric charts.
- Automatic refresh when search settings change.
- Configuration naming and retrieval score explanations.
- Execution time formatting and heading typography.

The initial application test run completed in 9.850 seconds.
Two static file response cleanup warnings were identified
and addressed in the test implementation.
