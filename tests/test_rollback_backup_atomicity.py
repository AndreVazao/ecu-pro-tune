from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import os
import threading

import pytest

import src.core.rollback_manager as rollback_module
from src.core.rollback_manager import RollbackManager


class FixedDateTime:
    @staticmethod
    def now() -> datetime:
        return datetime(2026, 12, 1, 2, 30, 45)


def _configure_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    configs = tmp_path / "configs"
    backups = tmp_path / "backups"
    configs.mkdir()
    backups.mkdir()
    monkeypatch.setattr(rollback_module, "CONFIGS_DIR", configs)
    monkeypatch.setattr(rollback_module, "BACKUPS_DIR", backups)
    monkeypatch.setattr(rollback_module, "datetime", FixedDateTime)
    return configs, backups


def test_concurrent_backups_publish_unique_complete_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configs, backups = _configure_paths(tmp_path, monkeypatch)
    profile = configs / "daily.json"
    original = b'{"rpm_limit": 6200, "enabled": true}\n'
    profile.write_bytes(original)

    manager = RollbackManager()
    real_link = os.link
    first_two_calls = threading.Barrier(2)
    lock = threading.Lock()
    call_count = 0

    def synchronized_link(source: str | os.PathLike[str], destination: str | os.PathLike[str]) -> None:
        nonlocal call_count
        with lock:
            call_index = call_count
            call_count += 1
        if call_index < 2:
            first_two_calls.wait(timeout=5)
        real_link(source, destination)

    monkeypatch.setattr(rollback_module.os, "link", synchronized_link)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: manager.backup_profile(profile.name), range(2)))

    assert all(result is not None for result in results)
    paths = [result for result in results if result is not None]
    assert len(set(paths)) == 2
    assert all(path.read_bytes() == original for path in paths)
    assert len(manager.list_backups()) == 2
    assert list(backups.glob(".ecu-backup-*.tmp")) == []


def test_backup_retries_when_destination_is_claimed_during_publish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configs, backups = _configure_paths(tmp_path, monkeypatch)
    profile = configs / "daily.json"
    original = b'{"rpm_limit": 6500}\n'
    profile.write_bytes(original)

    manager = RollbackManager()
    real_link = os.link
    collided = False

    def link_with_collision(source: str | os.PathLike[str], destination: str | os.PathLike[str]) -> None:
        nonlocal collided
        target = Path(destination)
        if not collided:
            collided = True
            target.write_bytes(b"pre-existing backup must not be overwritten")
            raise FileExistsError(target)
        real_link(source, destination)

    monkeypatch.setattr(rollback_module.os, "link", link_with_collision)
    result = manager.backup_profile(profile.name)

    assert result is not None
    assert result.name.endswith("_001.bak.json")
    first = backups / "daily.json_20261201_023045.bak.json"
    assert first.read_bytes() == b"pre-existing backup must not be overwritten"
    assert result.read_bytes() == original
    assert list(backups.glob(".ecu-backup-*.tmp")) == []


def test_backup_cleans_unique_temporary_file_when_publish_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configs, backups = _configure_paths(tmp_path, monkeypatch)
    profile = configs / "daily.json"
    profile.write_bytes(b'{"rpm_limit": 7000}\n')
    manager = RollbackManager()

    def fail_link(source: str | os.PathLike[str], destination: str | os.PathLike[str]) -> None:
        raise PermissionError("simulated publication failure")

    monkeypatch.setattr(rollback_module.os, "link", fail_link)
    with pytest.raises(PermissionError, match="simulated publication failure"):
        manager.backup_profile(profile.name)

    assert list(backups.glob("*.bak.json")) == []
    assert list(backups.glob(".ecu-backup-*.tmp")) == []
