import time
import uuid
from typing import Any, Callable, Dict, Optional

from app.auditor import audit_output
from app.storage import ReliabilityStorage

ExecutorFn = Callable[[str, Optional[str]], str]


class ReliabilityPipeline:
    def __init__(
        self,
        executor_fn: ExecutorFn,
        rules: Dict[str, Any],
        storage: Optional[ReliabilityStorage] = None,
        max_retries: int = 2,
    ) -> None:
        self.executor_fn = executor_fn
        self.rules = rules
        self.storage = storage or ReliabilityStorage()
        self.max_retries = max_retries

    def run(self, prompt: str, request_id: Optional[str] = None) -> Dict[str, Any]:
        req_id = request_id or str(uuid.uuid4())[:8]
        feedback: Optional[str] = None
        final_output = ""
        last_audit: Dict[str, Any] = {"passed": False, "issues": [], "parsed": None}

        for attempt in range(1, self.max_retries + 2):
            start_t = time.perf_counter()
            raw_output = self.executor_fn(prompt, feedback)
            latency_ms = (time.perf_counter() - start_t) * 1000.0

            audit_result = audit_output(raw_output, self.rules)
            self.storage.log_attempt(
                request_id=req_id,
                attempt_num=attempt,
                passed=audit_result["passed"],
                latency_ms=latency_ms,
                issues=audit_result["issues"],
                output_text=raw_output,
            )

            final_output = raw_output
            last_audit = audit_result

            if audit_result["passed"]:
                return {
                    "request_id": req_id,
                    "success": True,
                    "attempts_used": attempt,
                    "output": raw_output,
                    "parsed": audit_result["parsed"],
                    "issues": [],
                }

            feedback = "Previous output failed validation. Fix these issues:\n- " + "\n- ".join(
                audit_result["issues"]
            )

        return {
            "request_id": req_id,
            "success": False,
            "attempts_used": self.max_retries + 1,
            "output": final_output,
            "parsed": last_audit["parsed"],
            "issues": last_audit["issues"],
        }
