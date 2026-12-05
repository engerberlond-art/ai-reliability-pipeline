 # AI Reliability Pipeline

A Python pipeline designed to improve the reliability of LLM outputs through automated rule-based auditing, self-correction retry loops, and SQLite execution logging.

## Architecture

* **`app/executor.py`**: Connects to the Groq API (`openai/gpt-oss-120b` by default) to execute LLM requests with timeout and error handling.
* **`app/auditor.py`**: Validates outputs against configurable quality rules (word count bounds, forbidden/low-confidence phrases, JSON validity, and required JSON keys).
* **`app/pipeline.py`**: Orchestrates execution, validation, retry loops with error feedback, and attempt logging.
* **`app/storage.py`**: Stores each attempt in SQLite (`attempt_logs`) and computes summary metrics (total attempts, passed attempts, pass rate, and average latency).
* **`data/rules.json`**: Default validation rules configuration.
* **`tests/test_pipeline.py`**: Automated test verifying retry self-correction and SQLite summary metrics.
* **`main.py`**: Entry point that runs the end-to-end reliability pipeline using Groq and prints the result and storage summary.

## Project Structure

```text
ai-reliability-pipeline/
├── app/
│   ├── auditor.py
│   ├── executor.py
│   ├── pipeline.py
│   └── storage.py
├── data/
│   └── rules.json
├── tests/
│   └── test_pipeline.py
├── .gitignore
├── main.py
└── README.MD
```

## Running the Pipeline

Set your Groq API key and run `main.py` from the repository root:

```cmd
set GROQ_API_KEY=your_groq_api_key_here
python main.py
```

## Running the Test

Run the pipeline test from the repository root:

```cmd
set PYTHONPATH=. && python tests\test_pipeline.py
```
