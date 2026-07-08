import pandas as pd


def numeric_columns(dataframe: pd.DataFrame) -> list[str]:
    return dataframe.select_dtypes(include="number").columns.tolist()


def categorical_columns(dataframe: pd.DataFrame) -> list[str]:
    return dataframe.select_dtypes(exclude="number").columns.tolist()


def datetime_columns(dataframe: pd.DataFrame) -> list[str]:
    columns: list[str] = []
    for column in dataframe.columns:
        if pd.api.types.is_datetime64_any_dtype(dataframe[column]):
            columns.append(column)
            continue
        if any(token in column.lower() for token in ("date", "time", "month", "year")):
            columns.append(column)
    return columns
