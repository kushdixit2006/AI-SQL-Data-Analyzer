from sqlalchemy import inspect
from sqlalchemy.engine import Engine


def describe_schema(engine: Engine) -> str:
    """Return a compact text representation of database tables and columns."""
    inspector = inspect(engine)
    lines: list[str] = []

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        column_text = ", ".join(
            f"{column['name']} {column['type']}" for column in columns
        )
        lines.append(f"{table_name}({column_text})")

    return "\n".join(lines)
