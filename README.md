# FinnGen Analytics Agent

A lightweight research assistant for exploring FinnGen GWAS association data from a local DuckDB database. The project combines a LangGraph-based agent workflow, a DuckDB analytics layer, and an optional OpenAI-backed response path to answer natural-language questions about phenotypes, variants, genes, and dataset-wide patterns.

## What this project does

The agent can help you:

- summarize the overall dataset
- list available phenotypes
- inspect top variants for a phenotype
- find top genes associated with a phenotype or across the dataset
- search for a gene’s associations
- compare two phenotypes
- inspect shared genes across phenotypes
- review chromosome-level patterns and strongest effects

The system is designed for exploratory analysis rather than medical diagnosis. It works from local statistical association data and clearly distinguishes association from causation.

## Key features

- Natural-language querying through a small LangGraph workflow
- Router-based tool selection for different analytics tasks
- DuckDB-backed analytics over local FinnGen association data
- Optional OpenAI integration for richer responses when an API key is available
- Graceful fallback mode when no OpenAI key is configured
- Separate runtime, state, and DAG logs for debugging and tracing

## Project structure

```text
.
├── main.py                     # CLI entry point
├── requirements.txt            # Python dependencies
├── data/
│   ├── manifest/               # FinnGen manifest files
│   ├── metadata/               # Download metadata
│   ├── processed/              # Processed parquet inputs used to build the DB
│   └── raw/                    # Raw downloaded artifacts
├── database/
│   ├── finngen.db              # Local DuckDB database used at runtime
│   └── finngen.duckdb          # Alternate database artifact
├── logs/                       # Runtime logs (agent, state, DAG)
├── src/
│   ├── agent/
│   │   ├── config.py           # Model and API settings
│   │   ├── graph.py            # LangGraph workflow and execution logic
│   │   ├── logging_config.py   # Logging setup for runtime/state/DAG traces
│   │   ├── prompts.py          # System and answer prompts
│   │   ├── router.py           # Tool routing logic
│   │   ├── state.py            # Agent state definition
│   │   └── tools.py            # LangChain tool wrappers around analytics methods
│   ├── database/
│   │   ├── analytics.py        # DuckDB query layer
│   │   ├── config.py           # DB path and project-root settings
│   │   └── create_database.py  # Build the analytics DB from parquet files
│   ├── ingestion/
│   └── processing/
└── tests/                      # Regression and prompt-suite tests
```

## Prerequisites

- Python 3.10+ recommended
- A virtual environment is strongly recommended
- Optional: an OpenAI API key for the LLM-backed response path

## Installation

From the repository root:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Environment configuration

The agent reads configuration from the project environment and optionally from a local .env file in the project root.

Useful variables:

```bash
export OPENAI_API_KEY="your-api-key"         # optional but enables LLM-backed responses
export MODEL_NAME="gpt-4.1-mini"            # optional override
export MODEL_TEMPERATURE="0.2"              # optional override
export LOG_LEVEL="INFO"                     # optional logging level
```

If an OpenAI API key is not set, the agent falls back to a lightweight local response path that uses the tool output.

## Preparing the database

The analytics layer expects a DuckDB database populated from processed parquet files.

If the data has changed or you want to rebuild the database from scratch, run:

```bash
cd /usr/aathi
source venv/bin/activate
python src/database/create_database.py
```

This will create or refresh the database at [database/finngen.db](database/finngen.db) from files in [data/processed](data/processed).

## Running the agent

### From the command line

```bash
source venv/bin/activate
python main.py "Summarize the overall dataset"
```

### From Python

```bash
source venv/bin/activate
PYTHONPATH=/src python - <<'PY'
from agent.graph import FinnGenAgent

agent = FinnGenAgent()
print(agent.chat("List phenotypes"))
PY
```

## Example prompts

The agent is built to answer prompts such as:

```text
Summarize the overall dataset
List the top genes and explain their relevance
Compare type 2 diabetes and coronary artery disease
Find the strongest gene associations for APOE
Show me the top variants for hypertension
What are the strongest effects in the dataset
Summarize chromosome-level patterns
Which genes are shared between multiple phenotypes
```

## How the agent works

The runtime flow is:

1. A user question enters the graph.
2. The router selects the most relevant analytics tool.
3. The tool executes against the DuckDB-backed analytics layer.
4. The response node turns the tool result into a concise scientific summary.

The core implementation lives in [src/agent/graph.py](src/agent/graph.py), with tool definitions in [src/agent/tools.py](src/agent/tools.py) and query logic in [src/database/analytics.py](src/database/analytics.py).

## Logging

The project writes logs to the [logs](logs) directory:

- [logs/agent.log](logs/agent.log) for general runtime events
- [logs/agent_state.log](logs/agent_state.log) for state transitions and final answers
- [logs/agent_dag.log](logs/agent_dag.log) for graph execution traces

The logging setup is handled in [src/agent/logging_config.py](src/agent/logging_config.py).

## Testing

The repository includes regression tests and a prompt suite.

Run the core test suite:

```bash
source venv/bin/activate
pytest -q
```

Or run the specific regression suite:

```bash
source venv/bin/activate
pytest -q tests/test_router_and_logging.py
```

You can also run the prompt suite:

```bash
source venv/bin/activate
PYTHONPATH=/src python tests/prompt_suite.py
```

## Notes and limitations

- This project is intended for exploratory genomics analysis using local FinnGen summary statistics.
- The agent uses statistical associations only; it does not infer causation.
- It does not provide medical advice or treatment recommendations.
- If the underlying data changes, rebuild the database before running the agent again.
