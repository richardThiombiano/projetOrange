# Datascience Pathway set 4 hands-on

## Prerequisites

- Python 3.14
- [uv](https://github.com/astral-sh/uv) - Fast Python package installer and resolver

## Setup & Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Install Dependencies

```bash
uv sync
```

This creates a virtual environment and installs all required dependencies including LangChain, LangGraph, MLflow, and data processing libraries.

### 3. Configure the Application

#### Environment Configuration

Create a `config.env` file in the project root from the `config.env.sample`.


### Code Quality Tools

Use `deptry` to identify unused dependencies:

```bash
uv tool run deptry .
```

Use `pip-audit` to check for security vulnerabilities:

```bash
uv tool run pip-audit
```

See [pyproject.toml](pyproject.toml) for the complete dependency list.

### GenAI Models

- LLM: qwen3-6-27b-fp8 (managed)
- Embedding model: BAAI/bge-small-en-v1.5 (local CPU on PC or MPS on Mac)

### 4. TODO

- check the overall architecture in the `architecture` folder
- See the guided notebook [notebook_ai_ethics_checker_demo.ipynb](notebook/notebook_ai_ethics_checker_demo.ipynb). Fill the TODOs with your answers. The aim is to run the `AI Act compliance` agent on several use cases using the use case samples `ai_usecase_en.json` in [local_data](local_data) or on your own use case. The notebook must run without any errors.
- Save the agent outputs in the [work](work) folder.
- Push your project in your personal repo (instructions were sent by mail).