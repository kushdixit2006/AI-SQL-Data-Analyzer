def coalesce_text(*values: str | None) -> str:
    return next((value for value in values if value), "")
