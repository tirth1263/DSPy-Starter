# DSPy Starter Agent

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![DSPy](https://img.shields.io/badge/DSPy-ReAct-31C7B7)](https://dspy.ai/)
[![Nebius](https://img.shields.io/badge/Nebius-Token%20Factory-F4B860)](https://studio.nebius.ai/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

DSPy Starter Agent is a compact, production-minded starter project for building tool-using AI agents with [DSPy](https://dspy.ai/) and Nebius. It uses the ReAct pattern to let a language model decide when to search, when to compute, and when to produce a clear final answer.

**Live website:** [https://tirth1263.github.io/DSPy-Starter/](https://tirth1263.github.io/DSPy-Starter/)

![DSPy Starter Agent hero](docs/assets/hero-agent.png)

## Why This Project Stands Out

Most starter agents are either too tiny to be useful or too complex to learn from. This one is designed to sit in the sweet spot: simple enough to understand in one sitting, but complete enough to extend into a real research, reasoning, or automation workflow.

The agent can:

- Use Nebius-hosted LLMs through an OpenAI-compatible API.
- Orchestrate reasoning with DSPy's `dspy.ReAct` module.
- Search Wikipedia for factual grounding.
- Fetch detailed Wikipedia page excerpts when search results are not enough.
- Run Python-powered calculations and transformations.
- Return structured, readable answers from multi-step tasks.
- Expose a friendly CLI and importable Python package.

## Example Questions

Try questions that require both facts and computation:

- "What is the population of France multiplied by the number of Nobel Prizes won by Marie Curie?"
- "Calculate the square root of the year the Eiffel Tower was built."
- "Find the capital of Japan and its population."
- "Who won the Nobel Prize in Physics in 1921 and what was their age at the time?"

## How It Works

The core loop is intentionally small:

1. A user asks a question.
2. DSPy sends the question to a ReAct agent.
3. The agent chooses tools as needed: Wikipedia search, Wikipedia page retrieval, or Python computation.
4. DSPy records the trajectory of thoughts, tool calls, and observations.
5. The model synthesizes a final answer from the gathered evidence.

```mermaid
flowchart LR
    A["Question"] --> B["DSPy ReAct Agent"]
    B --> C["Wikipedia Search"]
    B --> D["Wikipedia Page Fetch"]
    B --> E["Python Computation"]
    C --> F["Tool Observations"]
    D --> F
    E --> F
    F --> G["Structured Answer"]
```

## Tech Stack

- **DSPy** for programming the LLM workflow.
- **Nebius Token Factory / AI Studio** for OpenAI-compatible model inference.
- **Meta-Llama-3.1-70B-Instruct** as the default model.
- **Wikipedia** for lightweight retrieval.
- **Python** for numerical reasoning and transformations.
- **Rich** for polished CLI output.
- **GitHub Pages** for the published website.

## Installation

Clone the repository:

```bash
git clone https://github.com/tirth1263/DSPy-Starter.git
cd DSPy-Starter
```

Install dependencies with `uv`:

```bash
uv sync
```

Or use standard Python tooling:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

On Windows PowerShell, activate the virtual environment with:

```powershell
.\.venv\Scripts\Activate.ps1
```

## Configuration

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Add your Nebius API key:

```env
NEBIUS_API_KEY=your_api_key_here
NEBIUS_API_BASE=https://api.tokenfactory.nebius.com/v1/
NEBIUS_MODEL=meta-llama/Meta-Llama-3.1-70B-Instruct
DSPY_TEMPERATURE=0.2
DSPY_MAX_TOKENS=1200
DSPY_MAX_ITERS=6
```

If your account still uses the older AI Studio endpoint, set:

```env
NEBIUS_API_BASE=https://api.studio.nebius.com/v1/
```

## Usage

Run the starter agent:

```bash
uv run main.py
```

Ask a question directly:

```bash
uv run main.py --question "What is the population of France multiplied by 2?"
```

Show the full ReAct trajectory:

```bash
uv run main.py \
  --question "Who won the Nobel Prize in Physics in 1921 and how old were they?" \
  --show-trajectory
```

With standard Python:

```bash
python main.py --question "Calculate the square root of the year the Eiffel Tower was built."
```

## Project Structure

```text
DSPy-Starter/
├── docs/                    # Published GitHub Pages website
├── src/dspy_starter/         # Agent package
│   ├── agent.py              # DSPy configuration and ReAct agent
│   ├── cli.py                # Command-line interface
│   ├── settings.py           # Environment configuration
│   └── tools.py              # Wikipedia and Python tools
├── tests/                    # Unit tests
├── main.py                   # Simple CLI entrypoint
├── pyproject.toml            # Package metadata and dependencies
└── README.md
```

## Customization Ideas

- Swap the model by changing `NEBIUS_MODEL`.
- Add a web search tool or private document retriever.
- Replace Wikipedia with your own knowledge base.
- Extend the signature with richer output fields such as `summary`, `sources`, or `confidence`.
- Add observability with DSPy's trajectory output.
- Deploy the agent behind an API using FastAPI or a serverless function.

## Testing

Run the test suite:

```bash
python -m pytest
```

The included tests avoid live LLM calls, so they can run in CI without a Nebius API key.

## Notes on Python Execution

DSPy's sandboxed `PythonInterpreter` uses Deno and Pyodide. If Deno is installed, the agent uses that secure interpreter path. If Deno is not available, the starter falls back to a small safe math evaluator that supports expressions, simple assignments, and `print(...)` for common calculation tasks.

Install Deno if you want the full DSPy sandbox:

```bash
curl -fsSL https://deno.land/install.sh | sh
```

## Security

- Never commit your `.env` file.
- Keep `NEBIUS_API_KEY` private.
- Use the included `.env.example` as the public template.
- Review any new tool before exposing it to an agent.

## License

This project is released under the [MIT License](LICENSE).

