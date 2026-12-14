from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from src.core.logger import setup_logger
from src.utils.json_utils import strict_json_loads
from src.utils.paths import CONFIGS_DIR, MAPS_DIR, PROFILES_DIR


logger = setup_logger("ecu_manager")


class ECUManager:
    def __init__(self) -> None:
        self.logger = logger

    def load_profile(
        self, profile_filename: str, *, user_owned: bool = False
    ) -> dict[str, Any]:
        if (
            not isinstance(profile_filename, str)
            or Path(profile_filename).name != profile_filename
            or "/" in profile_filename
            or "\\" in profile_filename
            or not profile_filename.endswith(".json")
        ):
            raise ValueError("Nome de perfil inválido.")

        profile_dir = PROFILES_DIR if user_owned else CONFIGS_DIR
        profile_path = profile_dir / profile_filename
        if profile_path.is_symlink():
            raise ValueError("O perfil não pode ser um link simbólico.")
        if not profile_path.is_file():
            raise FileNotFoundError(f"Perfil não encontrado: {profile_path}")

        self.logger.info("Loading profile: %s", profile_path)
        data = strict_json_loads(profile_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("O perfil não contém um objeto JSON.")
        return data

    @staticmethod
    def _map_path(filename: str) -> Path | None:
        if (
            not isinstance(filename, str)
            or Path(filename).name != filename
            or "\\" in filename
            or not filename.endswith(".json")
        ):
            return None

        candidate = (MAPS_DIR / filename).resolve()
        try:
            candidate.relative_to(MAPS_DIR.resolve())
        except ValueError:
            return None
        return candidate

    @staticmethod
    def _finite_numeric_array(value: Any) -> bool:
        return (
            isinstance(value, list)
            and bool(value)
            and all(
                isinstance(item, (int, float))
                and not isinstance(item, bool)
                and math.isfinite(item)
                for item in value
            )
        )

    def validate_profile_maps(self, profile_data: dict[str, Any]) -> list[str]:
        missing: list[str] = []
        filename = profile_data.get("map")
        if filename is not None:
            map_path = self._map_path(filename)
            if map_path is None:
                missing.append(f"Referência de mapa inválida: {filename}")
            elif not map_path.is_file():
                missing.append(str(map_path))
        return missing

    def apply_profile(self, profile_filename: str) -> tuple[bool, list[str]]:
        """Validate a profile and its local map references; never writes to an ECU."""
        profile = self.load_profile(profile_filename)
        missing = self.validate_profile_maps(profile)
        if missing:
            self.logger.error(
                "Missing or invalid maps for profile %s: %s",
                profile_filename,
                missing,
            )
            return False, missing
        self.logger.info(
            "Profile validated locally; no ECU operation performed: %s",
            profile_filename,
        )
        return True, []

    def resolve_profile_map(
        self, profile_filename: str, *, user_owned: bool = False
    ) -> tuple[str, dict[str, list[float]]]:
        """Resolve only the explicit profile 'map' reference; never guess other JSON fields."""
        profile = self.load_profile(profile_filename, user_owned=user_owned)
        filename = profile.get("map")
        if not isinstance(filename, str) or not filename:
            raise ValueError("O perfil não contém uma referência explícita 'map' válida.")
        map_path = self._map_path(filename)
        if map_path is None:
            raise ValueError(f"Referência de mapa inválida: {filename}")
        if not map_path.is_file():
            raise FileNotFoundError(f"Mapa não encontrado: {filename}")
        map_data = strict_json_loads(map_path.read_text(encoding="utf-8"))
        if not isinstance(map_data, dict):
            raise ValueError("O mapa não contém um objeto JSON.")
        arrays = {
            key: values
            for key, values in map_data.items()
            if self._finite_numeric_array(values)
        }
        if not arrays:
            raise ValueError("O mapa não contém arrays numéricos válidos.")
        return filename, arrays

    def list_numeric_arrays(
        self, profile_filename: str, *, user_owned: bool = False
    ) -> dict[str, list[float]]:
        profile = self.load_profile(profile_filename, user_owned=user_owned)
        arrays: dict[str, list[float]] = {}

        # An explicit map reference is authoritative. Never let embedded profile
        # arrays silently shadow the map selected by the user.
        if "map" in profile:
            filename = profile["map"]
            if not isinstance(filename, str):
                return arrays
            map_path = self._map_path(filename)
            if map_path is None or not map_path.is_file():
                return arrays
            try:
                map_data = strict_json_loads(map_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, ValueError):
                self.logger.exception("Could not read map: %s", map_path)
                return arrays
            if not isinstance(map_data, dict):
                return arrays
            for map_key, map_values in map_data.items():
                if self._finite_numeric_array(map_values):
                    arrays[f"{filename}:{map_key}"] = map_values
            return arrays

        # Preserve compatibility for legacy profiles that store numeric arrays
        # inline and do not declare a map reference.
        for key, value in profile.items():
            if self._finite_numeric_array(value):
                arrays[key] = value
        return arrays
