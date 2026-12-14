from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.core.map_library import MapLibrary


def test_library_lists_only_json_map_files_sorted_case_insensitively(tmp_path: Path) -> None:
    (tmp_path / "zeta.json").write_text('{"values":[0]}', encoding="utf-8")
    (tmp_path / "Alpha.json").write_text('{"values":[1]}', encoding="utf-8")
    (tmp_path / "notes.txt").write_text("ignored", encoding="utf-8")
    (tmp_path / "CON.json").write_text('{"values":[2]}', encoding="utf-8")
    assert MapLibrary(tmp_path).list_maps() == ["Alpha", "zeta"]


def test_load_map_returns_values_as_float(tmp_path: Path) -> None:
    (tmp_path / "daily.json").write_text('{"values":[1,2.5,-3]}', encoding="utf-8")
    assert MapLibrary(tmp_path).load_map("daily") == [1.0, 2.5, -3.0]


@pytest.mark.parametrize("payload", [
    "[]",
    '{"other":[1]}',
    '{"values":[]}',
    '{"values":[true]}',
    '{"values":["1"]}',
    '{"values":[NaN]}',
    '{"values":[1e999]}',
    '{"values":[101]}',
])
def test_load_map_rejects_malformed_or_invalid_payload(tmp_path: Path, payload: str) -> None:
    (tmp_path / "bad.json").write_text(payload, encoding="utf-8")
    with pytest.raises(ValueError):
        MapLibrary(tmp_path).load_map("bad")


def test_load_map_rejects_unsafe_name(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        MapLibrary(tmp_path).load_map("../escape")


def test_load_map_missing_raises_file_not_found(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        MapLibrary(tmp_path).load_map("missing")


def test_load_map_does_not_change_source_file(tmp_path: Path) -> None:
    original = '{"values":[4,5]}'
    (tmp_path / "safe.json").write_text(original, encoding="utf-8")
    assert MapLibrary(tmp_path).load_map("safe") == [4.0, 5.0]
    assert (tmp_path / "safe.json").read_text(encoding="utf-8") == original


def test_save_list_load_roundtrip_uses_map_editor_safe_save(tmp_path: Path) -> None:
    from src.tuning.map_editor import MapEditor

    MapEditor.save_values([0.0, 3.25, -7.5], "roundtrip", tmp_path)
    library = MapLibrary(tmp_path)

    assert library.list_maps() == ["roundtrip"]
    assert library.load_map("roundtrip") == [0.0, 3.25, -7.5]
