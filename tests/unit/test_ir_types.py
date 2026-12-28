"""The comparison that decides whether Hatch writes a change.

Consumer: anyone who changes `true` to `1`, or back, in a key Hatch only carries. With
`==`, Hatch would call the two equal, report no change and never write it.
"""

import pytest

from hatch.ir.types import FrozenDict, HostId, ServerSpec, Stdio, equal_as_json


def _spec(value):
    """A server whose Codex bag holds `value`."""
    return ServerSpec(
        transport=Stdio(command=()), extensions={HostId.CODEX: {"required": value}}
    )


@pytest.mark.parametrize(
    "a, b, same",
    [
        pytest.param(True, 1, False, id="boolean and number"),
        pytest.param(0.0, False, False, id="number and boolean"),
        pytest.param({"k": [1, True]}, {"k": [1, 1]}, False, id="nested"),
        pytest.param(_spec(True), _spec(1), False, id="in a spec's bag"),
        pytest.param([1], [1, 2], False, id="longer array"),
        pytest.param({"k": None}, {}, False, id="null and no key"),
        pytest.param(_spec(True), _spec(True), True, id="equal specs"),
        pytest.param(1, 1.0, True, id="one number, spelled twice"),
        pytest.param(
            FrozenDict(a=(1, True), b="x"),
            {"b": "x", "a": [1, True]},
            True,
            id="frozen and as parsed",
        ),
    ],
)
def test_equal_as_json(a, b, same):
    assert equal_as_json(a, b) is same
