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
