# Project Development Log

Project: Recipe Search
Course: CS 6821 Information Retrieval
Team: The Search Party
Contributor: Aayush Guragain

## November 2026: Planning and Implementation

- Established project scope and individual responsibilities.
- Designed the evaluation framework.
- Implemented evaluation metrics and CSV loaders.
- Developed automated experimental comparison scripts.
- Implemented 17 evaluation unit tests.
- Developed graph generation scripts.
- Prepared preliminary report and presentation sections.

## December 1, 2026: GitHub Integration

- Published evaluation framework to GitHub.
- Completed and merged pull request #1.
- Verified all 17 evaluation unit tests.

## December 5, 2026: System Integration

- Integrated Andrew's search engine with the evaluation framework.
- Reproduced the fixed sample of 10,000 recipes.
- Verified dataset fingerprint 52539e807936.
- Successfully executed all 45 project unit tests.
- Tested all six experimental configurations.
- Tested ranking and judging sheet generation.
- Compared preliminary judging workloads at cutoffs 5 and 10.
- Identified limitations involving ingredient exclusions.
- Organized project files and verification backups.

## December 6, 2026: Experimental Decisions

- Confirmed 30 evaluation queries.
- Confirmed binary relevance judgments.
- Confirmed retrieval cutoff of 10.
- Retained all six experimental configurations.
- Established BM25 versus TF-IDF precision hypothesis.
- Recommended finalizing queries before formal evaluation.

## December 7, 2026: Final Evaluation

- Integrated Ross's completed relevance judgments.
- Generated 1,800 retrieval entries.
- Verified 613 unique relevance judgments.
- Confirmed 151 relevant and 462 irrelevant pairs.
- Verified complete judgment coverage.
- Calculated all 18 aggregate metric values.
- Generated 180 individual query evaluation records.
- Verified aggregate results against individual query results.
- Generated six experimental graphs.
- Completed detailed experimental analysis.
- Updated evaluation methodology and report sections.
- Updated individual contributions and presentation content.
- Successfully executed all 45 project unit tests.

## December 7, 2026: Web Application Decision

Aayush approved development of a professional browser-based
interface using the existing Python retrieval system.

Planned components:

- Interactive recipe search.
- Configurable retrieval settings.
- Side-by-side experiment comparisons.
- Interactive evaluation dashboard.
- Individual query analysis.
- Responsive desktop and mobile layouts.
- Local execution.
- Public deployment was considered but not pursued.

The web application must not compromise the existing
retrieval system or experimental reproducibility.

The approved additional development budget is zero.
No paid services or additional paid API calls are planned.

## December 7, 2026: Web application

Aayush developed a Flask web application using the existing
retrieval engine and experimental evaluation results.

Implemented three interactive sections:

- Recipe search with configurable retrieval settings.
- Side by side experimental configuration comparison.
- Evaluation dashboard with aggregate metrics, individual
  query analysis and relevance inspection.

Browser testing was performed locally.

Interface refinements included automatic search refresh,
clearer configuration names, retrieval score explanations,
improved typography, timing units and hiding empty
ingredient matching sections.

Added 12 permanent application tests and a user guide.

All 57 automated tests passed.

The original retrieval algorithms and experimental
results were preserved.

No additional paid services or API calls were required.

## December 7, 2026: Final Application Verification

- Published the web application to GitHub.
- Verified all 57 automated tests without resource warnings.
- Created and verified a complete Git history backup.
- Created a fresh GitHub clone and Python environment.
- Installed all required dependencies.
- Copied the existing verified recipe sample.
- Regenerated rankings for all six configurations.
- Passed all 57 tests in 9.712 seconds.
- Verified application functionality in the browser.

Local execution was selected for the recorded presentation.
Public hosting is not required.

No additional expenditure was required for the application.
