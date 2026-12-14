from __future__ import annotations

import math
import re
from typing import Iterable


_RESERVED_WINDOWS_DEVICE_NAMES = frozenset(
    {"con", "prn", "aux", "nul", "conin$", "conout$"}
)


def _is_reserved_windows_device_name(name: str) -> bool:
    # Windows reserves device names even when a file extension is appended.
    # Trailing spaces/dots before the first dot are normalized by Win32 paths.
    stem = name.split(".", 1)[0].rstrip(" .").casefold()
    if stem in _RESERVED_WINDOWS_DEVICE_NAMES:
        return True
    return re.fullmatch(r"(?:com|lpt)[1-9¹²³]", stem, flags=re.IGNORECASE) is not None


def _is_numeric(value: object) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _is_finite_number(value: object) -> bool:
    if not _is_numeric(value):
        return False
    try:
        return math.isfinite(value)
    except (OverflowError, TypeError):
        return False


def clamp(value: float, minimum: float, maximum: float) -> float:
    if not all(_is_finite_number(item) for item in (value, minimum, maximum)):
        raise ValueError("O valor e os limites têm de ser números finitos.")
    if minimum > maximum:
        raise ValueError("O limite mínimo não pode exceder o máximo.")
    return max(minimum, min(maximum, value))


def validate_numeric_map(
    values: Iterable[float], minimum: float, maximum: float
) -> tuple[bool, str]:
    if (
        not _is_finite_number(minimum)
        or not _is_finite_number(maximum)
        or minimum > maximum
    ):
        return False, "Intervalo de validação inválido."

    data = list(values)
    if not data:
        return False, "Mapa vazio."

    for value in data:
        if not _is_numeric(value):
            return False, "Todos os valores devem ser numéricos."
        if not _is_finite_number(value):
            return False, "Todos os valores devem ser finitos."
        if value < minimum or value > maximum:
            return False, f"Valor fora do intervalo permitido: {minimum}..{maximum}."

    return True, "OK"


def validate_map_name(name: str) -> tuple[bool, str]:
    if not isinstance(name, str):
        return False, "Nome inválido."

    cleaned = name.strip()
    if not cleaned:
        return False, "Nome obrigatório."
    if len(cleaned) > 80:
        return False, "Nome demasiado longo."
    if cleaned in {".", ".."} or re.search(r'[<>:"/\\|?*\x00-\x1f]', cleaned):
        return False, "O nome contém caracteres não permitidos."
    if cleaned.endswith((" ", ".")):
        return False, "O nome não pode terminar com espaço ou ponto."
    if _is_reserved_windows_device_name(cleaned):
        return False, "O nome corresponde a um dispositivo reservado do Windows."

    return True, "OK"
