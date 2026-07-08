import json
from typing import Any


def parse_json_object(value: str) -> dict[str, Any]:
    return json.loads(value)
