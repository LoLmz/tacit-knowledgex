import sys
from pathlib import Path

import yaml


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


def get_required_config(config, key):
    value = config.get(key)
    if value is None or value == "":
        raise ValueError(f"Missing required config value: {key}")
    return value


def build_prompt(prompt_file_path, input_file_path):
    prompt = read_file(prompt_file_path)
    fragment = read_file(input_file_path)
    return prompt + fragment


def get_provider_by_modelname(model_name, secrets):
    if model_name.startswith("gem"):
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
        raise ValueError(f"Unrecognized model: '{model_name}'")

    return provider


config_path = "config.yaml"
config = yaml.safe_load(read_file(config_path)) or {}
secrets_path = config.get("secrets", "secrets.yaml")
secrets = yaml.safe_load(read_file(secrets_path)) or {}

prompt_file_path = get_required_config(config, "prompt")
input_file_path = get_required_config(config, "input_file")
output_folder_name = get_required_config(config, "output_folder_name")
content_name = get_required_config(config, "content_name")
model = get_required_config(config, "model")

if len(sys.argv) > 1:
    model = sys.argv[1]

output_file_path = f"{output_folder_name}/{content_name}_{model}.json"


def main():
    provider = get_provider_by_modelname(model, secrets)
    print(f"Using model: {model}")

    prompt_text = build_prompt(
        prompt_file_path=prompt_file_path,
        input_file_path=input_file_path,
    )
    result, total_tokens = provider.generate(prompt_text)

    print(result)
    print(total_tokens)

    final_output_file_path = get_available_output_path(output_file_path)
    write_file(final_output_file_path, result)
    print(f"Output written to: {final_output_file_path}")


if __name__ == "__main__":
    main()
