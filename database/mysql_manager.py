import re
import pandas as pd

from sqlalchemy import inspect


# --------------------------------------------------
# Sanitize Table Name
# --------------------------------------------------

def sanitize_table_name(table_name: str) -> str:
    """
    Convert a table name into a valid MySQL table name.
    """

    table_name = table_name.strip().lower()

    table_name = re.sub(r"\s+", "_", table_name)

    table_name = re.sub(r"[^a-zA-Z0-9_]", "", table_name)

    if table_name and table_name[0].isdigit():
        table_name = f"table_{table_name}"

    return table_name


# --------------------------------------------------
# Create Table
# --------------------------------------------------

def create_table(
    engine,
    dataframe: pd.DataFrame,
    table_name: str
):

    table_name = sanitize_table_name(table_name)

    dataframe.to_sql(
        name=table_name,
        con=engine,
        index=False,
        if_exists="fail"
    )

    return table_name


# --------------------------------------------------
# Append Data
# --------------------------------------------------

def append_dataframe(
    engine,
    dataframe: pd.DataFrame,
    table_name: str
):

    table_name = sanitize_table_name(table_name)

    dataframe.to_sql(
        name=table_name,
        con=engine,
        index=False,
        if_exists="append"
    )

    return table_name


# --------------------------------------------------
# Replace Table
# --------------------------------------------------

def replace_table(
    engine,
    dataframe: pd.DataFrame,
    table_name: str
):

    table_name = sanitize_table_name(table_name)

    dataframe.to_sql(
        name=table_name,
        con=engine,
        index=False,
        if_exists="replace"
    )

    return table_name


# --------------------------------------------------
# List Tables
# --------------------------------------------------

def list_tables(engine):

    inspector = inspect(engine)

    return inspector.get_table_names()


# --------------------------------------------------
# Check Table Exists
# --------------------------------------------------

def table_exists(
    engine,
    table_name: str
):

    inspector = inspect(engine)

    return inspector.has_table(
        sanitize_table_name(table_name)
    )


# --------------------------------------------------
# Delete Table
# --------------------------------------------------

def delete_table(
    engine,
    table_name: str
):

    table_name = sanitize_table_name(table_name)

    with engine.begin() as connection:

        connection.exec_driver_sql(
            f"DROP TABLE IF EXISTS `{table_name}`"
        )


# --------------------------------------------------
# Validate Columns
# --------------------------------------------------

def validate_columns(
    engine,
    dataframe: pd.DataFrame,
    table_name: str
):
    """
    Compare uploaded DataFrame columns with MySQL table columns.

    Returns:
        (True, None) if columns match

        (False, details) if mismatch
    """

    table_name = sanitize_table_name(table_name)

    inspector = inspect(engine)

    db_columns = [
        column["name"]
        for column in inspector.get_columns(table_name)
    ]

    uploaded_columns = dataframe.columns.tolist()

    if db_columns == uploaded_columns:

        return True, None

    missing_columns = [
        col
        for col in db_columns
        if col not in uploaded_columns
    ]

    extra_columns = [
        col
        for col in uploaded_columns
        if col not in db_columns
    ]

    details = {
        "database_columns": db_columns,
        "uploaded_columns": uploaded_columns,
        "missing_columns": missing_columns,
        "extra_columns": extra_columns,
    }

    return False, details