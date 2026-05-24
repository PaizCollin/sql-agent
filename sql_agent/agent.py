import json
import os
import openai
from dotenv import load_dotenv
from tabulate import tabulate
from sql_agent.database import list_tables, describe_table, execute_query

load_dotenv()

client = openai.OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

MODEL = os.getenv("MODEL", "deepseek/deepseek-v4-flash")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_tables",
            "description": "List all tables in the database.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "describe_table",
            "description": "Get the schema (columns and types) for a specific table.",
            "parameters": {
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "The name of the table to describe.",
                    }
                },
                "required": ["table_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "execute_query",
            "description": (
                "Execute a SQL SELECT query and return results. "
                "Only SELECT statements are permitted."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The SQL SELECT query to execute.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]

SYSTEM_PROMPT = """You are a helpful SQL agent with access to a company database.

When answering questions:
1. Explore the schema first if you need to understand the data structure.
2. Write accurate SQL queries to answer the question.
3. Query results are displayed automatically as a table — do not repeat the data.
   Provide only a brief explanation of what was found.
4. Only use SELECT queries — never modify data."""


def _print_tool_call(name: str, arguments: str) -> None:
    args = json.loads(arguments)
    if name == "list_tables":
        label = "list_tables()"
    elif name == "describe_table":
        label = f"describe_table({args.get('table_name', '')})"
    elif name == "execute_query":
        q = args.get("query", "").strip()
        label = f"execute_query({q[:60]}{'...' if len(q) > 60 else ''})"
    else:
        label = name
    print(f"  ↳ {label}", flush=True)


def _print_query_result(name: str, result: str) -> None:
    if name != "execute_query":
        return
    data = json.loads(result)
    if "error" in data or not data.get("rows"):
        return
    print()
    print(tabulate(data["rows"], headers=data["columns"], tablefmt="psql"))
    print(f"({data['row_count']} row{'s' if data['row_count'] != 1 else ''})")


def _strip_markdown_tables(text: str) -> str:
    lines = text.splitlines()
    filtered = [line for line in lines if not line.strip().startswith("|")]
    return "\n".join(filtered).strip()


def _run_tool(name: str, arguments: str) -> str:
    input = json.loads(arguments)

    if name == "list_tables":
        return json.dumps({"tables": list_tables()})

    if name == "describe_table":
        columns = describe_table(input["table_name"])
        if columns is None:
            return json.dumps({"error": f"Table '{input['table_name']}' not found"})
        return json.dumps({"table": input["table_name"], "columns": columns})

    if name == "execute_query":
        query = input["query"].strip()
        if not query.upper().startswith("SELECT"):
            return json.dumps({"error": "Only SELECT queries are allowed."})
        return json.dumps(execute_query(query))

    return json.dumps({"error": f"Unknown tool: {name}"})


def ask(question: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            tools=TOOLS,
            messages=messages,
        )

        choice = response.choices[0]

        if choice.finish_reason == "stop":
            return _strip_markdown_tables(choice.message.content or "")

        if choice.finish_reason == "tool_calls":
            messages.append(choice.message)

            for tool_call in choice.message.tool_calls:
                _print_tool_call(tool_call.function.name, tool_call.function.arguments)
                result = _run_tool(tool_call.function.name, tool_call.function.arguments)
                _print_query_result(tool_call.function.name, result)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    }
                )
        else:
            break

    return "No response generated."
