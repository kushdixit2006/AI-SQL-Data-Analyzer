import pandas as pd


def is_non_empty_dataframe(value: object) -> bool:
    return isinstance(value, pd.DataFrame) and not value.empty
