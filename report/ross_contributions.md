# Individual Contributions

**Ross Toth**  
The Search Party

## Completed Work

- Recommended RecipeNLG for the project and documented its provenance, access requirements, permitted use, and suitability for recipe search.
- Wrote Python utilities to inspect the dataset for missing values, blank fields, and malformed ingredient and direction lists.
- Designed 30 evaluation queries in 15 pairs and wrote a relevance rubric for each query. The second query in each pair added one requirement, allowing us to distinguish results that returned the wrong dish from results that returned the right dish but missed the added requirement.
- Developed `judge_relevance.py` to pool the top 10 results from six ranking configurations. Each distinct query–recipe pair was judged once, and every configuration that retrieved that pair used the same judgment.
- Implemented rubric expansion so the model received the full relevance criteria, including any requirements inherited from a base query. Verified that each batch returned exactly one usable judgment per requested pair and saved completed batches as the run progressed.
- Developed pilot and trial scripts and ran a trial that produced 38 relevance judgments.
- Extracted the recipe evidence for 54 cases flagged by the model, resolved each case manually using the written rubric, and incorporated the decisions into the final judgments.
- Verified that every pooled query–recipe pair had a final binary label and exported 613 relevance judgments for scoring.
- Documented how to run the judging program, review flagged cases, and export the final judgments.

## Development Tools

Python, the OpenAI API, JSON Schema, Git, and GitHub.

ChatGPT assisted with implementation and documentation at my direction.
