from __future__ import annotations

from pathlib import Path

import pytest

import src.core.profile_manager as profile_module
from src.core.profile_manager import ProfileManager


def test_profile_save_replaces_existing_file_without_leaving_temporary_files(
    tmp_path: Path,
) -> None:
    manager = ProfileManager(base_dir=tmp_path / "profiles")
    target = manager.save_profile("Daily", {"rpm_limit": 6200})

    updated = manager.save_profile("Daily", {"rpm_limit": 6800})

    assert updated == target
    assert manager.load_saved_profile("Daily") == {"rpm_limit": 6800}
    assert list(manager.base_dir.glob(".*.tmp")) == []


def test_profile_save_failure_preserves_existing_file_and_cleans_temporary_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager = ProfileManager(base_dir=tmp_path / "profiles")
    target = manager.save_profile("Daily", {"rpm_limit": 6200})
    original_content = target.read_text(encoding="utf-8")

    def fail_fsync(_file_descriptor: int) -> None:
        raise OSError("simulated storage sync failure")

    monkeypatch.setattr(profile_module.os, "fsync", fail_fsync)

    with pytest.raises(OSError, match="simulated storage sync failure"):
        manager.save_profile("Daily", {"rpm_limit": 6800})

    assert target.read_text(encoding="utf-8") == original_content
    assert manager.load_saved_profile("Daily") == {"rpm_limit": 6200}
    assert list(manager.base_dir.glob(".*.tmp")) == []


def test_profile_save_uses_distinct_temporary_paths(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager = ProfileManager(base_dir=tmp_path / "profiles")
    original_factory = profile_module.tempfile.NamedTemporaryFile
    temporary_paths: list[Path] = []

    def recording_factory(*args: object, **kwargs: object):
        stream = original_factory(*args, **kwargs)
        temporary_paths.append(Path(stream.name))
        return stream

    monkeypatch.setattr(
        profile_module.tempfile,
        "NamedTemporaryFile",
        recording_factory,
    )

    manager.save_profile("Daily", {"rpm_limit": 6200})
    manager.save_profile("Daily", {"rpm_limit": 6800})

    assert len(temporary_paths) == 2
    assert temporary_paths[0] != temporary_paths[1]
    assert all(not path.exists() for path in temporary_paths)
    assert manager.load_saved_profile("Daily") == {"rpm_limit": 6800}


def test_saved_profile_symlink_is_rejected_before_existence_check(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manager = ProfileManager(base_dir=tmp_path / "profiles")
    source = manager.base_dir / "Daily.json"
    original_is_symlink = Path.is_symlink
    original_exists = Path.exists

    def report_source_as_symlink(path: Path) -> bool:
        return True if path == source else original_is_symlink(path)

    def unexpected_exists_check(path: Path) -> bool:
        if path == source:
            raise AssertionError("A symlink must be rejected before exists().")
        return original_exists(path)

    monkeypatch.setattr(Path, "is_symlink", report_source_as_symlink)
    monkeypatch.setattr(Path, "exists", unexpected_exists_check)

    with pytest.raises(ValueError, match="O perfil não pode ser um link simbólico"):
        manager.load_saved_profile("Daily")


def test_config_profile_symlink_is_rejected_before_existence_check(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config_dir = tmp_path / "configs"
    config_dir.mkdir()
    target = config_dir / "Daily.json"
    monkeypatch.setattr(profile_module, "CONFIGS_DIR", config_dir)
    original_is_symlink = Path.is_symlink
    original_exists = Path.exists

    def report_target_as_symlink(path: Path) -> bool:
        return True if path == target else original_is_symlink(path)

    def unexpected_exists_check(path: Path) -> bool:
        if path == target:
            raise AssertionError("A symlink must be rejected before exists().")
        return original_exists(path)

    monkeypatch.setattr(Path, "is_symlink", report_target_as_symlink)
    monkeypatch.setattr(Path, "exists", unexpected_exists_check)

    manager = ProfileManager(base_dir=tmp_path / "profiles")
    with pytest.raises(ValueError, match="A configuração não pode ser um link simbólico"):
        manager.load_config_profile("Daily.json")
