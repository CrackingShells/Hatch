"""O4: relations, actions, names and diff's exit code agree with `Plan.model`."""

from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from hatch.ir.move import IDENTITY, concepts_of, universe_of
from hatch.ir.types import (
    Action,
    Lit,
    Location,
    MapAt,
    ProfileRef,
    Refusal,
    Relation,
    ServerSpec,
    Stdio,
    Undecodable,
)
from tests.oracle.client import Oracle
from tests.oracle.universes import moves
from tests.oracle.wire import carriage_from_wire, universe_from_wire, value_to_wire

pytestmark = pytest.mark.oracle

RELATIONS = {
    Relation.ONLY_LEFT: "onlyLeft",
    Relation.DIFFERS: "differs",
    Relation.SAME: "same",
    Relation.ONLY_RIGHT: "onlyRight",
    Relation.INEXPRESSIBLE: "inexpressible",
}

#: A verb and its flag, and the mode it writes in. The model has no `add`: it is `apply`.
VERBS: list[tuple[str, dict[str, bool], str]] = [
    ("diff", {}, "merge"),
    ("apply", {"replace": False}, "merge"),
    ("apply", {"replace": True}, "exact"),
    ("add", {}, "merge"),
    ("unapply", {"force": False}, "merge"),
    ("unapply", {"force": True}, "merge"),
    ("remove", {}, "merge"),
    ("save", {"replace": False}, "merge"),
    ("save", {"replace": True}, "exact"),
]

BROKEN = Undecodable(name="x", raw=0, reason="is not a table")


def _verb_to_wire(verb: str, flags: dict[str, bool]) -> dict[str, Any]:
    return (
        {"verb": "apply", "replace": False}
        if verb == "add"
        else {"verb": verb, **flags}
    )


def _action_to_wire(action: Action, spec: Any) -> Any:
    return {"put": spec} if action.kind == "put" else action.kind


@st.composite
def _entries(draw: st.DrawFn) -> dict[str, Any]:
    """A move whose sides may be broken or absent; no plan lists a name both lack."""
    case = draw(moves())
    ok = {"l": {"ok": case["l"]}, "r": {"ok": case["r"]}}
    left, right = draw(
        st.sampled_from(
            [(ok["l"], ok["r"])] * 4
            + [(ok["l"], "bad"), (ok["l"], None), ("bad", ok["r"]), (None, ok["r"])]
            + [("bad", "bad"), ("bad", None), (None, "bad")]
        )
    )
    return case | {"l": left, "r": right}


@pytest.mark.xfail(strict=True, reason="O4 before hatch.ir.planner")
@given(case=_entries())
def test_o4_relations_and_actions(oracle: Oracle, case: dict[str, Any]) -> None:
    """Each verb is also planned on what it has just put: there a lossy target shows."""
    from hatch.ir.planner import Target, action, relation

    target = Target(
        universe=universe_from_wire(case["universe"]),
        source_carriage=carriage_from_wire(case["a"]),
        target_carriage=carriage_from_wire(case["b"]),
    )

    def side(wire: Any) -> Any:
        return BROKEN if wire == "bad" else wire and wire["ok"]

    def check(verb: str, flags: dict[str, bool], mode: str, right: Any) -> Any:
        asked = case | {"r": right}
        compared = relation(target, mode, side(case["l"]), side(right))
        assert {"rel": RELATIONS[compared.relation]} == oracle(
            "Plan", op="relation", mode=mode, **asked
        )
        done = action(verb, compared, present=right is not None, **flags)
        expected = oracle(
            "Plan", op="action", verb=_verb_to_wire(verb, flags), **asked
        )["action"]
        assert _action_to_wire(done, done.spec) == expected
        return expected

    for verb, flags, mode in VERBS:
        done = check(verb, flags, mode, case["r"])
        if isinstance(done, dict):
            check(verb, flags, mode, {"ok": done["put"]})


#: Servers that differ in a value, or hold one the other leaves unset.
_TEXTS = [(Lit(text="a"),), (Lit(text="b"),)]
_SERVERS = [
    ServerSpec(transport=Stdio(command=command, cwd=cwd))
    for command in _TEXTS
    for cwd in [None, *_TEXTS]
]
_PROFILES = {
    "universe": {
        "concepts": ["transport.kind", "transport.command", "transport.cwd"],
        "values": ["stdio", *map(value_to_wire, _TEXTS)],
        "required": ["transport.kind", "transport.command"],
        "tr": "transport.kind",
        "scope": {},
    },
    "a": "id",
    "b": "id",
}

