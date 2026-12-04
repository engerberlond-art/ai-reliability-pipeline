import tempfile
from pathlib import Path
from typing import Optional

from app.pipeline import ReliabilityPipeline
from app.storage import ReliabilityStorage


def fake_llm_executor(prompt: str, feedback: Optional[str]) -> str:
    if feedback is None:
        # First attempt fails validation (missing required key 'result' and too short)
        return '{"status": "ok"}'
    # Retry attempt satisfies JSON format, required keys, and word count
    return (
        '{"status": "ok", "result": "Completed reliability check with structured '
        'output and verified all required validation rules cleanly."}'
    )


def run_test() -> None:
    rules = {
        "min_words": 10,
        "max_words": 200,
        "require_json": True,
        "required_keys": ["status", "result"],
        "forbidden_phrases": ["i don't know", "as an ai", "maybe", "not sure"],
    }

    with tempfile.TemporaryDirectory() as tmp_dir:
        db_file = Path(tmp_dir) / "test_reliability.db"
        storage = ReliabilityStorage(db_path=str(db_file))
        pipeline = ReliabilityPipeline(
            executor_fn=fake_llm_executor,
            rules=rules,
            storage=storage,
            max_retries=2,
        )

        outcome = pipeline.run("Generate a structured status report.", request_id="req-001")
        summary = storage.get_summary()

        assert outcome["success"] is True, f"Expected success, got: {outcome}"
        assert outcome["attempts_used"] == 2, f"Expected 2 attempts, got: {outcome}"
        assert outcome["parsed"]["status"] == "ok"
        assert summary["total_attempts"] == 2
        assert summary["passed_attempts"] == 1
        assert summary["pass_rate_percent"] == 50.0

        print("TEST PASSED!")
        print("Outcome:", outcome)
        print("Summary:", summary)


if __name__ == "__main__":
    run_test()
