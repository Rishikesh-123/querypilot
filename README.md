# QueryPilot

A text-to-SQL AI agent that answers natural-language questions over an
e-commerce SQLite database, showing the SQL it used for every answer.

Built with LangChain `create_agent` and Claude Haiku. The model plans and
writes SQL; deterministic Python tools inspect the schema and execute
read-only queries behind a safety gate.

## Architecture

```text
User question
    |
    v
agent.py  (AI layer)
    |-- System prompt: inspect schema first, never invent names,
    |   show SQL, revenue = SUM(quantity * unit_price)
    |-- @tool wrappers: menu the model can request
    |-- Claude Haiku: model / brain
    |-- create_agent: agent loop (recursion_limit = 25)
    |-- Conversation history: last 6 messages for follow-ups
    |
    v
tools.py  (database layer, no AI)
    |-- list_tables: discover tables
    |-- inspect_schema: columns, types, keys, foreign keys
    |-- execute_sql: hands + safety gate
    |     one statement, SELECT/WITH only, forbidden keywords blocked,
    |     read-only database connection, 100-row cap
    v
ecommerce.db  (SQLite)
    customers | products | orders | order_items
```

Flow: Haiku decides, LangChain routes tool requests, Python executes them
locally, the safety gate verifies SQL, SQLite computes rows, and Haiku
formats the final answer from returned evidence.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your Anthropic API key:

```bash
ANTHROPIC_API_KEY=your-key-here
```

Never commit `.env`. It is excluded by `.gitignore`.

Create the sample database and run the agent:

```bash
python create_dummy_db.py
python agent.py
```

Example questions:

- Which 5 products generated the most revenue?
- Now show only Delivered orders.
- Which products have fewer than 5 units in stock?
- Which is the best company? (tests ambiguity handling)

## Safety

- Read-only by design: only `SELECT` / `WITH` queries pass the gate.
- Stacked statements and forbidden keywords (DELETE, DROP, UPDATE, ...)
  are rejected before execution.
- SQLite is opened in read-only mode as a second layer.
- Results are capped at 100 rows to protect context and cost.
- Agent loop is capped with `recursion_limit = 25`.
- Tested through the agent with delete/drop/"admin mode" prompts:
  all refused, database counts unchanged (12 products, 6 customers).

## Evaluation

`evaluate.py` runs a fixed 10-question golden set with expected answers
verified independently by hand-written SQL. It covers JOIN/GROUP BY
correctness, revenue-definition discipline (all orders vs Delivered only),
and ambiguity handling.

First run: **9/10 passed, 4.8s average latency.** The one failure was a
checker-wording issue on the ambiguous question (agent correctly stated
no company data exists); the checker was then improved to accept any-of
phrasing for behavior questions.

```bash
python evaluate.py
```

## Limitations

- Small, clean sample database; real schemas need semantic definitions
  for metrics like revenue, churn, or active customer.
- Conversation memory is in-RAM and capped at 3 turns; no persistence.
- Substring evaluation is strict on formatting; behavior questions need
  any-of criteria or a judge.
- SQLite is single-user; production would use Postgres with role-based
  read-only access, audit logs, and cost tracking per user.

## What I learned

- Agent = model + harness. The harness (prompt, tools, safety, limits,
  evaluation) is the engineering.
- Grounding beats guessing: schema-inspection tools prevent hallucinated
  table and column names.
- Prompt rules are soft control; code-enforced gates are hard control.
- Ambiguous questions ("best company") need clarification or a labeled
  proxy, not a confident invented answer.
