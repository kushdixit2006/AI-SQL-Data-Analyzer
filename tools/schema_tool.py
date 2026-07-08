from sqlalchemy.engine import Engine

from database.schema import describe_schema


class SchemaTool:
    """Expose database schema information."""

    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def run(self) -> str:
        return describe_schema(self.engine)
