from __future__ import annotations

import json
from pathlib import Path

import pytest

import src.core.ecu_manager as ecu_module
from src.core.ecu_manager import ECUManager


def configure_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    configs = tmp_path / "configs"
    profiles = tmp_path / "profiles"
    maps = tmp_path / "maps"
    configs.mkdir()
    profiles.mkdir()
    maps.mkdir()
    monkeypatch.setattr(ecu_module, "CONFIGS_DIR", configs)
    monkeypatch.setattr(ecu_module, "PROFILES_DIR", profiles)
    monkeypatch.setattr(ecu_module, "MAPS_DIR", maps)
    return configs, profiles, maps


@pytest.mark.parametrize("user_owned", [False, True])
def test_explicit_map_reference_takes_priority_over_inline_numeric_arrays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, user_owned: bool
) -> None:
    configs, profiles, maps = configure_paths(tmp_path, monkeypatch)
    profile_dir = profiles if user_owned else configs
    (profile_dir / "stage.json").write_text(
        json.dumps(
            {
                "Profile_Name": "Stage",
                "boost": [91.0, 92.0],
                "map": "stage_map.json",
                "notes_json": "unrelated.json",
            }
        ),
        encoding="utf-8",
    )
    (maps / "stage_map.json").write_text(
        json.dumps({"values": [1.0, 2.0, 3.0]}), encoding="utf-8"
    )
    (maps / "unrelated.json").write_text(
        json.dumps({"wrong": [8.0, 8.0, 8.0]}), encoding="utf-8"
    )

    result = ECUManager().list_numeric_arrays("stage.json", user_owned=user_owned)

    assert result == {"stage_map.json:values": [1.0, 2.0, 3.0]}


@pytest.mark.parametrize("user_owned", [False, True])
def test_invalid_explicit_map_does_not_fall_back_to_inline_arrays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, user_owned: bool
) -> None:
    configs, profiles, _ = configure_paths(tmp_path, monkeypatch)
    profile_dir = profiles if user_owned else configs
    (profile_dir / "stage.json").write_text(
        json.dumps(
            {
                "Profile_Name": "Stage",
                "boost": [91.0, 92.0],
                "map": 123,
            }
        ),
        encoding="utf-8",
    )

    assert ECUManager().list_numeric_arrays(
        "stage.json", user_owned=user_owned
    ) == {}


def test_legacy_profile_without_map_keeps_inline_numeric_array_compatibility(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configs, _, _ = configure_paths(tmp_path, monkeypatch)
    (configs / "legacy.json").write_text(
        json.dumps({"Profile_Name": "Legacy", "boost": [1.0, 2.0]}),
        encoding="utf-8",
    )

    assert ECUManager().list_numeric_arrays("legacy.json") == {
        "boost": [1.0, 2.0]
    }
