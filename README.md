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

## Design decisions

- **Why limit retries?** The critic can keep finding gaps. After two extra rounds, the writer reports what is still missing instead of requesting more searches.
- **Why keep the question with each URL?** A single page can answer two different questions. The workflow keeps the first result for each question and URL pair, so both questions can use the same source.
- **Why send different fields to each model call?** Long requests hit Groq’s token limit during development. The critic sees the question and snippet for each result. The writer also gets titles and URLs for citations. This reduces prompt size while keeping the full snippets in state.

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

## Roadmap

These are proposed improvements. The current version runs from the command line.

### Next steps

- [ ] **Check citations.** Flag report links that do not appear in the search results. Test this with a report containing an invented URL. A matching URL alone cannot prove a claim.
- [ ] **Manage token limits.** Estimate prompt size before each model call. If space is tight, keep evidence for each question and include new findings from follow-up searches.
- [ ] **Show research progress.** Use `app.stream()` to display completed nodes, retry counts and the reason the workflow moved to the writer.
- [ ] **Measure report quality.** Run a small set of sample topics before and after changes. Compare question coverage, citation accuracy and the number of searches used.

### Later

- [ ] **Review the plan.** Let users edit the planner’s questions before spending search credits.
- [ ] **Add a web interface.** Expose the workflow through FastAPI and build a Streamlit page to preview and download the Markdown report.
