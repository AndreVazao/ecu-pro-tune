import json
from pathlib import Path

import pytest

from src.tuning.validators import clamp, validate_numeric_map, validate_map_name


def test_clamp():
    assert clamp(150, -100, 100) == 100
    assert clamp(-150, -100, 100) == -100


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf"), 10**1000, True])
def test_clamp_rejects_non_finite_or_non_numeric_values(value):
    with pytest.raises(ValueError, match="números finitos"):
        clamp(value, -100, 100)


@pytest.mark.parametrize(
    ("minimum", "maximum"),
    [
        (float("nan"), 100),
        (-100, float("inf")),
        (float("-inf"), 100),
    ],
)
def test_clamp_rejects_non_finite_bounds(minimum, maximum):
    with pytest.raises(ValueError, match="números finitos"):
        clamp(0, minimum, maximum)


def test_validate_numeric_map_rejects_oversized_integer_without_overflow():
    valid, message = validate_numeric_map([10**1000], -100, 100)
    assert not valid
    assert message == "Todos os valores devem ser finitos."


def test_validate_numeric_map():
    assert validate_numeric_map([0, 1, 2], -10, 10)[0]
    assert not validate_numeric_map([], -10, 10)[0]
    assert not validate_numeric_map([99], -10, 10)[0]


def test_validate_map_name():
    assert validate_map_name("Stage 1")[0]
    assert not validate_map_name("")[0]


def test_stage1_profile_shape():
    path = Path(__file__).resolve().parents[1] / "configs" / "stage1.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["Profile_Name"] == "Stage 1"
    assert data["map"] == "stage1_map.json"
