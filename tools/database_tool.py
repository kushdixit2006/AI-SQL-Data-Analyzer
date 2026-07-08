import pandas as pd
from sqlalchemy.engine import Engine

from database.mysql_manager import (
    append_dataframe,
    create_table,
    list_tables,
    table_exists,
)
from database.uploader import FileUploader
from database.validator import validate_dataframe, validate_table_schema


class DatabaseTool:
    """Database upload and schema-management operations."""

    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def load_file(self, uploaded_file) -> pd.DataFrame:
        dataframe = FileUploader.load_file(uploaded_file)
        validate_dataframe(dataframe)
        return dataframe

    def create_table(self, dataframe: pd.DataFrame, table_name: str) -> str:
        if table_exists(self.engine, table_name):
            raise ValueError("Table already exists.")
        validate_dataframe(dataframe)
        return create_table(self.engine, dataframe, table_name)

    def append_table(self, dataframe: pd.DataFrame, table_name: str) -> str:
        valid, details = validate_table_schema(self.engine, dataframe, table_name)
        if not valid:
            raise ValueError(f"Column mismatch: {details}")
        return append_dataframe(self.engine, dataframe, table_name)

    def list_tables(self) -> list[str]:
        return list_tables(self.engine)
