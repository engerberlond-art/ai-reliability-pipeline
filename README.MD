# AI Reliability Pipeline

A Python pipeline designed to improve the reliability of LLM outputs through automated rule-based auditing, self-correction retry loops, and SQLite execution logging.

## Architecture

* **`app/auditor.py`**: Validates outputs against configurable quality rules (word count bounds, forbidden/low-confidence phrases, JSON validity, and required JSON keys).
* **`app/pipeline.py`**: Orchestrates execution, validation, retry loops with error feedback, and attempt logging.
* **`app/storage.py`**: Stores each attempt in SQLite (`attempt_logs`) and computes summary metrics (total attempts, passed attempts, pass rate, and average latency).
* **`data/rules.json`**: Default validation rules configuration.
* **`tests/test_pipeline.py`**: Automated test verifying retry self-correction and SQLite summary metrics.

## Project Structure

```text
ai-reliability-pipeline/
├── app/
│   ├── auditor.py
│   ├── pipeline.py
│   └── storage.py
├── data/
│   └── rules.json
├── tests/
│   └── test_pipeline.py
├── .gitignore
└── README.md
```

## Running the Test

Run the pipeline test from the repository root:

```bash
python -m tests.test_pipeline
```
