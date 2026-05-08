# tacit-knowledgex

Tools for extracting procedural and tacit knowledge from repair-related inputs with large language models.

The repository contains two related subprojects:

- `LAG`: builds prompts from an ontology plus a transcript or YouTube video input, then generates RDF/Turtle output.
- `active_inference`: builds an Active Inference prompt from a text fragment, then generates structured JSON-like output.

Both subprojects are configured through a local `config.yaml` file and use provider classes for OpenAI, Google Gemini, Anthropic Claude on Vertex AI, and, Ollama.

## Repository Layout

```text
.
├── requirements.txt
├── LAG/
│   ├── config.yaml
│   ├── input/
│   ├── main.py
│   ├── providers/
│   └── secrets.example.yaml
└── active_inference/
    ├── config.yaml
    ├── fragment.txt
    ├── main.py
    ├── providers/
    └── secrets.example.yaml
```

## Setup

Create and activate a Python environment from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Secrets

Each subproject expects its own local `secrets.yaml` file. These files are ignored by Git.

For `LAG`:

```bash
cp LAG/secrets.example.yaml LAG/secrets.yaml
```

For `active_inference`:

```bash
cp active_inference/secrets.example.yaml active_inference/secrets.yaml
```

Then edit the copied files with the credentials you need:

```yaml
OPENAI_API_KEY: your-openai-api-key
GEMINI_API_KEY: your-gemini-api-key
ANTHROPIC_VERTEX_PROJECT_ID: your-google-cloud-project-id
ANTHROPIC_VERTEX_REGION: global
```

Claude is accessed through Anthropic Vertex AI. You can also provide the project and region through environment variables:

```bash
export ANTHROPIC_VERTEX_PROJECT_ID=your-google-cloud-project-id
export ANTHROPIC_VERTEX_REGION=global
```

## Run LAG

Edit `LAG/config.yaml`:

```yaml
ontology: input/ontology.ttl
input_file: input/transcript_example.json
prompt: input/prompt.txt
yt_url:
output_folder_name: output
content_name: iPhone_11_battery_replacement
modality: transcript
model: gemma-4-31b-it
```

Run from the `LAG` directory:

```bash
cd LAG
python main.py
```

You can override the configured model from the command line:

```bash
python main.py gpt-5.2
```

For transcript mode, `input_file` must point to a local transcript file. For video mode, set:

```yaml
modality: video
yt_url: https://www.youtube.com/watch?v=...
```

LAG writes `.ttl` files to the configured output folder. If a file already exists, a numeric suffix is added instead of overwriting it.

## Run ActiveInference

Edit `active_inference/config.yaml`:

```yaml
input_file: fragment.txt
prompt: prompt.txt
output_folder_name: outputs
content_name: op31
model: claude-opus-4-6
```

Run from the `active_inference` directory:

```bash
cd active_inference
python main.py
```

You can override the configured model from the command line:

```bash
python main.py gemini-2.5-flash
```

ActiveInference writes `.json` files to the configured output folder. If a file already exists, a numeric suffix is added instead of overwriting it.

