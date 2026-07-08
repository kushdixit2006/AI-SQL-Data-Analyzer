# AI Data Analyst

Production-oriented LangGraph application for querying a user-owned MySQL database with natural language, loading CSV/Excel data into MySQL, producing SQL-backed answers, optional Plotly visualizations, and data insights.

## Architecture

```text
Presentation Layer
  -> LangGraph Orchestration Layer
  -> Tools Layer
  -> Database Layer
```

Streamlit only connects to MySQL, handles uploads, invokes the compiled LangGraph graph, and renders returned state. LangGraph plans and executes the workflow. Nodes delegate to tools; tools contain implementation.

## Run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GROQ_API_KEY="your-key"
streamlit run app.py
```

## Current Workflow

```text
START -> Supervisor -> SQL Node -> Response Node -> END
```

The supervisor can also plan:

```text
START -> Supervisor -> SQL Node -> Visualization Node -> Analysis Node -> Response Node -> END
```

Future tools can be added by registering the tool and adding a node/route name, without placing business logic in existing nodes.
