# Research Agent · LangGraph

Turn a topic into a Markdown research report with source links and an explanation of what the evidence leaves unanswered.

The planner, critic and writer use the same Groq model with different prompts. Two Python nodes run Tavily searches. LangGraph manages the shared state and decides when to search again.

## Workflow

```mermaid
flowchart TD
    A([Topic]) --> B[Planner]
    B --> C[Web research]
    C --> D[Critic]
    D -->|Gaps, queries and retries left| E[Additional research]
    E --> D
    D -->|Enough evidence or no further searches| F[Writer]
    F --> G([Markdown report])
```

The planner generates two questions. Tavily returns up to two results per question. The critic can request up to two more searches per round, for at most two additional rounds. The writer receives any remaining gaps even when the retry limit is reached.

## Run locally

Install Python 3.12 and [uv](https://docs.astral.sh/uv/). Open this directory in VS Code and run in PowerShell.

```powershell
uv sync --locked
Copy-Item .env.example .env
```

On macOS or Linux use `cp .env.example .env` for the second command. Skip the copy if you already have a local .env file.

Fill in `GROQ_API_KEY` from [Groq](https://console.groq.com/keys) and `TAVILY_API_KEY` from [Tavily](https://app.tavily.com/) in .env. Keep both private.

```powershell
uv run main.py "Business opportunities in India's quick commerce industry"
```

Or use `uv run main.py` to enter a topic interactively. Open the generated file under `reports/` and press Ctrl+Shift+V in VS Code to preview Markdown.

Example terminal summary for a first-round success

```text
Questions: 2
Findings: 4
Sufficient: True
Retries: 0
```

## Code guide

- **state.py** defines the shared dictionary and the fields in one search result.
- **schemas.py** validates the planner and critic outputs with Pydantic.
- **config.py** loads credentials and sets the model and retry limit.
- **prompts.py** holds the three prompt templates.
- **nodes.py** contains all five nodes and the routing decision.
- **utils.py** keeps the first result for each exact question and URL pair.
- **graph.py** connects the nodes and compiles the graph.
- **main.py** runs the workflow and saves the report.

The critic receives only questions and snippets. The writer also receives titles and URLs. The state retains the scores and full returned snippets.

## Offline tests

```powershell
uv run --locked python -m unittest discover -s tests -v
```

The tests run the graph with simulated provider responses. They cover direct completion, a successful retry, the retry limit, empty follow-up queries, empty initial searches and duplicate filtering. GitHub Actions runs them on pushes and pull requests.

## Limits and troubleshooting

- A live run sends queries to Tavily and research data to Groq. It can consume API credits. Avoid confidential topics.
- A failed search logs a warning. If all initial searches return nothing, execution stops. Follow-up rounds preserve existing results.
- The critic assesses coverage from search snippets. Review source links and verify claims before relying on a report.
- Long results may still exceed provider limits. For a request-size error, reduce the number of results per query in nodes.py. For temporary rate limits, wait before retrying.
- The model in config.py must support structured output using JSON Schema.
