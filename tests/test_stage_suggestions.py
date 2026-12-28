from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.core.map_library import MapLibrary
from src.core.profile_manager import ProfileManager
from src.core.rollback_manager import RollbackManager
from src.tuning.stage_suggestions import (
    StageApprovalError,
    StageSuggestionEngine,
    StageSuggestionError,
)


def make_engine(tmp_path: Path) -> tuple[StageSuggestionEngine, ProfileManager, Path, Path, Path]:
    profiles = tmp_path / "profiles"
    maps = tmp_path / "maps"
    configs = tmp_path / "configs"
    backups = tmp_path / "backups"
    for directory in (profiles, maps, configs, backups):
        directory.mkdir(parents=True, exist_ok=True)

    manager = ProfileManager(base_dir=profiles)
    library = MapLibrary(maps_dir=maps)
    rollback = RollbackManager(
        profiles_dir=profiles,
        backups_dir=backups,
        configs_dir=configs,
    )
    engine = StageSuggestionEngine(
        profile_manager=manager,
        map_library=library,
        rollback_manager=rollback,
        configs_dir=configs,
    )
    return engine, manager, maps, configs, backups


def add_user_profile(
    manager: ProfileManager, maps: Path, values: list[float]
) -> dict[str, object]:
    (maps / "daily_map.json").write_text(
        json.dumps({"values": values}), encoding="utf-8"
    )
    original = {
        "Profile_Name": "Daily",
        "rpm_limit": 6200,
        "boost_target": 1.0,
        "map": "daily_map.json",
    }
    manager.save_profile("Daily", original)
    return original


def test_valid_stage_proposal_contains_concrete_explained_changes(tmp_path: Path) -> None:
    engine, manager, maps, _, _ = make_engine(tmp_path)
    add_user_profile(manager, maps, [0.0, 10.0, 20.0])

    proposal = engine.propose("Daily", "Stage 1", user_owned=True)

    assert proposal.stage == "stage1"
    assert proposal.delta == 1.0
    assert [change.proposed_value for change in proposal.changes] == [1.0, 11.0, 21.0]
    assert all(change.reason and "unidade(s) simulada(s)" in change.reason for change in proposal.changes)
    assert "Nada foi gravado" in proposal.summary
    assert manager.list_saved_profiles() == ["Daily"]
    assert sorted(path.name for path in maps.glob("*.json")) == ["daily_map.json"]


@pytest.mark.parametrize("stage", ["", "Stage 0", "Stage 4", "stage-one", "boost"])
def test_invalid_stage_target_is_rejected(tmp_path: Path, stage: str) -> None:
    engine, manager, maps, _, _ = make_engine(tmp_path)
    add_user_profile(manager, maps, [1.0, 2.0])

    with pytest.raises(StageSuggestionError, match="Alvo Stage inválido"):
        engine.propose("Daily", stage, user_owned=True)


def test_hard_safety_limit_rejects_excessive_stage_proposal(tmp_path: Path) -> None:
    engine, manager, maps, _, _ = make_engine(tmp_path)
    add_user_profile(manager, maps, [10.0, 99.5])

    with pytest.raises(StageSuggestionError, match="rejeitada no ponto 1"):
        engine.propose("Daily", "Stage 3", user_owned=True)

    assert manager.list_saved_profiles() == ["Daily"]
    assert sorted(path.name for path in maps.glob("*.json")) == ["daily_map.json"]


def test_non_finite_source_map_is_never_proposed(tmp_path: Path) -> None:
    engine, manager, maps, _, _ = make_engine(tmp_path)
    add_user_profile(manager, maps, [1.0, float("inf")])

    with pytest.raises(StageSuggestionError, match="Mapa de origem inválido"):
        engine.propose("Daily", "Stage 1", user_owned=True)


def test_without_explicit_approval_nothing_changes_or_gets_backed_up(tmp_path: Path) -> None:
    engine, manager, maps, _, backups = make_engine(tmp_path)
    original = add_user_profile(manager, maps, [0.0, 10.0])
    proposal = engine.propose("Daily", "Stage 1", user_owned=True)

    with pytest.raises(PermissionError, match="aprovação manual explícita"):
        engine.approve(proposal, new_profile_name="Daily Stage 1", approved=False)

    assert manager.load_saved_profile("Daily") == original
    assert manager.list_saved_profiles() == ["Daily"]
    assert sorted(path.name for path in maps.glob("*.json")) == ["daily_map.json"]
    assert list(backups.glob("*.bak.json")) == []


