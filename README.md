# SQL AI Agent

A conversational agent that answers natural language questions about a SQLite database. The agent uses tool calls to explore the schema and run `SELECT` queries, then summarizes the results.

## How it works

1. You ask a question in plain English
2. The agent inspects the database schema as needed
3. It generates and runs a SQL query
4. Results are printed as a table, followed by a brief explanation

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file with your [OpenRouter](https://openrouter.ai) API key:

```
OPENROUTER_API_KEY=your_key_here
```

Optionally override the model (defaults to `deepseek/deepseek-v4-flash`):

```
MODEL=openai/gpt-4o
```

## Usage

```bash
python main.py
```

```
SQL AI Agent ready. Type your question or 'quit' to exit.

You: How many employees are in each department?
```

Type `quit`, `exit`, or `q` to exit.

## Project structure

```
sql_agent/
  agent.py      # LLM loop, tool dispatch, response formatting
  database.py   # SQLite helpers (setup, query, schema inspection)
main.py         # CLI entry point
```
