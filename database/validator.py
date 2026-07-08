import pandas as pd
from sqlalchemy import inspect
from sqlalchemy.engine import Engine

from database.mysql_manager import sanitize_table_name


def validate_dataframe(dataframe: pd.DataFrame) -> None:
    """Validate upload data before writing it to MySQL."""
    if dataframe.empty:
        raise ValueError("Uploaded file does not contain any rows.")
    if dataframe.columns.duplicated().any():
        duplicates = dataframe.columns[dataframe.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate columns found: {duplicates}")


def validate_table_schema(
    engine: Engine,
    dataframe: pd.DataFrame,
    table_name: str,
) -> tuple[bool, dict[str, list[str]] | None]:
    """Compare DataFrame columns with an existing database table."""
    inspector = inspect(engine)
    db_columns = [
        column["name"]
        for column in inspector.get_columns(sanitize_table_name(table_name))
    ]
    uploaded_columns = dataframe.columns.tolist()

    if db_columns == uploaded_columns:
        return True, None

    return False, {
        "database_columns": db_columns,
        "uploaded_columns": uploaded_columns,
        "missing_columns": [col for col in db_columns if col not in uploaded_columns],
        "extra_columns": [col for col in uploaded_columns if col not in db_columns],
    }
