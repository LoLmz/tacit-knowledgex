import yaml
import sys
from pathlib import Path

def read_file(filename):
    with open(filename) as f:
        file_string = f.read() 
    return file_string

def write_file(filename, text):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        f.write(text)

def get_available_output_path(filename):
    path = Path(filename)
    if not path.exists():
        return str(path)

    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not candidate.exists():
            return str(candidate)
        counter += 1

def build_prompt(prompt_file_path, ontology_file_path, modality, input_file_path=None, yt_url=None):
    prompt_text = read_file(prompt_file_path)
    ontology = read_file(ontology_file_path)

    if modality not in {"transcript", "video"}:
        raise ValueError("modality must be either 'transcript' or 'video'")

    if modality == "transcript":
        if input_file_path is None:
            raise ValueError("input_file_path is required when modality is 'transcript'")

        transcript = read_file(input_file_path)
        video_url = ""

    else:  # modality == "video"
        if yt_url is None:
            raise ValueError("yt_url is required when modality is 'video'")

        transcript = ""
        video_url = yt_url

    prompt_text = (
        prompt_text
        .replace("{ONTOLOGY}", ontology)
        .replace("{MODALITY}", modality)
        .replace("{TRANSCRIPT}", transcript)
        .replace("{VIDEO_URL}", video_url)
    )

    return prompt_text

def get_provider_by_modelname_and_modality(model_name, modality):
    if model_name.startswith("gem"):
        if modality == "video":
            from providers.gemini import GeminiProvider_YT
            gemini_api_key = secrets.get("GEMINI_API_KEY") or secrets.get("gemini_api_key")
            provider = GeminiProvider_YT(model=model_name, api_key=gemini_api_key)
        else:
            from providers.gemini import GeminiProvider
            gemini_api_key = secrets.get("GEMINI_API_KEY") or secrets.get("gemini_api_key")
            provider = GeminiProvider(model=model_name, api_key=gemini_api_key)
    elif model_name.startswith("gpt"):
        from providers.gpt import GPTProvider
        openai_api_key = secrets.get("OPENAI_API_KEY") or secrets.get("openai_api_key")
        provider = GPTProvider(model=model_name, api_key=openai_api_key) 
    elif model_name.startswith("claude"):
        from providers.claude import ClaudeProvider
        claude_project_id = (
            secrets.get("ANTHROPIC_VERTEX_PROJECT_ID")
            or secrets.get("GOOGLE_CLOUD_PROJECT")
            or secrets.get("claude_project_id")
        )
        claude_region = secrets.get("ANTHROPIC_VERTEX_REGION") or secrets.get("claude_region")
        provider = ClaudeProvider(model=model_name, project_id=claude_project_id, region=claude_region)
    else:
        from providers.ollama import OllamaProvider
        provider = OllamaProvider(model = model_name)

    return provider

config_path = "config.yaml"
config = yaml.safe_load(read_file(config_path)) or {}

ontology_file_path = config.get("ontology")
input_file_path = config.get("input_file")
prompt_file_path = config.get("prompt")
yt_url = config.get("yt_url")
output_folder_name = config.get("output_folder_name")
content_name = config.get("content_name")
modality = config.get("modality")
model = config.get("model")

if len(sys.argv) > 1:
    model = sys.argv[1]

output_file_path = f"{output_folder_name}/{content_name}_{model}_{modality}.ttl"
secrets_path = "secrets.yaml"
secrets = yaml.safe_load(read_file(secrets_path)) or {}


def main():
    provider = get_provider_by_modelname_and_modality(model, modality)
    print(f"Using model: {model} in modality: {modality}")

    if modality == "transcript":
        prompt_text = build_prompt(
        prompt_file_path=prompt_file_path,
        ontology_file_path=ontology_file_path,
        modality="transcript",
        input_file_path=input_file_path
        )
        result, total_tokens = provider.generate(prompt_text)
        #result, total_tokens = provider.generate("Say your name!")
    else: # modality == "video"
        prompt_text = build_prompt(
        prompt_file_path=prompt_file_path,
        ontology_file_path=ontology_file_path,
        modality="video",
        yt_url=yt_url
        )
        result, total_tokens = provider.generate(prompt_text, yt_url=yt_url)

    print(result)
    print(total_tokens)

    final_output_file_path = get_available_output_path(output_file_path)
    write_file(final_output_file_path, result)
    print(f"Output written to: {final_output_file_path}")


if __name__ == "__main__":
    main()
