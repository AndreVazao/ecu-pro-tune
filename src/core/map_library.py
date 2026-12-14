from __future__ import annotations

from pathlib import Path
from typing import Any

from src.tuning.validators import validate_map_name, validate_numeric_map
from src.utils.json_utils import strict_json_loads
from src.utils.paths import MAPS_DIR


class MapLibrary:
    """Safe local map listing/loading; no ECU interaction."""

    def __init__(self, maps_dir: Path | None = None) -> None:
        self.maps_dir = Path(maps_dir) if maps_dir is not None else MAPS_DIR

    def list_maps(self) -> list[str]:
        if not self.maps_dir.is_dir():
            return []
        names: list[str] = []
        for candidate in self.maps_dir.glob("*.json"):
            if not candidate.is_file():
                continue
            valid, _ = validate_map_name(candidate.stem)
            if valid:
                names.append(candidate.stem)
        return sorted(names, key=str.casefold)

    def load_map(self, name: str) -> list[float]:
        valid, reason = validate_map_name(name)
        if not valid:
            raise ValueError(reason)
        target = self.maps_dir / f"{name}.json"
        resolved = target.resolve()
        try:
            resolved.relative_to(self.maps_dir.resolve())
        except ValueError as exc:
            raise ValueError("Referência de mapa fora da biblioteca.") from exc
        if not target.is_file():
            raise FileNotFoundError(f"Mapa não encontrado: {name}")
        data: Any = strict_json_loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != {"values"}:
            raise ValueError("Formato de mapa inválido; esperado objeto com 'values'.")
        values = data["values"]
        valid_values, reason = validate_numeric_map(values, -100.0, 100.0)
        if not valid_values:
            raise ValueError(f"Mapa inválido: {reason}")
        return [float(value) for value in values]
