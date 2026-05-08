from typing import Optional, Tuple
import os
from anthropic import AnthropicVertex


class ClaudeProvider:
    def __init__(self, model: str = "claude-opus-4-6", project_id: Optional[str] = None, region: Optional[str] = None, api_key: Optional[str] = None):
        self.model = model
        self.project_id = project_id or os.getenv("ANTHROPIC_VERTEX_PROJECT_ID") or os.getenv("GOOGLE_CLOUD_PROJECT")
        self.region = region or os.getenv("ANTHROPIC_VERTEX_REGION") or "global"

        if not self.project_id:
            raise ValueError("ANTHROPIC_VERTEX_PROJECT_ID or GOOGLE_CLOUD_PROJECT not set")

        self.client = AnthropicVertex(
            project_id=self.project_id,
            region=self.region
        )

    def _extract_text(self, message) -> str:
        return "".join(
            block.text for block in message.content
            if getattr(block, "type", None) == "text"
        )

    def _extract_total_tokens(self, message) -> int:
        if not message.usage:
            return 0
        return (message.usage.input_tokens or 0) + (message.usage.output_tokens or 0)

    def _create_message(self, *, messages, max_tokens: int):
        with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            messages=messages,
            thinking={"type": "adaptive"},
        ) as stream:
            return stream.get_final_message()

    def generate(self, prompt: str, max_tokens: int = 64000):
        messages = [
            {
                "role": "user",
                "content": f"{prompt}"
            }
        ]

        message = self._create_message(messages=messages, max_tokens=max_tokens)

        text = self._extract_text(message)
        tokens = self._extract_total_tokens(message)
        return text, tokens

