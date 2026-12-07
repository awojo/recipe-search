# Individual Contributions

**Aayush Guragain**

The Search Party

## Evaluation Framework

- Implemented precision, DCG, nDCG, reciprocal rank,
  and mean reciprocal rank calculations.
- Developed CSV loaders for queries, relevance
  judgments, and ranked retrieval results.
- Implemented automated individual query evaluation
  and aggregate experimental comparisons.
- Developed 17 unit tests for the evaluation framework.

## Integration and Verification

- Integrated the evaluation framework with Andrew's
  recipe search engine.
- Reproduced the fixed 10,000-recipe dataset sample.
- Verified the shared dataset fingerprint.
- Successfully ran all 45 existing project unit tests.
- Tested ranking generation, judging sheet generation,
  evaluation, and visualization.
- Compared preliminary judging workloads at different
  retrieval cutoffs.

## Final Experimental Evaluation

- Generated rankings for all six configurations
  using the final 30-query evaluation set.
- Verified all 1,800 retrieval entries against
  the 613 unique relevance judgments.
- Confirmed that no judgments were missing or duplicated.
- Calculated P@10, nDCG@10, and MRR@10.
- Generated 180 individual query evaluation records.
- Independently recalculated and verified all 18
  aggregate metric values from individual query results.

## Experimental Analysis

- Compared BM25 with the TF-IDF baseline.
- Analyzed tokenization, stemming, and stopword removal.
- Compared base queries with modified queries.
- Identified individual query improvements and declines.
- Examined queries with no relevant retrieved results.
- Generated six experimental graphs.
- Implemented reusable experimental analysis scripts.

## Documentation

- Prepared the evaluation methodology.
- Documented experimental configurations and metrics.
- Wrote the experimental results and analysis section.
- Prepared evaluation and reproduction instructions.
- Prepared presentation content covering the
  evaluation methodology, findings, and limitations.

## Development Tools

Python, Matplotlib, Git, GitHub, and Terminal.

## AI Assistance

ChatGPT assisted with project planning, implementation,
debugging, verification procedures, experimental
analysis, documentation, and presentation preparation.

I executed the implementation and evaluation commands,
reviewed their outputs, and verified the results through
unit tests, coverage checks, and numerical comparisons.

The relevance judging process was completed separately
by Ross Toth and is documented in his contributions
and the evaluation methodology.

## Web application development

Developed an interactive Flask web application integrating
the existing recipe retrieval engine and evaluation framework.

Implemented configurable recipe search, experimental
configuration comparison, interactive evaluation charts,
individual query analysis and recipe relevance inspection.

Performed local browser testing and interface refinements.

Added 12 automated application tests, bringing the complete
test suite to 57 tests, and documented installation,
dataset preparation and application usage.

Used ChatGPT for implementation assistance, debugging
and documentation. Executed and verified the application
locally.

No additional expenditure was required.
