"""O5: profile values print and parse as `ValueSyntax.model` does.

Profiles in git, `--env` on the command line and the output of `show` and `diff`
all use this syntax: a disagreement changes what a file means, or rewrites it.
"""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import ValidationError

from hatch.ir.types import Value
from tests.oracle.client import Oracle
from tests.oracle.wire import value_from_wire, value_to_wire
from tests.strategies import CHARACTERS, values

pytestmark = [
    pytest.mark.oracle,
    pytest.mark.xfail(strict=True, reason="O5 before hatch.profiles.value_syntax"),
]

# Pieces of references, so that whole, broken and nested ones all come up
_PIECES = st.sampled_from(
    [
        *("$", "{", "}", ":", "-", "a", " "),
        *("$$", "$}", "$:", "$-", "$VAR", "${", "${}", "${:x}", "${:-}"),
        *("${X", "${X}", "${X:-", "${X:-d}", "${a$:b}"),
        *("${dir:", "${dir:project}", "${dir:home}", "${dir:x}"),
        *("${vscode:", "${vscode:input:key}", "${nohost:x}"),
    ]
)
_TEXTS = st.lists(_PIECES | st.text(CHARACTERS, max_size=2), max_size=8).map("".join)


def _read_by_model(oracle: Oracle, text: str) -> Value | None:
    """The model's value, or `None` for a load error.

    To the model a host is any text. Hatch's hosts are a closed set, so an
    unknown one is a load error too (VD4).
    """
    wire = oracle("ValueSyntax", op="parse", text=text)["value"]
    try:
        return None if wire is None else value_from_wire(wire)
    except ValidationError:
        return None


@settings(max_examples=500)
@given(value=values())
def test_o5_print(oracle: Oracle, value: Value) -> None:
    from hatch.profiles.value_syntax import parse, render

    text = render(value)
    model = oracle("ValueSyntax", op="print", value=value_to_wire(value))
    assert text == model["text"]
    assert parse(text) == value


@settings(max_examples=500)
@given(text=_TEXTS)
def test_o5_parse(oracle: Oracle, text: str) -> None:
    from hatch.profiles.value_syntax import ValueSyntaxError, parse

    expected = _read_by_model(oracle, text)
    value = parse(text)
    if expected is None:
        assert isinstance(value, ValueSyntaxError)
    else:
        assert value == expected