_LAYOUT = MapAt(pointer=("servers",), dialect="profile")
_LOCATION = Location(
    path=Path("dev.toml"), format="toml", layouts=(_LAYOUT,), default_layout=_LAYOUT
)


def _server_to_wire(spec: ServerSpec) -> dict[str, Any]:
    return {
        concept: value if isinstance(value, str) else value_to_wire(value)
        for concept, value in concepts_of(spec).items()
    }


def _side_to_wire(side: ServerSpec | Undecodable | None) -> Any:
    match side:
        case ServerSpec():
            return {"ok": _server_to_wire(side)}
        case Undecodable():
            return "bad"
    return None


@st.composite
def _places(draw: st.DrawFn) -> dict[str, Any]:
    """Two profiles sharing names, and a target that renames or refuses some.

    The pool is small, so that renames collide, with each other and with the target.
    """
    names = st.sampled_from(["a", "b", "c", "d"])
    sides = st.dictionaries(names, st.sampled_from([*_SERVERS, BROKEN]), max_size=4)
    left, right = draw(sides), draw(sides)
    if draw(st.booleans()):  # Alike, which two draws seldom are
        right |= {name: side for name, side in left.items() if draw(st.booleans())}
    native = {name: draw(st.just(name) | st.none() | names) for name in left}
    return {"left": left, "right": right, "native": native}


def _key_to_wire(sources: tuple[str, ...]) -> Any:
    match sources:
        case ():
            return None
        case (name,):
            return {"src": name}
    return "bad"


@pytest.mark.xfail(strict=True, reason="O4 before hatch.ir.planner")
@given(case=_places(), verb_mode=st.sampled_from(VERBS))
def test_o4_names_and_exit_code(
    oracle: Oracle,
    case: dict[str, Any],
    verb_mode: tuple[str, dict[str, bool], str],
) -> None:
    """A whole place: its names, each planned as the model plans it, and the code."""
    from hatch.ir.planner import Target, exit_code, plan_names, plan_place

    left, right, native = case["left"], case["right"], case["native"]
    verb, flags, mode = verb_mode

    def native_name(name: str) -> str | Refusal:
        return native[name] or Refusal(reason=f"no entry can be called '{name}'")

    names = oracle("Plan", op="names", native=native, src=[*left], right=[*right])
    keys, stray = names["keys"], names["stray"]
    listed = plan_names(left, right, native_name)
    # In name order (D20), which is not the model's
    assert list(listed.sources) == sorted(names["names"])
    assert {n: _key_to_wire(s) for n, s in listed.sources.items()} == keys
    assert sorted(listed.refused) == sorted(stray)

    def expected(name: str, left: Any, right: Any) -> tuple[str, str, bool, Any]:
        sides = {**_PROFILES, "l": left, "r": right}
        rel = oracle("Plan", op="relation", mode=mode, **sides)["rel"]
        done = oracle("Plan", op="action", verb=_verb_to_wire(verb, flags), **sides)
        return name, rel, right is not None, done["action"]

    # The model's `diffEntries`
    rows = [
        expected(
            name,
            _side_to_wire(left[key["src"]]) if isinstance(key, dict) else key,
            _side_to_wire(right.get(name)),
        )
        for name, key in keys.items()
    ] + [expected(name, "bad", None) for name in stray]

    planned, refusals = plan_place(
        verb,
        ProfileRef(name="dev"),
        _LOCATION,
        True,
        left,
        right,
        Target(
            universe=universe_of(*_SERVERS),
            source_carriage=IDENTITY,
            target_carriage=IDENTITY,
        ),
        native_name,
        lambda name, spec: (spec, ()),
        **flags,
    )
    assert [
        (
            entry.name,
            RELATIONS[entry.relation],
            entry.right is not None,
            _action_to_wire(
                entry.action, entry.action.spec and _server_to_wire(entry.action.spec)
            ),
        )
        for entry in planned.entries
    ] == sorted(rows, key=lambda row: row[0])
    assert sorted(refusal.name for refusal in refusals) == sorted(
        name for name in left if name in stray or keys[native[name]] == "bad"
    )
    assert {"code": exit_code([planned])} == oracle(
        "Plan", op="exitCode", entries=[[rel, present] for _, rel, present, _ in rows]
    )
