# 6821_project
Folder Structure:
| Folder 			| Intended contents 							|
| `data/` 			| Dataset notes and prepared samples 			|
| `docs/` 			| Project guidance and supporting documentation |
| `evaluation/` 	| Test queries and relevance judgments 			|
| `experiments/` 	| Experiment configurations 					|
| `report/` 		| Written report and presentation materials 	|
| `results/` 		| Evaluation results and generated outputs 		|
| `src/` 			| Python source code 							|
*prepared by chatGPT6.2 Sol on 11/19/26

## Recipe Search

CS 6821 Information Retrieval
Western Michigan University, Fall 2026

Team: The Search Party

Contributors:

- Andrew Wojciechowski
- Ross Toth
- Aayush Guragain

## Run the Web Application

Activate your Python environment and install dependencies:

    python -m pip install -r requirements.txt

Prepare the verified 10,000-recipe sample using
docs/web_application_guide.md.

If ranking files are missing, regenerate them:

    python -m src.run_experiments --queries evaluation/query_set_upload.csv --output-dir results/rankings --k 10

Launch the application:

    python -m web.app

Open http://127.0.0.1:5050 in your browser.

Normal application use and reproduction of the completed
evaluation require no external API calls or paid services.

## Automated Tests

    python -m unittest discover -s evaluation -v

The complete test suite contains 57 tests.
Dataset-dependent tests require the prepared recipe sample.

## Documentation

- docs/search_engine_guide.md
- docs/evaluation_guide.md
- docs/relevance_guide.md
- docs/web_application_guide.md
- docs/TESTING_AND_VERIFICATION.md
- docs/AI_USAGE_LOG.md

Individual contributions are available in the report folder.
