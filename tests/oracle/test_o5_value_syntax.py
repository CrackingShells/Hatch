"""O5: profile values print and parse as `ValueSyntax.model` does.

Profiles in git, `--env` on the command line and the output of `show` and `diff`
all use this syntax: a disagreement changes what a file means, or rewrites it.
"""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from hatch.ir.types import HostId, Value
from tests.oracle.client import Oracle
from tests.oracle.wire import value_from_wire, value_to_wire
from tests.strategies import CHARACTERS, values

pytestmark = pytest.mark.oracle

# At the default 100, a slip that few texts show, such as a lost newline, often passes
_EXAMPLES = settings(max_examples=500)

# Pieces of references, so that whole, broken and nested ones all come up
_PIECES = st.sampled_from(
    [
        *("$", "{", "}", ":", "-", "a", " ", "\n"),
        *("$$", "$}", "$:", "$-", "$VAR", "${", "${}", "${:x}", "${:-}"),
        *("${X", "${X}", "${X:-", "${X:-d}", "${a$:b}"),
        *("${dir:", "${dir:project}", "${dir:home}", "${dir:x}"),
        *("${vscode:", "${vscode:input:key}", "${nohost:x}"),
    ]
)
# Every escape in every field: each field allows its own, and only those
_ESCAPES = st.builds(
    "{}${}}}".format,
    st.sampled_from(["${X", "${X:-a", "${vscode:a"]),
    st.sampled_from("$}:-{a"),
)
_TEXTS = st.one_of(
    _ESCAPES,
    st.just("${VSCODE:x}"),
    st.lists(_PIECES | st.text(CHARACTERS, max_size=2), max_size=8).map("".join),
)


def _read_by_model(oracle: Oracle, text: str) -> Value | None:
    """The model's value, or `None` for a load error.

    To the model a host is any text. Hatch's hosts are a closed set, so an
    unknown one is a load error too (VD4).
    """
    wire = oracle("ValueSyntax", op="parse", text=text)["value"]
    if wire is None:
        return None
    if any("host" in part and part["host"] not in HostId for part in wire):
        return None
    return value_from_wire(wire)


@_EXAMPLES
@given(value=values())
def test_o5_print(oracle: Oracle, value: Value) -> None:
    from hatch.profiles.value_syntax import parse, render

    text = render(value)
    model = oracle("ValueSyntax", op="print", value=value_to_wire(value))
    assert text == model["text"]
    assert parse(text) == value


@_EXAMPLES
@given(text=_TEXTS)
def test_o5_parse(oracle: Oracle, text: str) -> None:
    from hatch.profiles.value_syntax import ValueSyntaxError, parse

    expected = _read_by_model(oracle, text)
    value = parse(text)
    if expected is None:
        assert isinstance(value, ValueSyntaxError)
    else:
        assert value == expected
