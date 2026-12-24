from __future__ import annotations

import pytest

from src.utils.json_utils import strict_json_loads


@pytest.mark.parametrize(
    "content",
    [
        '{"values":[1],"values":[2]}',
        '{"profile":{"name":"first","name":"second"}}',
        '{"outer":{"items":[{"value":1,"value":2}]}}',
    ],
)
def test_strict_json_loads_rejects_duplicate_keys_at_any_depth(content: str) -> None:
    with pytest.raises(ValueError, match="Chave JSON duplicada"):
        strict_json_loads(content)


def test_strict_json_loads_accepts_distinct_keys_and_preserves_values() -> None:
    assert strict_json_loads('{"values":[1,2],"profile":{"name":"daily"}}') == {
        "values": [1, 2],
        "profile": {"name": "daily"},
    }
