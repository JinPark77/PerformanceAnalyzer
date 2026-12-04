import math
from dataclasses import asdict, is_dataclass
from datetime import datetime
from pathlib import Path

import numpy as np


def to_serializable(value):

    # Dataclass
    if is_dataclass(value):
        converted_dict = asdict(value)
        return to_serializable(converted_dict)

    # Dictionary
    if isinstance(value, dict):
        result = {}

        for key, item in value.items():
            converted_item = to_serializable(item)
            result[str(key)] = converted_item

        return result

    # List or Tuple
    if isinstance(value, (list, tuple)):
        result = []

        for item in value:
            converted_item = to_serializable(item)
            result.append(converted_item)

        return result

    # NumPy Scalar
    if isinstance(value, np.generic):
        converted_value = value.item()
        return to_serializable(converted_value)

    # Path
    if isinstance(value, Path):
        return str(value)

    # Datetime
    if isinstance(value, datetime):
        return value.isoformat()

    # Float
    if isinstance(value, float):
        if math.isfinite(value):
            return value
        else:
            return None

    # Other types
    return value