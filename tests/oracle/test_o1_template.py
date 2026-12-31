"""O1: the normal form of values and their carriage into fields agree with `Template`."""

from typing import Any

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from hatch.ir.types import DirRef, EnvRef, HostId, Lit, Value
from tests.oracle.client import Oracle
from tests.oracle.wire import value_from_wire, value_to_wire
from tests.strategies import parts, values

pytestmark = pytest.mark.oracle

# The predicates of the wire's `P`, as the header of `Oracle/Main.lean` names them
_PREDICATES = {
    "all": lambda text: True,
    "none": lambda text: False,
    "ident": lambda text: (
        text != "" and all(c.isascii() and (c.isalnum() or c == "_") for c in text)
    ),
    "noBrace": lambda text: "}" not in text,
    "noOpener": lambda text: "${" not in text,
    "noDollar": lambda text: "$" not in text,
}

# A field that takes references with defaults, and has no directory variable or escape
_FIELD = {
    "env": True,
    "envDefault": True,
    "dirVar": [],
    "hostRefs": [],
    "varOK": "all",
    "defaultOK": "noBrace",
    "litOK": "noOpener",
}

# What free draws seldom put side by side
_HARD_RUNS = st.sampled_from(
    [
        (Lit(text="${X}"),),
        (Lit(text="$"), Lit(text="{X}")),
        (Lit(text="$"), Lit(text=""), Lit(text="{X:-d}")),
        (DirRef(dir="home"), Lit(text="/d")),
        (EnvRef(var="X", default="d"),),
        (EnvRef(var="X:-d"),),
    ]
)


def _split_values() -> st.SearchStrategy[Value]:
    """Values in any form: empty literals, and literals in a row."""
    runs = st.lists(parts(), max_size=2).map(tuple) | _HARD_RUNS
    return st.lists(runs, max_size=3).map(lambda drawn: sum(drawn, ()))


def _syntaxes() -> st.SearchStrategy[dict[str, Any]]:
    """A field's syntax, as the wire's `Σ`."""
    return st.fixed_dictionaries(
        {
            "env": st.booleans(),
            "envDefault": st.booleans(),
            "dirVar": st.lists(st.sampled_from(["project", "home"]), unique=True),
            "hostRefs": st.lists(st.sampled_from([h.value for h in HostId])),
            "varOK": st.sampled_from(["all", "ident", {"in": ["X"]}, {"in": ["HOME"]}]),
            "defaultOK": st.sampled_from(["all", "none", "noBrace", "noDollar"]),
            "litOK": st.sampled_from(["all", "noOpener", "noDollar"]),
        }
    )


def _predicate(name: Any) -> Any:
    return name["in"].__contains__ if isinstance(name, dict) else _PREDICATES[name]


@given(value=st.lists(parts()).map(tuple) | _split_values())
def test_o1_normal_form(oracle: Oracle, value: Value) -> None:
    from hatch.ir.template import normalize

    answer = oracle("Template", op="norm", value=value_to_wire(value))
    assert normalize(value) == value_from_wire(answer["value"])


# A plausible bug differs on few cases, which free draws miss in some runs: each example
# is the case that decides one or more of them
@example(wire=_FIELD, value=(Lit(text="$"), Lit(text="{X}")))
@example(wire=_FIELD, value=(DirRef(dir="home"),))
@example(wire=_FIELD | {"varOK": {"in": ["X"]}}, value=(DirRef(dir="home"),))
@example(wire=_FIELD, value=(EnvRef(var="X", default="}"),))
@example(wire=_FIELD | {"envDefault": False}, value=(EnvRef(var="X", default=""),))
@given(wire=_syntaxes(), value=values() | _split_values() | _HARD_RUNS)
def test_o1_carry(oracle: Oracle, wire: dict[str, Any], value: Value) -> None:
    from hatch.ir.template import Syntax, carry, normalize

    syntax = Syntax(
        env=wire["env"],
        env_default=wire["envDefault"],
        dir_var=wire["dirVar"].__contains__,
        host_refs=lambda host, expr: host in wire["hostRefs"],
        var_ok=_predicate(wire["varOK"]),
        default_ok=_predicate(wire["defaultOK"]),
        lit_ok=_predicate(wire["litOK"]),
    )
    answer = oracle("Template", op="carry", syntax=wire, value=value_to_wire(value))[
        "value"
    ]
    result = carry(syntax, value)
    assert result.value == (None if answer is None else value_from_wire(answer))
    # A codec states a loss exactly where the field holds something else (D7)
    assert bool(result.reasons) == (result.value != normalize(value))
