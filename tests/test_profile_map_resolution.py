import json
from pathlib import Path

import pytest

from src.core import ecu_manager as ecu_manager_module
from src.core.ecu_manager import ECUManager


def setup_paths(tmp_path, monkeypatch):
    configs = tmp_path / "configs"
    maps = tmp_path / "maps"
    configs.mkdir()
    maps.mkdir()
    monkeypatch.setattr(ecu_manager_module, "CONFIGS_DIR", configs)
    monkeypatch.setattr(ecu_manager_module, "MAPS_DIR", maps)
    return configs, maps


def test_resolve_profile_map_requires_one_reference(tmp_path, monkeypatch):
    configs, maps = setup_paths(tmp_path, monkeypatch)
    (configs / "profile.json").write_text(
        json.dumps({"Profile_Name": "Test", "map": "map.json"}),
        encoding="utf-8",
    )
    (maps / "map.json").write_text(json.dumps({"fuel": [1, 2, 3]}), encoding="utf-8")
    assert ECUManager().resolve_profile_map("profile.json") == (
        "map.json",
        {"fuel": [1, 2, 3]},
    )


@pytest.mark.parametrize(
    "profile",
    [
        {"Profile_Name": "No map"},
        {"Profile_Name": "Two", "map_a": "a.json", "map_b": "b.json"},
    ],
)
def test_resolve_profile_map_rejects_missing_or_ambiguous_refs(
    tmp_path, monkeypatch, profile
):
    configs, maps = setup_paths(tmp_path, monkeypatch)
    (configs / "profile.json").write_text(json.dumps(profile), encoding="utf-8")
    with pytest.raises(ValueError, match="exatamente um mapa"):
        ECUManager().resolve_profile_map("profile.json")


def test_resolve_profile_map_rejects_invalid_map_data(tmp_path, monkeypatch):
    configs, maps = setup_paths(tmp_path, monkeypatch)
    (configs / "profile.json").write_text(
        json.dumps({"Profile_Name": "Test", "map": "map.json"}),
        encoding="utf-8",
    )
    (maps / "map.json").write_text(json.dumps({"metadata": "x"}), encoding="utf-8")
    with pytest.raises(ValueError, match="arrays numéricos"):
        ECUManager().resolve_profile_map("profile.json")


def test_resolve_profile_map_ignores_embedded_numeric_params(tmp_path, monkeypatch):
    configs, maps = setup_paths(tmp_path, monkeypatch)
    (configs / "profile.json").write_text(
        json.dumps({"Profile_Name": "Test", "boost": [1, 2], "map": "map.json"}),
        encoding="utf-8",
    )
    (maps / "map.json").write_text(json.dumps({"fuel": [3, 4]}), encoding="utf-8")
    assert ECUManager().resolve_profile_map("profile.json") == (
        "map.json",
        {"fuel": [3, 4]},
    )
