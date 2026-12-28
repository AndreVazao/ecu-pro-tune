from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.core.profile_manager import ProfileManager
from src.core.rollback_manager import RollbackManager
from src.core.map_library import MapLibrary
from src.tuning.validators import validate_map_name, validate_numeric_map
from src.utils.json_utils import strict_json_loads
from src.utils.paths import CONFIGS_DIR


_STAGE_DELTAS: dict[str, float] = {
    "stage1": 1.0,
    "stage2": 2.0,
    "stage3": 3.0,
}


class StageSuggestionError(ValueError):
    """A requested simulated Stage suggestion cannot be produced safely."""


class StageApprovalError(RuntimeError):
    """A suggestion is stale or cannot be published as a new profile."""


@dataclass(frozen=True)
class StageChange:
    index: int
    original_value: float
    proposed_value: float
    delta: float
    reason: str


@dataclass(frozen=True)
class StageProposal:
    source_profile_name: str
    source_user_owned: bool
    source_profile_json: str
    source_map_name: str
    source_map_values: tuple[float, ...]
    stage: str
    delta: float
    changes: tuple[StageChange, ...]
    summary: str


@dataclass(frozen=True)
class StageApprovalResult:
    profile_path: Path
    map_path: Path
    backup_path: Path


class StageSuggestionEngine:
    """Generate explainable, simulation-only map proposals; never applies ECU data.

    The current map format contains normalized numeric points, not physical units.
    The fixed Stage deltas below are deliberately abstract simulation units and
    must not be interpreted as boost, fuel, ignition, torque or RPM calibration.
    """

    def __init__(
        self,
        *,
        profile_manager: ProfileManager | None = None,
        map_library: MapLibrary | None = None,
        rollback_manager: RollbackManager | None = None,
        configs_dir: Path | None = None,
    ) -> None:
        self.profile_manager = profile_manager or ProfileManager()
        self.map_library = map_library or MapLibrary()
        self.rollback_manager = rollback_manager or RollbackManager()
        self.configs_dir = Path(configs_dir) if configs_dir is not None else CONFIGS_DIR

    @staticmethod
    def _normalize_stage(stage: str) -> str:
        if not isinstance(stage, str):
            raise StageSuggestionError("Alvo Stage inválido; escolhe Stage 1, 2 ou 3.")
        normalized = stage.strip().casefold().replace(" ", "")
        if normalized not in _STAGE_DELTAS:
            raise StageSuggestionError("Alvo Stage inválido; escolhe Stage 1, 2 ou 3.")
        return normalized

    @staticmethod
    def _profile_filename(name: str) -> str:
        valid, reason = validate_map_name(name)
        if not valid:
            raise StageSuggestionError(f"Nome de perfil inválido: {reason}")
        if name.strip().casefold().endswith(".json"):
            raise StageSuggestionError("Indica o nome do perfil sem a extensão .json.")
        return f"{name.strip()}.json"

    def _load_source_profile(
        self, profile_name: str, *, user_owned: bool
    ) -> dict[str, Any]:
        filename = self._profile_filename(profile_name)
        if user_owned:
            source = self.profile_manager.base_dir / filename
            if source.is_symlink():
                raise StageSuggestionError(
                    "O perfil de origem não pode ser um link simbólico."
                )
            profile = self.profile_manager.load_saved_profile(profile_name)
            if profile is None:
                raise FileNotFoundError(f"Perfil do utilizador não encontrado: {filename}")
            return profile

        source = self.configs_dir / filename
        if source.is_symlink():
            raise StageSuggestionError("O perfil de origem não pode ser um link simbólico.")
        if not source.is_file():
            raise FileNotFoundError(f"Perfil de configuração não encontrado: {filename}")
        data = strict_json_loads(source.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise StageSuggestionError("O perfil de origem não contém um objeto JSON.")
        return data

    @staticmethod
    def _map_stem(filename: str) -> str:
        if (
            not isinstance(filename, str)
            or Path(filename).name != filename
            or "/" in filename
            or "\\" in filename
            or Path(filename).suffix.casefold() != ".json"
        ):
            raise StageSuggestionError("Referência de mapa inválida; esperado nome JSON local.")
        stem = Path(filename).stem
        valid, reason = validate_map_name(stem)
        if not valid:
            raise StageSuggestionError(f"Referência de mapa inválida: {reason}")
        return stem

    def propose(
        self, profile_name: str, stage: str, *, user_owned: bool
    ) -> StageProposal:
        """Build a proposal without writing profiles, maps, backups or ECU data."""
        normalized_stage = self._normalize_stage(stage)
        profile = self._load_source_profile(profile_name, user_owned=user_owned)
        map_name = profile.get("map")
        if not isinstance(map_name, str) or not map_name:
            raise StageSuggestionError(
                "O perfil tem de indicar explicitamente o mapa de origem."
            )

        try:
            original_values = self.map_library.load_map(self._map_stem(map_name))
        except (OSError, ValueError) as exc:
            raise StageSuggestionError(f"Mapa de origem inválido: {exc}") from exc

        delta = _STAGE_DELTAS[normalized_stage]
        proposed_values: list[float] = []
        changes: list[StageChange] = []
        for index, original in enumerate(original_values):
            proposed = original + delta
            valid, reason = validate_numeric_map([proposed], -100.0, 100.0)
            if not valid:
                raise StageSuggestionError(
                    f"Proposta {normalized_stage.upper()} rejeitada no ponto {index}: {reason}"
                )
            proposed_values.append(proposed)
            changes.append(
                StageChange(
                    index=index,
                    original_value=original,
                    proposed_value=proposed,
                    delta=delta,
                    reason=(
                        f"Ponto {index}: +{delta:.1f} unidade(s) simulada(s) "
                        f"para o alvo {normalized_stage.upper()}; "
                        "ajuste abstrato, sem correspondência a uma grandeza física."
                    ),
                )
            )

        valid, reason = validate_numeric_map(proposed_values, -100.0, 100.0)
        if not valid:
            raise StageSuggestionError(f"Proposta rejeitada pelos limites de segurança: {reason}")

        return StageProposal(
            source_profile_name=profile_name,
            source_user_owned=user_owned,
            source_profile_json=json.dumps(
                profile, sort_keys=True, separators=(",", ":"), allow_nan=False
            ),
            source_map_name=map_name,
            source_map_values=tuple(original_values),
            stage=normalized_stage,
            delta=delta,
            changes=tuple(changes),
            summary=(
                f"{normalized_stage.upper()}: {len(changes)} pontos avaliados; "
                f"delta abstrato de +{delta:.1f}; intervalo permitido -100..100. "
                "Nada foi gravado ou aplicado."
            ),
        )

    def approve(
        self,
        proposal: StageProposal,
        *,
        new_profile_name: str,
        approved: bool,
    ) -> StageApprovalResult:
        """Publish a new user profile only after explicit approval=True."""
        if approved is not True:
            raise PermissionError("A aprovação manual explícita é obrigatória.")
        if not isinstance(proposal, StageProposal):
            raise TypeError("Proposta Stage inválida.")

        new_filename = self._profile_filename(new_profile_name)
        map_stem = self._new_map_stem(new_profile_name, proposal.stage)
        map_filename = f"{map_stem}.json"
        new_profile_path = self.profile_manager.base_dir / new_filename
        new_map_path = self.map_library.maps_dir / map_filename

        if new_profile_path.exists() or new_profile_path.is_symlink():
            raise FileExistsError(f"Já existe um perfil chamado '{new_profile_name}'.")
        if new_map_path.exists() or new_map_path.is_symlink():
            raise FileExistsError(f"Já existe um mapa chamado '{map_stem}'.")

        current_profile = self._load_source_profile(
            proposal.source_profile_name, user_owned=proposal.source_user_owned
        )
        current_profile_json = json.dumps(
            current_profile, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        if current_profile_json != proposal.source_profile_json:
            raise StageApprovalError("O perfil original mudou desde a criação da proposta.")

        try:
            current_map = self.map_library.load_map(self._map_stem(proposal.source_map_name))
        except (OSError, ValueError) as exc:
            raise StageApprovalError(f"O mapa original deixou de ser válido: {exc}") from exc
        if tuple(current_map) != proposal.source_map_values:
            raise StageApprovalError("O mapa original mudou desde a criação da proposta.")

        # Recompute the complete proposal so callers cannot forge its contents.
        fresh_proposal = self.propose(
            proposal.source_profile_name,
            proposal.stage,
            user_owned=proposal.source_user_owned,
        )
        if fresh_proposal != proposal:
            raise StageApprovalError("A proposta foi alterada ou deixou de corresponder à origem.")

        source_filename = self._profile_filename(proposal.source_profile_name)
        backup = (
            self.rollback_manager.backup_profile(source_filename)
            if proposal.source_user_owned
            else self.rollback_manager.backup_config_profile(source_filename)
        )
        if backup is None:
            raise StageApprovalError("Não foi possível criar o backup do perfil original.")

        proposed_values = [change.proposed_value for change in proposal.changes]
        valid, reason = validate_numeric_map(proposed_values, -100.0, 100.0)
        if not valid:
            raise StageApprovalError(f"A proposta deixou de respeitar os limites: {reason}")

        self.map_library.maps_dir.mkdir(parents=True, exist_ok=True)
        self._publish_map_create_only(new_map_path, proposed_values)
        new_profile = dict(current_profile)
        new_profile["Profile_Name"] = new_profile_name.strip()
        new_profile["map"] = map_filename
        new_profile["stage_suggestion"] = {
            "stage": proposal.stage,
            "source_profile": source_filename,
            "approval": "manual",
            "simulation_only": True,
            "delta_simulation_units": proposal.delta,
        }
        try:
            profile_path = self.profile_manager.create_profile(
                new_profile_name, new_profile
            )
        except Exception:
            # Remove only the map file this call created; never touch source data.
            new_map_path.unlink(missing_ok=True)
            raise

        return StageApprovalResult(
            profile_path=profile_path,
            map_path=new_map_path,
            backup_path=backup,
        )

    @staticmethod
    def _new_map_stem(profile_name: str, stage: str) -> str:
        suffix = f"_{stage}_map"
        prefix = profile_name.strip()[: 80 - len(suffix)]
        stem = f"{prefix}{suffix}"
        valid, reason = validate_map_name(stem)
        if not valid:
            raise StageSuggestionError(f"Nome do novo mapa inválido: {reason}")
        return stem

    @staticmethod
    def _publish_map_create_only(path: Path, values: list[float]) -> None:
        serialized = json.dumps(
            {"values": values}, indent=2, ensure_ascii=False, allow_nan=False
        ) + "\n"
        temporary: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                prefix=f".{path.name}.",
                suffix=".tmp",
                dir=path.parent,
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                stream.write(serialized)
                stream.flush()
                os.fsync(stream.fileno())
            # Atomic create-if-absent: an existing map is never overwritten.
            os.link(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
