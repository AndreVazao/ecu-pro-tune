from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.tuning.map_editor import MapEditor


def test_save_values_creates_named_map_file(tmp_path: Path) -> None:
    target = MapEditor.save_values([0.0, 1.25, -5.0], "road-map", tmp_path)

    assert target == tmp_path / "road-map.json"
    assert json.loads(target.read_text(encoding="utf-8")) == {"values": [0.0, 1.25, -5.0]}


@pytest.mark.parametrize("name", ["", ".", "..", "../escape", "folder\\map", "bad:name", "trailing."])
def test_save_values_rejects_unsafe_names(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError):
        MapEditor.save_values([1.0], name, tmp_path)


@pytest.mark.parametrize(
    "name",
    [
        "CON",
        "con",
        "PRN",
        "AUX",
        "NUL",
        "CONIN$",
        "CONOUT$",
        "COM1",
        "COM9",
        "LPT1",
        "LPT9",
        "COM¹",
        "LPT³",
        "CON.json",
        "CON .json",
        "AUX.profile",
    ],
)
def test_save_values_rejects_reserved_windows_device_names(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError, match="dispositivo reservado"):
        MapEditor.save_values([1.0], name, tmp_path)


@pytest.mark.parametrize("name", ["CONSOLE", "COM0", "COM10", "LPT0", "normal-con"])
def test_save_values_allows_names_that_only_resemble_reserved_devices(tmp_path: Path, name: str) -> None:
    target = MapEditor.save_values([1.0], name, tmp_path)
    assert target == tmp_path / f"{name}.json"


@pytest.mark.parametrize("values", [[], [float("nan")], [float("inf")], [-101.0], [101.0]])
def test_save_values_rejects_invalid_numeric_data(tmp_path: Path, values: list[float]) -> None:
    with pytest.raises(ValueError):
        MapEditor.save_values(values, "invalid", tmp_path)


def test_save_values_refuses_to_overwrite_existing_map(tmp_path: Path) -> None:
    target = tmp_path / "existing.json"
    original = '{"values":[7]}'
    target.write_text(original, encoding="utf-8")

    with pytest.raises(FileExistsError):
        MapEditor.save_values([2.0], "existing", tmp_path)

    assert target.read_text(encoding="utf-8") == original
    assert not list(tmp_path.glob(".map-save-*.tmp"))


def test_save_values_cleans_temp_file_after_publication(tmp_path: Path) -> None:
    MapEditor.save_values([2.0], "created", tmp_path)

    assert not list(tmp_path.glob(".map-save-*.tmp"))
