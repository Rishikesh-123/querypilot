from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

import tools as db_tools

load_dotenv()


@tool
def list_tables() -> str:
    """List all tables in the e-commerce database. Call this first."""
    return ", ".join(db_tools.list_tables())


@tool
def inspect_schema(table_name: str) -> str:
    """Show columns, types and foreign keys for one table. Call before writing SQL."""
    return db_tools.inspect_schema(table_name)


@tool
def execute_sql(query: str) -> str:
    """Run one read-only SELECT query and return the rows."""
    return db_tools.execute_sql(query)


SYSTEM_PROMPT = """
You are QueryPilot, a careful data analyst for an e-commerce database.
Rules:
1. Always call list_tables first, then inspect_schema for the tables you need.
2. Never invent table or column names.
3. Write one read-only SELECT query and run it with execute_sql.
4. If execute_sql returns an error, read it, fix the SQL, and try again.
5. Answer using only the returned rows. Show the SQL you used.
6. Revenue means SUM(quantity * unit_price) from order_items unless the user says otherwise. State if cancelled orders are included.
"""


model = ChatAnthropic(model="claude-haiku-5-5")

agent = create_agent(
    model,
    tools=[list_tables, inspect_schema, execute_sql],
    system_prompt=SYSTEM_PROMPT,
)


def ask(question: str, history: list | None = None) -> str:
    messages = (history or []) + [{"role": "user", "content": question}]
    try:
        result = agent.invoke(
            {"messages": messages},
            {"recursion_limit": 25},
        )
    except Exception as e:
        if "recursion" in str(e).lower():
            return "Stopped: agent exceeded step limit. Try a simpler question."
        raise
    final = result["messages"][-1]
    if isinstance(final.content, str):
        return final.content
    return "\n".join(
        block["text"] for block in final.content
        if isinstance(block, dict) and block.get("type") == "text"
    )


if __name__ == "__main__":
    print("QueryPilot ready. Type a question, or 'exit'.")
    history = []
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if question:
            answer = ask(question, history)
            print("\nQueryPilot:", answer)
            history.append({"role": "user", "content": question})
            history.append({"role": "assistant", "content": answer})
            history = history[-6:]
