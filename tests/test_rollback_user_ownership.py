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
        return datetime(2026, 12, 4, 2, 30, 45)


def _manager(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[RollbackManager, Path, Path, Path]:
    profiles = tmp_path / "profiles"
    backups = tmp_path / "backups"
    configs = tmp_path / "configs"
    profiles.mkdir()
    backups.mkdir()
    configs.mkdir()
    monkeypatch.setattr(rollback_module, "PROFILES_DIR", profiles)
    monkeypatch.setattr(rollback_module, "BACKUPS_DIR", backups)
    monkeypatch.setattr(rollback_module, "CONFIGS_DIR", configs)
    monkeypatch.setattr(rollback_module, "datetime", FixedDateTime)
    return RollbackManager(), profiles, backups, configs


def test_backup_user_profile_publishes_complete_unique_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, profiles, backups, _ = _manager(tmp_path, monkeypatch)
    profile = profiles / "daily.json"
    original = b'{"rpm_limit":6200}\n'
    profile.write_bytes(original)

    first = manager.backup_profile(profile.name)
    profile.write_bytes(b'{"rpm_limit":6800}\n')
    second = manager.backup_profile(profile.name)

    assert first is not None and second is not None
    assert first != second
    assert first.read_bytes() == original
    assert second.read_bytes() == b'{"rpm_limit":6800}\n'
    assert len(manager.list_backups()) == 2
    assert list(backups.glob(".ecu-backup-*.tmp")) == []


def test_concurrent_backup_publication_never_overwrites(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, profiles, backups, _ = _manager(tmp_path, monkeypatch)
    (profiles / "daily.json").write_bytes(b'{"rpm_limit":6200}\n')
    real_link = os.link
    barrier = threading.Barrier(2)
    lock = threading.Lock()
    calls = 0

    def synchronized_link(source: str | os.PathLike[str], destination: str | os.PathLike[str]) -> None:
        nonlocal calls
        with lock:
            index = calls
            calls += 1
        if index < 2:
            barrier.wait(timeout=5)
        real_link(source, destination)

    monkeypatch.setattr(rollback_module.os, "link", synchronized_link)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: manager.backup_profile("daily.json"), range(2)))

    paths = [path for path in results if path is not None]
    assert len(paths) == 2
    assert len(set(paths)) == 2
    assert all(path.read_bytes() == b'{"rpm_limit":6200}\n' for path in paths)
    assert len(manager.list_backups()) == 2
    assert list(backups.glob(".ecu-backup-*.tmp")) == []


def test_restore_rejects_float_overflow_before_replacing_user_profile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, profiles, backups, _ = _manager(tmp_path, monkeypatch)
    profile = profiles / "daily.json"
    profile.write_text('{"rpm_limit":7100}', encoding="utf-8")
    backup = backups / "daily.json_20261204_023045.bak.json"
    backup.write_text('{"rpm_limit":1e999}', encoding="utf-8")

    with pytest.raises(ValueError, match="JSON válido"):
        manager.restore_backup(backup.name)

    assert profile.read_text(encoding="utf-8") == '{"rpm_limit":7100}'
    assert list(profiles.glob(".*.restore.tmp")) == []


def test_restore_does_not_replace_bundled_template_even_for_legacy_backup_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, profiles, backups, configs = _manager(tmp_path, monkeypatch)
    template = configs / "stage1.json"
    template.write_text('{"Profile_Name":"Factory"}', encoding="utf-8")
    backup = backups / "stage1.json_20261204_023045.bak.json"
    backup.write_text('{"Profile_Name":"User restored copy"}', encoding="utf-8")

    restored = manager.restore_backup(backup.name)

    assert restored == profiles / "stage1.json"
    assert restored.read_text(encoding="utf-8") == '{"Profile_Name":"User restored copy"}'
    assert template.read_text(encoding="utf-8") == '{"Profile_Name":"Factory"}'


def test_backup_profile_reads_user_store_not_bundled_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, profiles, backups, configs = _manager(tmp_path, monkeypatch)
    (configs / "daily.json").write_text('{"rpm_limit":5000}', encoding="utf-8")

    assert manager.backup_profile("daily.json") is None
    assert manager.list_backups() == []

    (profiles / "daily.json").write_text('{"rpm_limit":6200}', encoding="utf-8")
    backup = manager.backup_profile("daily.json")

    assert backup is not None
    assert backup.read_text(encoding="utf-8") == '{"rpm_limit":6200}'


@pytest.mark.parametrize(
    "filename",
    [
        "../outside.json",
        r"..\\outside.json",
        "CON.json",
        "nul.json",
        "COM1.json",
        "LPT9.json",
        "bad:name.json",
        "trailing .json ",
        "trailingdot.json.",
        "bad|name.json",
    ],
)
def test_profile_filename_rejects_windows_unsafe_names(filename: str) -> None:
    assert RollbackManager._safe_profile_filename(filename) is False


def test_backup_rejects_symlinked_profile_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, profiles, _, _ = _manager(tmp_path, monkeypatch)
    outside = tmp_path / "outside.json"
    outside.write_text('{"rpm_limit":6200}', encoding="utf-8")
    link = profiles / "linked.json"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is not available in this environment")

    with pytest.raises(ValueError, match="link simbólico"):
        manager.backup_profile(link.name)


def test_restore_rejects_symlinked_backup_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manager, _, backups, _ = _manager(tmp_path, monkeypatch)
    outside = tmp_path / "outside.bak.json"
    outside.write_text('{"rpm_limit":6200}', encoding="utf-8")
    link = backups / "daily.json_20261204_023045.bak.json"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is not available in this environment")

    with pytest.raises(ValueError, match="link simbólico"):
        manager.restore_backup(link.name)


@pytest.mark.parametrize(
    "backup_filename",
    [
        "CON.json_20261204_023045.bak.json",
        "nul.json_20261204_023045.bak.json",
        "bad:name.json_20261204_023045.bak.json",
    ],
)
def test_restore_rejects_backup_with_windows_unsafe_profile_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, backup_filename: str
) -> None:
    manager, profiles, backups, _ = _manager(tmp_path, monkeypatch)
    backup = backups / backup_filename
    backup.write_text('{"rpm_limit":6200}', encoding="utf-8")

    with pytest.raises(ValueError, match="nome de perfil inválido"):
        manager.restore_backup(backup_filename)

    assert list(profiles.iterdir()) == []
