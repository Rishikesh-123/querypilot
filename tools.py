import sqlite3

DB_PATH = "ecommerce.db"

def list_tables() -> list[str]:
    """Return the names of all user tables in the database."""
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    con.close()
    return [row[0] for row in rows]

def inspect_schema(table_name: str) -> str:
    """Return columns and foreign keys for one table."""
    if table_name not in list_tables():
        return f"Error: table '{table_name}' does not exist. Available: {list_tables()}"
    con = sqlite3.connect(DB_PATH)
    columns = con.execute(f"PRAGMA table_info({table_name})").fetchall()
    fks = con.execute(f"PRAGMA foreign_key_list({table_name})").fetchall()
    con.close()
    lines = [f"Table: {table_name}"]
    for _, name, col_type, not_null, _, pk in columns:
        lines.append(f"  {name} {col_type}" + (" PRIMARY KEY" if pk else "") + (" NOT NULL" if not_null else ""))
    for fk in fks:
        lines.append(f"  FOREIGN KEY {fk[3]} -> {fk[2]}({fk[4]})")
    return "\n".join(lines)

import re

FORBIDDEN = {"insert", "update", "delete", "drop", "alter", "create", "replace", "truncate", "pragma", "attach", "detach", "vacuum", "reindex"}

def execute_sql(query: str) -> str:
    """Run one read-only SELECT query and return rows as text."""
    cleaned = query.strip().rstrip(";").strip()
    if ";" in cleaned:
        return "Error: only one SQL statement is allowed."
    words = re.findall(r"[a-zA-Z_]+", cleaned.lower())
    if not words or words[0] not in {"select", "with"}:
        return "Error: only SELECT queries are allowed."
    blocked = FORBIDDEN.intersection(words)
    if blocked:
        return f"Error: blocked keyword(s): {', '.join(sorted(blocked))}. Read-only queries only."
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        cur = con.execute(cleaned)
        rows = cur.fetchmany(101)
        columns = [d[0] for d in cur.description] if cur.description else []
    except sqlite3.Error as e:
        return f"Error: {e}"
    finally:
        con.close()
    if not rows:
        return "No rows returned."
    lines = [" | ".join(columns)]
    lines += [" | ".join(str(v) for v in row) for row in rows[:100]]
    if len(rows) > 100:
        lines.append("... truncated at 100 rows")
    return "\n".join(lines)
