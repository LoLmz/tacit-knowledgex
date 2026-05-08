import os
from typing import Optional, Tuple

from google import genai

class GeminiProvider:
    """
    Provider for Google Gemini models.
    Responsible only for communication with the Gemini API.
    """

    def __init__(self, model: str = "gemini-2.5-flash", api_key: Optional[str] = None):
        self.model = model
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")

        self.client = genai.Client(api_key=self.api_key)

    def generate(self, prompt: str) -> Tuple[str, int]:
        """
        Generate a response from the model and return it along with token count.
        """
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )
        text = response.text or ""
        tokens = response.usage_metadata.total_token_count if response.usage_metadata else 0

        return text, tokens
    
class GeminiProvider_YT(GeminiProvider):
    """
    Provider for Google Gemini models.
    youtube URL as input
    """
    def generate(self, prompt: str, yt_url:str) -> Tuple[str, int]:
        """
        Generate a response from the model and return it along with token count.
        """
        response = self.client.models.generate_content(
            model=self.model,
            contents=[
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt},
                        {"file_data": {"file_uri": yt_url}},
                    ],
                },
            ]
        )
        text = response.text or ""
        tokens = response.usage_metadata.total_token_count if response.usage_metadata else 0

        return text, tokens
    
