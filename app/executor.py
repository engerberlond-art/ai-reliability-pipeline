import json
import os
from typing import Callable, Optional
from urllib import request


def create_groq_executor(
    model: str = "llama-3.3-70b-versatile",
    api_key_env: str = "GROQ_API_KEY",
    timeout_sec: int = 30,
) -> Callable[[str, Optional[str]], str]:
    def executor(prompt: str, feedback: Optional[str] = None) -> str:
        api_key = os.getenv(api_key_env)
        if not api_key:
            raise RuntimeError(f"Missing environment variable: {api_key_env}")

        system_msg = (
            "You are a precise assistant. Respond strictly in valid JSON format "
            "with required keys 'status' and 'result', without extra markdown wrappers."
        )
        user_content = prompt
        if feedback:
            user_content = f"{prompt}\n\nCorrection required:\n{feedback}"

        payload = {
            "model": model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_content},
            ],
        }

        req = request.Request(
            url="https://api.groq.com/openai/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "ai-reliability-pipeline/1.0",
            },
            method="POST",
        )

        with request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"]

    return executor
