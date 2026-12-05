from __future__ import annotations

import os
import re
import tempfile
import time
from datetime import datetime
from pathlib import Path, PureWindowsPath

from src.utils.json_utils import strict_json_loads
from src.utils.paths import BACKUPS_DIR, CONFIGS_DIR, PROFILES_DIR, ensure_directories


_BACKUP_PATTERN = re.compile(
    r"^(?P<profile>.+\\.json)_(?P<date>\\d{8})_(?P<time>\\d{6})(?:_(?P<sequence>\\d{3}))?\\.bak\\.json$"
)
_RESTORE_TEMP_PATTERN = ".*.restore.tmp"
_STALE_RESTORE_TEMP_SECONDS = 24 * 60 * 60


class RollbackManager:
    """Back up user profiles; bundled configuration files are never restore targets."""

    def __init__(
        self,
        profiles_dir: Path | None = None,
        backups_dir: Path | None = None,
        configs_dir: Path | None = None,
    ) -> None:
        ensure_directories()
        self.profiles_dir = Path(profiles_dir) if profiles_dir is not None else PROFILES_DIR
        self.backups_dir = Path(backups_dir) if backups_dir is not None else BACKUPS_DIR
        self.configs_dir = Path(configs_dir) if configs_dir is not None else CONFIGS_DIR
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        self.cleanup_stale_restore_temps()

    @staticmethod
    def _safe_profile_filename(filename: str) -> bool:
        if not isinstance(filename, str) or not filename.endswith(".json"):
            return False
        windows_name = PureWindowsPath(filename)
        stem = windows_name.stem.rstrip(" .").upper()
        reserved = {"CON", "PRN", "AUX", "NUL"} | {
            f"{prefix}{number}"
            for prefix in ("COM", "LPT")
            for number in range(1, 10)
        }
        return (
            windows_name.name == filename
            and "/" not in filename
            and "\\\\" not in filename
            and not any(character in filename for character in '<>:"|?*')
            and not filename.endswith((" ", "."))
            and stem not in reserved
        )

    @classmethod
    def profile_filename_from_backup(cls, backup_filename: str) -> str:
        if (
            not isinstance(backup_filename, str)
            or Path(backup_filename).name != backup_filename
            or "/" in backup_filename
            or "\\\\" in backup_filename
        ):
            raise ValueError("Nome de backup inválido.")
        match = _BACKUP_PATTERN.fullmatch(backup_filename)
        if match is None:
            raise ValueError("Formato de backup inválido.")
        profile_filename = match.group("profile")
        if not cls._safe_profile_filename(profile_filename):
            raise ValueError("O backup contém um nome de perfil inválido.")
        return profile_filename

    def get_restore_target(self, backup_filename: str) -> Path | None:
        """Return the user-profile destination for a listed backup without writing."""
        profile_filename = self.profile_filename_from_backup(backup_filename)
        source = self.backups_dir / backup_filename
        if source.is_symlink():
            raise ValueError("O backup não pode ser um link simbólico.")
        if not source.is_file():
            return None
        return self.profiles_dir / profile_filename

    def _backup_source(self, profile_filename: str, source_dir: Path) -> Path | None:
        if not self._safe_profile_filename(profile_filename):
            raise ValueError("Nome de perfil inválido.")
        source = source_dir / profile_filename
        if source.is_symlink():
            raise ValueError("O perfil de origem não pode ser um link simbólico.")
        if not source.is_file():
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        source_bytes = source.read_bytes()
        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=self.backups_dir,
                prefix=".ecu-backup-",
                suffix=".tmp",
                delete=False,
            ) as stream:
                stream.write(source_bytes)
                stream.flush()
                os.fsync(stream.fileno())
                temporary = Path(stream.name)

            for _ in range(1000):
                destination = self._next_backup_path(profile_filename, timestamp)
                try:
                    os.link(temporary, destination)
                except FileExistsError:
                    continue
                return destination
            raise RuntimeError("Limite de backups concorrentes excedido.")
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def backup_profile(self, profile_filename: str) -> Path | None:
        """Back up a profile owned by the user (PROFILES_DIR)."""
        return self._backup_source(profile_filename, self.profiles_dir)

    def backup_config_profile(self, profile_filename: str) -> Path | None:
        """Snapshot a bundled template; any restore becomes a user-owned profile."""
        return self._backup_source(profile_filename, self.configs_dir)

    def _next_backup_path(self, profile_filename: str, timestamp: str) -> Path:
        first = self.backups_dir / f"{profile_filename}_{timestamp}.bak.json"
        if not first.exists() and not first.is_symlink():
            return first
        for sequence in range(1, 1000):
            candidate = (
                self.backups_dir
                / f"{profile_filename}_{timestamp}_{sequence:03d}.bak.json"
            )
            if not candidate.exists() and not candidate.is_symlink():
                return candidate
        raise RuntimeError("Limite de backups no mesmo segundo excedido.")

    def list_backups(self) -> list[str]:
        return sorted(
            (
                file.name
                for file in self.backups_dir.glob("*.bak.json")
                if file.is_file()
                and not file.is_symlink()
                and _BACKUP_PATTERN.fullmatch(file.name)
            ),
            reverse=True,
        )

    def cleanup_stale_restore_temps(
        self, max_age_seconds: int = _STALE_RESTORE_TEMP_SECONDS
    ) -> int:
        """Remove only abandoned restore temp files older than the safety window."""
        if max_age_seconds < 0:
            raise ValueError("A idade mínima tem de ser não negativa.")
        cutoff = time.time() - max_age_seconds
        removed = 0
        for candidate in self.profiles_dir.glob(_RESTORE_TEMP_PATTERN):
            if candidate.is_symlink():
                continue
            try:
                if candidate.stat().st_mtime < cutoff:
                    candidate.unlink()
                    removed += 1
            except FileNotFoundError:
                continue
        return removed

    def restore_backup(
        self, backup_filename: str, *, overwrite: bool = False
    ) -> Path | None:
        destination = self.get_restore_target(backup_filename)
        if destination is None:
            return None

        source = self.backups_dir / backup_filename
        try:
            backup_text = source.read_text(encoding="utf-8")
            restored_data = strict_json_loads(backup_text)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            raise ValueError("O backup não contém JSON válido.") from exc
        if not isinstance(restored_data, dict):
            raise ValueError("O backup não contém um objeto JSON.")

        # A symlink destination is never followed or replaced implicitly.
        if destination.is_symlink():
            raise ValueError("O destino do perfil não pode ser um link simbólico.")
        if destination.exists() and not overwrite:
            raise FileExistsError(
                f"Já existe um perfil do utilizador com o nome {destination.name}."
            )

        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\\n",
                prefix=f".{destination.name}.",
                suffix=".restore.tmp",
                dir=self.profiles_dir,
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                stream.write(backup_text)
                stream.flush()
                os.fsync(stream.fileno())

            if overwrite:
                temporary.replace(destination)
            else:
                # Atomic create-if-absent prevents a concurrent profile from being lost.
                try:
                    os.link(temporary, destination)
                except FileExistsError as exc:
                    raise FileExistsError(
                        f"Já existe um perfil do utilizador com o nome {destination.name}."
                    ) from exc
            temporary.unlink(missing_ok=True)
            temporary = None
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return destination
