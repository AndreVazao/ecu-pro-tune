from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from src.utils.json_utils import strict_json_loads
from src.utils.paths import PROFILES_DIR, CONFIGS_DIR, ensure_directories


class ProfileManager:
    def __init__(self, base_dir: Path | None = None) -> None:
        ensure_directories()
        self.base_dir = Path(base_dir) if base_dir is not None else PROFILES_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _profile_path(name: str, base_dir: Path) -> Path:
        if not isinstance(name, str):
            raise ValueError("Nome de perfil inválido.")
        cleaned = name.strip()
        if (
            not cleaned
            or cleaned in {".", ".."}
            or Path(cleaned).name != cleaned
            or "/" in cleaned
            or "\\" in cleaned
            or cleaned.endswith(".json")
        ):
            raise ValueError("Nome de perfil inválido.")
        return base_dir / f"{cleaned}.json"

    @staticmethod
    def _reject_symlink(target: Path, description: str) -> None:
        # Check before exists(): exists() follows links and returns False for
        # dangling links, which would otherwise hide an unsafe path.
        if target.is_symlink():
            raise ValueError(f"{description} não pode ser um link simbólico.")

    def list_saved_profiles(self) -> list[str]:
        return sorted(
            file.stem for file in self.base_dir.glob("*.json") if file.is_file()
        )

    def list_config_profiles(self) -> list[str]:
        return sorted(
            file.name for file in CONFIGS_DIR.glob("*.json") if file.is_file()
        )

    def save_profile(self, name: str, data: dict[str, Any]) -> Path:
        if not isinstance(data, dict):
            raise TypeError("Os dados do perfil têm de ser um objeto.")
        target = self._profile_path(name, self.base_dir)
        serialized = json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )

        temporary: Path | None = None
        try:
            # Create a unique temporary file in the destination directory so
            # concurrent saves never share a fixed ".tmp" path.
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                prefix=f".{target.name}.",
                suffix=".tmp",
                dir=target.parent,
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                stream.write(serialized)
                stream.flush()
                os.fsync(stream.fileno())

            # The temporary file is closed before replacement for Windows.
            # os.replace via Path.replace is atomic on the same filesystem.
            temporary.replace(target)
            temporary = None
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    # Preserve the original write/replace exception.
                    pass

        return target

    def create_profile(self, name: str, data: dict[str, Any]) -> Path:
        """Create a new user profile atomically without replacing an existing one."""
        if not isinstance(data, dict):
            raise TypeError("Os dados do perfil têm de ser um objeto.")
        target = self._profile_path(name, self.base_dir)
        serialized = json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )

        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                prefix=f".{target.name}.",
                suffix=".tmp",
                dir=target.parent,
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                stream.write(serialized)
                stream.flush()
                os.fsync(stream.fileno())

            # Atomic create-if-absent: an approval can never overwrite a profile.
            os.link(temporary, target)
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass

        return target

    def load_saved_profile(self, name: str) -> dict[str, Any] | None:
        target = self._profile_path(name, self.base_dir)
        self._reject_symlink(target, "O perfil")
        if not target.exists():
            return None
        data = strict_json_loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("O ficheiro de perfil não contém um objeto JSON.")
        return data

    def load_config_profile(self, filename: str) -> dict[str, Any] | None:
        if (
            not isinstance(filename, str)
            or Path(filename).name != filename
            or "/" in filename
            or "\\" in filename
            or not filename.endswith(".json")
        ):
            raise ValueError("Nome de configuração inválido.")
        target = CONFIGS_DIR / filename
        self._reject_symlink(target, "A configuração")
        if not target.exists():
            return None
        data = strict_json_loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("A configuração não contém um objeto JSON.")
        return data
