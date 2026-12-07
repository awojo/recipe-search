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
