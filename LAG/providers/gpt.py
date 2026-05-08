from openai import OpenAI
import os
from typing import Optional, Tuple

class GPTProvider:
    """
    Provider for OpenAI GPT models.
    Responsible only for communication with the OpenAI API.
    """

    def __init__(self, model: str = "gpt-5.2", api_key: Optional[str] = None):
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")

        self.client = OpenAI(api_key=self.api_key)

    def generate(self, prompt: str) -> Tuple[str, int]:
        """
        Generate a response from the model and return it along with token count.
        """
        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ]
        )

        total_tokens = response.usage.total_tokens if response.usage else 0
        return response.output_text, total_tokens

