import json

import pytest

from src.core import ecu_manager as ecu_manager_module
from src.core.ecu_manager import ECUManager


def configure_paths(tmp_path, monkeypatch):
    configs = tmp_path / "configs"
    maps = tmp_path / "maps"
    configs.mkdir()
    maps.mkdir()
    monkeypatch.setattr(ecu_manager_module, "CONFIGS_DIR", configs)
    monkeypatch.setattr(ecu_manager_module, "MAPS_DIR", maps)
    return configs, maps


def test_profile_map_resolution_uses_explicit_map_field_only(tmp_path, monkeypatch):
    configs, maps = configure_paths(tmp_path, monkeypatch)
    (configs / "stage.json").write_text(
        json.dumps({"Profile_Name": "Stage", "extra_json": "other.json", "map": "stage.json"}),
        encoding="utf-8",
    )
    (maps / "stage.json").write_text(
        json.dumps({"values": [0.0, 1.0, 2.0]}), encoding="utf-8"
    )
    filename, arrays = ECUManager().resolve_profile_map("stage.json")
    assert filename == "stage.json"
    assert arrays == {"values": [0.0, 1.0, 2.0]}


def test_profile_map_resolution_rejects_multiple_table_arrays(tmp_path, monkeypatch):
    configs, maps = configure_paths(tmp_path, monkeypatch)
    (configs / "stage.json").write_text(
        json.dumps({"Profile_Name": "Stage", "map": "stage.json"}),
        encoding="utf-8",
    )
    (maps / "stage.json").write_text(
        json.dumps({"fuel": [1.0, 2.0], "ignition": [3.0, 4.0]}),
        encoding="utf-8",
    )
    filename, arrays = ECUManager().resolve_profile_map("stage.json")
    assert filename == "stage.json"
    assert len(arrays) == 2


@pytest.mark.parametrize(
    "profile",
    [
        {"Profile_Name": "Missing"},
        {"Profile_Name": "Invalid", "map": "../escape.json"},
        {"Profile_Name": "InvalidType", "map": 123},
    ],
)
def test_profile_map_resolution_rejects_missing_or_invalid_reference(
    tmp_path, monkeypatch, profile
):
    configs, _ = configure_paths(tmp_path, monkeypatch)
    (configs / "stage.json").write_text(json.dumps(profile), encoding="utf-8")
    with pytest.raises(ValueError, match="referência explícita|Referência de mapa inválida"):
        ECUManager().resolve_profile_map("stage.json")
