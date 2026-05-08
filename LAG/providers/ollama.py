from ollama import Client

class OllamaProvider:
    def __init__(self, host: str = 'http://172.16.61.73:11434', headers: dict = None, model: str = "gemma3"):
        self.client = Client(host=host, headers=headers)
        self.model = model

    def generate(self, prompt: str) -> tuple[str, int]:
        #print(prompt)

        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            options={"num_ctx": 64000, "temperature": 0.2, "num_predict": -1}
        )
        text = response["response"]

        print(text)
        
        total_tokens = response["usage"]["eval_count"] if "usage" in response else 0
        return text, total_tokens