def test_manual_approval_creates_new_profile_and_map_and_preserves_original(
    tmp_path: Path,
) -> None:
    engine, manager, maps, _, backups = make_engine(tmp_path)
    original = add_user_profile(manager, maps, [0.0, 10.0, 20.0])
    original_profile_bytes = (manager.base_dir / "Daily.json").read_bytes()
    original_map_bytes = (maps / "daily_map.json").read_bytes()
    proposal = engine.propose("Daily", "Stage 2", user_owned=True)

    result = engine.approve(
        proposal, new_profile_name="Daily Stage 2", approved=True
    )

    created = manager.load_saved_profile("Daily Stage 2")
    assert result.profile_path == manager.base_dir / "Daily Stage 2.json"
    assert result.map_path == maps / "Daily Stage 2_stage2_map.json"
    assert result.backup_path.is_file()
    assert result.backup_path.read_bytes() == original_profile_bytes
    assert created is not None
    assert created["Profile_Name"] == "Daily Stage 2"
    assert created["map"] == result.map_path.name
    assert created["stage_suggestion"] == {
        "stage": "stage2",
        "source_profile": "Daily.json",
        "approval": "manual",
        "simulation_only": True,
        "delta_simulation_units": 2.0,
    }
    assert json.loads(result.map_path.read_text(encoding="utf-8")) == {
        "values": [2.0, 12.0, 22.0]
    }
    assert manager.load_saved_profile("Daily") == original
    assert (manager.base_dir / "Daily.json").read_bytes() == original_profile_bytes
    assert (maps / "daily_map.json").read_bytes() == original_map_bytes
    assert manager.list_saved_profiles() == ["Daily", "Daily Stage 2"]
    assert not list(manager.base_dir.glob(".*.tmp"))
    assert not list(maps.glob(".*.tmp"))


def test_approval_rejects_stale_original_profile(tmp_path: Path) -> None:
    engine, manager, maps, _, backups = make_engine(tmp_path)
    add_user_profile(manager, maps, [0.0, 10.0])
    proposal = engine.propose("Daily", "Stage 1", user_owned=True)
    manager.save_profile("Daily", {"Profile_Name": "Daily", "map": "daily_map.json", "rpm_limit": 7000})

    with pytest.raises(StageApprovalError, match="perfil original mudou"):
        engine.approve(proposal, new_profile_name="Daily Stage 1", approved=True)

    assert manager.list_saved_profiles() == ["Daily"]
    assert list(backups.glob("*.bak.json")) == []
    assert sorted(path.name for path in maps.glob("*.json")) == ["daily_map.json"]


def test_atomic_create_profile_never_overwrites_existing_profile(tmp_path: Path) -> None:
    manager = ProfileManager(base_dir=tmp_path / "profiles")
    target = manager.create_profile("New", {"rpm_limit": 6200})
    original = target.read_bytes()

    with pytest.raises(FileExistsError):
        manager.create_profile("New", {"rpm_limit": 7000})

    assert target.read_bytes() == original
    assert manager.load_saved_profile("New") == {"rpm_limit": 6200}
    assert list(manager.base_dir.glob(".*.tmp")) == []


def test_config_profile_is_backed_up_before_creating_user_owned_stage_profile(
    tmp_path: Path,
) -> None:
    engine, manager, maps, configs, backups = make_engine(tmp_path)
    template = {
        "Profile_Name": "Factory",
        "rpm_limit": 6000,
        "map": "factory_map.json",
    }
    template_path = configs / "Factory.json"
    template_path.write_text(json.dumps(template), encoding="utf-8")
    (maps / "factory_map.json").write_text(
        json.dumps({"values": [5.0, 15.0]}), encoding="utf-8"
    )
    original_bytes = template_path.read_bytes()

    proposal = engine.propose("Factory", "Stage 1", user_owned=False)
    result = engine.approve(
        proposal, new_profile_name="Factory Stage 1", approved=True
    )

    assert result.backup_path.is_file()
    assert result.backup_path.read_bytes() == original_bytes
    assert template_path.read_bytes() == original_bytes
    assert manager.load_saved_profile("Factory Stage 1") is not None
    assert len(list(backups.glob("*.bak.json"))) == 1


def test_unsafe_map_reference_is_rejected_without_path_fallback(tmp_path: Path) -> None:
    engine, manager, maps, _, _ = make_engine(tmp_path)
    manager.save_profile(
        "Daily", {"Profile_Name": "Daily", "map": "../daily_map.json"}
    )
    (maps / "daily_map.json").write_text(
        json.dumps({"values": [1.0, 2.0]}), encoding="utf-8"
    )

    with pytest.raises(StageSuggestionError, match="Mapa de origem inválido"):
        engine.propose("Daily", "Stage 1", user_owned=True)


def test_user_profile_symlink_is_rejected_before_profile_loading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine, manager, maps, _, _ = make_engine(tmp_path)
    add_user_profile(manager, maps, [0.0, 10.0])
    source_path = manager.base_dir / "Daily.json"
    original_is_symlink = Path.is_symlink

    def report_source_as_symlink(path: Path) -> bool:
        if path == source_path:
            return True
        return original_is_symlink(path)

    def unexpected_profile_read(name: str) -> dict[str, object] | None:
        raise AssertionError("A symlinked user profile must not be read.")

    monkeypatch.setattr(Path, "is_symlink", report_source_as_symlink)
    monkeypatch.setattr(manager, "load_saved_profile", unexpected_profile_read)

    with pytest.raises(StageSuggestionError, match="perfil de origem não pode ser um link simbólico"):
        engine.propose("Daily", "Stage 1", user_owned=True)
