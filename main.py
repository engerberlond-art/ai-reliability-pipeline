import json
from pathlib import Path

from app.executor import create_groq_executor
from app.pipeline import ReliabilityPipeline
from app.storage import ReliabilityStorage


def main() -> None:
    rules_path = Path("data/rules.json")
    rules = json.loads(rules_path.read_text(encoding="utf-8"))

    storage = ReliabilityStorage(db_path="reliability_logs.db")
    executor = create_groq_executor(model="llama-3.3-70b-versatile")
    pipeline = ReliabilityPipeline(
        executor_fn=executor,
        rules=rules,
        storage=storage,
        max_retries=2,
    )

    prompt = (
        "Provide a concise technical summary of why automated output validation "
        "improves reliability in production LLM systems."
    )

    result = pipeline.run(prompt=prompt)
    summary = storage.get_summary()

    print("Pipeline Result:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("\nStorage Summary:")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
