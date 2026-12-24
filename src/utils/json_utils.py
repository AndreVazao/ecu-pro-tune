from __future__ import annotations

import json
import math
from typing import Any


def _reject_nonstandard_constant(value: str) -> None:
    raise ValueError(f"Constante JSON não permitida: {value}")


def _parse_finite_float(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError("Valor numérico JSON fora do intervalo finito.")
    return parsed


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject ambiguous JSON objects instead of silently keeping the last value."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Chave JSON duplicada: {key}")
        result[key] = value
    return result


def strict_json_loads(content: str) -> Any:
    """Decode JSON while rejecting duplicate keys and non-finite numeric values."""
    return json.loads(
        content,
        object_pairs_hook=_reject_duplicate_keys,
        parse_constant=_reject_nonstandard_constant,
        parse_float=_parse_finite_float,
    )
