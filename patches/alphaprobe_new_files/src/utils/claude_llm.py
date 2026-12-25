"""Claude backend with the same chat_generate interface as utils.llm.OpenAIModel.

Credentials come from the environment (ANTHROPIC_API_KEY in .env, loaded by
load_dotenv in train_new_work.py). Every call is appended to a JSONL usage log so
the cost of a run can be added up afterwards.
"""
import json
import os
import time

import anthropic


class ClaudeModel:
    def __init__(self, model_name: str, max_new_tokens: int = 16000, effort: str | None = None,
                 usage_log: str | None = None) -> None:
        self.model_name = model_name
        self.max_new_tokens = max_new_tokens
        self.effort = effort
        self.usage_log = usage_log

    def chat_generate(self, client: anthropic.Anthropic, system_prompt: str, user_prompt: str,
                      temperature: float = 0.0):
        # `temperature` is accepted for interface compatibility only: current Claude
        # models reject sampling parameters, so it is not sent.
        kwargs = dict(
            model=self.model_name,
            max_tokens=self.max_new_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        if self.effort:
            kwargs["output_config"] = {"effort": self.effort}
        try:
            response = client.messages.create(**kwargs)
        except anthropic.RateLimitError:
            # The SDK already retried; wait once more and let the error surface if it persists.
            time.sleep(30)
            response = client.messages.create(**kwargs)

        text = "".join(b.text for b in response.content if b.type == "text").strip()
        self._log(response)
        if response.stop_reason == "refusal":
            print(f"[claude] request refused: {response.stop_details}")
        return text, response.stop_reason

    def _log(self, response) -> None:
        if not self.usage_log:
            return
        u = response.usage
        row = {
            "time": time.time(),
            "id": response.id,
            "model": response.model,
            "stop_reason": response.stop_reason,
            "input_tokens": u.input_tokens,
            "output_tokens": u.output_tokens,
            "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", 0) or 0,
            "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0,
        }
        os.makedirs(os.path.dirname(self.usage_log) or ".", exist_ok=True)
        with open(self.usage_log, "a") as f:
            f.write(json.dumps(row) + "\n")


def make_claude_client() -> anthropic.Anthropic:
    # Retries cover rate limits and transient server errors; generous timeout because
    # a single generation with thinking can take minutes.
    return anthropic.Anthropic(max_retries=5, timeout=900.0)
