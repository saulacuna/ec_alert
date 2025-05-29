import datetime
import decimal
from typing import Any

def sanitize_json(data: Any) -> Any:
    """
    Recursively converts non-serializable objects (e.g., datetime, Decimal) into JSON-serializable formats.

    Args:
        data (Any): Original data (dict, list, or primitive type).

    Returns:
        Any: Sanitized data, safe for json.dumps.
    """
    if isinstance(data, dict):
        return {k: sanitize_json(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [sanitize_json(item) for item in data]
    elif isinstance(data, (datetime.date, datetime.datetime)):
        return data.isoformat()
    elif isinstance(data, decimal.Decimal):
        return float(data)
    return data
